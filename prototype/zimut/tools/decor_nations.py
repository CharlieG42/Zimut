#!/usr/bin/env python3
"""decor_nations.py — Remet en ordre les 30 éléments de décor de chaque Nation (assets/sprites/decor/<nation>/).

    python3 tools/decor_nations.py            # renomme + redécoupe, puis supprime les planches copiées
    python3 tools/decor_nations.py --dry-run  # affiche seulement ce qui serait fait

Pourquoi : sur les planches prompts_sprites/elements/<nation>.png, les étiquettes sont décalées par rapport
aux dessins, et les fichiers découpés ont repris ces étiquettes (ex. Brasier : « souche_porte.png » est un
lampadaire, « hotel_de_ville.png » une forge). De plus, le détourage a percé les objets clairs (glace, coquillages,
nuages : taches transparentes au milieu de l'objet).

Ce que fait l'outil, pour chaque Nation :
  1. renomme chaque image d'après son vrai contenu (table RENAME, établie à l'œil, image par image) ;
     noms identiques d'une Nation à l'autre : arbre, rocher, buisson, herbe, fleur, champignons, cristaux, eclat,
     tronc, souche, maison, tour, tour_2, dome, forge, mausolee, echoppe, puits, fontaine, statue, lanterne,
     banniere, borne, pont, escalier, grotte, portail, arche, chariot (+ _2 quand une Nation en a deux) ;
  2. redécoupe l'élément depuis la planche (retrouvé par corrélation) : seule la couleur de fond (blanc ou gris
     selon la planche) reliée au bord, ou en grande plage enfermée (ouverture d'une arche), devient transparente —
     plus de trous dans les objets clairs ; bord adouci, couleurs de bord décontaminées ;
  3. supprime la copie de la planche (planche_elements.png) du dossier du jeu : elle reste dans prompts_sprites/elements/
     et n'alourdit plus l'APK.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DECOR = os.path.join(ROOT, "assets", "sprites", "decor")
PLANCHES = os.path.normpath(os.path.join(ROOT, "..", "..", "prompts_sprites", "elements"))

# ancien nom (étiquette décalée) -> vrai contenu
COMMON = {"banniere": "banniere", "bibliotheque": "echoppe", "borne": "borne", "chariot": "chariot", "echoppe": "maison",
          "entree_grotte": "grotte", "escalier": "escalier", "fontaine": "fontaine", "hotel_de_ville": "forge",
          "mausolee": "souche", "pont": "pont", "puits": "puits", "statue": "arche", "arche_runes": "mausolee"}
RENAME = {
    "brasier": {"arbre": "arbre", "atelier": "dome", "buisson": "tronc", "champignons": "fleur", "cristaux": "cristaux",
                "eclat_cristal": "eclat", "fleur_cristal": "herbe", "herbe": "buisson", "lanterne": "statue", "maison": "tour",
                "portail": "portail", "roche_veinee": "champignons", "rocher": "rocher", "souche_porte": "lanterne",
                "tour_de_guet": "tour_2", "tronc": "rocher_2"},
    "brumes": {"arbre": "arbre", "atelier": "dome", "buisson": "eclat", "champignons": "champignons", "cristaux": "fleur",
               "eclat_cristal": "cristaux", "fleur_cristal": "herbe", "herbe": "buisson", "lanterne": "lanterne", "maison": "tour",
               "portail": "statue", "roche_veinee": "rocher_2", "rocher": "rocher", "souche_porte": "portail",
               "tour_de_guet": "tour_2", "tronc": "tronc"},
    "cimes": {"arbre": "herbe", "atelier": "dome", "buisson": "eclat", "champignons": "champignons", "cristaux": "rocher_2",
              "eclat_cristal": "cristaux", "fleur_cristal": "fleur", "herbe": "buisson", "lanterne": "statue", "maison": "tour",
              "portail": "portail", "roche_veinee": "rocher", "rocher": "arbre", "souche_porte": "lanterne",
              "tour_de_guet": "tour_2", "tronc": "tronc"},
    "cristaux": {"arbre": "arbre", "atelier": "dome", "buisson": "eclat", "champignons": "champignons", "cristaux": "rocher_2",
                 "eclat_cristal": "cristaux", "fleur_cristal": "fleur", "herbe": "buisson", "lanterne": "lanterne", "maison": "tour_2",
                 "portail": "statue", "roche_veinee": "rocher", "rocher": "herbe", "souche_porte": "portail",
                 "tour_de_guet": "tour", "tronc": "tronc"},
    "marees": {"arbre": "arbre", "atelier": "statue_2", "buisson": "eclat", "champignons": "champignons", "cristaux": "rocher_2",
               "eclat_cristal": "cristaux", "fleur_cristal": "fleur", "herbe": "buisson", "lanterne": "lanterne", "maison": "tour",
               "portail": "statue", "roche_veinee": "rocher", "rocher": "herbe", "souche_porte": "portail",
               "tour_de_guet": "tour_2", "tronc": "tronc"},
    "ombres": {"arbre": "herbe", "atelier": "dome", "buisson": "eclat", "champignons": "champignons", "cristaux": "rocher",
               "eclat_cristal": "cristaux", "fleur_cristal": "fleur", "herbe": "buisson", "lanterne": "lanterne", "maison": "tour",
               "portail": "statue", "roche_veinee": "rocher_2", "rocher": "arbre", "souche_porte": "portail",
               "tour_de_guet": "tour_2", "tronc": "tronc"},
    "rouages": {"arbre": "arbre", "atelier": "dome", "buisson": "cristaux", "champignons": "champignons", "cristaux": "rocher_2",
                "eclat_cristal": "fleur", "fleur_cristal": "herbe", "herbe": "eclat", "lanterne": "statue", "maison": "tour",
                "portail": "portail", "roche_veinee": "rocher", "rocher": "buisson", "souche_porte": "lanterne",
                "tour_de_guet": "tour_2", "tronc": "tronc"},
    "sables": {"arbre": "arbre", "atelier": "dome", "buisson": "eclat", "champignons": "champignons", "cristaux": "rocher_2",
               "eclat_cristal": "cristaux", "fleur_cristal": "fleur", "herbe": "buisson", "lanterne": "statue", "maison": "tour",
               "portail": "portail", "roche_veinee": "rocher", "rocher": "herbe", "souche_porte": "lanterne",
               "tour_de_guet": "tour_2", "tronc": "tronc"},
    "sylvestre": {"arbre": "arbre", "atelier": "dome", "buisson": "eclat", "champignons": "champignons", "cristaux": "rocher",
                  "eclat_cristal": "cristaux", "fleur_cristal": "fleur", "herbe": "buisson", "lanterne": "lanterne", "maison": "arbre_2",
                  "portail": "statue", "roche_veinee": "rocher_2", "rocher": "herbe", "souche_porte": "portail",
                  "tour_de_guet": "tour", "tronc": "tronc"},
    "vents": {"arbre": "arbre", "atelier": "dome", "buisson": "eclat", "champignons": "champignons", "cristaux": "rocher",
              "eclat_cristal": "cristaux", "fleur_cristal": "fleur", "herbe": "buisson", "lanterne": "lanterne", "maison": "tour",
              "portail": "statue", "roche_veinee": "rocher_2", "rocher": "herbe", "souche_porte": "portail",
              "tour_de_guet": "tour_2", "tronc": "tronc"},
}


# rôles dont la silhouette peut avoir de vrais jours (on voit le sol à travers)
# éléments dont le découpage d'origine est trop ébréché : on part de son enveloppe convexe
HULL = {("cristaux", "tour")}
# halos lumineux peints en fondu vers le fond blanc : convertis en transparence progressive (seuil d'écart de couleur)
GLOW = {("ombres", "champignons"): 110, ("ombres", "cristaux"): 110, ("ombres", "eclat"): 110, ("ombres", "fleur"): 110}
OPENINGS = {"arche", "portail", "pont", "chariot", "puits", "echoppe", "forge", "banniere", "statue", "statue_2", "fontaine"}


def recut(planche: np.ndarray, cut: np.ndarray, bgcol: np.ndarray, role: str = "", hull: bool = False, glow: int = 0) -> np.ndarray:
    """Retrouve l'élément dans la planche et le redécoupe : fond = la couleur unie de la planche (blanc ou gris),
    reliée au bord du cadre, plus les grandes plages de fond enfermées (ouverture d'une arche, entre deux
    poteaux) ; les reflets clairs à l'intérieur de l'objet restent opaques."""
    h, w = cut.shape[:2]
    mask = (cut[..., 3] > 128).astype(np.uint8)
    tmpl = cv2.cvtColor(cut[..., :3], cv2.COLOR_RGB2BGR)
    big = cv2.cvtColor(planche, cv2.COLOR_RGB2BGR)
    res = cv2.matchTemplate(big, tmpl, cv2.TM_SQDIFF, mask=cv2.merge([mask, mask, mask]))
    _, _, loc, _ = cv2.minMaxLoc(res)
    x, y = loc
    m = 8
    x0, y0 = max(0, x - m), max(0, y - m)
    x1, y1 = min(planche.shape[1], x + w + m), min(planche.shape[0], y + h + m)
    reg = planche[y0:y1, x0:x1]
    diff = np.abs(reg.astype(np.int16) - bgcol.astype(np.int16)).max(axis=2)
    cand = (diff <= 3).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(cand, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])).tolist())
    border.discard(0)
    # une plage de fond enfermée n'est un vrai jour (ouverture d'arche, entre deux poteaux) que si le découpage
    # d'origine la laissait déjà transparente : sinon c'est un reflet blanc de l'objet (perle, neige, nacre).
    prior = np.zeros(cand.shape, np.uint8)
    py, px = y - y0, x - x0
    prior[py:py + h, px:px + w] = (cut[..., 3] < 60)
    enclosed = []
    for i in range(1, n):
        if role not in OPENINGS or i in border or stats[i, cv2.CC_STAT_AREA] < 300:
            continue
        zone = lab == i
        if prior[zone].mean() >= 0.6:
            enclosed.append(i)
    bg = np.isin(lab, list(border) + enclosed) & (cand > 0)
    # le blanc de l'objet qui touche le fond sans contour (neige, nacre) ne doit pas « fuir » vers l'intérieur :
    # loin du bord de la silhouette d'origine (trous rebouchés), on reste opaque.
    sil = np.zeros(cand.shape, np.uint8)
    sil[py:py + h, px:px + w] = (cut[..., 3] > 128)
    cnts, _ = cv2.findContours(sil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(sil)
    if hull and cnts:
        # silhouette pleine (bâtisse, rocher) : l'enveloppe convexe rattrape un découpage d'origine ébréché
        cv2.drawContours(filled, [cv2.convexHull(np.concatenate(cnts))], -1, 1, thickness=-1)
        deep = cv2.distanceTransform(filled, cv2.DIST_L2, 3) > 12
    else:
        cv2.drawContours(filled, cnts, -1, 1, thickness=-1)
        deep = cv2.distanceTransform(filled, cv2.DIST_L2, 3) > 6
    bg &= ~(deep & ~np.isin(lab, enclosed))
    fg = np.where(bg, 0, 255).astype(np.uint8)
    # on ne garde que l'objet (et ses morceaux notables), pas un bout d'étiquette ou de voisin
    n2, lab2, stats2, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n2 > 1:
        areas = stats2[1:, cv2.CC_STAT_AREA]
        keep = [i + 1 for i, a in enumerate(areas) if a >= max(60, areas.max() * 0.02)]
        fg = np.where(np.isin(lab2, keep), 255, 0).astype(np.uint8)
    fg = cv2.erode(fg, np.ones((3, 3), np.uint8), iterations=1)
    fg = cv2.GaussianBlur(fg, (0, 0), 0.8)
    if glow:
        # fondu clair relié au fond : alpha proportionnel à l'écart à la couleur du fond
        soft = (diff <= glow).astype(np.uint8)
        ns, labs = cv2.connectedComponents(soft, connectivity=4)
        bl = set(np.unique(np.concatenate([labs[0, :], labs[-1, :], labs[:, 0], labs[:, -1]])).tolist())
        bl.discard(0)
        zone = np.isin(labs, list(bl))
        ramp = np.clip(diff.astype(np.float32) / glow, 0.0, 1.0) ** 1.5 * 255.0
        fg = np.where(zone, np.minimum(fg.astype(np.float32), ramp), fg).astype(np.uint8)
    a = fg.astype(np.float32)[..., None] / 255.0
    col = reg.astype(np.float32)
    bgf = bgcol.astype(np.float32).reshape(1, 1, 3)
    dec = np.where(a > 0.02, (col - (1.0 - a) * bgf) / np.maximum(a, 0.02), col)
    out = np.dstack([np.clip(dec, 0, 255).astype(np.uint8), fg])
    ys, xs = np.where(fg > 8)
    if ys.size == 0:
        return cut
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def holes(rgba: np.ndarray) -> int:
    """Pixels transparents enfermés dans l'objet (trous du détourage)."""
    t = (rgba[..., 3] < 60).astype(np.uint8)
    n, lab = cv2.connectedComponents(t, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])).tolist())
    return int((~np.isin(lab, list(border)) & (t > 0)).sum())


