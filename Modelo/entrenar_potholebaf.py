"""Entrenamiento de PotholeBAF-Net sobre imágenes RGB y máscaras binarias de 572×572.

Ejecutar con .venv/bin/python entrenar_potholebaf.py desde este proyecto.
Cada corrida conserva el mejor modelo y su umbral calibrado en validación.
"""
import argparse
import csv
import json
import math
import os
import random
import statistics
import tempfile
import subprocess
import sys
import time
from contextlib import nullcontext
from datetime import datetime
from pathlib import Path

os.environ.setdefault("NO_ALBUMENTATIONS_UPDATE", "1")
import albumentations as A
import cv2
import numpy as np
import torch
from torch.nn import functional as F
from torch.utils.data import DataLoader, Dataset

from potholebaf.model import PotholeBAFNet

SIZE = 572
PAPER_SEEDS = (42, 123, 2026)
THRESHOLDS = tuple(i / 40 for i in range(2, 33))
PROJECT = Path(__file__).resolve().parent
WORKSPACE = PROJECT.parent
LOSS_PARAMETERS = {
    "lambda_bce": 0.3, "lambda_ft": 0.7, "alpha_fp": 0.7,
    "beta_fn": 0.3, "gamma": 0.75, "s": 1.0,
}


def transforms(training, seed):
    ops = []
    if training:
        ops = [
            A.HorizontalFlip(p=0.5),
            A.VerticalFlip(p=0.2),
            A.RandomRotate90(p=0.3),
            A.Affine(scale=(0.85, 1.15), translate_percent=(-0.08, 0.08),
                     rotate=(-20, 20), keep_ratio=True, mask_interpolation=cv2.INTER_NEAREST,
                     border_mode=cv2.BORDER_CONSTANT, fill=0, fill_mask=0, p=0.5),
            A.OneOf([A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2),
                     A.CLAHE(), A.RandomGamma(gamma_limit=(80, 120))], p=0.6),
            A.OneOf([A.GaussianBlur(), A.MotionBlur(), A.MedianBlur()], p=0.25),
            A.OneOf([A.HueSaturationValue(), A.RGBShift(), A.ToGray()], p=0.25),
            A.GaussNoise(p=0.2),
        ]
    ops.append(A.Normalize(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)))
    return A.Compose(ops, seed=seed)


class Frames(Dataset):
    def __init__(self, root, split, seed):
        folder = root / split
        images = {p.stem: p for p in (folder / "images").glob("*.jpg")}
        masks = {p.stem: p for p in (folder / "masks").glob("*.png")}
        if not images or images.keys() != masks.keys():
            raise ValueError(f"Faltan imágenes o máscaras emparejadas en {folder}")
        self.pairs = [(images[k], masks[k]) for k in sorted(images)]
        self.transform = transforms(split == "train", seed)

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, idx):
        image_path, mask_path = self.pairs[idx]
        image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
        if image is None or mask is None or image.shape[:2] != (SIZE, SIZE) or mask.shape != (SIZE, SIZE):
            raise ValueError(f"Par ilegible o distinto de {SIZE}×{SIZE}: {image_path}, {mask_path}")
        sample = self.transform(image=cv2.cvtColor(image, cv2.COLOR_BGR2RGB), mask=mask)
        rgb = torch.from_numpy(np.ascontiguousarray(sample["image"].transpose(2, 0, 1)))
        binary = torch.from_numpy((sample["mask"] > 0).astype(np.float32)).unsqueeze(0)
        return rgb, binary


def loss_function(logits, target):
    # Ecs. 34–37. Reducción sobre los píxeles de todo el lote en precisión simple.
    logits = logits.float()
    bce = F.binary_cross_entropy_with_logits(logits, target)
    prob = logits.sigmoid()
    tp = (prob * target).sum()
    fp = (prob * (1 - target)).sum()
    fn = ((1 - prob) * target).sum()
    cfg = LOSS_PARAMETERS
    index = (tp + cfg["s"]) / (tp + cfg["alpha_fp"] * fp + cfg["beta_fn"] * fn + cfg["s"])
    error = (1 - index).clamp_min(0)
    # At perfect overlap use zero loss and a finite subgradient.
    safe_error = torch.where(error > 0, error, torch.ones_like(error))
    focal = torch.where(error > 0, safe_error.pow(cfg["gamma"]), torch.zeros_like(error))
    return cfg["lambda_bce"] * bce + cfg["lambda_ft"] * focal


