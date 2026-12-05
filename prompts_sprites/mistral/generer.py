#!/usr/bin/env python3
"""Génère les fiches de commande des planches « façon Wakfu » de chaque Nation (README.md + <nation>.md).

Chaque fiche contient 6 prompts prêts à coller (sol, végétation, village, grands bâtiments, sites, donjons).
L'ORDRE des cases est celui que lisent les outils de découpe (tools/sol_tuiles.py, tools/decor_wk.py) :
ne jamais le changer, seulement adapter le contenu de chaque case à la Nation.

    python3 prompts_sprites/mistral/generer.py
"""
from __future__ import annotations

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# Rôle de chaque case (nom de fichier produit) : identique pour toutes les Nations.
SOL_ROLES = ["herbe_1", "herbe_2", "herbe_3", "herbe_fleurs", "paves_1", "paves_2", "paves_herbe", "terre",
             "terre_cailloux", "sable", "dalles", "eau", "eau_reflets", "herbe_haute_1", "herbe_haute_2", "mousse"]
VEG_ROLES = ["arbre", "arbre_2", "arbre_3", "arbre_4", "sapin", "sapin_2", "saule", "arbre_ancien", "buisson",
             "buisson_2", "buisson_3", "haie", "ble", "soja", "mais", "potager", "meule", "cloture", "epouvantail",
             "herbe", "herbe_2", "fougeres", "fleur", "rocher_mousse", "souche_champignons"]
VIL_ROLES = ["maison", "tour", "dome", "forge", "echoppe", "maison_2", "tour_2", "mausolee", "souche", "puits",
             "fontaine", "statue", "lanterne", "banniere", "borne", "pont", "escalier", "grotte", "portail", "arche",
             "chariot", "rocher", "rocher_2", "tronc", "caisses"]
GRAND_ROLES = ["grande_maison", "auberge", "marche_couvert", "eglise", "chapelle", "sanctuaire", "temple",
               "bibliotheque", "mairie", "moulin", "grange", "caserne", "entrepot", "atelier_alchimiste", "manoir",
               "ecole_magie"]
GRAND_FOOT = ["2×2", "2×2", "2×2", "2×2", "1×1", "2×2", "3×3", "2×2", "2×2", "2×2", "2×2", "2×2", "2×2", "1×1",
              "3×3", "3×3"]
SITE_ROLES = ["cimetiere", "tombe", "crypte", "grotte_colline", "gouffre", "carriere", "mine", "cercle_pierres",
              "ruines", "cascade", "source_sacree", "campement", "autel", "arbre_maison", "ponton", "eboulis"]
SITE_FOOT = ["2×2", "1×1", "1×1", "2×2", "2×2", "2×2", "1×1", "2×2", "2×2", "2×2", "1×1", "2×2", "1×1", "2×2",
             "1×1", "2×2"]
DONJON_ROLES = ["donjon_crypte", "donjon_grotte", "donjon_escalier", "donjon_portail", "donjon_arbre", "donjon_tour",
                "donjon_trappe", "donjon_mine", "donjon_temple", "donjon_terrier", "donjon_gouffre",
                "donjon_forteresse", "donjon_crypte_ferme", "donjon_grotte_ferme", "donjon_portail_ferme",
                "donjon_arbre_ferme"]
DONJON_FOOT = ["2×2"] * 6 + ["1×1"] + ["2×2"] * 4 + ["3×3"] + ["2×2"] * 4

STYLE = """Planche de sprites pour un jeu vidéo isométrique 2D, style Wakfu / Dofus (Ankama) : dessin vectoriel
cel-shading, contour fin brun foncé régulier, aplats nets avec 2 à 3 teintes par surface, aucun grain,
aucun coup de pinceau visible. Couleurs vives et saturées, détails charmants, silhouettes variées et
reconnaissables. Lumière venant du haut à gauche. Vue isométrique 2:1 (caméra plongeante à 30°),
objets vus de 3/4 face. Même style et même finition que les planches de la Sylve jointes en référence
({refs})."""

RULES = """Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille régulière {g} × {g}
(cases de {px} px), UN SEUL objet par case, centré, occupant 75 à 85 % de la hauteur de sa case, rien ne
déborde sur une autre case. {plate}Aucune ombre portée sur le fond. Pas de texte, pas de cadre.
Ordre exact ligne par ligne, de gauche à droite."""
NO_PLATE = "AUCUNE plaque de sol, de sable, d'herbe ou de terre sous les objets : le pied repose directement sur le blanc. "
PLATE = "Chaque bâtiment est posé sur un petit parvis assorti (dallage en losange) de la largeur de son emprise. "
SOL_RULES = """Chaque tuile est un losange isométrique 2:1 parfait (largeur = 2 × hauteur), vu de dessus,
SANS épaisseur ni tranche, raccordable sans couture avec ses voisines (bords continus), très peu de texture.
Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille 4 × 4 (une tuile centrée par case),
tuiles séparées par au moins 60 px de blanc, pas d'ombre portée, pas de texte.
Ordre exact ligne par ligne, de gauche à droite."""

SEND = """Envoi sur GitHub (dépôt WildZimut/Zimut, branche main) : fichier image BINAIRE (envoi de fichier,
jamais en contenu texte ni en base64), après avoir vérifié qu'il s'ouvre comme un PNG valide de 2048 × 2048.
Chemin : {path}"""

