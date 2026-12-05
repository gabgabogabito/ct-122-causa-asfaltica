"""Inferencia por fotograma y mediciones sobre una nube organizada en milímetros."""

import base64
import hashlib
import io
import json
from functools import lru_cache
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, UnidentifiedImageError
from scipy import ndimage as ndi
from scipy.io import loadmat, whosmat
from scipy.optimize import linear_sum_assignment
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = ROOT / "Modelo"
FAN = ROOT / "Dataset 3D para testear el modelo" / "Fan"
sys.path.insert(0, str(MODEL))
from evaluar_fan_3d import MIN_REF_PIXELS, metrics, predict
from geometria_fan import fit_plane, footprint, ray_calibration
from potholebaf.model import PotholeBAFNet

MAX_PIXELS = 4_000_000
CLOUD_BUDGET = 20_000
DEFAULT_RGB_SCALE = 0.80


@lru_cache(maxsize=1)
def _network():
    torch.set_num_threads(3)
    checkpoint = torch.load(MODEL / "pesos" / "PotholeBAF-Net_semilla42_mejor.pt",
                            weights_only=True, map_location="cpu")
    model = PotholeBAFNet(pretrained=False).eval()
    model.load_state_dict(checkpoint["model"])
    return model, float(checkpoint["threshold"])


@lru_cache(maxsize=1)
def _known_files():
    cases = json.loads((HERE / "referencias.json").read_text())
    return ({row["rgb_sha256"]: row["case"] for row in cases},
            {row["xyz_sha256"]: row["case"] for row in cases},
            {row["case"]: row["scale"] for row in cases if "scale" in row})


def _hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _load_files(rgb_path, xyz_path):
    rgb_hashes, xyz_hashes, _ = _known_files()
    rgb_case = rgb_hashes.get(_hash(rgb_path))
    xyz_case = xyz_hashes.get(_hash(xyz_path))
    if rgb_case != xyz_case:
        raise ValueError("Los archivos no forman el mismo par de Fan. Selecciona el RGB y el XYZ del mismo fotograma.")
    try:
        with Image.open(rgb_path) as image:
            w, h = image.size
            if min(w, h) < 16 or w * h > MAX_PIXELS:
                raise ValueError("El RGB debe tener al menos 16 píxeles por lado y hasta 4 megapíxeles.")
            rgb = np.asarray(image.convert("RGB"))
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as exc:
        raise ValueError("No se pudo abrir la imagen RGB.") from exc
    try:
        fields = {name: (shape, dtype) for name, shape, dtype in whosmat(xyz_path)}
    except Exception as exc:
        raise ValueError("Usa un archivo MATLAB (.mat) de Fan con la variable xyzPoints.") from exc
    if "xyzPoints" not in fields:
        raise ValueError("Falta la variable xyzPoints en el archivo MATLAB.")
    shape, dtype = fields["xyzPoints"]
    if shape != (h, w, 3) or dtype not in ("single", "double"):
        raise ValueError("xyzPoints debe ser una matriz real H × W × 3 con las mismas dimensiones que el RGB.")
    try:
        xyz = loadmat(xyz_path, variable_names=["xyzPoints"])["xyzPoints"]
    except Exception as exc:
        raise ValueError("No se pudo leer la matriz xyzPoints del archivo MATLAB.") from exc
    if not np.issubdtype(xyz.dtype, np.floating):
        raise ValueError("Las coordenadas de xyzPoints deben ser números reales.")
    manual = None
    if rgb_case is not None:
        with Image.open(FAN / rgb_case / "label.png") as image:
            manual = np.asarray(image.convert("RGB"))[..., 0] > 0
        if manual.shape != (h, w):
            raise ValueError("La anotación de Fan tiene dimensiones incompatibles.")
    return rgb, xyz, manual, rgb_case


