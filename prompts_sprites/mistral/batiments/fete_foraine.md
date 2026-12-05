# Planche commune — Fête foraine

Site spécial réutilisable dans toutes les Nations (place de fête, événement). Même règles que les autres planches.

## Style commun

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
Nation : commune à toutes les Nations — fête foraine itinérante, joyeuse et colorée.
Signature architecturale (à respecter sur TOUS les bâtiments de la planche) : murs en bois peint ;
toits de toile rayée ; ornements : fanions, étoiles et ampoules.
Palette dominante : bleu nuit, crème, rouge vif, jaune d'or, touches de violet et de vert.
```

## Fête foraine — `prompts_sprites/batiments/fete_foraine.png`

```
Contraintes : image carrée 2048 × 2048, fond blanc pur #FFFFFF, grille régulière 4 × 4
(cases de 512 px), UN SEUL objet par case, centré, occupant 75 à 85 % de la hauteur de sa case, rien ne
déborde sur une autre case. AUCUNE plaque de sol, d'herbe ou d'eau sous les objets : le pied repose
directement sur le blanc. Aucune ombre portée sur le fond. Pas de texte, pas de cadre, pas de numéro.
Ordre exact ligne par ligne, de gauche à droite.
L'emprise au sol entre crochets est en cases isométriques (1 case = la largeur d'une petite maison) :
dessine la base de chaque objet avec cette largeur. Toutes les silhouettes doivent être nettement
DIFFÉRENTES les unes des autres (hauteur, forme du toit, volumes).

1 grand chapiteau de cirque à larges rayures bleu nuit et crème, mâts de bois, fanions colorés, étoiles cousues [3×3] ; 2 petite tente de foire rayée rouge et crème, entrée relevée [2×2] ; 3 roulotte de forain peinte, étoiles et rideau rouge, grandes roues [1×1] ; 4 podium rond de cirque à bord rouge et bleu en dents de scie [1×1] ; 5 stand de jeux à lots (chamboule-tout), auvent rayé, peluches suspendues [1×1] ; 6 grappe de ballons colorés attachés à un piquet [1×1] ; 7 deux grands miroirs sur pied à cadre doré [1×1] ; 8 petit manège à chevaux de bois sous un toit rayé [2×2] ; 9 stand de friandises (barbe à papa, pommes d'amour) [1×1] ; 10 mât avec guirlandes de fanions en étoile [1×1] ; 11 petite grande roue de bois à nacelles colorées [2×2] ; 12 théâtre de marionnettes à rideau rouge [1×1] ; 13 cage de bois sur roues (vide, rideau à moitié tiré) [1×1] ; 14 palissade couverte d'affiches de spectacle (sans texte lisible) [1×1] ; 15 tonneaux et caisses de forain peints [1×1] ; 16 guérite de billetterie rayée avec petit toit pointu [1×1].

Envoi sur GitHub (dépôt WildZimut/Zimut, branche main) : fichier image BINAIRE (envoi de fichier,
jamais en contenu texte ni en base64), après avoir vérifié qu'il s'ouvre comme un PNG valide de 2048 × 2048.
Chemin : prompts_sprites/batiments/fete_foraine.png
```

<details><summary>Noms de fichiers produits par la découpe</summary>

1 `fete_chapiteau`, 2 `fete_tente`, 3 `fete_roulotte`, 4 `fete_podium`, 5 `fete_stand_jeux`, 6 `fete_ballons`, 7 `fete_miroirs`, 8 `fete_manege`, 9 `fete_friandises`, 10 `fete_guirlande`, 11 `fete_grande_roue`, 12 `fete_marionnettes`, 13 `fete_cage`, 14 `fete_affiches`, 15 `fete_tonneaux`, 16 `fete_billetterie`

</details>