PLANCHES = [
    ("sol", "Tuiles de sol", "prompts_sprites/sols/{nat}_tuiles.png", 4, SOL_ROLES, None),
    ("vegetation", "Végétation et cultures", "prompts_sprites/decors_wk/{nat}_vegetation_v3.png", 5, VEG_ROLES, None),
    ("village", "Village : petits bâtiments et accessoires (1 case au sol)", "prompts_sprites/decors_wk/{nat}_village.png", 5, VIL_ROLES, None),
    ("grands", "Grands bâtiments", "prompts_sprites/decors_wk/{nat}_grands_batiments.png", 4, GRAND_ROLES, GRAND_FOOT),
    ("sites", "Sites et lieux remarquables", "prompts_sprites/decors_wk/{nat}_sites.png", 4, SITE_ROLES, SITE_FOOT),
    ("donjons", "Entrées de donjon", "prompts_sprites/decors_wk/{nat}_donjons.png", 4, DONJON_ROLES, DONJON_FOOT),
]

N = {}

N["brasier"] = dict(
    zone="Terres de Cendre", biome="Brasier",
    ambiance="terres volcaniques chaleureuses (pas sinistres) : roche sombre, braises, coulées de lave lumineuses, cendre grise, arbres aux feuillages rouges et orangés, villages de forgerons",
    palette="rouge braise, orange vif, jaune incandescent, gris cendre chaud, brun-noir de la roche volcanique, touches de vert olive",
    sol=["cendre grise tassée", "cendre gris-brun", "cendre claire", "cendre avec petites braises rougeoyantes",
         "dalles de basalte", "dalles de basalte fissurées", "dalles de basalte avec mousse olive",
         "terre brûlée", "terre brûlée avec cailloux de pumice", "sable volcanique noir", "grandes dalles de pierre rouge",
         "lave en fusion orange", "lave avec croûte sombre et reflets", "herbe sèche roussie dense",
         "seconde herbe sèche roussie", "pierre couverte de lichen orange"],
    veg=["érable aux feuilles rouge vif", "arbre aux feuilles orange flamme", "bouleau blanc aux feuilles cuivrées",
         "arbre de braise aux fleurs incandescentes", "conifère noir aux aiguilles rougeoyantes", "conifère calciné élancé",
         "arbre pleureur aux lianes rouges", "grand arbre ancien creux d'où sortent des braises",
         "buisson de charbon arrondi", "buisson à baies rouges brillantes", "buisson aux fleurs rouges",
         "haie de roche volcanique taillée", "carré de céréale cuivrée", "carré de piments verts et rouges",
         "carré de maïs rouge", "potager de citrouilles et poivrons", "tas de charbon",
         "clôture en fer forgé", "épouvantail en fer et chiffons", "touffe d'herbe roussie avec braises",
         "seconde touffe d'herbe sèche", "fougère rouge", "parterre de fleurs de feu",
         "rocher de lave refroidie", "souche calcinée avec champignons orange lumineux"],
    vil=["maison de pierre sombre au toit de tuiles rouges", "tour de guet en basalte et bois noirci",
         "maison ronde en pierre au toit de cuivre", "grande forge avec cheminée fumante et enclume",
         "échoppe de forgeron à auvent rouge (armes, outils)", "maison à colombages noircis au toit rouge",
         "tour fine de pierre rouge", "petit mausolée de basalte aux braises sacrées",
         "maison creusée dans un rocher volcanique", "puits de pierre sombre", "fontaine à eau chaude fumante",
         "statue de guerrier de feu sur socle", "brasero sur pied", "bannière rouge et or sur mât",
         "borne de chemin en basalte gravée d'une flamme", "petit pont de pierre au-dessus d'un ruisseau de lave",
         "escalier de basalte", "entrée de grotte volcanique rougeoyante", "portail magique de pierre au cercle de flammes",
         "arche de basalte", "charrette de minerai", "gros rocher de basalte", "petit rocher de basalte",
         "tronc calciné couché", "tas de caisses et tonneaux de poudre"],
    grands=["grande maison de maître forgeron", "auberge de la Braise avec enseigne", "marché couvert aux colonnes de basalte",
            "temple du Feu au clocher pointu rouge", "chapelle de la flamme éternelle", "sanctuaire au foyer sacré",
            "temple ancien de basalte à colonnes", "bibliothèque aux vitraux orange", "maison du conseil à horloge",
            "moulin à vent aux ailes de toile rouge", "grande fonderie (grange)", "caserne des gardes de braise",
            "entrepôt de minerai", "atelier d'alchimiste aux fioles de feu", "palais de pierre rouge", "école de pyromancie à tourelles"],
    sites=["cimetière de stèles de basalte", "tombe isolée sous un brasero", "crypte de basalte", "grotte au flanc d'un volcan",
           "fissure béante de lave", "carrière d'obsidienne avec grue", "entrée de mine de soufre avec rails",
           "cercle de menhirs ardents", "ruines calcinées", "cascade de lave entre deux rochers",
           "source chaude fumante entourée de pierres", "campement de forgerons (tentes et feu)", "autel runique de feu",
           "arbre de braise géant habité", "ponton sur un lac de lave refroidie", "champ d'éboulis volcaniques"],
    donjons=["porte de crypte dans une butte de cendre", "gueule de grotte volcanique aux stalactites de feu",
             "escalier qui s'enfonce entre deux statues de guerriers de feu", "portail runique de flammes dans des ruines",
             "porte dans un arbre calciné géant", "tour de basalte en ruine à la porte béante", "trappe de fer brûlant au sol",
             "entrée de mine abandonnée rougeoyante", "temple englouti dans la roche volcanique", "terrier de salamandre géante",
             "gouffre de lave avec échelle et chaînes", "grande porte de forteresse volcanique (boss)"])

