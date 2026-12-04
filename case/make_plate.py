"""
3D-printed switch plate for the Directionless60 PCB (+ a small fit-test coupon).

Geometry (all mm, origin = board top-left, y down, same as board_meta.json):
  z 3.0 .. 4.5  top skin, 1.5 mm  -> MX clips grab this; 14.05 mm switch cutouts
  z 0.0 .. 3.0  stiffening ribs under the skin, stopping 0.5 mm above the PCB
                (MX: plate top is 5.0 mm above the PCB top)
  badge pocket  88.3 x 20.3 x 2.0 mm in the empty deck right of the space bar,
                for an optional 88 x 20 x 2.0 mm badge/logo insert that sits flush

Built from axis-aligned boxes on a compressed grid, so the mesh is exact and
watertight.  Print TOP FACE UP (ribs on the bed).

  "<KiCad>/bin/python.exe" make_plate.py [--cut 14.05]
"""
import argparse
import json
import os
import struct

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "plate")
META = os.path.join(HERE, "..", "hardware", "board_meta.json")

U = 19.05
BOARD_W, BOARD_H = 15 * U, 97.5
Z_RIB, Z_TOP = 3.0, 4.5             # rib height, total plate thickness
UNDER_X, UNDER_Y = 15.0, 15.6       # pocket under each switch (clips are on N/S faces)
STAB_CUT = (7.4, -7.5, 8.0)         # width, y-top, y-bottom of the through cutout (rel. to key centre)
STAB_UNDER = (9.0, -8.5, 9.0)       # roomier pocket in the rib layer for the housing base
POCKET_W, POCKET_H, POCKET_D = 88.3, 20.3, 2.0


def stab_dx(w):
    if w >= 6:
        return 50.0
    return 11.938 if w >= 2 else None


# Split seam for printing in two halves on a smaller bed: one x per row, always on a
# key boundary (centre of the 5 mm gap between switches); row 4 runs under the space bar,
# clear of its switch and stabilizers.  KERF is the total gap between the halves.
SEAM_X = [8 * U, 7.5 * U, 7.75 * U, 7.25 * U, 7.5 * U]
KERF = 0.2


def seam_voids(H):
    k, v = KERF / 2, []
    for r, x in enumerate(SEAM_X):
        y0 = 0 if r == 0 else r * U
        y1 = H if r == len(SEAM_X) - 1 else (r + 1) * U
        v.append((x - k, y0 - (k if r else 0), x + k, y1 + (0 if r == len(SEAM_X) - 1 else k), 0, Z_TOP))
        if r:
            a, b = sorted((SEAM_X[r - 1], x))
            v.append((a - k, y0 - k, b + k, y0 + k, 0, Z_TOP))
    return v


def seam_x_at(y):
    return np.array(SEAM_X)[np.clip((np.asarray(y) // U).astype(int), 0, len(SEAM_X) - 1)]


def build(keys, outline, pocket, cut, split=False):
    """keys: list of (x, y, w, cut_size).  Returns boxes: list of (x0,y0,x1,y1,z0,z1) voids."""
    voids = seam_voids(outline[1]) if split else []
    for x, y, w, c in keys:
        c = c or cut
        voids.append((x - c / 2, y - c / 2, x + c / 2, y + c / 2, 0, Z_TOP))
        voids.append((x - UNDER_X / 2, y - UNDER_Y / 2, x + UNDER_X / 2, y + UNDER_Y / 2, 0, Z_RIB))
        d = stab_dx(w)
        if d:
            for s in (-1, 1):
                sx = x + s * d
                cw, t, b = STAB_CUT
                voids.append((sx - cw / 2, y + t, sx + cw / 2, y + b, 0, Z_TOP))
                uw, t, b = STAB_UNDER
                voids.append((sx - uw / 2, y + t, sx + uw / 2, y + b, 0, Z_RIB))
    if pocket:
        px0, py0 = pocket
        voids.append((px0, py0, px0 + POCKET_W, py0 + POCKET_H, Z_TOP - POCKET_D, Z_TOP))
    return voxelise(outline, voids)


def voxelise(outline, voids):
    W, H = outline
    xs = sorted({0.0, W, *[max(0, min(W, v)) for b in voids for v in (b[0], b[2])]})
    ys = sorted({0.0, H, *[max(0, min(H, v)) for b in voids for v in (b[1], b[3])]})
    zs = sorted({0.0, Z_TOP, *[v for b in voids for v in (b[4], b[5])]})
    xs, ys, zs = (np.unique(np.round(a, 4)) for a in (xs, ys, zs))
    cx, cy, cz = ((a[1:] + a[:-1]) / 2 for a in (xs, ys, zs))
    solid = np.ones((len(cz), len(cy), len(cx)), bool)
    for x0, y0, x1, y1, z0, z1 in voids:
        solid[np.ix_((cz > z0) & (cz < z1), (cy > y0) & (cy < y1), (cx > x0) & (cx < x1))] = False
    return xs, ys, zs, solid


def mesh(xs, ys, zs, solid):
    """boundary quads of the voxel set -> triangles (outward normals)"""
    nz, ny, nx = solid.shape
    pad = np.zeros((nz + 2, ny + 2, nx + 2), bool)
    pad[1:-1, 1:-1, 1:-1] = solid
    tris = []
    V = lambda k, j, i: (xs[i], ys[j], zs[k])
    for axis in range(3):
        a = pad[1:-1, 1:-1, 1:-1]
        for sgn in (1, -1):
            sl = [slice(1, -1)] * 3
            sl[axis] = slice(1 + sgn, pad.shape[axis] - 1 + sgn)
            face = a & ~pad[tuple(sl)]
            for k, j, i in zip(*np.nonzero(face)):
                if axis == 0:   # z faces
                    kk = k + (sgn > 0)
                    q = [V(kk, j, i), V(kk, j, i + 1), V(kk, j + 1, i + 1), V(kk, j + 1, i)]
                elif axis == 1:  # y faces
                    jj = j + (sgn > 0)
                    q = [V(k, jj, i), V(k + 1, jj, i), V(k + 1, jj, i + 1), V(k, jj, i + 1)]
                else:           # x faces
                    ii = i + (sgn > 0)
                    q = [V(k, j, ii), V(k, j + 1, ii), V(k + 1, j + 1, ii), V(k + 1, j, ii)]
                # orientation: grid y points down, so flip handedness accordingly
                n = np.zeros(3)
                n[2 - axis] = sgn
                t1, t2 = (q[0], q[1], q[2]), (q[0], q[2], q[3])
                e = np.cross(np.subtract(t1[1], t1[0]), np.subtract(t1[2], t1[0]))
                if np.dot(e, n) < 0:
                    t1, t2 = t1[::-1], t2[::-1]
                tris += [t1, t2]
    T = np.array(tris, np.float64)
    T[:, :, 1] = -T[:, :, 1]          # y down -> y up for the STL (keeps the board readable)
    T = T[:, ::-1, :]                 # mirroring flips winding; restore outward normals
    return T


def check(T):
    edges = {}
    for t in np.round(T, 5):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = (tuple(t[a]), tuple(t[b]))
            edges[k] = edges.get(k, 0) + 1
    bad = sum(1 for (a, b), n in edges.items() if n != 1 or edges.get((b, a), 0) != 1)
    vol = np.sum(np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2]))) / 6
    return bad, vol


