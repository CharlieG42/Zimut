# Bâtiments et vie de village — Cristaux — Caverne de Cristal

Dossier des outils : `cristaux`. Architecture : **village souterrain lumineux** — murs en roche bleutée taillée incrustée de cristaux, toits de plaques de cristal et chapeaux de champignons géants.

Envoyer **une planche à la fois** : coller le bloc « Style commun » puis le prompt de la planche. Joindre les planches de la Sylve et les captures d'ambiance fournies par Charlie.

## Style commun (à mettre en tête de chaque demande)

```
Planche de sprites pour un jeu vidéo isométrique 2D de style fantasy cartoon, dans l'esprit des jeux
d'Ankama (Wakfu, Dofus Touch) : contour fin brun foncé, ombrages doux et lumineux, couleurs chaudes et
saturées, lumière dorée venant du haut à gauche. Formes généreuses et légèrement bombées, rien de
parfaitement droit (poutres un peu tordues, toits qui débordent largement, pierres arrondies), beaucoup
de petits détails de vie (pots, outils, linge, fanions, plantes au pied des murs). Vue isométrique 2:1
(caméra plongeante à 30°) : on voit le toit et deux façades (avant-gauche et avant-droite).
S'inspirer de l'AMBIANCE des captures jointes, sans recopier aucun bâtiment, logo, emblème ou
personnage existant : tout doit être une création originale.
Même finition que les planches de la Sylve jointes (prompts_sprites/decors_wk/sylvestre_*.png).
Nation : Cristaux — Caverne de Cristal — village souterrain lumineux.
Signature architecturale (à respecter sur TOUS les bâtiments de la planche) : murs en roche bleutée taillée incrustée de cristaux ;
toits de plaques de cristal et chapeaux de champignons géants ; ornements : cristaux roses lumineux et lanternes de quartz.
Palette dominante : bleu cristal, cyan, rose quartz, violet, blanc lumineux.
```

## Habitations — `prompts_sprites/batiments/cristaux_habitations.png`

```
Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille régulière 4 × 4
(cases de 512 px), UN SEUL objet par case, centré, occupant 75 à 85 % de la hauteur de sa case, rien ne
déborde sur une autre case. AUCUNE plaque de sol, d'herbe ou d'eau sous les objets : le pied repose
directement sur le blanc. Aucune ombre portée sur le fond. Pas de texte, pas de cadre, pas de numéro.
Ordre exact ligne par ligne, de gauche à droite.
L'emprise au sol entre crochets est en cases isométriques (1 case = la largeur d'une petite maison) :
dessine la base de chaque objet avec cette largeur. Toutes les silhouettes doivent être nettement
DIFFÉRENTES les unes des autres (hauteur, forme du toit, volumes).

1 maison à étage avec escalier extérieur en bois qui monte à une porte d'étage et petit balcon ; murs en roche bleutée taillée incrustée de cristaux, toit de plaques de cristal et chapeaux de champignons géants [1×1] ; 2 petite maison basse et trapue au toit très arrondi de chapeau de champignon qui descend presque au sol, une seule fenêtre, cheminée [1×1] ; 3 maison en L avec petite cour fermée par un muret et un portillon ; murs en roche bleutée taillée incrustée de cristaux, toit de plaques de cristal et chapeaux de champignons géants [2×2] ; 4 maison-tour étroite et haute sur trois niveaux, toit très pointu de plaques de cristal et chapeaux de champignons géants, petites fenêtres décalées [1×1] ; 5 maison sur pilotis avec escalier de bois et passerelle, à poser au bord de l'eau ; cristaux roses lumineux et lanternes de quartz [1×1] ; 6 deux maisons mitoyennes accolées, hauteurs et toits décalés, deux portes de couleurs différentes ; murs en roche bleutée taillée incrustée de cristaux [2×2] ; 7 maison avec toit-terrasse aménagé (petites tables, plantes en pots, guirlande de fanions) et escalier extérieur ; murs en roche bleutée taillée incrustée de cristaux [2×2] ; 8 maison haute à grand pignon en façade, lucarnes et cheminée, toit de plaques de cristal et chapeaux de champignons géants qui déborde largement [1×1] ; 9 maison ronde au toit conique de chapeau de champignon, porte arrondie et petit auvent [1×1] ; 10 maison avec appentis sur le côté, bûcher de bois rangé et outils accrochés ; toit de plaques de cristal et chapeaux de champignons géants [1×1] ; 11 cabane modeste de bois brut, cheminée tordue qui fume, toit de chapeau de champignon rapiécé [1×1] ; 12 maison avec jardinet clos d'une petite clôture, potager et arbre fruitier ; murs en roche bleutée taillée incrustée de cristaux, toit de plaques de cristal et chapeaux de champignons géants [2×2] ; 13 maison bourgeoise à deux étages, volets, balcon fleuri, deux cheminées ; murs en roche bleutée taillée incrustée de cristaux, toit de plaques de cristal et chapeaux de champignons géants, cristaux roses lumineux et lanternes de quartz [2×2] ; 14 maison troglodyte creusée dans un gros rocher, porte et fenêtres rondes, petit auvent de chapeau de champignon [1×1] ; 15 maisonnette perchée dans un arbre trapu, échelle de corde et petite plateforme [1×1] ; 16 maison abandonnée : toit de plaques de cristal et chapeaux de champignons géants percé, volets de travers, lierre, planches clouées sur la porte [1×1].

Envoi sur GitHub (dépôt WildZimut/Zimut, branche main) : fichier image BINAIRE (envoi de fichier,
jamais en contenu texte ni en base64), après avoir vérifié qu'il s'ouvre comme un PNG valide de 2048 × 2048.
Chemin : prompts_sprites/batiments/cristaux_habitations.png
```