N["brumes"] = dict(
    zone="Marais des Brumes", biome="Brumes",
    ambiance="marais mystérieux mais accueillant : brume légère, eaux vertes, saules pleureurs, nénuphars, champignons géants, maisons sur pilotis",
    palette="vert d'eau, turquoise, mauve doux, vert mousse, brun tourbe, blanc brumeux, touches de rose",
    sol=["herbe de marais vert-bleu", "herbe humide foncée", "herbe claire avec brume légère", "herbe avec petites fleurs mauves",
         "passerelle de planches", "planches moussues", "planches avec joncs", "tourbe brune humide", "tourbe avec cailloux",
         "vase claire", "dalles de pierre moussues", "eau verte calme", "eau verte avec nénuphars", "joncs denses",
         "roseaux denses", "mousse spongieuse"],
    veg=["saule aux feuilles bleu-vert", "cyprès des marais", "bouleau pâle", "arbre aux fleurs mauves", "conifère sombre",
         "conifère fin couvert de mousse", "saule pleureur géant", "vieux cyprès aux racines aériennes", "buisson de mousse",
         "buisson à baies bleues", "buisson aux fleurs roses", "haie de joncs", "carré de riz", "carré de lentilles d'eau",
         "carré de roseaux à massette", "potager de courges et choux mauves", "meule de roseaux", "clôture en bois flotté",
         "épouvantail de marais", "touffe de joncs", "seconde touffe d'herbes humides", "fougère des marais", "nénuphars en fleurs",
         "rocher couvert de mousse", "souche avec champignons luminescents bleus"],
    vil=["maison sur pilotis au toit de chaume", "tour de guet sur pilotis", "hutte ronde de roseaux", "forge de marais fumante",
         "échoppe de pêcheur à auvent", "maison de bois au toit mauve", "tour fine de pierre moussue", "petit mausolée envahi de lierre",
         "maison dans un champignon géant", "puits de pierre moussue", "fontaine aux nénuphars", "statue de sage encapuchonné",
         "lanterne à luciole", "bannière turquoise sur mât", "borne de chemin moussue", "petit pont de bois en arc",
         "escalier de bois sur pilotis", "entrée de grotte humide", "portail magique de brume", "arche de bois flotté",
         "barque chargée de paniers", "gros rocher moussu", "petit rocher moussu", "tronc flotté couché", "tas de paniers et tonneaux"],
    grands=["grande maison sur pilotis", "auberge du Héron", "marché flottant couvert", "temple de la Brume au clocher",
            "chapelle des lucioles", "sanctuaire du saule sacré", "temple ancien englouti à colonnes", "bibliothèque des herbiers",
            "maison du conseil à horloge", "moulin à eau", "grange à roseaux", "caserne des gardes du marais", "entrepôt de tourbe",
            "atelier d'herboriste aux fioles vertes", "manoir sur pilotis", "école de magie des brumes à tourelles"],
    sites=["cimetière noyé de stèles penchées", "tombe isolée sous un saule", "crypte moussue", "grotte dans une butte de tourbe",
           "trou d'eau sombre et profond", "tourbière d'extraction avec grue", "entrée de galerie inondée", "cercle de pierres dans la brume",
           "ruines englouties", "petite chute d'eau entre des rochers moussus", "source claire entourée de pierres",
           "campement de pêcheurs", "autel runique couvert de lierre", "arbre-maison dans un vieux saule", "ponton de pêche",
           "amas de rochers et de troncs flottés"],
    donjons=["porte de crypte dans une butte de mousse", "gueule de grotte suintante", "escalier englouti entre deux statues",
             "portail runique de brume dans des ruines", "porte dans un saule creux géant", "tour moussue en ruine",
             "trappe de bois au sol des marais", "galerie de tourbe abandonnée", "temple englouti dans les roseaux",
             "terrier de crapaud géant", "gouffre d'eau noire avec échelle", "grande porte de forteresse des brumes (boss)"])

