"""Geometría de un par propio, sin anotaciones de referencia."""
import base64
import json
import numpy as np
from scipy import ndimage as ndi
from scipy.io import loadmat, whosmat
from scipy.spatial import ConvexHull, QhullError

from geometria_fan import fit_plane, footprint, ray_calibration
from motor_geometria import _basis, _camera, _cloud, _measure


def minimum_rectangle(points):
    """Promedio de extremos en los ejes del rectángulo de área mínima."""
    try:
        hull = points[ConvexHull(points).vertices]
    except QhullError as exc:
        raise ValueError("Contorno degenerado.") from exc
    vectors = np.roll(hull, -1, axis=0) - hull
    axes = vectors / np.linalg.norm(vectors, axis=1)[:, None]
    lengths = np.ptp(hull @ axes.T, axis=0)
    widths = np.ptp(hull @ np.column_stack((-axes[:, 1], axes[:, 0])).T, axis=0)
    best = (lengths * widths).argmin()
    return float(lengths[best]), float(widths[best])


def process(path, width, height, rgb_file, mask_file):
    try:
        entries = {name: (shape, dtype) for name, shape, dtype in whosmat(path)}
    except Exception as exc:
        raise ValueError("Usa un MAT de MATLAB v5–v7.2 con la variable xyzPoints.") from exc
    shape, dtype = entries.get("xyzPoints", (None, None))
    if shape != (height, width, 3) or dtype not in ("single", "double"):
        raise ValueError("xyzPoints debe tener forma alto × ancho × 3 y coincidir con el RGB.")
    xyz = loadmat(path, variable_names=["xyzPoints"])["xyzPoints"]
    if not np.issubdtype(xyz.dtype, np.floating):
        raise ValueError("El XYZ debe contener coordenadas reales en milímetros.")
    ray = _camera(xyz)
    rgb = np.fromfile(rgb_file, dtype=np.uint8).reshape(height, width, 4)[:, :, :3]
    mask = np.fromfile(mask_file, dtype=np.uint8).reshape(height, width) > 0
    labels, _ = ndi.label(mask, structure=np.ones((3, 3)))
    counts = np.bincount(labels.ravel())
    eligible = [i for i in np.argsort(-counts[1:]) + 1 if counts[i] >= 64]
    regions = ndi.find_objects(labels)
    objects = []
    for i in eligible:
        rows, cols = regions[i - 1]
        y, x, h, w = rows.start, cols.start, rows.stop - rows.start, cols.stop - cols.start
        margin = max(48, round(.25 * max(w, h)))
        left, top = max(0, x - margin), max(0, y - margin)
        region = np.s_[top:y+h+margin, left:x+w+margin]
        local = labels[region]
        selected = local == i
        coords = xyz[region]
        valid = np.isfinite(coords).all(axis=2) & (coords[..., 2] > 0)
        clipped = x == 0 or y == 0 or x+w == width or y+h == height
        measure, plane = _measure(selected, local > 0, coords, valid, left, top, ray, clipped)
        budget = min(20000, max(128, 200000 // max(1, len(eligible))))
        cloud = _cloud(rgb[region], coords, valid, selected, np.zeros_like(selected), plane, budget)
        objects.append(dict(id=len(objects)+1, bbox=[x, y, w, h], prediction=measure, reference=None, errors=None, cloud=cloud))
    return json.dumps(objects, ensure_ascii=False, allow_nan=False)
