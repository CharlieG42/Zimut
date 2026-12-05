#!/usr/bin/env python3
"""Génère les fiches de commande des planches « Bâtiments et vie de village » (lot 2) pour Mistral.

Par Nation : 5 planches (habitations, artisans et commerces, places et monuments, eau et passages,
accessoires) + 1 planche commune (fête foraine). Chaque case = une FORME (le rôle, identique pour toutes
les Nations, qui donne la diversité des silhouettes) + la SIGNATURE de la Nation (matériaux, toits,
ornements) qui donne l'identité. L'ORDRE des cases est celui que liront les outils de découpe : ne jamais
le changer.

    python3 prompts_sprites/mistral/batiments/generer.py
"""
from __future__ import annotations

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------------------------------------
# Formes (rôle, emprise, description générique avec la signature de la Nation)
# ---------------------------------------------------------------------------------------------------------
HABITATIONS = [
    ("hab_etage", "1×1", "maison à étage avec escalier extérieur en bois qui monte à une porte d'étage et petit balcon ; murs en {murs}, toit de {toit}"),
    ("hab_chaumiere", "1×1", "petite maison basse et trapue au toit très arrondi de {rustique} qui descend presque au sol, une seule fenêtre, cheminée"),
    ("hab_cour", "2×2", "maison en L avec petite cour fermée par un muret et un portillon ; murs en {murs}, toit de {toit}"),
    ("hab_tour", "1×1", "maison-tour étroite et haute sur trois niveaux, toit très pointu de {toit}, petites fenêtres décalées"),
    ("hab_pilotis", "1×1", "maison sur pilotis avec escalier de bois et passerelle, à poser au bord de l'eau ; {ornement}"),
    ("hab_mitoyennes", "2×2", "deux maisons mitoyennes accolées, hauteurs et toits décalés, deux portes de couleurs différentes ; murs en {murs}"),
    ("hab_terrasse", "2×2", "maison avec toit-terrasse aménagé (petites tables, plantes en pots, guirlande de fanions) et escalier extérieur ; murs en {murs}"),
    ("hab_pignon", "1×1", "maison haute à grand pignon en façade, lucarnes et cheminée, toit de {toit} qui déborde largement"),
    ("hab_ronde", "1×1", "maison ronde au toit conique de {rustique}, porte arrondie et petit auvent"),
    ("hab_appentis", "1×1", "maison avec appentis sur le côté, bûcher de bois rangé et outils accrochés ; toit de {toit}"),
    ("hab_cabane", "1×1", "cabane modeste de bois brut, cheminée tordue qui fume, toit de {rustique} rapiécé"),
    ("hab_jardin", "2×2", "maison avec jardinet clos d'une petite clôture, potager et arbre fruitier ; murs en {murs}, toit de {toit}"),
    ("hab_bourgeoise", "2×2", "maison bourgeoise à deux étages, volets, balcon fleuri, deux cheminées ; murs en {murs}, toit de {toit}, {ornement}"),
    ("hab_rocher", "1×1", "maison troglodyte creusée dans un gros rocher, porte et fenêtres rondes, petit auvent de {rustique}"),
    ("hab_arbre", "1×1", "maisonnette perchée dans un arbre trapu, échelle de corde et petite plateforme"),
    ("hab_abandonnee", "1×1", "maison abandonnée : toit de {toit} percé, volets de travers, lierre, planches clouées sur la porte"),
]

