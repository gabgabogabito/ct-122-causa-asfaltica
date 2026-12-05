"""Exporta el checkpoint de PotholeBAF-Net para ONNX Runtime Web."""
import argparse
from pathlib import Path
import sys
import torch
import onnx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Modelo"))
from potholebaf.model import PotholeBAFNet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    args.destino.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = torch.load(ROOT / "Modelo/pesos/PotholeBAF-Net_semilla42_mejor.pt", weights_only=True, map_location="cpu")
    model = PotholeBAFNet(pretrained=False).eval()
    model.load_state_dict(checkpoint["model"])
    torch.set_num_threads(3)
    torch.backends.mha.set_fastpath_enabled(False)
    with torch.no_grad():
        torch.onnx.export(model, torch.zeros((1, 3, 572, 572)), args.destino, opset_version=17,
                          dynamo=False, input_names=["rgb"], output_names=["logits"])
    onnx.checker.check_model(args.destino)
    print(f"Modelo verificado: {args.destino}")


if __name__ == "__main__":
    main()