<details><summary>Noms de fichiers produits par la découpe</summary>

1 `hab_etage`, 2 `hab_chaumiere`, 3 `hab_cour`, 4 `hab_tour`, 5 `hab_pilotis`, 6 `hab_mitoyennes`, 7 `hab_terrasse`, 8 `hab_pignon`, 9 `hab_ronde`, 10 `hab_appentis`, 11 `hab_cabane`, 12 `hab_jardin`, 13 `hab_bourgeoise`, 14 `hab_rocher`, 15 `hab_arbre`, 16 `hab_abandonnee`

</details>

## Artisans et commerces — `prompts_sprites/batiments/cristaux_artisans.png`

```
Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille régulière 4 × 4
(cases de 512 px), UN SEUL objet par case, centré, occupant 75 à 85 % de la hauteur de sa case, rien ne
déborde sur une autre case. AUCUNE plaque de sol, d'herbe ou d'eau sous les objets : le pied repose
directement sur le blanc. Aucune ombre portée sur le fond. Pas de texte, pas de cadre, pas de numéro.
Ordre exact ligne par ligne, de gauche à droite.
L'emprise au sol entre crochets est en cases isométriques (1 case = la largeur d'une petite maison) :
dessine la base de chaque objet avec cette largeur. Toutes les silhouettes doivent être nettement
DIFFÉRENTES les unes des autres (hauteur, forme du toit, volumes).

1 taverne à étage avec grande terrasse couverte sur le toit (tables, chaises, fanions), escalier extérieur, bancs devant, enseigne en bois suspendue (sans texte) ; murs en roche bleutée taillée incrustée de cristaux, toit de plaques de cristal et chapeaux de champignons géants [2×2] ; 2 forge ouverte sous un auvent : enclume, soufflet, foyer rougeoyant, cheminée qui fume [1×1] ; 3 moulin à eau avec grande roue à aubes sur le côté (à poser au bord de l'eau) ; murs en roche bleutée taillée incrustée de cristaux [2×2] ; 4 boulangerie avec four à pain bombé accolé, étal de pains et brioches sous un petit auvent [1×1] ; 5 boutique d'objets avec vitrine, enseigne suspendue en forme d'objet (sans texte) et marchandises devant la porte [1×1] ; 6 étal de marché à auvent de toile rayée, caisses de fruits et légumes colorés [1×1] ; 7 étal de produits locaux : gemmes et champignons lumineux, sous un auvent assorti à la Nation [1×1] ; 8 roulotte de marchand ambulant à grandes roues, toit bombé, auvent déplié et marchandises accrochées [1×1] ; 9 tente de marchand à rayures avec mât, fanion et tapis devant l'entrée [1×1] ; 10 atelier de tisserand : métier à tisser sous un auvent, rouleaux de tissus colorés [1×1] ; 11 scierie / menuiserie : hangar ouvert, grande scie, tas de planches et rondins [2×2] ; 12 échoppe d'alchimiste : alambic de cuivre, fioles colorées qui fument, chaudron devant la porte [1×1] ; 13 banque à colonnes et large escalier, grosses portes cloutées, sacs d'or ; cristaux roses lumineux et lanternes de quartz [2×2] ; 14 écurie et relais de montures : stalles ouvertes, foin, abreuvoir, selles accrochées [2×2] ; 15 relais de courrier : guichet avec boîte aux lettres et panneau d'annonces couvert d'un petit toit [1×1] ; 16 halle de stockage ouverte : palan, caisses et sacs empilés, charrette devant [2×2].

Envoi sur GitHub (dépôt WildZimut/Zimut, branche main) : fichier image BINAIRE (envoi de fichier,
jamais en contenu texte ni en base64), après avoir vérifié qu'il s'ouvre comme un PNG valide de 2048 × 2048.
Chemin : prompts_sprites/batiments/cristaux_artisans.png
```