def write_stl(path, T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    rec = np.zeros(len(T), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, T
    with open(path, "wb") as f:
        f.write(b"Directionless60 plate".ljust(80, b" "))
        f.write(struct.pack("<I", len(T)))
        f.write(rec.tobytes())


def preview(path, xs, ys, solid, scale=4):
    """top view (dark = top skin, mid = badge pocket) and bottom view (ribs) stacked"""
    W, H = int(xs[-1] * scale), int(ys[-1] * scale)
    img = Image.new("RGB", (W + 20, 2 * H + 40), "white")
    d = ImageDraw.Draw(img)
    top, mid, bot = solid[-1], solid[len(solid) // 2] if len(solid) > 2 else solid[0], solid[0]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            box = [10 + xs[i] * scale, 10 + ys[j] * scale, 10 + xs[i + 1] * scale, 10 + ys[j + 1] * scale]
            if top[j, i]:
                d.rectangle(box, fill=(40, 40, 46))
            elif solid[:, j, i].any():
                d.rectangle(box, fill=(150, 120, 200))
            b2 = [box[0], box[1] + H + 20, box[2], box[3] + H + 20]
            if bot[j, i]:
                d.rectangle(b2, fill=(90, 90, 100))
            elif solid[:, j, i].any():
                d.rectangle(b2, fill=(200, 200, 210))
    d.text((12, H + 12), "TOP (purple = badge pocket)", fill="black")
    d.text((12, 2 * H + 30), "UNDERSIDE (dark = ribs, light = 1.5 mm skin)", fill="black")
    img.save(path)


def emit(name, xs, ys, zs, solid):
    T = mesh(xs, ys, zs, solid)
    T -= T.reshape(-1, 3).min(0)                     # sit at the origin, on z = 0
    bad, vol = check(T)
    size = T.reshape(-1, 3).max(0)
    write_stl(os.path.join(OUT, name + ".stl"), T)
    preview(os.path.join(OUT, name + "_preview.png"), xs, ys, solid)
    print(f"{name}.stl  {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} mm, {len(T)} tris, "
          f"open/bad edges {bad}, {vol / 1000:.1f} cm3")
    return vol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cut", type=float, default=14.05, help="switch cutout size (mm)")
    cut = ap.parse_args().cut
    os.makedirs(OUT, exist_ok=True)

    meta = json.load(open(META))
    keys = [(k["x"], k["y"], k["w"], None) for k in meta["keys"]]
    deck_x0 = 10 * U                                   # right of the space bar
    pocket = (deck_x0 + (BOARD_W - deck_x0 - POCKET_W) / 2, 76.0)
    emit("plate", *build(keys, (BOARD_W, BOARD_H), pocket, cut))

    # same plate in two halves (fits a 250 x 210 mm bed, e.g. Prusa MK4)
    xs, ys, zs, solid = build(keys, (BOARD_W, BOARD_H), pocket, cut, split=True)
    cx, cy = (xs[1:] + xs[:-1]) / 2, (ys[1:] + ys[:-1]) / 2
    left = cx[None, :] < seam_x_at(cy)[:, None]
    emit("plate_left_half", xs, ys, zs, solid & left[None])
    emit("plate_right_half", xs, ys, zs, solid & ~left[None])
    preview(os.path.join(OUT, "plate_split_preview.png"), xs, ys, solid)

    # fit-test coupon: 2u with stabs + three 1u cutouts (13.95 / 14.05 / 14.15) + badge pocket
    ck = [(U, U / 2, 2, None), (2.5 * U, U / 2, 1, 13.95), (3.5 * U, U / 2, 1, 14.05), (4.5 * U, U / 2, 1, 14.15)]
    cw = 5 * U
    emit("fit_test_coupon", *build(ck, (cw, U - 0.2 + POCKET_H + 1.3), ((cw - POCKET_W) / 2, U - 0.2), cut))


if __name__ == "__main__":
    main()