ARTISANS = [
    ("art_taverne", "2×2", "taverne à étage avec grande terrasse couverte sur le toit (tables, chaises, fanions), escalier extérieur, bancs devant, enseigne en bois suspendue (sans texte) ; murs en {murs}, toit de {toit}"),
    ("art_forge", "1×1", "forge ouverte sous un auvent : enclume, soufflet, foyer rougeoyant, cheminée qui fume"),
    ("art_moulin_eau", "2×2", "moulin à eau avec grande roue à aubes sur le côté (à poser au bord de l'eau) ; murs en {murs}"),
    ("art_boulangerie", "1×1", "boulangerie avec four à pain bombé accolé, étal de pains et brioches sous un petit auvent"),
    ("art_boutique", "1×1", "boutique d'objets avec vitrine, enseigne suspendue en forme d'objet (sans texte) et marchandises devant la porte"),
    ("art_etal", "1×1", "étal de marché à auvent de toile rayée, caisses de fruits et légumes colorés"),
    ("art_etal_local", "1×1", "étal de produits locaux : {produit}, sous un auvent assorti à la Nation"),
    ("art_roulotte", "1×1", "roulotte de marchand ambulant à grandes roues, toit bombé, auvent déplié et marchandises accrochées"),
    ("art_tente", "1×1", "tente de marchand à rayures avec mât, fanion et tapis devant l'entrée"),
    ("art_tisserand", "1×1", "atelier de tisserand : métier à tisser sous un auvent, rouleaux de tissus colorés"),
    ("art_menuiserie", "2×2", "scierie / menuiserie : hangar ouvert, grande scie, tas de planches et rondins"),
    ("art_alchimiste", "1×1", "échoppe d'alchimiste : alambic de cuivre, fioles colorées qui fument, chaudron devant la porte"),
    ("art_banque", "2×2", "banque à colonnes et large escalier, grosses portes cloutées, sacs d'or ; {ornement}"),
    ("art_ecurie", "2×2", "écurie et relais de montures : stalles ouvertes, foin, abreuvoir, selles accrochées"),
    ("art_annonces", "1×1", "relais de courrier : guichet avec boîte aux lettres et panneau d'annonces couvert d'un petit toit"),
    ("art_halle", "2×2", "halle de stockage ouverte : palan, caisses et sacs empilés, charrette devant"),
]

PLACES = [
    ("pl_fontaine", "2×2", "grande fontaine sculptée à bassin rond et jet d'eau, ornée de {embleme}, pour le centre d'une place"),
    ("pl_fontaine_murale", "1×1", "petite fontaine sur borne avec vasque et filet d'eau"),
    ("pl_statue", "1×1", "statue d'un héros de la Nation sur un haut socle orné de {embleme}"),
    ("pl_puits", "1×1", "puits couvert d'un petit toit de {toit}, seau et manivelle"),
    ("pl_kiosque", "2×2", "kiosque à musique octogonal sur estrade, toit de {toit}, guirlandes"),
    ("pl_arche_voyage", "2×2", "arche de voyage magique : grand anneau de pierre posé debout sur un socle, cercle de lumière en son centre, deux lanternes de chaque côté"),
    ("pl_tour_guet", "1×1", "tour de guet haute avec plateforme et toit de {toit}, échelle"),
    ("pl_colonne", "1×1", "colonne ou obélisque commémoratif surmonté de {embleme}"),
    ("pl_sanctuaire", "1×1", "petit sanctuaire de quartier avec offrandes, bougies et fleurs"),
    ("pl_quetes", "1×1", "grand panneau d'affichage à petit toit, couvert de feuilles épinglées (sans texte lisible)"),
    ("pl_porte_ville", "3×3", "porte de ville fortifiée : grand portail voûté entre deux tours rondes à créneaux, bannières ; pierre et {murs}"),
    ("pl_rempart", "2×2", "segment de rempart droit à créneaux avec escalier qui monte au chemin de ronde"),
    ("pl_escalier", "2×2", "escalier monumental de pierre avec rampes et deux vasques fleuries, pour relier deux niveaux"),
    ("pl_jardin", "2×2", "jardin public : parterre fleuri bordé de pierres, banc, arbre taillé en boule"),
    ("pl_lampadaire", "1×1", "grand lampadaire à trois lanternes, {ornement}"),
    ("pl_estrade", "1×1", "estrade ronde de crieur public avec petit pupitre et bannière"),
]

