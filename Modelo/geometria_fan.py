"""Geometría de las nubes organizadas de Fan."""

import numpy as np


def fit_plane(points):
    """Plano ortogonal con pesos biquadrados de Tukey, orientado hacia la cámara."""
    weights = np.ones(len(points))
    for _ in range(15):
        center = np.average(points, axis=0, weights=weights)
        delta = points - center
        normal = np.linalg.eigh((delta * weights[:, None]).T @ delta)[1][:, 0]
        if center @ normal > 0:
            normal = -normal
        residuals = delta @ normal
        median = np.median(residuals)
        sigma = 1.4826 * np.median(abs(residuals - median))
        if sigma < 1e-12:
            break
        u = (residuals - median) / (4.685 * sigma)
        next_weights = np.square(np.maximum(1.0 - u * u, 0))
        if np.max(abs(weights - next_weights)) < 1e-6:
            break
        weights = next_weights
    return center, normal, sigma, np.percentile(abs(residuals), 95)


def ray_calibration(xyz):
    """Comprueba el modelo de cámara pinhole usando los puntos organizados de Fan."""
    stride = 40
    sample = xyz[::stride, ::stride]
    v, u = np.mgrid[:sample.shape[0], :sample.shape[1]] * stride
    valid = np.isfinite(sample).all(2) & (sample[:, :, 2] > 0)
    design = np.column_stack((u[valid], v[valid], np.ones(valid.sum())))
    xy_over_z = sample[valid, :2] / sample[valid, 2, None]
    coefficients = np.linalg.lstsq(design, xy_over_z, rcond=None)[0]
    max_error = float(np.max(np.abs(design @ coefficients - xy_over_z)))
    return coefficients, max_error


def footprint(mask, top, left, coefficients, center, normal):
    """Área de las celdas de la máscara al intersectar sus rayos con el plano sano."""
    v, u = np.nonzero(mask)
    corners = []
    for dx, dy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
        design = np.column_stack((u + left + dx, v + top + dy, np.ones(len(v))))
        directions = np.column_stack((design @ coefficients, np.ones(len(v))))
        distance = (center @ normal) / (directions @ normal)
        if np.any(distance <= 0) or not np.all(np.isfinite(distance)):
            raise ValueError("La máscara contiene rayos sin intersección frente a la cámara")
        corners.append(directions * distance[:, None])
    a, b, c, d = corners
    return abs(np.cross(c - a, d - b) @ normal).sum() / 2