N["cimes"] = dict(
    zone="Hauts Pics du Givre", biome="Montagne",
    ambiance="montagne enneigée lumineuse : neige, glace bleue, roche grise, sapins enneigés, chalets de bois aux toits rouges",
    palette="blanc neige, bleu glacier, gris roche, vert sapin, rouge et brun chaleureux des chalets",
    sol=["neige tassée", "neige légèrement bleutée", "neige fraîche brillante", "neige avec petites fleurs alpines",
         "dalles de pierre grise", "dalles de pierre enneigées", "dalles avec touffes d'herbe", "roche grise", "roche avec cailloux",
         "gravier clair", "grandes dalles de granit", "glace bleue", "glace avec reflets", "herbe alpine dense", "seconde herbe alpine",
         "pierre couverte de lichen"],
    veg=["chêne enneigé", "hêtre aux feuilles dorées", "bouleau enneigé", "arbre aux fleurs blanches", "sapin enneigé",
         "épicéa fin enneigé", "mélèze doré", "vieux pin noueux enneigé", "buisson enneigé", "buisson à baies rouges sous la neige",
         "buisson de bruyère rose", "haie de pierres sèches", "carré d'orge", "carré de pommes de terre", "carré de seigle",
         "potager de choux et navets", "meule de foin enneigée", "clôture de bois enneigée", "épouvantail en manteau de laine",
         "touffe d'herbe alpine", "seconde touffe givrée", "fougère givrée", "parterre d'edelweiss", "rocher enneigé", "souche enneigée avec champignons"],
    vil=["chalet de bois au toit rouge enneigé", "tour de guet en pierre et bois", "maison ronde de pierre au toit de lauze",
         "forge de montagne fumante", "échoppe de fourrures à auvent", "chalet au toit bleu", "tour fine de pierre grise",
         "petit mausolée de granit", "maison creusée dans un rocher", "puits couvert de neige", "fontaine gelée",
         "statue d'alpiniste sur socle", "lanterne de montagne", "bannière bleue et blanche sur mât", "cairn de pierres",
         "petit pont de bois au-dessus d'un torrent", "escalier taillé dans la roche", "entrée de grotte glacée",
         "portail magique de glace", "arche de pierre enneigée", "traîneau chargé de bois", "gros rocher gris", "petit rocher gris",
         "tronc couché enneigé", "tas de caisses et tonneaux"],
    grands=["grand chalet à étage", "auberge du Pic avec enseigne", "marché couvert de bois", "église de montagne au clocher pointu",
            "chapelle de col", "sanctuaire de pierres et drapeaux de prière", "temple ancien de granit", "bibliothèque du monastère",
            "maison du conseil à horloge", "moulin à vent de pierre", "grange de montagne", "caserne des gardes des cols",
            "entrepôt de bois", "atelier d'alchimiste aux cristaux de givre", "manoir de pierre", "monastère-école de magie à tourelles"],
    sites=["cimetière de montagne", "tombe sous un cairn", "crypte de granit", "grotte dans la falaise", "crevasse béante",
           "carrière de granit avec grue", "entrée de mine d'argent", "cercle de pierres levées enneigées", "ruines d'un fort",
           "cascade gelée", "source chaude fumante", "campement d'alpinistes", "autel runique de pierre", "chalet perché dans un grand pin",
           "ponton sur un lac gelé", "champ d'éboulis"],
    donjons=["porte de crypte dans une butte enneigée", "gueule de grotte de glace", "escalier taillé entre deux statues de géants",
             "portail runique de givre", "porte dans un vieux pin creux", "tour de garde en ruine", "trappe de bois cerclée de fer dans la neige",
             "entrée de mine abandonnée givrée", "temple pris dans la glace", "terrier de yéti", "crevasse avec échelle et cordes",
             "grande porte de forteresse de glace (boss)"])

N["vents"] = dict(
    zone="Plateau des Vents", biome="Vents",
    ambiance="plateaux aériens et lumineux : herbes hautes ondulantes, nuages, rochers flottants, moulins, cerfs-volants, maisons aux toits pointus",
    palette="bleu ciel, blanc nuage, vert tendre, jaune paille, gris pierre clair, touches de violet",
    sol=["herbe rase vert tendre", "herbe agitée par le vent", "herbe claire", "herbe avec petites fleurs blanches", "dalles de pierre claire",
         "dalles claires usées", "dalles avec herbe", "terre claire", "terre avec cailloux", "sable pâle", "grandes dalles blanches",
         "nuage cotonneux (sol de nuage)", "nuage avec reflets dorés", "herbes hautes couchées par le vent", "secondes herbes hautes", "mousse claire"],
    veg=["arbre au feuillage arrondi penché par le vent", "arbre aux feuilles argentées", "bouleau élancé", "arbre aux fleurs blanches",
         "conifère penché", "conifère fin", "arbre aux branches flottantes", "vieil arbre tordu par le vent", "buisson rond",
         "buisson à baies violettes", "buisson aux fleurs bleues", "haie basse", "carré de blé doré ondulant", "carré de lin bleu",
         "carré de tournesols", "potager de choux", "meule de foin", "clôture de bois", "épouvantail avec écharpe au vent",
         "touffe d'herbe haute", "seconde touffe d'herbe", "fougère", "parterre de fleurs des champs", "rocher flottant moussu",
         "souche avec champignons"],
    vil=["maison au toit pointu bleu", "tour de guet à girouette", "maison ronde au toit de chaume", "forge fumante", "échoppe à auvent rayé bleu",
         "maison au toit violet", "tour fine avec cerf-volant", "petit mausolée de pierre blanche", "maison dans un rocher flottant", "puits",
         "fontaine", "statue d'aviateur sur socle", "lanterne", "bannière bleue sur mât", "borne de chemin", "petit pont de pierre",
         "escalier de pierre", "entrée de grotte", "portail magique de vent tourbillonnant", "arche de pierre", "charrette de sacs",
         "gros rocher", "petit rocher", "tronc couché", "tas de caisses et tonneaux"],
    grands=["grande maison à étage", "auberge des Nuages", "marché couvert", "église au clocher pointu", "chapelle", "sanctuaire des vents (carillons)",
            "temple ancien à colonnes", "bibliothèque", "maison du conseil à horloge", "grand moulin à vent", "grange", "caserne",
            "entrepôt", "atelier d'alchimiste", "manoir", "école de magie à tourelles et dirigeable amarré"],
    sites=["cimetière", "tombe isolée", "crypte", "grotte dans une colline", "gouffre ouvert sur le ciel", "carrière avec grue",
           "entrée de mine", "cercle de pierres levées", "ruines", "cascade qui tombe dans le vide", "source", "campement",
           "autel runique", "arbre-maison", "ponton d'amarrage de dirigeable", "rochers flottants"],
    donjons=["porte de crypte dans une butte", "gueule de grotte venteuse", "escalier entre deux statues", "portail runique de vent",
             "porte dans un arbre creux", "tour en ruine battue par le vent", "trappe de bois", "entrée de mine", "temple dans les nuages",
             "terrier géant", "gouffre avec échelle", "grande porte de forteresse céleste (boss)"])