EAU = [
    ("eau_pont_pierre", "2×2", "pont de pierre en arche aux parapets massifs, tablier de planches, franchit un cours d'eau ; le pont SEUL, sans l'eau"),
    ("eau_pont_bois", "2×2", "pont de bois en planches avec rambardes de cordes ; le pont SEUL, sans l'eau"),
    ("eau_passerelle", "2×2", "passerelle de rondins liés par des cordes, légèrement incurvée, entre deux piliers de bois ; seule, sans l'eau"),
    ("eau_ponton", "2×2", "ponton de bois sur pilotis avec poteaux d'amarrage et cordages ; seul, sans l'eau"),
    ("eau_quai", "2×2", "segment de quai de pierre : mur de soutènement, bittes d'amarrage, anneaux de fer, caisses ; seul, sans l'eau"),
    ("eau_bateau", "2×2", "bateau de pêche à voile amarré, voile décorée de {embleme}, filets"),
    ("eau_navire", "3×3", "grand navire marchand à quai, coque ronde et généreuse, voile ornée de {embleme}, cargaison sur le pont"),
    ("eau_barque", "1×1", "petite barque à rames"),
    ("eau_gue", "1×1", "gué de grosses pierres plates alignées"),
    ("eau_lavoir", "1×1", "lavoir couvert d'un petit toit de {toit}, bassin de pierre"),
    ("eau_escalier", "1×1", "escalier de pierre qui descend vers l'eau, marches usées et mousse"),
    ("eau_phare", "1×1", "phare / tour-lanterne de port, rayé, lanterne lumineuse au sommet"),
    ("eau_roseaux", "1×1", "touffe de roseaux, quenouilles et feuilles de nénuphar (bord de l'eau)"),
    ("eau_rochers", "1×1", "groupe de rochers moussus qui émergent de l'eau, sans l'eau"),
    ("eau_sechoir", "1×1", "séchoir à filets de pêche entre deux perches, poissons qui sèchent"),
    ("eau_cabane", "1×1", "cabane de pêcheur sur pilotis avec cannes à pêche et nasse"),
]

ACCESSOIRES = [
    ("acc_caisses", "caisses de bois empilées"), ("acc_tonneaux", "deux tonneaux cerclés"),
    ("acc_sacs", "sacs de grain appuyés les uns contre les autres"), ("acc_charrette", "charrette à bras chargée"),
    ("acc_banc", "banc de bois"), ("acc_table", "table ronde et deux tabourets"),
    ("acc_tonneau_enseigne", "tonneau servant d'enseigne de taverne avec chope posée dessus"),
    ("acc_enseigne", "enseigne en bois suspendue à un poteau (sans texte)"),
    ("acc_fanions", "guirlande de fanions tendue entre deux poteaux"),
    ("acc_lanterne", "lanterne sur poteau, {ornement}"), ("acc_jardiniere", "jardinière de fleurs"),
    ("acc_bois", "tas de bûches"), ("acc_abreuvoir", "abreuvoir de bois"),
    ("acc_cloture", "courte clôture de deux segments"), ("acc_brouette", "brouette"),
    ("acc_panier", "panier de {produit}"), ("acc_outils", "outils appuyés contre un chevalet"),
    ("acc_ardoise", "chevalet avec ardoise de menu (sans texte lisible)"),
    ("acc_embleme", "objet emblématique de la Nation : {objet}"), ("acc_potelets", "deux potelets reliés par une corde"),
    ("acc_feu", "marmite sur feu de camp"), ("acc_linge", "linge qui sèche sur une corde entre deux perches"),
    ("acc_planches", "pile de planches"), ("acc_caisse_ouverte", "caisse ouverte remplie de {produit}"),
    ("acc_chariot", "petit chariot de marchandises bâché"),
]

