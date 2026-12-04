#!/usr/bin/env python3
"""painted_biome.py — Transforme une île peinte (illustration isométrique) en zone jouable du mode Iso.

    python3 tools/painted_biome.py tools/painted/brasier_cendres.json [--preview /tmp/apercu.png]

Entrée : un fichier de description (voir tools/painted/brasier_cendres.json) :
  image        illustration (fond blanc), chemin relatif au fichier de description
  px_per_m     échelle : pixels de l'illustration par mètre du monde
  pitch_deg    inclinaison de la vue de l'illustration (hauteur / largeur du losange du sol = sin)
  island       contour du plateau (pixels) : tout ce qui est dehors (falaises, vide) est interdit
  blocked      polygones interdits en plus (eau…)
  elements     éléments qui peuvent cacher un personnage : cadre, pied (point au sol), largeur d'emprise
  start, pois  départ et lieux, en pixels (recalés sur la case praticable la plus proche)

Sorties (dans prototype/zimut) :
  <out_dir>/sol.webp           l'illustration détourée (fond transparent), recadrée sur l'île
  <out_dir>/occ_<nom>.webp     un calque par élément, détouré (GrabCut), coupé à la ligne de son pied
  <out_dir>/marche.png         masque praticable fin (4 échantillons par mètre), repère du monde
  data/boards/<stem>.json      planche : cases jouables (3 m), départ, lieux, projection, calques

Repère : vue orthographique, lacet 45°, inclinaison p. Un point du sol (x, z) du monde tombe sur le pixel
  px = ox + k·(x − z)/√2      py = oy + k·sin(p)·(x + z)/√2
Les calques sont posés debout au pied de chaque élément, face à la caméra : vus par la caméra, leurs pixels
recouvrent exactement ceux de l'illustration, et la profondeur décide qui est devant ou derrière.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

CELL = 3.0          # côté d'une case d'Aventure (Adv3DWorld.CELL)
WALK_RES = 4        # échantillons du masque fin par mètre
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def remove_white(rgb: np.ndarray) -> np.ndarray:
    """Alpha : le fond blanc relié au bord devient transparent, bord adouci, couleurs de bord décontaminées."""
    mn = rgb.min(axis=2).astype(np.int16)
    mx = rgb.max(axis=2).astype(np.int16)
    cand = ((mn > 228) & ((mx - mn) < 22)).astype(np.uint8)
    n, lab = cv2.connectedComponents(cand, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])).tolist())
    border.discard(0)
    bg = np.isin(lab, list(border)) & (cand > 0)
    # grandes plages blanches enfermées (le ciel vu sous une arche) : transparentes aussi
    counts = np.bincount(lab.ravel())
    big = [i for i in range(1, n) if counts[i] > 1500 and i not in border]
    if big:
        bg |= np.isin(lab, big) & (cand > 0)
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8), iterations=1)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
    a = alpha.astype(np.float32)[..., None] / 255.0
    col = rgb.astype(np.float32)
    dec = np.where(a > 0.02, (col - (1.0 - a) * 255.0) / np.maximum(a, 0.02), col)
    rgba = np.dstack([np.clip(dec, 0, 255).astype(np.uint8), alpha])
    return rgba


class Proj:
    def __init__(self, k: float, pitch_deg: float):
        self.k = k
        self.s = math.sin(math.radians(pitch_deg))
        self.c = math.cos(math.radians(pitch_deg))
        self.ox = 0.0
        self.oy = 0.0

    def to_px(self, x, z):
        r = math.sqrt(2.0)
        return self.ox + self.k * (x - z) / r, self.oy + self.k * self.s * (x + z) / r

    def to_world(self, px, py):
        r = math.sqrt(2.0)
        a = (px - self.ox) * r / self.k
        b = (py - self.oy) * r / (self.k * self.s)
        return (a + b) * 0.5, (b - a) * 0.5


def poly_mask(shape, polys) -> np.ndarray:
    m = np.zeros(shape, np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.array(p, np.int32)], 255)
    return m


def ground_palette(rgba: np.ndarray, island, elements, n: int = 8) -> np.ndarray:
    """Couleurs typiques du sol (k-moyennes en Lab) : herbe, sentiers, dallage, hors des éléments."""
    h, w = rgba.shape[:2]
    m = poly_mask((h, w), [island])
    for el in elements:
        x0, y0, x1, y1 = el["box"]
        m[y0:y1, x0:x1] = 0
    m[rgba[..., 3] < 200] = 0
    lab = cv2.cvtColor(rgba[..., :3], cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    idx = np.flatnonzero(m.ravel() > 0)
    rng = np.random.default_rng(7)
    sample = lab[rng.choice(idx, size=min(60000, idx.size), replace=False)]
    _, _, centers = cv2.kmeans(sample, n, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    return centers


def cut_element(rgba: np.ndarray, el: dict, ground: np.ndarray) -> np.ndarray:
    """Détourage GrabCut dans le cadre de l'élément, coupé à la ligne du pied ; renvoie RGBA.
    Dans le bas du cadre, les pixels couleur de sol sont exclus d'office (sinon le calque emporterait un
    morceau de terrain qui masquerait les pieds des personnages)."""
    x0, y0, x1, y1 = el["box"]
    bx, by = el["base"]
    crop = rgba[y0:y1, x0:x1].copy()
    h, w = crop.shape[:2]
    bgr = cv2.cvtColor(crop[..., :3], cv2.COLOR_RGB2BGR)
    mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    # intérieur probable : le cadre resserré ; colonne centrale au-dessus du pied : sûrement l'élément
    m = max(4, int(min(w, h) * 0.06))
    mask[m:h - m, m:w - m] = cv2.GC_PR_FGD
    cx = bx - x0
    cy = by - y0
    core_w = max(6, int(w * 0.18))
    mask[int(h * 0.25):max(int(h * 0.25) + 1, cy - 8), max(0, cx - core_w // 2):min(w, cx + core_w // 2)] = cv2.GC_FGD
    mask[:3, :] = cv2.GC_BGD
    mask[:, :3] = cv2.GC_BGD
    mask[:, w - 3:] = cv2.GC_BGD
    mask[crop[..., 3] < 30] = cv2.GC_BGD
    lab = cv2.cvtColor(crop[..., :3], cv2.COLOR_RGB2LAB).reshape(-1, 1, 3).astype(np.float32)
    dist = np.min(np.linalg.norm(lab - ground.reshape(1, -1, 3), axis=2), axis=1).reshape(h, w)
    low = np.zeros((h, w), bool)
    low[int(h * 0.3):, :] = True
    # seulement pour les arbres (ou si demandé) : un bâtiment a souvent les teintes brunes du sol
    if el.get("ground_cut", el.get("kind") == "tree"):
        low[:int(h * 0.7), :] = False
        ground_like = (dist < 12.0) & low
        mask[ground_like & (mask != cv2.GC_FGD)] = cv2.GC_BGD
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(bgr, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # plus grande région, trous bouchés, bord adouci
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n > 1:
        best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        fg = np.where(lab == best, 255, 0).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    inv = cv2.bitwise_not(fg)
    n2, lab2 = cv2.connectedComponents(inv, connectivity=4)
    border = set(np.unique(np.concatenate([lab2[0, :], lab2[-1, :], lab2[:, 0], lab2[:, -1]])).tolist())
    holes = ~np.isin(lab2, list(border)) & (inv > 0)
    fg[holes] = 255
    fg[cy:, :] = 0                       # le calque s'arrête à la ligne du pied
    fg = cv2.GaussianBlur(fg, (0, 0), 0.9)
    out = crop.copy()
    out[..., 3] = (fg.astype(np.float32) * crop[..., 3].astype(np.float32) / 255.0).astype(np.uint8)
    return out[:cy]


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    desc_path = os.path.abspath(sys.argv[1])
    preview = sys.argv[sys.argv.index("--preview") + 1] if "--preview" in sys.argv else ""
    d = json.load(open(desc_path, encoding="utf-8"))
    base_dir = os.path.dirname(desc_path)
    img_path = os.path.normpath(os.path.join(base_dir, d["image"])) if not os.path.isabs(d["image"]) else d["image"]
    if not os.path.exists(img_path):
        img_path = os.path.normpath(os.path.join(ROOT, d["image"]))
    rgb = np.array(Image.open(img_path).convert("RGB"))
    H, W = rgb.shape[:2]
    rgba = remove_white(rgb)
    k = float(d["px_per_m"])
    pr = Proj(k, float(d["pitch_deg"]))

    # Repère du monde : l'île tient dans x, z ≥ une case de marge.
    pts = [pr.to_world(px, py) for px, py in d["island"]]
    minx = min(p[0] for p in pts) - CELL
    minz = min(p[1] for p in pts) - CELL
    maxx = max(p[0] for p in pts) + CELL
    maxz = max(p[1] for p in pts) + CELL
    r2 = math.sqrt(2.0)
    pr.ox = k / r2 * (minx - minz)
    pr.oy = k * pr.s / r2 * (minx + minz)
    cols = int(math.ceil((maxx - minx) / CELL))
    rows = int(math.ceil((maxz - minz) / CELL))

    # Masque praticable fin, en pixels de l'illustration puis rééchantillonné dans le repère du monde.
    allowed = poly_mask((H, W), [d["island"]])
    allowed[poly_mask((H, W), [b["poly"] for b in d.get("blocked", [])]) > 0] = 0
    allowed[rgba[..., 3] < 128] = 0
    for el in d["elements"]:
        bx, by = el["base"]
        hw = el["foot"] * 0.5
        hh = hw * pr.s
        cv2.fillPoly(allowed, [np.array([[bx - hw, by], [bx, by - hh], [bx + hw, by], [bx, by + hh]], np.int32)], 0)
    fw, fh = cols * int(CELL) * WALK_RES, rows * int(CELL) * WALK_RES
    xs = (np.arange(fw) + 0.5) / WALK_RES
    zs = (np.arange(fh) + 0.5) / WALK_RES
    X, Z = np.meshgrid(xs, zs)
    PX = pr.ox + k * (X - Z) / r2
    PY = pr.oy + k * pr.s * (X + Z) / r2
    inside = (PX >= 0) & (PX < W) & (PY >= 0) & (PY < H)
    walk = np.zeros((fh, fw), np.uint8)
    walk[inside] = allowed[PY[inside].astype(int), PX[inside].astype(int)]
    walk = cv2.morphologyEx(walk, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(walk, connectivity=4)
    if n > 1:
        best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        walk = np.where(lab == best, 255, 0).astype(np.uint8)

    # Cases de 3 m : jouables si leur centre l'est et si au moins 55 % de la case l'est.
    cs = int(CELL) * WALK_RES
    cell_ok = np.zeros((rows, cols), bool)
    for cy in range(rows):
        for cx in range(cols):
            blk = walk[cy * cs:(cy + 1) * cs, cx * cs:(cx + 1) * cs]
            ctr = walk[cy * cs + cs // 2, cx * cs + cs // 2]
            cell_ok[cy, cx] = ctr > 0 and (blk > 0).mean() >= 0.55
    # une case isolée ne sert à rien : on garde la plus grande région de cases
    n2, lab2 = cv2.connectedComponents(cell_ok.astype(np.uint8), connectivity=4)
    if n2 > 1:
        sizes = [(lab2 == i).sum() for i in range(1, n2)]
        cell_ok = lab2 == (1 + int(np.argmax(sizes)))

    def world_of(p):
        return pr.to_world(float(p[0]), float(p[1]))

    taken = set()

    def snap_cell(p):
        x, z = world_of(p)
        best = None
        bd = 1e18
        for cy in range(rows):
            for cx in range(cols):
                if not cell_ok[cy, cx] or (cx, cy) in taken:
                    continue
                dd = ((cx + 0.5) * CELL - x) ** 2 + ((cy + 0.5) * CELL - z) ** 2
                if dd < bd:
                    bd = dd
                    best = (cx, cy)
        return best

    start = snap_cell(d["start"])
    taken.add(start)
    pois = {}
    for p in d["pois"]:
        c = snap_cell(p["at"])
        taken.add(c)
        info = {kk: vv for kk, vv in p.items() if kk != "at"}
        pois["%d,%d" % c] = info

    # Calques d'occultation.
    out_dir = os.path.join(ROOT, d["out_dir"])
    os.makedirs(out_dir, exist_ok=True)
    res_dir = "res://" + d["out_dir"].strip("/")
    occ = []
    ground = ground_palette(rgba, d["island"], d["elements"])
    for el in d["elements"]:
        if not el.get("occlude", True):
            continue                  # élément bas : son emprise bloque le passage, pas besoin de calque
        cut = cut_element(rgba, el, ground)
        name = "occ_%s.webp" % el["name"]
        Image.fromarray(cut, "RGBA").save(os.path.join(out_dir, name), "WEBP", quality=90, method=6)
        x0, y0, x1, y1 = el["box"]
        bx, by = el["base"]
        wx, wz = world_of(el["base"])
        occ.append({
            "name": el["name"], "kind": el["kind"], "tex": res_dir + "/" + name,
            "base": [round(wx, 3), round(wz, 3)],
            "w": round((x1 - x0) / k, 4), "h": round((by - y0) / (k * pr.c), 4),
            "off": round(((x0 + x1) * 0.5 - bx) / k, 4),
        })

    # Sol : l'illustration détourée, recadrée sur ce qui est visible.
    ys, xs2 = np.where(rgba[..., 3] > 0)
    cx0, cy0 = max(0, xs2.min() - 8), max(0, ys.min() - 8)
    cx1, cy1 = min(W, xs2.max() + 8), min(H, ys.max() + 8)
    Image.fromarray(rgba[cy0:cy1, cx0:cx1], "RGBA").save(os.path.join(out_dir, "sol.webp"), "WEBP", quality=90, method=6)
    Image.fromarray(walk, "L").save(os.path.join(out_dir, "marche.png"), optimize=True)

    # ox / oy intègrent le décalage : x, z sont directement ceux du monde du jeu (origine au coin de la grille).
    board = {
        "painted": True, "iso": False, "cols": cols, "rows": rows,
        "mask": ["".join("#" if cell_ok[y, x] else "." for x in range(cols)) for y in range(rows)],
        "start": list(start), "pois": pois,
        "paint": {
            "ground": res_dir + "/sol.webp", "crop": [int(cx0), int(cy0)], "size": [int(cx1 - cx0), int(cy1 - cy0)],
            "px_per_m": k, "pitch_deg": float(d["pitch_deg"]), "ox": round(pr.ox, 3), "oy": round(pr.oy, 3),
            "zoom": float(d.get("zoom", 21.0)), "background": d.get("background", [0.1, 0.1, 0.12]),
            "walk": res_dir + "/marche.png", "walk_res": WALK_RES,
        },
        "occluders": occ,
        "source": os.path.relpath(img_path, ROOT),
    }
    stem = d["stem"]
    with open(os.path.join(ROOT, "data", "boards", stem + ".json"), "w", encoding="utf-8") as f:
        json.dump(board, f, ensure_ascii=False, separators=(",", ":"))
    print("planche %s : %d × %d cases (%d jouables), %d lieux, %d calques" % (stem, cols, rows, int(cell_ok.sum()), len(pois), len(occ)))

    if preview:
        sc = 0.25
        pv = Image.fromarray(rgba).convert("RGBA").resize((int(W * sc), int(H * sc)))
        ov = Image.new("RGBA", pv.size, (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        for cy in range(rows):
            for cx in range(cols):
                corners = [pr.to_px(cx * CELL, cy * CELL), pr.to_px((cx + 1) * CELL, cy * CELL),
                           pr.to_px((cx + 1) * CELL, (cy + 1) * CELL), pr.to_px(cx * CELL, (cy + 1) * CELL)]
                pts2 = [(px * sc, py * sc) for px, py in corners]
                if cell_ok[cy, cx]:
                    dr.polygon(pts2, fill=(60, 255, 90, 60), outline=(255, 255, 255, 90))
        for el in d["elements"]:
            bx, by = el["base"]
            dr.ellipse((bx * sc - 4, by * sc - 4, bx * sc + 4, by * sc + 4), fill=(255, 40, 40, 255))
            x0, y0, x1, y1 = el["box"]
            dr.rectangle((x0 * sc, y0 * sc, x1 * sc, y1 * sc), outline=(255, 80, 80, 160))
        for key in pois:
            cx, cy = map(int, key.split(","))
            px, py = pr.to_px((cx + 0.5) * CELL, (cy + 0.5) * CELL)
            dr.ellipse((px * sc - 6, py * sc - 6, px * sc + 6, py * sc + 6), fill=(80, 160, 255, 255))
        px, py = pr.to_px((start[0] + 0.5) * CELL, (start[1] + 0.5) * CELL)
        dr.ellipse((px * sc - 7, py * sc - 7, px * sc + 7, py * sc + 7), fill=(255, 230, 40, 255))
        Image.alpha_composite(pv, ov).save(preview)


if __name__ == "__main__":
    main()
