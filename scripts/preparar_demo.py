"""Descarga pares oficiales de Fan y genera sus resultados para el visor."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "Output Final"
VISOR = OUTPUT / "visor"
DATA = ROOT / "Dataset 3D para testear el modelo" / "Fan"
SOURCE = "https://raw.githubusercontent.com/ruirangerfan/stereo_pothole_datasets/master"
FILES = (("rgb", "png", "rgb"), ("ptcloud", "mat", "xyz"), ("label", "png", "label"))


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def download(url, target, digest):
    if target.is_file() and sha256(target) == digest:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as partial:
        temporary = Path(partial.name)
    try:
        with urlopen(url, timeout=60) as response, temporary.open("wb") as file:
            shutil.copyfileobj(response, file)
        if sha256(temporary) != digest:
            raise ValueError(f"SHA-256 distinto del original registrado: {target.name}")
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def prepare(case, info):
    seq, frame = case.split("-")
    folder = OUTPUT / "inputs" / case
    paths = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        tasks = []
        for origin, ext, kind in FILES:
            target = DATA / case / "label.png" if kind == "label" else folder / f"{kind}.{ext}"
            url = f"{SOURCE}/dataset{seq}/{origin}/{frame}.{ext}"
            tasks.append(pool.submit(download, url, target, info[kind + "_sha256"]))
            paths[kind] = target
        for task in tasks:
            task.result()
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("casos", nargs="*", help="IDs de Fan, por ejemplo 2-38 2-02")
    parser.add_argument("--todos", action="store_true", help="Prepara los diez casos de la selección")
    parser.add_argument("--solo-descargar", action="store_true", help="Omite la generación de la demo estática")
    args = parser.parse_args()
    rows = json.loads((VISOR / "referencias.json").read_text())
    records = {r["case"]: r for r in rows if "scale" in r}
    if args.todos and args.casos:
        parser.error("Usa --todos o indica los casos explícitamente.")
    cases = list(records) if args.todos else args.casos or ["2-38"]
    for case in cases:
        if case not in records:
            parser.error(f"Caso fuera de la selección: {case}")
    if not args.solo_descargar:
        sys.path.insert(0, str(VISOR))
        from motor import analizar
    for case in dict.fromkeys(cases):
        print(f"Preparando Fan {case}…", flush=True)
        paths = prepare(case, records[case])
        if args.solo_descargar:
            continue
        result = analizar(paths["rgb"], paths["xyz"])
        target = VISOR / "muestras" / f"{case}.js"
        target.parent.mkdir(exist_ok=True)
        data = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        target.write_text(f"window.recibirResultadoFan({json.dumps(case)},{data});\n", encoding="utf-8")
        print(f"IoU de {case}: {result['iou']:.2%} a escala {result['scale']:.2f}×", flush=True)
    print(f"Pares disponibles en {OUTPUT / 'inputs'}")


if __name__ == "__main__":
    main()