FETE = [
    ("fete_chapiteau", "3×3", "grand chapiteau de cirque à larges rayures bleu nuit et crème, mâts de bois, fanions colorés, étoiles cousues"),
    ("fete_tente", "2×2", "petite tente de foire rayée rouge et crème, entrée relevée"),
    ("fete_roulotte", "1×1", "roulotte de forain peinte, étoiles et rideau rouge, grandes roues"),
    ("fete_podium", "1×1", "podium rond de cirque à bord rouge et bleu en dents de scie"),
    ("fete_stand_jeux", "1×1", "stand de jeux à lots (chamboule-tout), auvent rayé, peluches suspendues"),
    ("fete_ballons", "1×1", "grappe de ballons colorés attachés à un piquet"),
    ("fete_miroirs", "1×1", "deux grands miroirs sur pied à cadre doré"),
    ("fete_manege", "2×2", "petit manège à chevaux de bois sous un toit rayé"),
    ("fete_friandises", "1×1", "stand de friandises (barbe à papa, pommes d'amour)"),
    ("fete_guirlande", "1×1", "mât avec guirlandes de fanions en étoile"),
    ("fete_grande_roue", "2×2", "petite grande roue de bois à nacelles colorées"),
    ("fete_marionnettes", "1×1", "théâtre de marionnettes à rideau rouge"),
    ("fete_cage", "1×1", "cage de bois sur roues (vide, rideau à moitié tiré)"),
    ("fete_affiches", "1×1", "palissade couverte d'affiches de spectacle (sans texte lisible)"),
    ("fete_tonneaux", "1×1", "tonneaux et caisses de forain peints"),
    ("fete_billetterie", "1×1", "guérite de billetterie rayée avec petit toit pointu"),
]

KINDS = [
    ("habitations", "Habitations", 4, HABITATIONS),
    ("artisans", "Artisans et commerces", 4, ARTISANS),
    ("places", "Places et monuments", 4, PLACES),
    ("eau", "Eau et passages", 4, EAU),
    ("accessoires", "Accessoires de village", 5, ACCESSOIRES),
]

