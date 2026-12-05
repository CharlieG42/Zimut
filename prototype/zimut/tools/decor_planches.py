#!/usr/bin/env python3
"""Découpe les planches de décor « végétation » et « sol » (prompts_sprites/decors/<nation>_*.png).

Planches générées sur fond blanc pur, une grille régulière (5 × 5 végétation, 4 × 4 sol), un objet par case :
  - végétation -> assets/sprites/decor/<nation>/<rôle>.png (détourage du fond blanc relié au bord, trous
    rebouchés sauf pour les clôtures, liseré blanc décontaminé, recadrage serré, 384 px de haut au plus) ;
  - sol -> assets/sprites/decor/<nation>/sol/<rôle>.png : la face supérieure du losange 2:1 est « dépliée »
    en carré (vue de dessus) pour être posée à plat sur le sol du jeu, bords fondus irréguliers.

    python3 tools/decor_planches.py [nation ...]        # défaut : toutes les planches présentes
"""
from __future__ import annotations

import os
import sys
import zlib

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.normpath(os.path.join(ROOT, "..", "..", "prompts_sprites", "decors"))
DST = os.path.join(ROOT, "assets", "sprites", "decor")

VEGETATION = [
    "arbre_3", "arbre_4", "arbre_5", "arbre_6", "sapin",
    "sapin_2", "saule", "arbre_ancien", "buisson_2", "buisson_3",
    "buisson_4", "haie", "ble", "soja", "mais",
    "potager", "meule", "cloture", "epouvantail", "herbe_2",
    "herbe_3", "fougeres", "fleurs_champs", "rocher_mousse", "souche_champignons",
]
SOL = [
    "herbe_1", "herbe_2", "herbe_3", "trefles",
    "feuilles", "mousse", "paquerettes", "cailloux",
    "flaque", "racines", "sentier", "paves",
    "sillons", "pas_japonais", "champignons", "pietine",
]
# Planches dont l'ordre diffère de la demande (le générateur a sauté ou permuté des objets) : ordre réel.
VEG_ORDER = {
    "cimes": ["sapin", "sapin_2", "arbre_5", "arbre_6", "sapin_3", "arbre_4", "arbre_3", "buisson_2", "buisson_3",
              "buisson_4", "haie", "ble", "soja", "mais", "potager", "meule", "cloture", "epouvantail", "herbe_2",
              "herbe_3", "fougeres", "fleurs_champs", "rocher_mousse", "souche_champignons", "cairn"],
    "ombres": ["arbre_3", "arbre_4", "arbre_5", "arbre_6", "sapin", "sapin_2", "saule", "arbre_ancien", "buisson_2",
               "buisson_3", "buisson_4", "haie", "ble", "soja", "mais", "meule", "cloture", "potager", "epouvantail",
               "rocher_mousse", "herbe_2", "herbe_3", "fougeres", "fleurs_champs", "souche_champignons"],
}
# Objets ajourés : on garde transparents les jours enfermés (entre les barreaux).
OPEN = {"cloture"}
MAX_H = 384
SOL_PX = 256