<details><summary>Noms de fichiers produits par la découpe</summary>

1 `art_taverne`, 2 `art_forge`, 3 `art_moulin_eau`, 4 `art_boulangerie`, 5 `art_boutique`, 6 `art_etal`, 7 `art_etal_local`, 8 `art_roulotte`, 9 `art_tente`, 10 `art_tisserand`, 11 `art_menuiserie`, 12 `art_alchimiste`, 13 `art_banque`, 14 `art_ecurie`, 15 `art_annonces`, 16 `art_halle`

</details>

## Places et monuments — `prompts_sprites/batiments/cristaux_places.png`

```
Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille régulière 4 × 4
(cases de 512 px), UN SEUL objet par case, centré, occupant 75 à 85 % de la hauteur de sa case, rien ne
déborde sur une autre case. AUCUNE plaque de sol, d'herbe ou d'eau sous les objets : le pied repose
directement sur le blanc. Aucune ombre portée sur le fond. Pas de texte, pas de cadre, pas de numéro.
Ordre exact ligne par ligne, de gauche à droite.
L'emprise au sol entre crochets est en cases isométriques (1 case = la largeur d'une petite maison) :
dessine la base de chaque objet avec cette largeur. Toutes les silhouettes doivent être nettement
DIFFÉRENTES les unes des autres (hauteur, forme du toit, volumes).

1 grande fontaine sculptée à bassin rond et jet d'eau, ornée d'un cristal, pour le centre d'une place [2×2] ; 2 petite fontaine sur borne avec vasque et filet d'eau [1×1] ; 3 statue d'un héros de la Nation sur un haut socle orné d'un cristal [1×1] ; 4 puits couvert d'un petit toit de plaques de cristal et chapeaux de champignons géants, seau et manivelle [1×1] ; 5 kiosque à musique octogonal sur estrade, toit de plaques de cristal et chapeaux de champignons géants, guirlandes [2×2] ; 6 arche de voyage magique : grand anneau de pierre posé debout sur un socle, cercle de lumière en son centre, deux lanternes de chaque côté [2×2] ; 7 tour de guet haute avec plateforme et toit de plaques de cristal et chapeaux de champignons géants, échelle [1×1] ; 8 colonne ou obélisque commémoratif surmonté d'un cristal [1×1] ; 9 petit sanctuaire de quartier avec offrandes, bougies et fleurs [1×1] ; 10 grand panneau d'affichage à petit toit, couvert de feuilles épinglées (sans texte lisible) [1×1] ; 11 porte de ville fortifiée : grand portail voûté entre deux tours rondes à créneaux, bannières ; pierre et roche bleutée taillée incrustée de cristaux [3×3] ; 12 segment de rempart droit à créneaux avec escalier qui monte au chemin de ronde [2×2] ; 13 escalier monumental de pierre avec rampes et deux vasques fleuries, pour relier deux niveaux [2×2] ; 14 jardin public : parterre fleuri bordé de pierres, banc, arbre taillé en boule [2×2] ; 15 grand lampadaire à trois lanternes, cristaux roses lumineux et lanternes de quartz [1×1] ; 16 estrade ronde de crieur public avec petit pupitre et bannière [1×1].

Envoi sur GitHub (dépôt WildZimut/Zimut, branche main) : fichier image BINAIRE (envoi de fichier,
jamais en contenu texte ni en base64), après avoir vérifié qu'il s'ouvre comme un PNG valide de 2048 × 2048.
Chemin : prompts_sprites/batiments/cristaux_places.png
```

