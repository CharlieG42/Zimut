#!/usr/bin/env python3
"""Tuiles de sol « façon Wakfu » (planche prompts_sprites/sols/<nation>_tuiles.png, grille 4 × 4, fond blanc).

Chaque case porte une tuile isométrique 2:1 vue de dessus (avec ou sans tranche). On garde la face supérieure :
un losange de 256 × 128 px au format des tuiles de combat (assets/sprites/tiles/<préfixe>_XX.png), que le sol
peint de la vue Iso répète sans fondu (mode « net »).

    python3 tools/sol_tuiles.py [nation] [planche]
"""
from __future__ import annotations

import importlib.util
import os
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.normpath(os.path.join(ROOT, "..", "..", "prompts_sprites", "sols"))
DST = os.path.join(ROOT, "assets", "sprites", "tiles")
_spec = importlib.util.spec_from_file_location("dp", os.path.join(ROOT, "tools", "decor_planches.py"))
dp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dp)

# Ordre réel de la planche (rangées de 4) -> nom de la tuile.
ORDER = ["herbe_1", "herbe_2", "herbe_3", "herbe_fleurs",
         "paves_1", "paves_2", "paves_herbe", "terre",
         "terre_cailloux", "sable", "dalles", "eau",
         "eau_reflets", "herbe_haute_1", "herbe_haute_2", "mousse"]
TW, TH = 256, 128
HARMONY = 0.8
FLATTEN = 0.9


def top_face(img: np.ndarray, box) -> np.ndarray:
    x, y, w, h = box
    crop = img[y:y + h, x:x + w]
    m = (255 - crop.min(axis=2)) > 18
    ys, xs = np.nonzero(m)
    left, right, top = xs.min(), xs.max(), ys.min()
    hw = (right - left) / 2.0
    cx = left + hw
    # les planches ne sont pas toujours en 2:1 exact : la hauteur du losange se lit sur les pointes gauche et droite
    yl = np.median(ys[xs <= left + 2])
    yr = np.median(ys[xs >= right - 2])
    cy = (yl + yr) / 2.0
    hh = cy - top
    k = 0.92                                  # on rentre : herbes qui dépassent, liseré sombre du bord
    # échantillonnage direct : pixel (u, v) de la tuile -> point du losange source
    u, v = np.meshgrid(np.arange(TW, dtype=np.float32), np.arange(TH, dtype=np.float32))
    mx = (cx + (u - TW / 2.0) / (TW / 2.0) * hw * k).astype(np.float32)
    my = (cy + (v - TH / 2.0) / (TH / 2.0) * hh * k).astype(np.float32)
    rgb = cv2.remap(crop, mx, my, cv2.INTER_AREA if hw * 2 > TW else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    d = np.abs(u - TW / 2.0) / (TW / 2.0) + np.abs(v - TH / 2.0) / (TH / 2.0)
    a = np.clip((1.0 - d) * 60.0, 0, 1)
    return np.dstack([rgb, a * 255]).astype(np.uint8)


def main(nation: str = "sylvestre", planche: str = "") -> None:
    paths = [planche] if planche else [os.path.join(SRC, nation + n) for n in ("_tuiles.png", "_tuiles.jpg", "_tuiles_copie.jpg")]
    raw = None
    for path in paths:
        raw = cv2.imread(path) if os.path.exists(path) else None
        if raw is not None and len(dp.grid_cells(dp.strip_lines(cv2.cvtColor(raw, cv2.COLOR_BGR2RGB)), 4)) == len(ORDER):
            break
        raw = None                    # illisible (fichier abîmé à l'envoi) ou grille incomplète : suivant
    if raw is None:
        sys.exit("aucune planche lisible pour " + nation)
    print("  planche : " + os.path.basename(path))
    img = dp.strip_lines(cv2.cvtColor(raw, cv2.COLOR_BGR2RGB))
    cells = dp.find_objects(img, 4, len(ORDER))
    tiles = {ORDER[k]: top_face(img, b) for k, b in cells.items()}
    # Dégradé interne d'une tuile (bord éclairé d'un côté) : une fois répétée, elle ferait des rayures. On retire la
    # composante lente (flou large, normalisé par l'alpha) en gardant la couleur moyenne et le détail.
    for name in list(tiles):
        t = tiles[name].astype(np.float32)
        a = t[..., 3:4] / 255.0
        sig = TW / 5.0
        num = cv2.GaussianBlur(t[..., :3] * a, (0, 0), sig)
        den = cv2.GaussianBlur(a, (0, 0), sig)[..., None] + 1e-4
        low = num / den
        mean = (t[..., :3] * a).sum(axis=(0, 1)) / max(1.0, a.sum())
        t[..., :3] = np.clip(t[..., :3] - (low - mean) * FLATTEN, 0, 255)
        tiles[name] = t.astype(np.uint8)
    # Familles harmonisées : les variantes gardent leur dessin mais se rapprochent de la teinte moyenne du groupe
    # (sinon damier visible une fois répétées sur le sol).
    for group in (["herbe_1", "herbe_2", "herbe_3", "herbe_fleurs"], ["paves_1", "paves_2", "paves_herbe"]):
        means = {}
        for g in group:
            t = tiles[g].astype(np.float32)
            a = t[..., 3:4] / 255.0
            means[g] = (t[..., :3] * a).sum(axis=(0, 1)) / max(1.0, a.sum())
        target = np.mean([means[g] for g in group], axis=0)
        for g in group:
            t = tiles[g].astype(np.float32)
            t[..., :3] = np.clip(t[..., :3] + (target - means[g]) * HARMONY, 0, 255)
            tiles[g] = t.astype(np.uint8)
    for name, out in tiles.items():
        cv2.imwrite(os.path.join(DST, f"{nation}_wk_{name}.png"), cv2.cvtColor(out, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print(f"  {nation} : {len(cells)} tuiles")


if __name__ == "__main__":
    main(*sys.argv[1:])
