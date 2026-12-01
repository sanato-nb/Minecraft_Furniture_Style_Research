"""Bounded orthographic box renderer for procedural fixtures."""

from math import cos, sin

import numpy as np

# x-, x+, y-, y+, z-, z+. Each UV uses the two varying local axes.
FACE_IDS = (6, 4, 3, 5, 1, 2)


def rotation(angles):
    a, b, c = angles
    rx = np.array(((1, 0, 0), (0, cos(a), -sin(a)), (0, sin(a), cos(a))))
    ry = np.array(((cos(b), 0, sin(b)), (0, 1, 0), (-sin(b), 0, cos(b))))
    rz = np.array(((cos(c), -sin(c), 0), (sin(c), cos(c), 0), (0, 0, 1)))
    return rz @ ry @ rx


def intersect(origins, direction, center, dimensions, angles):
    half = np.asarray(dimensions) / 2
    rotate = rotation(angles)
    local = (origins - center) @ rotate
    ray = direction @ rotate
    parallel = np.abs(ray) < 1e-15
    outside = np.any(parallel & (np.abs(local) > half), axis=-1)
    denom = np.where(parallel, 1, ray)
    a, b = (-half - local) / denom, (half - local) / denom
    entry = np.where(parallel, -np.inf, np.minimum(a, b))
    leave = np.where(parallel, np.inf, np.maximum(a, b)).min(axis=-1)
    axis = entry.argmax(axis=-1)
    distance = entry.max(axis=-1)
    visible = ~outside & (distance >= 0) & (distance <= leave)
    face = axis * 2 + (ray[axis] < 0)
    hit = local + np.where(visible, distance, 0)[..., None] * ray
    x, y, z = np.moveaxis((hit + half) / (2 * half), -1, 0)
    us = np.stack((1-y, y, x, 1-x, x, x), axis=-1)
    vs = np.stack((z, z, z, z, 1-y, y), axis=-1)
    selected_u = np.take_along_axis(us, face[..., None], axis=-1)[..., 0]
    selected_v = np.take_along_axis(vs, face[..., None], axis=-1)[..., 0]
    return np.where(visible, distance, np.inf), np.asarray(FACE_IDS)[face], selected_u, selected_v


def render(origins, direction, boxes):
    """Nearest front surface of each box, straight RGBA8, source-over in byte color space."""
    shape = origins.shape[:-1]
    if not boxes:
        return np.zeros(shape + (4,), np.uint8), np.zeros(shape, np.uint8)
    depths, ids, samples = [], [], []
    for index, (center, dimensions, angles, texture) in enumerate(boxes):
        depth, face, u, v = intersect(origins, direction, center, dimensions, angles)
        h, w = texture.shape[:2]
        x = np.clip(np.floor(u * w), 0, w - 1).astype(int)
        y = np.clip(np.floor((1.0 - v) * h), 0, h - 1).astype(int)
        color = texture[y, x].copy()
        color[~np.isfinite(depth)] = 0
        depths.append(depth)
        ids.append(face + 6 * index)
        samples.append(color)
    colors = np.stack(samples, axis=-2)
    face_ids = np.stack(ids, axis=-1)
    order = np.argsort(np.stack(depths, axis=-1), axis=-1, kind="stable")
    premultiplied = np.zeros(shape + (3,))
    opacity = np.zeros(shape)
    face = np.zeros(shape, np.uint8)
    for layer in range(len(boxes) - 1, -1, -1):
        slot = order[..., layer, None]
        rgba = np.take_along_axis(colors, slot[..., None], axis=-2)[..., 0, :] / 255
        alpha = rgba[..., 3]
        premultiplied = rgba[..., :3] * alpha[..., None] + premultiplied * (1 - alpha[..., None])
        opacity = alpha + opacity * (1 - alpha)
        face = np.where(alpha > 0, np.take_along_axis(face_ids, slot, axis=-1)[..., 0], face)
    rgb = np.divide(premultiplied, opacity[..., None], out=np.zeros_like(premultiplied),
                    where=opacity[..., None] > 0)
    return np.rint(np.concatenate((rgb, opacity[..., None]), axis=-1) * 255).astype(np.uint8), face.astype(np.uint8)


def state_boxes(base, detail, active):
    """Fixed two-part fixture: visible toggles detail, powered rotates it 90 degrees."""
    visible, powered = active
    return [base, (detail[0], detail[1], (0, 0, powered * np.pi / 2), detail[3])] if visible else [base]


def regression_checks():
    y, x = np.mgrid[:2, :2]
    rays = np.stack((x - .5, .5 - y, np.full_like(x, 4)), axis=-1)
    direction = np.array((0, 0, -1))
    base = ((0, 0, 0), (2, 2, .5), (0, 0, 0), np.array([[[0, 0, 255, 255]]], dtype=np.uint8))
    pixels = np.array([[[255, 0, 0, 0], [255, 0, 0, 128]],
                       [[255, 0, 0, 255], [255, 0, 0, 0]]], dtype=np.uint8)
    detail = ((0, 0, 1), (2, 2, .5), (0, 0, 0), pixels)
    blue, mixed, red = [0, 0, 255, 255], [128, 0, 127, 255], [255, 0, 0, 255]
    reference = {(False, False): ([[blue, blue], [blue, blue]], [[2, 2], [2, 2]]),
                 (False, True): ([[blue, blue], [blue, blue]], [[2, 2], [2, 2]]),
                 (True, False): ([[blue, mixed], [red, blue]], [[2, 8], [8, 2]]),
                 (True, True): ([[mixed, blue], [blue, red]], [[8, 2], [2, 8]])}
    for state, (expected_rgb, expected_face) in reference.items():
        actual = render(rays, direction, state_boxes(base, detail, state))
        if actual[0].tolist() != expected_rgb or actual[1].tolist() != expected_face:
            raise ValueError(f"State/alpha regression: {state}")
    rotations = ([[blue, mixed], [red, blue]], [[mixed, blue], [blue, red]],
                 [[blue, red], [mixed, blue]], [[red, blue], [blue, mixed]])
    for turn, expected in enumerate(rotations):
        rotated = (detail[0], detail[1], (0, 0, turn * np.pi / 2), detail[3])
        if render(rays, direction, [base, rotated])[0].tolist() != expected:
            raise ValueError(f"Orientation regression: {turn}")
    return {"states": 4, "orientations": 4, "alpha_values": [0, 128, 255], "pixels_compared": 32}