# ---------------------------------------------------------------------------------------------------------
# Signatures des Nations
# ---------------------------------------------------------------------------------------------------------
N = {
    "sylvestre": dict(
        titre="Sylve — Forêt Sylvestre",
        archi="village de campagne chaleureux",
        murs="colombages de bois miel et crépi crème", toit="tuiles orange arrondies", rustique="chaume doré",
        ornement="poutres sculptées, fanions verts et lierre", embleme="une feuille", objet="grosse citrouille décorée",
        produit="pommes, citrouilles et légumes", palette="vert prairie, orange tuile, bois miel, crème, touches de rouge"),
    "brasier": dict(
        titre="Brasier — Terres de Cendre",
        archi="cité de forgerons volcanique, chaleureuse et pas sinistre",
        murs="pierre sombre de basalte, poutres noircies et ferrures", toit="tuiles rouge braise", rustique="tôle de cuivre martelée",
        ornement="braseros, lanternes de feu et ferronnerie", embleme="une flamme", objet="enclume posée sur un billot",
        produit="minerai brillant et piments", palette="rouge braise, orange, gris cendre chaud, brun-noir, touches d'or",
        eau={"eau_pont_pierre": "pont de basalte en arche au-dessus d'un ruisseau de lave (le pont SEUL, sans la lave)",
             "eau_ponton": "plateforme de fer sur pilotis pour un lac de lave refroidie ; seule",
             "eau_bateau": "wagonnet de minerai sur un court tronçon de rails",
             "eau_navire": "grosse foreuse à vapeur montée sur chenilles, chargée de minerai",
             "eau_barque": "chariot de forgeron chargé de lingots",
             "eau_lavoir": "bassin de trempe des forgerons qui fume",
             "eau_phare": "haute cheminée de fonderie qui crache des étincelles",
             "eau_roseaux": "fumerolles qui sortent d'une fissure rougeoyante",
             "eau_sechoir": "râtelier d'épées et de lances fraîchement forgées",
             "eau_cabane": "cabane de mineur sur pilotis de fer"}),
    "brumes": dict(
        titre="Brumes — Marais des Brumes",
        archi="village de marais sur pilotis, mystérieux mais accueillant",
        murs="bois flotté vert-gris et pilotis", toit="bardeaux mauves moussus", rustique="roseaux tressés",
        ornement="lanternes en champignon lumineux et filets", embleme="une grenouille", objet="gros champignon lanterne",
        produit="champignons et herbes des marais", palette="vert d'eau, mauve doux, vert mousse, brun tourbe, blanc brumeux"),
    "cimes": dict(
        titre="Montagne — Hauts Pics du Givre",
        archi="village de chalets montagnards",
        murs="rondins sur soubassement de pierre grise", toit="bardeaux rouges couverts de neige", rustique="planches enneigées",
        ornement="balcons sculptés, glaçons et fourrures", embleme="un flocon", objet="traîneau chargé de bois",
        produit="fromages et fourrures", palette="blanc neige, bleu glacier, gris roche, rouge et brun chaleureux"),
    "vents": dict(
        titre="Vents — Plateau des Vents",
        archi="village aérien sur des rochers flottants",
        murs="pierre claire et chaux blanche", toit="ardoises bleu ciel pointues", rustique="toile tendue claire",
        ornement="girouettes, petites éoliennes, cerfs-volants et rubans", embleme="une spirale de vent", objet="grand cerf-volant posé",
        produit="plumes et miel", palette="bleu ciel, blanc nuage, vert tendre, jaune paille, touches de violet",
        eau={"eau_pont_pierre": "pont de pierre suspendu entre deux rochers flottants (le pont SEUL)",
             "eau_ponton": "embarcadère de bois en porte-à-faux pour dirigeables, avec poteaux et cordages",
             "eau_quai": "bord de falaise aménagé avec rambarde, treuil et caisses",
             "eau_bateau": "petit dirigeable amarré à un poteau, ballon décoré d'une spirale",
             "eau_navire": "grand bateau volant à voiles et ballons, amarré",
             "eau_barque": "nacelle de montgolfière posée",
             "eau_gue": "pas japonais de petites pierres flottantes",
             "eau_lavoir": "citerne à eau de pluie avec gouttière",
             "eau_escalier": "escalier de pierre qui longe un rocher flottant",
             "eau_phare": "tour à cerfs-volants avec manche à air",
             "eau_roseaux": "touffe de hautes herbes ondulantes et fleurs de pissenlit",
             "eau_rochers": "petits rochers flottants avec touffes d'herbe",
             "eau_sechoir": "séchoir à voiles et toiles qui claquent au vent",
             "eau_cabane": "cabane accrochée sous un rocher, échelle de corde"}),
    "ombres": dict(
        titre="Ombres — Nécropole d'Ombre",
        archi="cité nocturne féérique plutôt qu'effrayante",
        murs="pierre violette taillée et ferronnerie", toit="ardoises bleu nuit très pointues", rustique="tuiles ébréchées",
        ornement="lanternes spectrales vertes, petits crânes stylisés mignons et corbeaux", embleme="une lune", objet="chaudron bouillonnant de vert",
        produit="potions et bougies", palette="violet, pourpre, bleu nuit, vert spectral lumineux, touches d'or"),
    "sables": dict(
        titre="Désert — Dunes Perdues",
        archi="village d'oasis",
        murs="terre crue ocre aux angles arrondis", toit="dômes blancs et toits-terrasses", rustique="toile tendue colorée",
        ornement="tapis, jarres et mosaïques turquoise", embleme="un soleil", objet="jarre géante peinte",
        produit="épices et dattes", palette="or, ocre, sable clair, terracotta, turquoise, vert palme",
        eau={"eau_bateau": "char à voile des sables",
             "eau_navire": "caravane : grand chariot bâché tiré, chargé de jarres et de tapis",
             "eau_barque": "barque à fond plat d'oasis",
             "eau_quai": "margelle de pierre d'une oasis avec jarres ; seule",
             "eau_phare": "minaret-vigie à coupole",
             "eau_sechoir": "séchoir à dattes et tapis sur des perches",
             "eau_cabane": "cabane de palmes au bord de l'oasis"}),
    "marees": dict(
        titre="Marées — Côtes des Marées",
        archi="port de pêcheurs ensoleillé",
        murs="chaux blanche et bois peint en bleu", toit="bardeaux bleus et blancs bombés avec hublots ronds", rustique="planches de bateau",
        ornement="filets, ancres, étoiles de mer et cordages", embleme="un poisson", objet="ancre posée sur un rouleau de cordage",
        produit="poissons et coquillages", palette="bleu océan, turquoise, sable clair, blanc chaux, corail, jaune"),
    "cristaux": dict(
        titre="Cristaux — Caverne de Cristal",
        archi="village souterrain lumineux",
        murs="roche bleutée taillée incrustée de cristaux", toit="plaques de cristal et chapeaux de champignons géants", rustique="chapeau de champignon",
        ornement="cristaux roses lumineux et lanternes de quartz", embleme="un cristal", objet="géode ouverte brillante",
        produit="gemmes et champignons lumineux", palette="bleu cristal, cyan, rose quartz, violet, blanc lumineux",
        eau={"eau_bateau": "barque à lanterne de cristal pour lac souterrain",
             "eau_navire": "grand radeau-bac sur flotteurs de champignons, avec cabane",
             "eau_phare": "colonne de cristal lumineux servant de balise",
             "eau_sechoir": "séchoir à champignons sur perches"}),
    "rouages": dict(
        titre="Rouages — Ateliers des Rouages",
        archi="ville d'ingénieurs steampunk joyeuse",
        murs="brique rouge et poutres d'acier rivetées", toit="cuivre vert-de-gris et zinc", rustique="tôle ondulée",
        ornement="engrenages, tuyaux, cheminées à vapeur et horloges", embleme="un engrenage", objet="robot-automate au repos",
        produit="pièces mécaniques et ressorts", palette="cuivre, laiton, brique rouge, bleu acier, vert-de-gris, blanc vapeur",
        eau={"eau_pont_pierre": "pont métallique à poutres rivetées (le pont SEUL)",
             "eau_bateau": "bateau à vapeur à roue à aubes, petite cheminée",
             "eau_navire": "grand vapeur marchand à deux cheminées",
             "eau_phare": "phare mécanique à lentille tournante et engrenages",
             "eau_lavoir": "pompe à eau à balancier et réservoir"}),
}
ORDER = ["sylvestre", "brasier", "brumes", "cimes", "vents", "ombres", "sables", "marees", "cristaux", "rouages"]