def metrics(tp, fp, fn, tn):
    tp, fp, fn, tn = map(int, (tp, fp, fn, tn))
    dice = 2 * tp / max(2 * tp + fp + fn, 1)
    return {
        "iou": tp / max(tp + fp + fn, 1),
        "dice": dice,
        "f1": dice,
        "precision": tp / max(tp + fp, 1),
        "recall": tp / max(tp + fn, 1),
        "mcc": (tp * tn - fp * fn) / max(math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)), 1),
    }


def autocast_context(device):
    return torch.autocast("cuda", dtype=torch.float16) if device.type == "cuda" else nullcontext()


def log_batches(loader, label):
    started = last = time.monotonic()
    for index, batch in enumerate(loader, 1):
        yield batch
        now = time.monotonic()
        if index == 1 or index == len(loader) or now - last >= 60:
            elapsed = now - started
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} | {label} | lote {index}/{len(loader)} "
                  f"({100 * index / len(loader):.1f}%) | {index / max(elapsed, .001):.2f} lotes/s",
                  flush=True)
            last = now


@torch.inference_mode()
def evaluate(model, loader, device, thresholds, label, with_loss=False):
    """Acumula la matriz de confusión global para cada umbral con una sola inferencia."""
    model.eval()
    thresholds = np.asarray(thresholds, dtype=np.float32)
    width = len(thresholds) + 1
    histogram = np.zeros((2, width), dtype=np.int64)
    loss_sum = torch.zeros((), device=device)
    for image, target in log_batches(loader, label):
        with autocast_context(device):
            logits = model(image.to(device))
        if with_loss:
            loss_sum += loss_function(logits, target.to(device)) * len(image)
        probability = logits.float().sigmoid().cpu().numpy().ravel()
        # side=left implica que la igualdad exacta es fondo (ecuación 39).
        bins = np.searchsorted(thresholds, probability, side="left")
        labels = target.numpy().ravel().astype(np.intp)
        histogram += np.bincount(bins + width * labels, minlength=2 * width).reshape(2, width)
    negative, positive = histogram
    tn, fn = negative.cumsum()[:-1], positive.cumsum()[:-1]
    fp, tp = negative.sum() - tn, positive.sum() - fn
    scores = [metrics(*counts) for counts in zip(tp, fp, fn, tn)]
    return scores, (loss_sum.item() / len(loader.dataset) if with_loss else None)


def seed_worker(_):
    seed = torch.initial_seed() % 2**32
    random.seed(seed)
    np.random.seed(seed)
    torch.utils.data.get_worker_info().dataset.transform.set_random_seed(seed)
    cv2.setNumThreads(0)


def train_epoch(model, loader, optimizer, scaler, device, label):
    model.train()
    total = torch.zeros((), device=device)
    intersection = torch.zeros((), dtype=torch.int64, device=device)
    union = torch.zeros_like(intersection)
    for image, mask in log_batches(loader, label):
        image, mask = image.to(device), mask.to(device)
        optimizer.zero_grad(set_to_none=True)
        with autocast_context(device):
            logits = model(image)
        loss = loss_function(logits, mask)
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        total += loss.detach() * image.shape[0]
        pred = logits.detach() > 0
        truth = mask.bool()
        intersection += torch.count_nonzero(pred & truth)
        union += torch.count_nonzero(pred | truth)
    return total.item() / len(loader.dataset), intersection.item() / max(union.item(), 1)


def save_checkpoint(path, checkpoint):
    tmp = path.with_suffix(".tmp")
    torch.save(checkpoint, tmp)
    tmp.replace(path)