def components(img: np.ndarray, thr: int = 14) -> list[tuple[int, int, int, int]]:
    """Boîtes des objets : pixels non blancs, dilatés pour souder chaque objet, triés en lignes puis colonnes."""
    diff = 255 - img.min(axis=2)
    mask = (diff > thr).astype(np.uint8)
    mask = cv2.dilate(mask, np.ones((25, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    boxes = [tuple(int(v) for v in st[i, :4]) for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 4000]
    boxes.sort(key=lambda b: b[1] + b[3] / 2)
    rows: list[list] = []
    for b in boxes:
        cy = b[1] + b[3] / 2
        if rows and abs(cy - rows[-1][0]) < 90:
            rows[-1][1].append(b)
            rows[-1][0] = (rows[-1][0] * (len(rows[-1][1]) - 1) + cy) / len(rows[-1][1])
        else:
            rows.append([cy, [b]])
    out = []
    for _, r in rows:
        out.extend(sorted(r, key=lambda b: b[0]))
    return out


def strip_lines(img: np.ndarray, thr: int = 14) -> np.ndarray:
    """Efface les traits de grille ou de séparation (lignes et colonnes presque entièrement non blanches et fines)."""
    out = img.copy()
    nonw = (255 - img.min(axis=2)) > thr
    h, w = nonw.shape
    # un trait de grille traverse presque toute l'image et reste fin (les rangées voisines, à ±4 px, sont claires)
    rm, cm = nonw.mean(axis=1), nonw.mean(axis=0)
    def thin(m: np.ndarray, i: int) -> bool:
        return m[i] > 0.6 and min(m[max(0, i - 4)], m[min(len(m) - 1, i + 4)]) < m[i] * 0.5
    rows = [i for i in range(h) if thin(rm, i)]
    cols = [i for i in range(w) if thin(cm, i)]
    for r in rows:
        out[max(0, r - 1):r + 2, :] = 255
    for c in cols:
        out[:, max(0, c - 1):c + 2] = 255
    return out


def grid_cells(img: np.ndarray, cols: int, thr: int = 14) -> dict[int, tuple[int, int, int, int]]:
    """Comme grid_boxes, mais indexé par case (ligne × cols + colonne) : une case vide est simplement absente,
    les objets suivants gardent leur rang (et donc leur nom)."""
    diff = 255 - img.min(axis=2)
    mask = (diff > thr).astype(np.uint8)
    ys, xs = np.nonzero(mask)
    X0, X1, Y0, Y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    cw, ch = (X1 - X0) / cols, (Y1 - Y0) / cols
    n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(mask, np.ones((3, 3), np.uint8)), connectivity=8)
    cells: dict[int, list] = {}
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 60:
            continue
        cx = min(cols - 1, max(0, int((cen[i][0] - X0) / cw)))
        cy = min(cols - 1, max(0, int((cen[i][1] - Y0) / ch)))
        cells.setdefault(cy * cols + cx, []).append(st[i])
    out = {}
    for k, parts in cells.items():
        big = max(int(p[cv2.CC_STAT_AREA]) for p in parts)
        parts = [p for p in parts if p[cv2.CC_STAT_AREA] >= big * 0.04]
        if big < 600:
            continue                    # étiquette ou miette isolée : pas un objet
        x0 = min(int(p[0]) for p in parts)
        y0 = min(int(p[1]) for p in parts)
        x1 = max(int(p[0] + p[2]) for p in parts)
        y1 = max(int(p[1] + p[3]) for p in parts)
        out[k] = (x0, y0, x1 - x0, y1 - y0)
    return out


def reading_order(img: np.ndarray, expected: int, thr: int = 14) -> dict[int, tuple[int, int, int, int]]:
    """Objets lus dans l'ordre de lecture (rangées regroupées par hauteur, puis de gauche à droite), sans supposer
    une grille régulière (le générateur décale parfois une rangée). Vide si le compte ne tombe pas juste."""
    diff = 255 - img.min(axis=2)
    mask = (diff > thr).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(mask, np.ones((15, 15), np.uint8)), connectivity=8)
    objs = [(int(st[i, 0]), int(st[i, 1]), int(st[i, 2]), int(st[i, 3])) for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 2500]
    if not objs:
        return {}
    hmed = float(np.median([o[3] for o in objs]))
    # étiquettes de texte ([2×2], noms) : basses et isolées sous un objet — écartées
    objs = [o for o in objs if o[3] >= hmed * 0.3]
    hmed = float(np.median([o[3] for o in objs]))
    # deux objets d'une même colonne qui se touchent (rangées serrées) : on coupe à la rangée la plus vide
    split = []
    for o in objs:
        x, y, w, h = o
        k = int(round(h / hmed)) if h > hmed * 1.55 else 1
        if k >= 2:
            prof = mask[y:y + h, x:x + w].sum(axis=1).astype(np.float32)
            cuts = [0]
            for j in range(1, k):
                c0 = int(h * j / k)
                a, b = max(cuts[-1] + 20, c0 - int(h / k * 0.35)), min(h - 20, c0 + int(h / k * 0.35))
                cuts.append(a + int(np.argmin(prof[a:b])) if b > a else c0)
            cuts.append(h)
            for j in range(k):
                split.append((x, y + cuts[j], w, cuts[j + 1] - cuts[j]))
        else:
            split.append(o)
    objs = split
    # morceau détaché (vapeur, flamme, petite pièce) : rattaché à l'objet le plus proche
    def gap(a, b):
        dx = max(0, max(a[0], b[0]) - min(a[0] + a[2], b[0] + b[2]))
        dy = max(0, max(a[1], b[1]) - min(a[1] + a[3], b[1] + b[3]))
        return max(dx, dy)
    amed = float(np.median([o[2] * o[3] for o in objs]))
    while len(objs) > expected:
        i = min(range(len(objs)), key=lambda k: objs[k][2] * objs[k][3])
        j = min((k for k in range(len(objs)) if k != i), key=lambda k: gap(objs[i], objs[k]))
        if gap(objs[i], objs[j]) > 90 or objs[i][2] * objs[i][3] > amed * 0.2:
            break
        a, b = objs[i], objs[j]
        x0, y0 = min(a[0], b[0]), min(a[1], b[1])
        merged = (x0, y0, max(a[0] + a[2], b[0] + b[2]) - x0, max(a[1] + a[3], b[1] + b[3]) - y0)
        objs = [o for k, o in enumerate(objs) if k not in (i, j)] + [merged]
    # objet en trop (le générateur en ajoute parfois un en fin de planche) : on garde les premiers lus
    if len(objs) < expected or len(objs) > expected + 2:
        return {}
    objs.sort(key=lambda o: o[1] + o[3])
    rows: list[list] = []
    for o in objs:
        foot = o[1] + o[3]
        if rows and foot - rows[-1][0] < hmed * 0.45:
            rows[-1][1].append(o)
        else:
            rows.append([foot, [o]])
    ordered = []
    for _, r in rows:
        ordered.extend(sorted(r, key=lambda o: o[0]))
    ordered = ordered[:expected]
    # boîtes resserrées (la dilatation a élargi de 7 px)
    return {k: (o[0] + 7, o[1] + 7, max(1, o[2] - 14), max(1, o[3] - 14)) for k, o in enumerate(ordered)}


def find_objects(img: np.ndarray, cols: int, expected: int) -> dict[int, tuple[int, int, int, int]]:
    """Ordre de lecture si le compte d'objets est exact, sinon grille régulière (cases vides tolérées)."""
    ro = reading_order(img, expected)
    return ro if ro else grid_cells(img, cols)


def grid_boxes(img: np.ndarray, cols: int, thr: int = 14) -> list[tuple[int, int, int, int]]:
    """Boîtes par case d'une grille régulière cols × cols posée sur l'emprise du contenu : chaque morceau
    non blanc (un peu dilaté) va à la case de son centre ; une boîte par case, lignes puis colonnes."""
    diff = 255 - img.min(axis=2)
    mask = (diff > thr).astype(np.uint8)
    ys, xs = np.nonzero(mask)
    X0, X1, Y0, Y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    cw, ch = (X1 - X0) / cols, (Y1 - Y0) / cols
    n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(mask, np.ones((3, 3), np.uint8)), connectivity=8)
    cells: dict[tuple[int, int], list] = {}
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 60:
            continue
        cx = min(cols - 1, int((cen[i][0] - X0) / cw))
        cy = min(cols - 1, int((cen[i][1] - Y0) / ch))
        cells.setdefault((cy, cx), []).append(st[i])
    out = []
    for r in range(cols):
        for c in range(cols):
            parts = cells.get((r, c))
            if not parts:
                continue
            # miettes d'un voisin (bout de citrouille, brin) : on ne garde que les morceaux d'au moins 4 %
            big = max(int(p[cv2.CC_STAT_AREA]) for p in parts)
            parts = [p for p in parts if p[cv2.CC_STAT_AREA] >= big * 0.04]
            x0 = min(int(p[0]) for p in parts)
            y0 = min(int(p[1]) for p in parts)
            x1 = max(int(p[0] + p[2]) for p in parts)
            y1 = max(int(p[1] + p[3]) for p in parts)
            out.append((x0, y0, x1 - x0, y1 - y0))
    return out