STYLE = """Planche de sprites pour un jeu vidéo isométrique 2D de style fantasy cartoon, dans l'esprit des jeux
d'Ankama (Wakfu, Dofus Touch) : contour fin brun foncé, ombrages doux et lumineux, couleurs chaudes et
saturées, lumière dorée venant du haut à gauche. Formes généreuses et légèrement bombées, rien de
parfaitement droit (poutres un peu tordues, toits qui débordent largement, pierres arrondies), beaucoup
de petits détails de vie (pots, outils, linge, fanions, plantes au pied des murs). Vue isométrique 2:1
(caméra plongeante à 30°) : on voit le toit et deux façades (avant-gauche et avant-droite).
S'inspirer de l'AMBIANCE des captures jointes, sans recopier aucun bâtiment, logo, emblème ou
personnage existant : tout doit être une création originale.
Même finition que les planches de la Sylve jointes (prompts_sprites/decors_wk/sylvestre_*.png).
Nation : {titre} — {archi}.
Signature architecturale (à respecter sur TOUS les bâtiments de la planche) : murs en {murs} ;
toits de {toit} ; ornements : {ornement}.
Palette dominante : {palette}."""

RULES = """Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille régulière {g} × {g}
(cases de {px} px), UN SEUL objet par case, centré, occupant 75 à 85 % de la hauteur de sa case, rien ne
déborde sur une autre case. AUCUNE plaque de sol, d'herbe ou d'eau sous les objets : le pied repose
directement sur le blanc. Aucune ombre portée sur le fond. Pas de texte, pas de cadre, pas de numéro.
Ordre exact ligne par ligne, de gauche à droite."""
FOOT = """L'emprise au sol entre crochets est en cases isométriques (1 case = la largeur d'une petite maison) :
dessine la base de chaque objet avec cette largeur. Toutes les silhouettes doivent être nettement
DIFFÉRENTES les unes des autres (hauteur, forme du toit, volumes)."""
SEND = """Envoi sur GitHub (dépôt WildZimut/Zimut, branche main) : fichier image BINAIRE (envoi de fichier,
jamais en contenu texte ni en base64), après avoir vérifié qu'il s'ouvre comme un PNG valide de 2048 × 2048.
Chemin : {path}"""