<details><summary>Noms de fichiers produits par la découpe</summary>

1 `pl_fontaine`, 2 `pl_fontaine_murale`, 3 `pl_statue`, 4 `pl_puits`, 5 `pl_kiosque`, 6 `pl_arche_voyage`, 7 `pl_tour_guet`, 8 `pl_colonne`, 9 `pl_sanctuaire`, 10 `pl_quetes`, 11 `pl_porte_ville`, 12 `pl_rempart`, 13 `pl_escalier`, 14 `pl_jardin`, 15 `pl_lampadaire`, 16 `pl_estrade`

</details>

## Eau et passages — `prompts_sprites/batiments/cristaux_eau.png`

```
Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille régulière 4 × 4
(cases de 512 px), UN SEUL objet par case, centré, occupant 75 à 85 % de la hauteur de sa case, rien ne
déborde sur une autre case. AUCUNE plaque de sol, d'herbe ou d'eau sous les objets : le pied repose
directement sur le blanc. Aucune ombre portée sur le fond. Pas de texte, pas de cadre, pas de numéro.
Ordre exact ligne par ligne, de gauche à droite.
L'emprise au sol entre crochets est en cases isométriques (1 case = la largeur d'une petite maison) :
dessine la base de chaque objet avec cette largeur. Toutes les silhouettes doivent être nettement
DIFFÉRENTES les unes des autres (hauteur, forme du toit, volumes).

1 pont de pierre en arche aux parapets massifs, tablier de planches, franchit un cours d'eau ; le pont SEUL, sans l'eau [2×2] ; 2 pont de bois en planches avec rambardes de cordes ; le pont SEUL, sans l'eau [2×2] ; 3 passerelle de rondins liés par des cordes, légèrement incurvée, entre deux piliers de bois ; seule, sans l'eau [2×2] ; 4 ponton de bois sur pilotis avec poteaux d'amarrage et cordages ; seul, sans l'eau [2×2] ; 5 segment de quai de pierre : mur de soutènement, bittes d'amarrage, anneaux de fer, caisses ; seul, sans l'eau [2×2] ; 6 barque à lanterne de cristal pour lac souterrain [2×2] ; 7 grand radeau-bac sur flotteurs de champignons, avec cabane [3×3] ; 8 petite barque à rames [1×1] ; 9 gué de grosses pierres plates alignées [1×1] ; 10 lavoir couvert d'un petit toit de plaques de cristal et chapeaux de champignons géants, bassin de pierre [1×1] ; 11 escalier de pierre qui descend vers l'eau, marches usées et mousse [1×1] ; 12 colonne de cristal lumineux servant de balise [1×1] ; 13 touffe de roseaux, quenouilles et feuilles de nénuphar (bord de l'eau) [1×1] ; 14 groupe de rochers moussus qui émergent de l'eau, sans l'eau [1×1] ; 15 séchoir à champignons sur perches [1×1] ; 16 cabane de pêcheur sur pilotis avec cannes à pêche et nasse [1×1].

Envoi sur GitHub (dépôt WildZimut/Zimut, branche main) : fichier image BINAIRE (envoi de fichier,
jamais en contenu texte ni en base64), après avoir vérifié qu'il s'ouvre comme un PNG valide de 2048 × 2048.
Chemin : prompts_sprites/batiments/cristaux_eau.png
```