def run_seed(args, seed, output, device):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    cv2.setNumThreads(0)
    loaders = {}
    for split in ("train", "val", "test"):
        loaders[split] = DataLoader(
            Frames(args.data, split, seed), batch_size=args.batch_size, shuffle=split == "train",
            num_workers=args.workers, worker_init_fn=seed_worker,
            generator=torch.Generator().manual_seed(seed),
            persistent_workers=False, pin_memory=device.type == "cuda",
        )
    sizes = " | ".join(f"{split}: {len(loader.dataset)} pares" for split, loader in loaders.items())
    print(f"Semilla {seed} | {sizes}", flush=True)
    model = PotholeBAFNet(pretrained=args.pretrained).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs, eta_min=0)
    scaler = torch.amp.GradScaler("cuda", enabled=device.type == "cuda")
    best_path = output / "mejor.pt"
    # Per-epoch histories and optimizer/RNG state form an atomic resume point.
    last_path = output / "ultimo.pt"
    rows = []
    best_iou = -1.0
    best_slot = 0
    if last_path.exists():
        state = torch.load(last_path, map_location="cpu", weights_only=True)
        model.load_state_dict(state["model"])
        optimizer.load_state_dict(state["optimizer"])
        scheduler.load_state_dict(state["scheduler"])
        scaler.load_state_dict(state["scaler"])
        torch.set_rng_state(state["torch_rng"])
        if device.type == "cuda":
            torch.cuda.set_rng_state_all(state["device_rng"])
        elif device.type == "mps":
            torch.mps.set_rng_state(state["device_rng"])
        rows, best_iou, best_slot = state["rows"], state["best_iou"], state["best_slot"]
        del state
        print(f"Semilla {seed} | reanudando tras la época {len(rows)}", flush=True)

    with (output / "historial.csv").open("w", newline="") as handle:
        history = csv.writer(handle)
        history.writerow(["epoca", "lr", "perdida_train", "iou_val_umbral_0_5",
                          "perdida_val", "iou_train_umbral_0_5"])
        history.writerows(rows)
        handle.flush()
        for epoch in range(len(rows) + 1, args.epochs + 1):
            epoch_seed = (seed + epoch - 1) % 2**32
            loaders["train"].dataset.transform.set_random_seed(epoch_seed)
            for loader in loaders.values():
                loader.generator.manual_seed(epoch_seed)
            label = f"semilla {seed} | época {epoch}/{args.epochs}"
            lr = optimizer.param_groups[0]["lr"]
            loss, train_iou = train_epoch(model, loaders["train"], optimizer, scaler, device, label + " | train")
            scores, val_loss = evaluate(model, loaders["val"], device, [0.5], label + " | val", True)
            iou = scores[0]["iou"]
            scheduler.step()
            if not all(map(math.isfinite, (loss, val_loss, train_iou, iou))):
                raise FloatingPointError(f"Pérdida o IoU no finita en época {epoch}")
            if iou > best_iou:
                best_iou = iou
                best_slot = 1 - best_slot
                save_checkpoint(output / f"seleccion_{best_slot}.pt", {
                    "model": model.state_dict(), "epoch": epoch, "seed": seed,
                    "size": SIZE, "val_iou_at_0.5": iou,
                })
            rows.append([epoch, lr, loss, iou, val_loss, train_iou])
            device_rng = None
            if device.type == "cuda":
                device_rng = torch.cuda.get_rng_state_all()
            elif device.type == "mps":
                device_rng = torch.mps.get_rng_state()
            save_checkpoint(last_path, {
                "model": model.state_dict(), "optimizer": optimizer.state_dict(),
                "scheduler": scheduler.state_dict(), "scaler": scaler.state_dict(),
                "torch_rng": torch.get_rng_state(), "device_rng": device_rng,
                "rows": rows, "best_iou": best_iou, "best_slot": best_slot,
            })
            history.writerow(rows[-1])
            handle.flush()
            print(f"Semilla {seed} | época {epoch}/{args.epochs} | pérdida train {loss:.5f} "
                  f"| pérdida val {val_loss:.5f} | IoU train {train_iou:.5f} | IoU val {iou:.5f}",
                  flush=True)

    checkpoint = torch.load(output / f"seleccion_{best_slot}.pt", map_location="cpu", weights_only=True)
    model.load_state_dict(checkpoint["model"])
    candidates, _ = evaluate(model, loaders["val"], device, THRESHOLDS, f"semilla {seed} | umbrales val")
    top = max(range(len(candidates)), key=lambda i: candidates[i]["iou"])
    threshold = THRESHOLDS[top]
    checkpoint["threshold"] = threshold
    save_checkpoint(best_path, checkpoint)
    result = {
        "seed": seed, "best_epoch": checkpoint["epoch"], "threshold": threshold,
        "val": candidates[top], "test": evaluate(model, loaders["test"], device, [threshold], f"semilla {seed} | prueba")[0][0],
    }
    temp = output / "metricas.tmp"
    temp.write_text(json.dumps(result, indent=2), encoding="utf-8")
    temp.replace(output / "metricas.json")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=WORKSPACE / "Dataset Entrenamiento")
    parser.add_argument("--resume", type=Path, help="Directorio de una ejecución interrumpida, con iguales opciones.")
    parser.add_argument("--out", type=Path, default=WORKSPACE / "Resultados Entrenamiento" / "runs")
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--seeds", nargs="+", type=int, default=PAPER_SEEDS)
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"), default="auto")
    parser.add_argument("--pretrained", action=argparse.BooleanOptionalAction, default=True,
                        help="Inicializa EfficientNet-B3 con pesos ImageNet (predeterminado).")
    args = parser.parse_args()
    if min(args.epochs, args.batch_size) < 1 or args.workers < 0:
        parser.error("epochs y batch-size deben ser positivos y workers no negativo")
    if len(set(args.seeds)) != len(args.seeds) or any(s < 0 or s >= 2**32 for s in args.seeds):
        parser.error("seeds requiere semillas únicas en [0, 2^32)")
    if args.device == "auto":
        args.device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    device = torch.device(args.device)
    args.out.mkdir(parents=True, exist_ok=True)
    output = args.resume or Path(tempfile.mkdtemp(prefix=f"potholebaf_{datetime.now():%Y%m%d_%H%M%S}_", dir=args.out))
    config = dict(vars(args), input_size=[SIZE, SIZE], output_size=[SIZE, SIZE],
                  optimizer="AdamW", lr=3e-4, weight_decay=1e-4,
                  scheduler="CosineAnnealingLR", eta_min=0, t_max=args.epochs,
                  checkpoint_threshold=0.5, threshold_grid=THRESHOLDS, threshold_step=0.025,
                  post_processing=False, loss=LOSS_PARAMETERS,
                  transformer_layers=2, attention_heads=4, embedding_dim=256, ffn_dim=512,
                  transformer_dropout=0.05, decoder_channels=[192, 128, 80, 48],
                  cuda_amp=device.type == "cuda", torch_version=torch.__version__,
                  albumentations_version=A.__version__)
    config_path = output / "config.json"
    serialized = json.loads(json.dumps(config, default=str))
    if args.resume:
        original = json.loads(config_path.read_text())
        for key in ("data", "batch_size", "epochs", "seeds", "device", "workers", "pretrained"):
            if original[key] != serialized[key]:
                parser.error(f"Para reanudar, {key} debe valer {original[key]}")
    else:
        config_path.write_text(json.dumps(serialized, indent=2), encoding="utf-8")
    print(f"Dispositivo {device} | {args.epochs} épocas por semilla | batch {args.batch_size} | {output}", flush=True)
    results = []
    for seed in args.seeds:
        run = output / f"seed_{seed}"
        run.mkdir(exist_ok=bool(args.resume))
        metrics_file = run / "metricas.json"
        if args.resume and metrics_file.exists():
            results.append(json.loads(metrics_file.read_text()))
        else:
            results.append(run_seed(args, seed, run, device))
    summary = {}
    for split in ("val", "test"):
        summary[split] = {}
        for name in results[0][split]:
            scores = [r[split][name] for r in results]
            summary[split][name] = {"media": statistics.mean(scores),
                                    "desv_muestral": statistics.stdev(scores) if len(scores) > 1 else None}
    (output / "resumen.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Resultados y checkpoints en {output}", flush=True)
    if args.epochs == 40:
        subprocess.run([sys.executable, str(PROJECT / "generar_reporte_entrenamiento.py"), str(output)], check=True)


if __name__ == "__main__":
    main()