def cut_sprite(img: np.ndarray, box, keep_holes: bool) -> np.ndarray:
    x, y, w, h = box
    pad = 6
    x0, y0 = max(0, x - pad), max(0, y - pad)
    crop = img[y0:y + h + pad, x0:x + w + pad].astype(np.float32)
    diff = 255 - crop.min(axis=2)
    # fond : blanc cassé relié au bord (les planches générées ont un léger halo clair autour des objets)
    cand = (diff <= 26).astype(np.uint8)
    n, lab = cv2.connectedComponents(cand, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist()) - {0}
    bg = np.isin(lab, list(border))
    # jours enfermés presque blancs (entre feuilles, entre barreaux) : transparents ; les blancs crème restent
    pure = (diff <= 12).astype(np.uint8)
    n3, lab3, st3, _ = cv2.connectedComponentsWithStats(pure, connectivity=4)
    for i in range(1, n3):
        if st3[i, cv2.CC_STAT_AREA] >= (150 if keep_holes else 14):
            bg |= lab3 == i
    fg = (~bg).astype(np.uint8)
    # garder les morceaux significatifs (le plus grand + ceux qui en valent au moins 2 %)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n2 > 1:
        big = st2[1:, cv2.CC_STAT_AREA].max()
        fg = np.isin(lab2, [i for i in range(1, n2) if st2[i, cv2.CC_STAT_AREA] >= big * 0.02]).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(fg * 255, np.ones((3, 3), np.uint8)), (0, 0), 0.8).astype(np.float32) / 255.0
    # liseré : retirer le blanc mêlé au bord (couleur = a*c + (1-a)*255)
    af = np.maximum(a, 1e-3)[..., None]
    rgb = np.clip((crop - (1.0 - af) * 255.0) / af, 0, 255)
    rgb = np.where(a[..., None] > 0.98, crop, rgb)
    out = np.dstack([rgb, a * 255.0]).astype(np.uint8)
    ys, xs = np.nonzero(out[..., 3] > 8)
    out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if out.shape[0] > MAX_H:
        s = MAX_H / out.shape[0]
        out = cv2.resize(out, (max(1, round(out.shape[1] * s)), MAX_H), interpolation=cv2.INTER_AREA)
    return out