def _camera(xyz):
    samples = xyz[::40, ::40]
    good = np.isfinite(samples).all(2) & (samples[..., 2] > 0)
    if good.sum() >= 12:
        ray, error = ray_calibration(xyz)
    else:
        # En un recorte pequeño la cuadrícula de 40 px de Fan puede tener sólo un punto.
        stride = max(1, min(xyz.shape[:2]) // 24)
        samples = xyz[::stride, ::stride]
        valid = np.isfinite(samples).all(2) & (samples[..., 2] > 0)
        y, x = np.nonzero(valid)
        if len(y) < 12:
            raise ValueError("Faltan puntos XYZ válidos para reconstruir los rayos de cámara.")
        design = np.column_stack((x * stride, y * stride, np.ones(len(x))))
        xy_over_z = samples[valid, :2] / samples[valid, 2, None]
        ray, _, rank, _ = np.linalg.lstsq(design, xy_over_z, rcond=None)
        if rank < 3:
            raise ValueError("Los puntos XYZ deben cubrir una superficie bidimensional.")
        error = float(np.abs(design @ ray - xy_over_z).max())
    pixel_scales = np.linalg.svd(ray[:2], compute_uv=False)
    if pixel_scales[-1] <= 1e-12 or error > pixel_scales[-1] * .5:
        raise ValueError("El XYZ no corresponde a una nube organizada en coordenadas de cámara como la de Fan.")
    return ray


def _image_mask(mask):
    # Un índice transparente para el fondo y otro blanco para los píxeles de bache.
    image = Image.fromarray(mask.astype(np.uint8)).convert("P")
    image.putpalette([0, 0, 0, 255, 255, 255])
    stream = io.BytesIO()
    image.save(stream, "PNG", transparency=0, bits=1)
    return "data:image/png;base64," + base64.b64encode(stream.getvalue()).decode("ascii")


def _components(mask):
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    ids = np.where(stats[1:, cv2.CC_STAT_AREA] >= MIN_REF_PIXELS)[0] + 1
    return labels, {int(i): stats[i] for i in ids}


def _pairings(pred, pred_stats, manual, manual_stats):
    pred_ids = list(pred_stats)
    ref_ids = list(manual_stats)
    paired = {}
    if pred_ids and ref_ids:
        active = (pred > 0) & (manual > 0)
        codes, overlaps = np.unique(np.stack((pred[active], manual[active]), axis=1), axis=0,
                                    return_counts=True)
        ps = {i: k for k, i in enumerate(pred_ids)}
        rs = {i: k for k, i in enumerate(ref_ids)}
        scores = np.zeros((len(ps), len(rs)))
        for (p, r), overlap in zip(codes.tolist(), overlaps):
            if p in ps and r in rs:
                union = pred_stats[p][-1] + manual_stats[r][-1] - overlap
                scores[ps[p], rs[r]] = overlap / union
        rows, cols = linear_sum_assignment(scores, maximize=True)
        paired = {pred_ids[p]: ref_ids[r] for p, r in zip(rows, cols) if scores[p, r] > 0}
    order = sorted(pred_ids, key=lambda i: -int(pred_stats[i][-1]))
    return [(p, paired.get(p)) for p in order] + [(None, r) for r in ref_ids if r not in paired.values()]


def severidad(diameter, depth, area):
    """ASTM D6433-18, tabla X1.1 y § X1.17.1.2. Unidades: mm y cm²."""
    if diameter is None or depth is None:
        return None, "Geometría insuficiente", None
    if diameter > 750:
        equivalent_count = area / 5000. if area is not None else None
        return ("M" if depth <= 25 else "H"), "Diámetro superior a 750 mm · § X1.17.1.2", equivalent_count
    limits = []
    if diameter < 100:
        limits.append("diámetro < 100 mm")
    if depth < 13:
        limits.append("profundidad menor a 1 cm (mínimo ASTM: 13 mm)" if depth < 10
                      else "profundidad < 13 mm")
    if limits:
        return None, "Fuera de tabla · " + " y ".join(limits), None
    col = 0 if diameter < 200 else 1 if diameter < 450 else 2
    row = 0 if depth <= 25 else 1 if depth <= 50 else 2
    return (("L", "L", "M"), ("L", "M", "H"), ("M", "M", "H"))[row][col], "Tabla X1.1 · ASTM D6433-18", None


def _basis(normal):
    horizontal = np.array([1., 0., 0.])
    if abs(horizontal @ normal) > .92:
        horizontal = np.array([0., 1., 0.])
    u = horizontal - (horizontal @ normal) * normal
    u /= np.linalg.norm(u)
    return np.column_stack((u, np.cross(normal, u), normal))


def _dimensions(mask, left, top, ray, center, normal):
    # Los cuatro vértices de las celdas del borde mantienen el tamaño físico del píxel.
    edge = mask & ~ndi.binary_erosion(mask, border_value=0)
    y, x = np.nonzero(edge)
    xy = np.column_stack((x + left, y + top))
    vertices = (xy[:, None] + np.array([[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]])).reshape(-1, 2)
    directions = np.column_stack((vertices @ ray[:2] + ray[2], np.ones(len(vertices))))
    t = (center @ normal) / (directions @ normal)
    if not np.isfinite(t).all() or np.any(t <= 0):
        raise ValueError("El contorno cruza el horizonte del plano estimado.")
    local = (directions * t[:, None] - center) @ _basis(normal)[:, :2]
    _, (length, width), _ = cv2.minAreaRect(local.astype(np.float32))
    return (length + width) / 2.


def _measure(mask, occupied, xyz, valid, left, top, ray, clipped):
    inside = mask & valid
    data = dict(label="Bache", area_cm2=None, diameter_mm=None, depth_mm=None,
                depth_p95_mm=None, depth_raw_max_mm=None, severity=None,
                severity_reason="Geometría insuficiente", coverage=float(inside.sum() / mask.sum()),
                equivalent_count=None, pavement_noise_p95_mm=None)
    dist = ndi.distance_transform_edt(~mask)
    ring = (dist > 8) & (dist <= 40) & valid & ~occupied
    if ring.sum() < 30:
        return data, None
    ring_points = xyz[ring]
    center, normal, _, noise = fit_plane(ring_points)
    data["pavement_noise_p95_mm"] = float(noise)
    try:
        data["area_cm2"] = float(footprint(mask, top, left, ray, center, normal) / 100.)
        data["diameter_mm"] = float(_dimensions(mask, left, top, ray, center, normal))
    except ValueError:
        pass
    if inside.any():
        depths = (center - xyz[inside]) @ normal
        data["depth_p95_mm"] = max(0., float(np.percentile(depths, 95)))
        data["depth_raw_max_mm"] = max(0., float(depths.max()))
        data["depth_mm"] = data["depth_raw_max_mm"]
    severity, reason, number = severidad(data["diameter_mm"], data["depth_mm"], data["area_cm2"])
    if clipped:
        severity, reason, number = None, "Contorno recortado por el borde de la imagen", None
    data.update(severity=severity, severity_reason=reason, equivalent_count=number)
    return data, (center, normal)


def _encoded(array):
    return base64.b64encode(np.ascontiguousarray(array).tobytes()).decode("ascii")


def _sample(indices, limit, rng):
    return indices if len(indices) <= limit else rng.choice(indices, size=limit, replace=False)


def _cloud(rgb, xyz, valid, pred, manual, plane, budget):
    if plane is None:
        return None
    center, normal = plane
    flags = pred.astype(np.uint8) + 2 * manual.astype(np.uint8)
    union = flags > 0
    boundary = (union ^ ndi.binary_erosion(union)) & valid
    rng = np.random.default_rng(42)
    zones = [np.flatnonzero(boundary), np.flatnonzero(union & valid & ~boundary),
             np.flatnonzero(~union & valid)]
    caps = [min(len(zone), int(budget * fraction)) for zone, fraction in zip(zones, (.12, .52, .36))]
    for i in (1, 2, 0):
        caps[i] += min(budget - sum(caps), len(zones[i]) - caps[i])
    indices = np.concatenate([_sample(z, cap, rng) for z, cap in zip(zones, caps)])
    if not len(indices):
        return None
    yy, xx = np.unravel_index(indices, valid.shape)
    points = (xyz[yy, xx] - center) @ _basis(normal)
    flags = flags[yy, xx]
    focus = points[flags > 0] if np.any(flags) else points
    points[:, :2] -= np.median(focus[:, :2], axis=0)
    return dict(count=len(points), positions=_encoded(points.astype("<f4")),
                colors=_encoded(rgb[yy, xx]), flags=_encoded(flags))


def _rectangle(stats):
    x0 = min(int(s[0]) for s in stats)
    y0 = min(int(s[1]) for s in stats)
    x1 = max(int(s[0] + s[2]) for s in stats)
    y1 = max(int(s[1] + s[3]) for s in stats)
    return x0, y0, x1 - x0, y1 - y0


def _differences(pred, ref):
    if pred is None or ref is None:
        return None, None
    errors, percents = {}, {}
    for key in ("area_cm2", "depth_mm", "diameter_mm"):
        pv, rv = pred[key], ref[key]
        diff = abs(pv - rv) if pv is not None and rv is not None else None
        errors[key] = diff
        percents[key] = 100 * diff / rv if diff is not None and rv else None
    return errors, percents


def analizar(rgb_path, xyz_path):
    """Analiza un par subido; la referencia sólo se recupera si coinciden ambos SHA-256."""
    rgb, xyz, manual, case = _load_files(Path(rgb_path), Path(xyz_path))
    height, width = rgb.shape[:2]
    ray = _camera(xyz)
    network, threshold = _network()
    _, _, demo_scales = _known_files()
    scale = demo_scales.get(case, DEFAULT_RGB_SCALE)
    pred = predict(network, rgb, threshold, scale=scale)
    iou = metrics(manual, pred)["IoU"] if manual is not None else None
    pred_cc, pred_stats = _components(pred)
    manual_cc, ref_stats = _components(manual) if manual is not None else (np.zeros_like(pred_cc), {})
    pairs = _pairings(pred_cc, pred_stats, manual_cc, ref_stats)
    valid = np.isfinite(xyz).all(axis=2) & (xyz[..., 2] > 0)
    objects = []
    budget = min(CLOUD_BUDGET, max(128, 200_000 // max(1, len(pairs))))
    for i, (p, r) in enumerate(pairs, start=1):
        stats = ([pred_stats[p]] if p is not None else []) + ([ref_stats[r]] if r is not None else [])
        x, y, w, h = _rectangle(stats)
        margin = max(48, round(.25 * max(w, h)))
        x0, y0 = max(0, x - margin), max(0, y - margin)
        region = np.s_[y0:min(height, y + h + margin), x0:min(width, x + w + margin)]
        coords, good = xyz[region], valid[region]
        estimates, planes, masks = [], [], []
        for cc, idx, table in ((pred_cc, p, pred_stats), (manual_cc, r, ref_stats)):
            labels = cc[region]
            mask = labels == idx if idx is not None else np.zeros(good.shape, bool)
            masks.append(mask)
            if idx is None:
                estimates.append(None)
                planes.append(None)
                continue
            left, top, ew, eh, _ = table[idx]
            clipped = left == 0 or top == 0 or left + ew == width or top + eh == height
            estimate, plane = _measure(mask, labels > 0, coords, good, x0, y0, ray, clipped)
            estimates.append(estimate)
            planes.append(plane)
        prediction, reference = estimates
        errors, percentages = _differences(prediction, reference)
        cloud = _cloud(rgb[region], coords, good, *masks, planes[0] or planes[1], budget)
        objects.append(dict(id=i, bbox=[x, y, w, h], prediction=prediction, reference=reference,
                            errors=errors, error_pct=percentages, cloud=cloud))
    return dict(case=case, width=width, height=height, units="mm", iou=iou, threshold=threshold,
                scale=scale, scale_selection="manual_iou" if case in demo_scales else "default",
                prediction_mask=_image_mask(pred), manual_mask=_image_mask(manual) if manual is not None else None,
                objects=objects)