N["ombres"] = dict(
    zone="Nécropole d'Ombre", biome="Ombres",
    ambiance="nécropole féérique plutôt qu'effrayante : pierre violette, lueurs magiques, arbres aux feuillages pourpres, lanternes spectrales, corbeaux",
    palette="violet, pourpre, bleu nuit, vert spectral lumineux, gris pierre, touches d'or",
    sol=["herbe pourpre", "herbe violette sombre", "herbe lilas", "herbe avec petites fleurs lumineuses", "dalles de pierre violette",
         "dalles violettes fissurées", "dalles avec herbe pourpre", "terre sombre", "terre avec ossements polis (discrets)", "sable gris",
         "grandes dalles gravées", "eau sombre lumineuse", "eau avec reflets spectraux", "herbe haute pourpre", "seconde herbe haute",
         "mousse luminescente"],
    veg=["arbre aux feuilles pourpres", "arbre aux feuilles violettes", "bouleau noir", "arbre aux fleurs lumineuses", "conifère sombre",
         "conifère fin violet", "saule pleureur violet", "vieil arbre noueux à visage", "buisson pourpre", "buisson à baies lumineuses",
         "buisson aux fleurs violettes", "haie taillée sombre", "carré de céréale argentée", "carré de plantes à bulbes lumineux",
         "carré de tiges violettes", "potager de citrouilles", "meule de foin gris", "grille en fer forgé", "épouvantail à tête de citrouille",
         "touffe d'herbe pourpre", "seconde touffe", "fougère violette", "parterre de fleurs lumineuses", "rocher moussu violet",
         "souche avec champignons lumineux"],
    vil=["maison à colombages au toit violet", "tour de guet", "maison ronde au dôme violet", "forge aux flammes vertes",
         "échoppe à auvent violet", "maison au toit bleu nuit", "tour fine", "petit mausolée de pierre", "maison dans une souche",
         "puits", "fontaine aux eaux lumineuses", "statue d'ange sur socle", "lanterne spectrale", "bannière violette sur mât",
         "borne gravée", "petit pont de pierre", "escalier de pierre", "entrée de crypte", "portail magique violet", "arche de pierre",
         "charrette", "gros rocher", "petit rocher", "tronc couché", "tas de caisses et tonneaux"],
    grands=["grande maison", "auberge du Corbeau", "marché couvert", "cathédrale au clocher pointu", "chapelle", "sanctuaire des esprits",
            "temple ancien", "bibliothèque des grimoires", "maison du conseil à horloge", "moulin", "grange", "caserne", "entrepôt",
            "atelier d'alchimiste", "manoir hanté (charmant)", "école de magie à tourelles"],
    sites=["grand cimetière", "tombe isolée", "crypte", "grotte", "gouffre", "carrière", "mine", "cercle de pierres lumineuses",
           "ruines", "cascade", "source spectrale", "campement", "autel runique", "arbre-maison", "ponton", "éboulis"],
    donjons=["porte de crypte", "gueule de grotte", "escalier entre deux statues", "portail runique violet", "porte dans un arbre creux",
             "tour en ruine", "trappe", "mine abandonnée", "temple englouti", "terrier géant", "gouffre avec échelle",
             "grande porte de nécropole (boss)"])

N["sables"] = dict(
    zone="Dunes Perdues", biome="Désert",
    ambiance="désert chaleureux : dunes dorées, oasis, palmiers, cactus, maisons de terre aux dômes, tentes colorées",
    palette="or, ocre, sable clair, terracotta, turquoise des oasis, touches de vert palme",
    sol=["sable doré", "sable ocre", "sable clair", "sable avec petites fleurs du désert", "dalles de grès", "dalles de grès usées",
         "dalles avec touffes", "terre craquelée", "terre avec cailloux", "sable très clair", "grandes dalles de terracotta", "eau turquoise d'oasis",
         "eau avec reflets", "herbes sèches denses", "secondes herbes sèches", "grès couvert de lichen"],
    veg=["palmier dattier", "palmier éventail", "acacia", "arbre aux fleurs roses", "cactus colonnaire", "cactus en tonneau",
         "palmier pleureur", "vieil arbre à palabres", "buisson sec", "buisson à baies rouges", "buisson aux fleurs orange", "haie de cactus",
         "carré de blé doré", "carré de pois chiches", "carré de millet", "potager de melons et courges", "meule de paille", "clôture de palmes",
         "épouvantail en tissus colorés", "touffe d'herbe sèche", "seconde touffe", "aloès", "parterre de fleurs du désert", "rocher de grès",
         "souche de palmier"],
    vil=["maison de terre au toit plat", "tour de guet de terre", "maison ronde à dôme blanc", "forge fumante", "échoppe à auvent rayé",
         "maison au dôme bleu", "minaret fin", "petit mausolée à coupole", "maison troglodyte", "puits de pierre", "fontaine en mosaïque",
         "statue de sphinx sur socle", "lanterne orientale", "bannière orange sur mât", "borne de caravane", "petit pont de pierre",
         "escalier de grès", "entrée de grotte", "portail magique de sable tourbillonnant", "arche de grès", "chariot de caravane",
         "gros rocher de grès", "petit rocher", "tronc de palmier couché", "tas de jarres et caisses"],
    grands=["grande maison à patio", "caravansérail", "souk couvert", "temple au dôme doré", "petite mosquée-chapelle", "sanctuaire de l'oasis",
            "temple ancien à colonnes", "bibliothèque aux coupoles", "palais du conseil", "moulin à eau (noria)", "grange de terre", "caserne",
            "entrepôt d'épices", "atelier d'alchimiste", "palais", "école de magie aux coupoles"],
    sites=["cimetière de stèles", "tombe isolée", "petite pyramide-crypte", "grotte dans une falaise", "gouffre de sable", "carrière de grès",
           "mine", "cercle de pierres", "ruines antiques", "cascade d'oasis", "source", "campement de nomades", "autel runique",
           "arbre-maison dans un baobab", "ponton d'oasis", "éboulis de grès"],
    donjons=["porte de tombeau dans une dune", "gueule de grotte", "escalier entre deux sphinx", "portail runique de sable",
             "porte dans un baobab creux", "tour en ruine", "trappe dans le sable", "mine abandonnée", "temple ensablé", "terrier de ver des sables",
             "gouffre avec échelle", "grande pyramide (boss)"])