def main() -> None:
    dry = "--dry-run" in sys.argv
    for nat, table in RENAME.items():
        if os.environ.get("NATIONS") and nat not in os.environ["NATIONS"].split(","):
            continue
        folder = os.path.join(DECOR, nat)
        full = dict(COMMON)
        full.update(table)
        news = list(full.values())
        assert len(news) == len(set(news)) == 30, (nat, sorted(news))
        planche_path = os.path.join(PLANCHES, "%s.png" % nat)
        planche = np.array(Image.open(planche_path).convert("RGB"))
        bgcol = np.median(planche[4:40, 4:40].reshape(-1, 3), axis=0)     # fond uni : blanc ou gris selon la planche
        done = []
        for old, new in sorted(full.items()):
            src = os.path.join(folder, old + ".png")
            if not os.path.exists(src):
                if os.path.exists(os.path.join(folder, new + ".png")):
                    continue          # déjà traité
                print("  absent :", nat, old)
                continue
            cut = np.array(Image.open(src).convert("RGBA"))
            fresh = recut(planche, cut, bgcol, new, (nat, new) in HULL, GLOW.get((nat, new), 0))
            h0, h1 = holes(cut), holes(fresh)
            best = fresh
            done.append((old, new, best, h0, h1))
        if dry:
            for old, new, _, h0, h1 in done:
                print("%-10s %-15s -> %-12s trous %6d -> %6d" % (nat, old, new, h0, h1))
            continue
        # deux passes : tout lire, puis tout écrire (les noms se croisent : maison -> tour, echoppe -> maison…)
        for old, _, _, _, _ in done:
            os.remove(os.path.join(folder, old + ".png"))
            imp = os.path.join(folder, old + ".png.import")
            if os.path.exists(imp):
                os.remove(imp)
        for old, new, img, h0, h1 in done:
            Image.fromarray(img, "RGBA").save(os.path.join(folder, new + ".png"), optimize=True)
        pl = os.path.join(folder, "planche_elements.png")
        if os.path.exists(pl):
            os.remove(pl)
            if os.path.exists(pl + ".import"):
                os.remove(pl + ".import")
        print("%-10s : %d éléments renommés et redécoupés (trous %d -> %d)" % (nat, len(done), sum(d[3] for d in done), sum(d[4] for d in done)))


if __name__ == "__main__":
    main()
