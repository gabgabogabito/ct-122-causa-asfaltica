import base64
import numpy as np
from scipy import ndimage as ndi
from geometria_fan import fit_plane, footprint, ray_calibration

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
    from medicion import minimum_rectangle
    length, width = minimum_rectangle(local)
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