N["marees"] = dict(
    zone="Côtes des Marées", biome="Marées",
    ambiance="côte ensoleillée : plages, rochers, coquillages, phares, maisons de pêcheurs aux volets bleus, coraux",
    palette="bleu océan, turquoise, sable clair, blanc chaux, corail, touches de rouge et jaune",
    sol=["herbe des dunes", "herbe littorale", "herbe claire", "herbe avec petites fleurs", "pavés clairs du port", "pavés usés",
         "pavés avec algues", "sable humide", "sable avec galets", "sable clair", "grandes dalles de quai", "eau turquoise",
         "eau avec écume", "oyats denses", "seconds oyats", "rocher couvert d'algues"],
    veg=["arbre du littoral penché", "pin parasol", "bouleau", "arbre aux fleurs roses", "pin maritime", "pin maritime fin",
         "tamaris", "vieux figuier", "buisson côtier", "buisson à baies", "buisson aux fleurs bleues", "haie de tamaris", "carré de blé",
         "carré d'algues séchées", "carré de vignes", "potager", "tas de filets", "clôture de bois flotté", "épouvantail de pêcheur",
         "touffe d'oyats", "seconde touffe", "fougère", "parterre de fleurs", "rocher couvert d'algues", "souche avec coquillages"],
    vil=["maison de pêcheur blanche aux volets bleus", "tour de guet", "cabane ronde", "forge", "échoppe de poissonnier à auvent",
         "maison au toit bleu", "petit phare", "petit mausolée de coquillages", "maison dans une coquille géante", "puits",
         "fontaine en forme de poisson", "statue de marin sur socle", "lanterne", "bannière bleue sur mât", "bouée-borne",
         "petit pont de pierre", "escalier de quai", "entrée de grotte marine", "portail magique d'eau", "arche de corail", "charrette de poissons",
         "gros rocher", "petit rocher", "tronc flotté", "tas de caisses et tonneaux"],
    grands=["grande maison", "auberge du Port", "halle aux poissons", "église au clocher", "chapelle des marins", "sanctuaire des marées",
            "temple ancien de corail", "bibliothèque maritime", "capitainerie à horloge", "moulin", "hangar à bateaux", "caserne",
            "entrepôt du port", "atelier d'alchimiste", "manoir", "grand phare (école de magie)"],
    sites=["cimetière marin", "tombe isolée", "crypte", "grotte marine", "trou souffleur", "carrière de sel", "mine", "cercle de pierres",
           "épave échouée", "cascade dans les rochers", "source", "campement de pêcheurs", "autel runique", "arbre-maison", "ponton",
           "rochers et coquillages"],
    donjons=["porte de crypte", "gueule de grotte marine", "escalier entre deux statues", "portail runique d'eau", "porte dans un arbre creux",
             "phare en ruine", "trappe", "mine", "temple englouti", "terrier de crabe géant", "gouffre avec échelle", "grande porte de forteresse marine (boss)"])

N["cristaux"] = dict(
    zone="Caverne de Cristal", biome="Cristaux",
    ambiance="caverne magique lumineuse : cristaux géants bleus et roses, champignons lumineux, roche bleutée, lacs souterrains",
    palette="bleu cristal, cyan, rose quartz, violet, blanc lumineux, gris bleuté",
    sol=["roche bleutée lisse", "roche bleue", "roche claire", "roche avec petits cristaux", "dalles de cristal", "dalles fissurées",
         "dalles avec mousse lumineuse", "terre de caverne", "terre avec éclats de cristal", "sable blanc", "grandes dalles gravées",
         "eau souterraine turquoise", "eau avec reflets", "mousse haute lumineuse", "seconde mousse haute", "lichen bleu"],
    veg=["arbre de cristal bleu", "arbre de cristal rose", "arbre pâle", "arbre aux fleurs lumineuses", "colonne de cristal", "colonne fine",
         "arbre pleureur de cristal", "grand arbre de quartz", "buisson de cristaux", "buisson à baies lumineuses", "buisson aux fleurs roses",
         "haie de cristaux", "carré de céréale cristalline", "carré de champignons cultivés", "carré de tiges lumineuses", "potager",
         "tas de minerai", "clôture de cristal", "épouvantail de mineur", "touffe de mousse", "seconde touffe", "fougère lumineuse",
         "parterre de fleurs de cristal", "rocher bleu", "souche avec champignons lumineux"],
    vil=["maison de pierre au toit de cristal", "tour de guet", "maison ronde au dôme de quartz", "forge", "échoppe de gemmes", "maison au toit bleu",
         "tour fine de cristal", "petit mausolée de quartz", "maison dans un cristal géant", "puits", "fontaine lumineuse", "statue de mineur",
         "lanterne à cristal", "bannière bleue sur mât", "borne de cristal", "petit pont de pierre", "escalier", "entrée de galerie",
         "portail magique de cristal", "arche de cristal", "wagonnet de gemmes", "gros rocher", "petit rocher", "tronc pétrifié", "tas de caisses"],
    grands=["grande maison", "auberge", "marché aux gemmes", "temple au clocher de cristal", "chapelle", "sanctuaire de cristal",
            "temple ancien", "bibliothèque", "maison du conseil", "moulin à eau souterrain", "grange", "caserne", "entrepôt", "atelier d'alchimiste",
            "manoir", "école de magie de cristal"],
    sites=["cimetière", "tombe", "crypte", "grotte", "gouffre lumineux", "carrière de cristal", "entrée de mine", "cercle de cristaux",
           "ruines", "cascade souterraine", "source lumineuse", "campement de mineurs", "autel", "arbre-maison de cristal", "ponton sur lac souterrain",
           "éboulis de cristaux"],
    donjons=["porte de crypte", "gueule de grotte de cristal", "escalier entre deux statues", "portail runique de cristal", "porte dans un arbre de cristal",
             "tour en ruine", "trappe", "mine abandonnée", "temple de cristal", "terrier géant", "gouffre avec échelle", "grande porte de forteresse (boss)"])