def cut_sol(img: np.ndarray, box, seed: int) -> np.ndarray:
    """Face supérieure du losange -> carré vu de dessus, bords fondus et irréguliers."""
    x, y, w, h = box
    crop = img[y:y + h, x:x + w]
    diff = 255 - crop.min(axis=2)
    m = (diff > 14).astype(np.uint8)
    ys, xs = np.nonzero(m)
    left, right, top = xs.min(), xs.max(), ys.min()
    hw = (right - left) / 2.0
    cx = left + hw
    hh = hw / 2.0              # losange 2:1
    cy = top + hh
    hw *= 0.93                 # on rentre un peu : herbes qui dépassent, tranche du bloc
    hh *= 0.93
    n = SOL_PX
    u, v = np.meshgrid(np.linspace(0, 1, n, dtype=np.float32), np.linspace(0, 1, n, dtype=np.float32))
    mx = (cx + (u - v) * hw).astype(np.float32)
    my = (cy + (u + v - 1.0) * hh).astype(np.float32)
    rgb = cv2.remap(crop, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # bord fondu en tache arrondie et bruitée (jamais de coins carrés visibles une fois posée au sol)
    rng = np.random.default_rng(seed)
    noise = cv2.GaussianBlur(rng.random((n, n)).astype(np.float32), (0, 0), n / 14)
    noise = (noise - noise.min()) / max(1e-6, noise.max() - noise.min())
    r = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2) * 2.0
    edge = np.clip((0.95 - r - (noise - 0.5) * 0.45) / 0.42, 0, 1)
    a = edge * edge * (3 - 2 * edge)
    return np.dstack([rgb, a * 255]).astype(np.uint8)


def save_png(path: str, rgba: np.ndarray) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bgra = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)
    if path.endswith(".webp"):
        cv2.imwrite(path, bgra, [cv2.IMWRITE_WEBP_QUALITY, 92])      # dépôt léger, qualité visuelle intacte
    else:
        cv2.imwrite(path, bgra, [cv2.IMWRITE_PNG_COMPRESSION, 9])


def main(nations: list[str]) -> None:
    if not nations:
        nations = sorted({f.split("_")[0] for f in os.listdir(SRC) if f.endswith(".png")})
    for nat in nations:
        veg = os.path.join(SRC, nat + "_vegetation.png")
        if os.path.exists(veg):
            img = cv2.cvtColor(cv2.imread(veg), cv2.COLOR_BGR2RGB)
            boxes = grid_boxes(img, 5)
            names = VEG_ORDER.get(nat, VEGETATION)
            if len(boxes) != len(names):
                print(f"  {nat} végétation : {len(boxes)} objets trouvés au lieu de {len(names)} — ignorée")
            else:
                for name, b in zip(names, boxes):
                    save_png(os.path.join(DST, nat, name + ".png"), cut_sprite(img, b, name in OPEN))
                print(f"  {nat} végétation : {len(boxes)} éléments")
        sol = os.path.join(SRC, nat + "_sol.png")
        if os.path.exists(sol):
            img = cv2.cvtColor(cv2.imread(sol), cv2.COLOR_BGR2RGB)
            boxes = grid_boxes(img, 4)
            if len(boxes) != len(SOL):
                print(f"  {nat} sol : {len(boxes)} tuiles trouvées au lieu de {len(SOL)} — ignorée")
            else:
                for i, (name, b) in enumerate(zip(SOL, boxes)):
                    save_png(os.path.join(DST, nat, "sol", name + ".png"), cut_sol(img, b, zlib.crc32(nat.encode()) % 1000 + i))
                print(f"  {nat} sol : {len(boxes)} tuiles")


if __name__ == "__main__":
    main(sys.argv[1:])