def items(kind: str, forms: list, d: dict) -> list[str]:
    over = d.get("eau", {}) if kind == "eau" else {}
    out = []
    for f in forms:
        role, foot, text = (f[0], None, f[1]) if len(f) == 2 else f
        text = over.get(role, text).format(**d)
        out.append(text + (f" [{foot}]" if foot else ""))
    return out


def planche(title: str, path: str, g: int, lst: list[str], foot: bool, roles: list[str]) -> str:
    body = RULES.format(g=g, px=2048 // g) + ("\n" + FOOT if foot else "")
    body += "\n\n" + " ; ".join(f"{i + 1} {t}" for i, t in enumerate(lst)) + ".\n\n" + SEND.format(path=path)
    names = ", ".join(f"{i + 1} `{r}`" for i, r in enumerate(roles))
    return (f"## {title} — `{path}`\n\n```\n{body}\n```\n\n<details><summary>Noms de fichiers produits par la découpe"
            f"</summary>\n\n{names}\n\n</details>\n")


def nation_md(nat: str, d: dict) -> str:
    out = [f"# Bâtiments et vie de village — {d['titre']}\n",
           f"Dossier des outils : `{nat}`. Architecture : **{d['archi']}** — murs en {d['murs']}, toits de {d['toit']}.\n",
           "Envoyer **une planche à la fois** : coller le bloc « Style commun » puis le prompt de la planche. Joindre "
           "les planches de la Sylve et les captures d'ambiance fournies par Charlie.\n",
           "## Style commun (à mettre en tête de chaque demande)\n", "```\n" + STYLE.format(**d) + "\n```\n"]
    for kind, title, g, forms in KINDS:
        path = f"prompts_sprites/batiments/{nat}_{kind}.png"
        out.append(planche(title, path, g, items(kind, forms, d), g == 4, [f[0] for f in forms]))
    return "\n".join(out)


def fete_md() -> str:
    d = dict(titre="commune à toutes les Nations", archi="fête foraine itinérante, joyeuse et colorée",
             murs="bois peint", toit="toile rayée", ornement="fanions, étoiles et ampoules",
             palette="bleu nuit, crème, rouge vif, jaune d'or, touches de violet et de vert")
    out = ["# Planche commune — Fête foraine\n",
           "Site spécial réutilisable dans toutes les Nations (place de fête, événement). Même règles que les "
           "autres planches.\n", "## Style commun\n", "```\n" + STYLE.format(**d) + "\n```\n"]
    lst = [f"{t} [{f}]" for _, f, t in FETE]
    out.append(planche("Fête foraine", "prompts_sprites/batiments/fete_foraine.png", 4, lst, True, [r for r, _, _ in FETE]))
    return "\n".join(out)


README = """# Lot 2 : bâtiments et vie de village (commandes Mistral)

But : **diversifier les bâtiments** et donner aux villages la vie des captures de référence (Wakfu, Dofus
Touch) : habitations de formes très différentes, artisans et commerces, places avec fontaine, ponts, quais
et bateaux, petits accessoires partout. Fiches générées par `generer.py` (modifier là, puis
`python3 prompts_sprites/mistral/batiments/generer.py`).

## Ce qu'on retient des captures

- **Une signature par Nation** : le matériau et la couleur des toits suffisent à reconnaître le lieu
  (tuiles orange et colombages, maisons de marins bleu et blanc à hublots, bambou vert, ardoises sombres…).
  Chaque fiche fixe cette signature dans le « Style commun ».
- **Des silhouettes variées** : maisons à étage avec escalier extérieur, tours, maisons en L, sur pilotis,
  mitoyennes, à toit-terrasse ; c'est ce qui manque le plus aujourd'hui.
- **Des bâtiments qui racontent une fonction** : taverne à terrasse, forge, moulin à eau, étals, roulottes.
- **L'eau et les passages** : ponts en arche, passerelles, pontons, quais avec bateaux, escaliers vers l'eau.
- **Les places** : fontaine au centre d'un pavage, statue, puits, panneaux, bancs.
- **Les accessoires** : caisses, tonneaux, sacs, fanions, lanternes autour de chaque bâtiment.
- **En combat** (capture de plage) : les gros objets restent au bord de l'arène, à l'intérieur seulement des
  obstacles bas (rochers, clôtures, panneau) ; les transitions de sol sont nettes. Les accessoires serviront
  d'obstacles de combat.

Les captures servent d'**ambiance** uniquement : les prompts demandent des créations originales, sans
recopier de bâtiment, de logo ni d'emblème existant.

## Les planches

| Planche | Grille | Chemin dans le dépôt |
|---|---|---|
| Habitations (16 maisons) | 4 × 4 | `prompts_sprites/batiments/<nation>_habitations.png` |
| Artisans et commerces | 4 × 4 | `prompts_sprites/batiments/<nation>_artisans.png` |
| Places et monuments | 4 × 4 | `prompts_sprites/batiments/<nation>_places.png` |
| Eau et passages | 4 × 4 | `prompts_sprites/batiments/<nation>_eau.png` |
| Accessoires (25 objets) | 5 × 5 | `prompts_sprites/batiments/<nation>_accessoires.png` |
| Fête foraine (commune) | 4 × 4 | `prompts_sprites/batiments/fete_foraine.png` |

| Nation | Fiche |
|---|---|
{table}
| Commune | [fete_foraine.md](fete_foraine.md) |

**Ordre conseillé** : commencer par la Sylve (habitations puis artisans) pour valider le style, puis les autres.
Rien n'oblige à tout commander : chaque planche s'intègre seule.

## Règles à rappeler à chaque demande

1. **Une planche à la fois**, « Style commun » en tête, planches de la Sylve et captures jointes.
2. **Ordre des cases strict** : les outils nomment les fichiers d'après la position.
3. **Un seul objet par case**, 75 à 85 % de la hauteur, fond blanc pur, **aucune plaque de sol ni d'eau**,
   aucun texte.
4. **Envoi en fichier image binaire** sur `main`, PNG 2048 × 2048 vérifié ; ne pas toucher aux autres fichiers.
5. Correction ciblée (case n°, défaut) plutôt que nouvelle planche complète.

## Après réception (côté jeu)

Découpe dans `assets/sprites/decor/<nation>_wk/` (préfixes `hab_`, `art_`, `pl_`, `eau_`, `acc_`, `fete_`),
puis placement : maisons variées dans les hameaux, artisans autour d'une place avec fontaine, ponts et
pontons là où un chemin croise l'eau, accessoires au pied des bâtiments et comme obstacles bas en combat.
"""


def elide(text: str) -> str:
    return re.sub(r"\b([dD])e ([aeéèiouœAEÉIOU])", r"\1'\2", text)


def main() -> None:
    for nat in ORDER:
        with open(os.path.join(HERE, nat + ".md"), "w", encoding="utf-8") as f:
            f.write(elide(nation_md(nat, N[nat])))
    with open(os.path.join(HERE, "fete_foraine.md"), "w", encoding="utf-8") as f:
        f.write(elide(fete_md()))
    table = "\n".join(f"| {N[n]['titre']} | [{n}.md]({n}.md) |" for n in ORDER)
    with open(os.path.join(HERE, "README.md"), "w", encoding="utf-8") as f:
        f.write(README.format(table=table))
    print("fiches écrites :", ", ".join(ORDER), "+ fete_foraine")


if __name__ == "__main__":
    for _, _, g, forms in KINDS:
        assert len(forms) == g * g
    assert len(FETE) == 16
    main()