N["rouages"] = dict(
    zone="Ateliers des Rouages", biome="Rouages",
    ambiance="ville d'ingénieurs steampunk joyeuse : cuivre, laiton, engrenages, tuyaux, vapeur, briques rouges, horloges",
    palette="cuivre, laiton doré, brique rouge, bleu acier, vert-de-gris, blanc vapeur",
    sol=["herbe entretenue", "herbe foncée", "herbe claire", "herbe avec petites fleurs", "pavés de briques", "pavés usés", "pavés avec herbe",
         "terre battue", "terre avec boulons", "sable clair", "plaques de métal rivetées", "eau de canal", "eau avec reflets huileux", "herbe haute",
         "seconde herbe haute", "métal couvert de vert-de-gris"],
    veg=["arbre taillé en boule", "arbre aux feuilles cuivrées", "bouleau", "arbre aux fleurs", "conifère", "conifère fin",
         "arbre mécanique à feuilles de laiton", "vieil arbre aux racines cerclées de métal", "buisson taillé", "buisson à baies", "buisson fleuri",
         "haie taillée", "carré de blé", "carré de houblon", "carré de maïs", "potager", "bobines de câble", "clôture de métal",
         "épouvantail mécanique", "touffe d'herbe", "seconde touffe", "fougère", "parterre de fleurs", "rocher", "souche avec champignons"],
    vil=["maison de briques au toit de cuivre", "tour de guet à horloge", "maison ronde à dôme de cuivre", "forge à vapeur", "échoppe d'outils",
         "maison au toit bleu acier", "cheminée d'usine fine", "petit mausolée de laiton", "maison dans une chaudière", "puits à pompe",
         "fontaine à engrenages", "statue d'inventeur", "lampadaire à gaz", "bannière sur mât", "borne mécanique", "petit pont de métal",
         "escalier de métal", "entrée de tunnel", "portail magique à engrenages", "arche de briques", "chariot à vapeur", "gros rocher",
         "petit rocher", "tuyau couché", "tas de caisses et tonneaux"],
    grands=["grande maison de briques", "auberge de l'Engrenage", "halle de marché en verre et métal", "église à horloge", "chapelle",
            "sanctuaire de l'horloge", "temple ancien", "bibliothèque", "hôtel de ville à grande horloge", "moulin à vapeur", "grange", "caserne",
            "entrepôt", "atelier d'inventeur", "manoir", "académie des ingénieurs"],
    sites=["cimetière", "tombe", "crypte", "grotte", "puits de mine", "carrière avec grue à vapeur", "entrée de mine", "cercle de piliers",
           "ruines d'usine", "chute d'eau avec roue", "source", "campement", "autel", "arbre-maison", "ponton", "tas de ferraille"],
    donjons=["porte de crypte", "gueule de tunnel", "escalier entre deux automates", "portail runique à engrenages", "porte dans un arbre mécanique",
             "tour d'usine en ruine", "trappe de métal", "mine abandonnée", "temple mécanique", "terrier de taupe mécanique", "puits avec échelle",
             "grande porte de forteresse mécanique (boss)"])

TITLES = {"brasier": "Brasier — Terres de Cendre", "brumes": "Brumes — Marais des Brumes", "cimes": "Montagne — Hauts Pics du Givre",
          "vents": "Vents — Plateau des Vents", "ombres": "Ombres — Nécropole d'Ombre", "sables": "Désert — Dunes Perdues",
          "marees": "Marées — Côtes des Marées", "cristaux": "Cristaux — Caverne de Cristal", "rouages": "Rouages — Ateliers des Rouages"}
REFS = "prompts_sprites/decors_wk/sylvestre_*.png et prompts_sprites/sols/sylvestre_tuiles_copie.jpg"


def items(lst, roles, foot=None):
    out = []
    for i, (txt, role) in enumerate(zip(lst, roles)):
        f = f" [{foot[i]}]" if foot else ""
        out.append(f"{i + 1} {txt}{f}")
    return " ; ".join(out) + "."