<details><summary>Noms de fichiers produits par la découpe</summary>

1 `eau_pont_pierre`, 2 `eau_pont_bois`, 3 `eau_passerelle`, 4 `eau_ponton`, 5 `eau_quai`, 6 `eau_bateau`, 7 `eau_navire`, 8 `eau_barque`, 9 `eau_gue`, 10 `eau_lavoir`, 11 `eau_escalier`, 12 `eau_phare`, 13 `eau_roseaux`, 14 `eau_rochers`, 15 `eau_sechoir`, 16 `eau_cabane`

</details>

## Accessoires de village — `prompts_sprites/batiments/cristaux_accessoires.png`

```
Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille régulière 5 × 5
(cases de 409 px), UN SEUL objet par case, centré, occupant 75 à 85 % de la hauteur de sa case, rien ne
déborde sur une autre case. AUCUNE plaque de sol, d'herbe ou d'eau sous les objets : le pied repose
directement sur le blanc. Aucune ombre portée sur le fond. Pas de texte, pas de cadre, pas de numéro.
Ordre exact ligne par ligne, de gauche à droite.

1 caisses de bois empilées ; 2 deux tonneaux cerclés ; 3 sacs de grain appuyés les uns contre les autres ; 4 charrette à bras chargée ; 5 banc de bois ; 6 table ronde et deux tabourets ; 7 tonneau servant d'enseigne de taverne avec chope posée dessus ; 8 enseigne en bois suspendue à un poteau (sans texte) ; 9 guirlande de fanions tendue entre deux poteaux ; 10 lanterne sur poteau, cristaux roses lumineux et lanternes de quartz ; 11 jardinière de fleurs ; 12 tas de bûches ; 13 abreuvoir de bois ; 14 courte clôture de deux segments ; 15 brouette ; 16 panier de gemmes et champignons lumineux ; 17 outils appuyés contre un chevalet ; 18 chevalet avec ardoise de menu (sans texte lisible) ; 19 objet emblématique de la Nation : géode ouverte brillante ; 20 deux potelets reliés par une corde ; 21 marmite sur feu de camp ; 22 linge qui sèche sur une corde entre deux perches ; 23 pile de planches ; 24 caisse ouverte remplie de gemmes et champignons lumineux ; 25 petit chariot de marchandises bâché.

Envoi sur GitHub (dépôt WildZimut/Zimut, branche main) : fichier image BINAIRE (envoi de fichier,
jamais en contenu texte ni en base64), après avoir vérifié qu'il s'ouvre comme un PNG valide de 2048 × 2048.
Chemin : prompts_sprites/batiments/cristaux_accessoires.png
```

<details><summary>Noms de fichiers produits par la découpe</summary>

1 `acc_caisses`, 2 `acc_tonneaux`, 3 `acc_sacs`, 4 `acc_charrette`, 5 `acc_banc`, 6 `acc_table`, 7 `acc_tonneau_enseigne`, 8 `acc_enseigne`, 9 `acc_fanions`, 10 `acc_lanterne`, 11 `acc_jardiniere`, 12 `acc_bois`, 13 `acc_abreuvoir`, 14 `acc_cloture`, 15 `acc_brouette`, 16 `acc_panier`, 17 `acc_outils`, 18 `acc_ardoise`, 19 `acc_embleme`, 20 `acc_potelets`, 21 `acc_feu`, 22 `acc_linge`, 23 `acc_planches`, 24 `acc_caisse_ouverte`, 25 `acc_chariot`

</details>
