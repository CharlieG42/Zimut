#!/usr/bin/env python3
"""Décor « façon Wakfu » d'une Nation : planches prompts_sprites/decors_wk/<nation>_vegetation.* et _elements.*
(grilles 5 × 5 sur fond blanc, ordre du prompt) -> assets/sprites/decor/<dossier>_wk/<rôle>.png.

Les planches envoyées par le chat sont petites (≈ 180 px par objet) : chaque élément est agrandi ×2
(bicubique + accentuation douce), ce qui garde des aplats nets dans ce style dessiné.

    python3 tools/decor_wk.py [nation]          # défaut : sylvestre -> decor/sylve_wk/
"""
from __future__ import annotations

import importlib.util
import os
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.normpath(os.path.join(ROOT, "..", "..", "prompts_sprites", "decors_wk"))
DST = os.path.join(ROOT, "assets", "sprites", "decor")
_spec = importlib.util.spec_from_file_location("dp", os.path.join(ROOT, "tools", "decor_planches.py"))
dp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dp)

OUT_DIR = {"sylvestre": "sylve_wk"}
VEGETATION = [
    "arbre", "arbre_2", "arbre_3", "arbre_4", "sapin",
    "sapin_2", "saule", "arbre_ancien", "buisson", "buisson_2",
    "buisson_3", "haie", "ble", "soja", "mais",
    "potager", "meule", "cloture", "epouvantail", "herbe",
    "herbe_2", "fougeres", "fleur", "rocher_mousse", "souche_champignons",
]
ELEMENTS = [
    "maison", "tour", "dome", "forge", "echoppe",
    "maison_2", "tour_2", "mausolee", "souche", "puits",
    "fontaine", "statue", "lanterne", "banniere", "borne",
    "pont", "escalier", "grotte", "portail", "arche",
    "chariot", "rocher", "rocher_2", "tronc", "caisses",
]
OPEN = {"cloture", "pont", "arche"}
UP = 2.0


def find(nation: str, kind: str) -> str:
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = os.path.join(SRC, f"{nation}_{kind}{ext}")
        if os.path.exists(p) and cv2.imread(p) is not None:
            return p
    return ""


def enlarge(rgba: np.ndarray) -> np.ndarray:
    h, w = rgba.shape[:2]
    s = min(UP, dp.MAX_H / max(1, h))
    if s <= 1.0:
        return rgba
    big = cv2.resize(rgba, (round(w * s), round(h * s)), interpolation=cv2.INTER_CUBIC)
    rgb = big[..., :3].astype(np.float32)
    blur = cv2.GaussianBlur(rgb, (0, 0), 1.2)
    rgb = np.clip(rgb + (rgb - blur) * 0.6, 0, 255)
    big[..., :3] = rgb.astype(np.uint8)
    return big


def main(nation: str = "sylvestre") -> None:
    out = os.path.join(DST, OUT_DIR.get(nation, nation + "_wk"))
    for kind, names in (("vegetation", VEGETATION), ("elements", ELEMENTS)):
        path = find(nation, kind)
        if not path:
            print(f"  {nation} {kind} : planche absente ou illisible")
            continue
        img = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        boxes = dp.grid_boxes(img, 5)
        if len(boxes) != len(names):
            print(f"  {nation} {kind} : {len(boxes)} objets au lieu de {len(names)} — ignorée")
            continue
        for name, b in zip(names, boxes):
            dp.save_png(os.path.join(out, name + ".png"), enlarge(dp.cut_sprite(img, b, name in OPEN)))
        print(f"  {nation} {kind} : {len(boxes)} éléments -> {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