def nation_md(nat: str, d: dict) -> str:
    don = d["donjons"] + [f"l'entrée n° {k} en version FERMÉE (grille, chaînes, sceau magique rouge)" for k in (1, 2, 4, 5)]
    lists = {"sol": d["sol"], "vegetation": d["veg"], "village": d["vil"], "grands": d["grands"], "sites": d["sites"], "donjons": don}
    lines = [f"# Planches « façon Wakfu » — {TITLES[nat]}", "",
             f"Zone : **{d['zone']}** (biome `{d['biome']}`), dossier des outils : `{nat}`.", "",
             f"**Ambiance** : {d['ambiance']}.", "", f"**Palette** : {d['palette']}.", "",
             "Envoyer une planche à la fois. Coller le bloc « Style commun » puis le prompt de la planche. "
             "Joindre comme référence les planches de la Sylve : " + REFS + ".", "",
             "## Style commun (à mettre en tête de chaque demande)", "", "```",
             STYLE.format(refs=REFS) + f"\nNation : {d['zone']} — {d['ambiance']}.\nPalette dominante : {d['palette']}.", "```", ""]
    for key, title, path, g, roles, foot in PLANCHES:
        p = path.format(nat=nat)
        lines += [f"## {title} — `{p}`", "", "```"]
        if key == "sol":
            lines.append(SOL_RULES)
        else:
            rule = RULES.format(g=g, px=2048 // g, plate=PLATE if key == "grands" else NO_PLATE)
            if foot:
                rule += "\nL'emprise au sol entre crochets est en cases isométriques (1 case = la largeur d'une petite maison) :\ndessine la base de chaque objet avec cette largeur."
            lines.append(rule)
        lines += ["", items(lists[key], roles, foot), "", SEND.format(path=p), "```", "",
                  "<details><summary>Noms de fichiers produits par la découpe (pour information)</summary>", "",
                  ", ".join(f"{i + 1} `{r}`" for i, r in enumerate(roles)), "", "</details>", ""]
    return "\n".join(lines)


README = """# Commandes de planches « façon Wakfu » pour Mistral

Ces fiches décrivent, Nation par Nation, les **6 planches** qui donnent à une zone le rendu de la Sylve en vue
Iso (bêta). Elles sont générées par `generer.py` : modifier les textes là-bas puis relancer
`python3 prompts_sprites/mistral/generer.py`.

| Nation | Fiche |
|---|---|
{table}

## Les 6 planches d'une Nation

| Planche | Grille | Chemin dans le dépôt | Outil de découpe |
|---|---|---|---|
| Tuiles de sol | 4 × 4 | `prompts_sprites/sols/<nation>_tuiles.png` | `tools/sol_tuiles.py <nation>` |
| Végétation et cultures | 5 × 5 | `prompts_sprites/decors_wk/<nation>_vegetation_v3.png` | `tools/decor_wk.py <nation>` |
| Village (1 case) | 5 × 5 | `prompts_sprites/decors_wk/<nation>_village.png` | idem |
| Grands bâtiments (parvis) | 4 × 4 | `prompts_sprites/decors_wk/<nation>_grands_batiments.png` | idem |
| Sites | 4 × 4 | `prompts_sprites/decors_wk/<nation>_sites.png` | idem |
| Entrées de donjon | 4 × 4 | `prompts_sprites/decors_wk/<nation>_donjons.png` | idem |

## Règles à rappeler à chaque demande

1. **Une planche à la fois**, avec le bloc « Style commun » en tête et les planches de la Sylve jointes en référence.
2. **Ordre des cases strict** (ligne par ligne, de gauche à droite) : les outils nomment les fichiers d'après la
   position. On adapte le *contenu* de chaque case à la Nation, jamais l'ordre.
3. **Un seul objet par case**, 75 à 85 % de la hauteur de la case, rien ne déborde ; fond blanc pur #FFFFFF ;
   **aucune plaque de sol sous les objets** (sauf le parvis des grands bâtiments) ; aucun texte.
4. **Envoi en fichier image binaire** sur `main` (jamais en texte ni en base64 : la planche arrive abîmée),
   après avoir vérifié que le PNG s'ouvre en 2048 × 2048. Ne pas toucher aux fichiers existants d'une autre Nation.
5. Si le résultat ne convient pas, demander une **correction ciblée** (case n°, défaut) plutôt qu'une nouvelle
   planche complète : le style reste homogène.

## Après réception

Claude vérifie chaque planche (lisibilité, ordre, plaques, couleurs), la compare au décor en place, la découpe
(`tools/sol_tuiles.py`, `tools/decor_wk.py`), corrige si besoin (plaques, teinte de la pierre), puis l'intègre.
Le jeu prend automatiquement le dossier `assets/sprites/decor/<nation>_wk/` et les tuiles `<nation>_wk_*` dès
qu'ils existent.

### Cas du Brasier

La seule zone du Brasier, les **Terres de Cendre**, est aujourd'hui une **île peinte** en vue Iso
(`brasier_cendres_peint`). Les planches du Brasier serviront si l'on passe cette zone en carte générée façon Wakfu
(réglage à ajouter), et dès maintenant pour les combats et les futures zones du Brasier.
"""


def main() -> None:
    order = ["brasier", "brumes", "cimes", "vents", "ombres", "sables", "marees", "cristaux", "rouages"]
    for nat in order:
        with open(os.path.join(HERE, nat + ".md"), "w", encoding="utf-8") as f:
            f.write(nation_md(nat, N[nat]))
    table = "\n".join(f"| {TITLES[n]} | [{n}.md]({n}.md) |" for n in order)
    with open(os.path.join(HERE, "README.md"), "w", encoding="utf-8") as f:
        f.write(README.format(table=table))
    print("fiches écrites :", ", ".join(order))


if __name__ == "__main__":
    for nat, d in N.items():
        for k, n in (("sol", 16), ("veg", 25), ("vil", 25), ("grands", 16), ("sites", 16), ("donjons", 12)):
            assert len(d[k]) == n, (nat, k, len(d[k]))
    main()
