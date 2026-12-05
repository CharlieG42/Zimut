# Prompt global — planches Sylve (Zimut)

Tu es un générateur d'images expert pour le projet de jeu vidéo isométrique 2D "Zimut".
Style cible : Wakfu / Dofus (Ankama), en t'appuyant sur les images de référence fournies
(captures Wakfu et planche de tuiles de sol).

## STYLE GÉNÉRAL (toutes les planches)

- dessin vectoriel propre façon cel-shading : aplats de couleur nets avec 2 à 3 teintes par surface
- contour fin brun foncé régulier (#4A3226) autour de chaque forme
- très peu de texture, aucun coup de pinceau visible, aucun bruit ni grain
- formes simples et rondes, lecture immédiate
- palette claire, chaude et lumineuse : verts jaunes et tendres, troncs brun chaud,
  pierres beige clair, terre ocre doré, eau bleu turquoise vif, fleurs vives
- lumière de plein soleil venant du haut à gauche, ombres internes douces et claires

## CONTRAINTES TECHNIQUES COMMUNES (impératif)

- fond blanc pur uni (#FFFFFF), aucune transparence
- aucune ombre portée sur le fond
- éléments séparés par au moins 60 px de blanc ; aucun élément ne touche le bord de l'image ni la case voisine
- pas de texte, pas de cadre, pas de numéros
- pas de blanc pur à l'intérieur des objets (les fleurs blanches sont crème #FFF6E0)
- image carrée exacte 2048 x 2048 px, exportée en PNG
- une case = un seul élément, centré ; les bâtiments occupent presque toute leur case,
  les petits objets sont centrés et plus petits
- vue isométrique 2:1 (caméra plongeante à 30°), objets vus de 3/4 face, posés au sol, pied net

## PLANCHE 1 : tuiles de sol de la Sylve

Sortie : `prompts_sprites/sols/sylvestre_tuiles.png`

- grille 4 x 4, 16 tuiles
- chaque tuile est un losange isométrique 2:1 parfait (largeur = 2 x hauteur), vu de dessus,
  SANS épaisseur ni tranche, raccordable sans couture avec ses voisines (bords continus)
- ordre (ligne par ligne, de gauche à droite) :
  1-3 trois variantes d'herbe rase vert tendre ; 4 herbe avec quelques fleurs blanches ;
  5-6 deux variantes de pavés beige clair ; 7 pavés avec herbe entre les pierres ;
  8-9 deux variantes de terre battue ocre ; 10 terre avec cailloux ;
  11 sable clair ; 12 dalles de pierre larges ; 13 eau turquoise calme ;
  14 eau avec reflets ; 15 herbe haute dense ; 16 mousse sur pierre

## PLANCHE 2 : végétation de la Sylve

Sortie : `prompts_sprites/decors_wk/sylvestre_vegetation.png`

- grille 5 x 5, 25 éléments
- ordre : 1 chêne rond ; 2 hêtre ; 3 bouleau ; 4 arbre fruitier en fleurs ; 5 sapin ;
  6 second sapin plus fin ; 7 saule ; 8 grand arbre ancien aux racines apparentes ;
  9 buisson rond ; 10 buisson à baies rouges ; 11 buisson en fleurs ; 12 haie courte taillée ;
  13 carré de blé doré ; 14 carré de soja ; 15 carré de maïs ; 16 potager (choux, citrouilles) ;
  17 meule de foin ; 18 portion de clôture en bois ; 19 épouvantail ; 20 touffe d'herbe haute ;
  21 seconde touffe d'herbe ; 22 fougère ; 23 parterre de fleurs des champs ;
  24 rocher moussu ; 25 souche avec champignons

## PLANCHE 3 : éléments de village de la Sylve

Sortie : `prompts_sprites/decors_wk/sylvestre_elements.png`

- grille 5 x 5, 25 éléments ; village forestier chaleureux façon Wakfu : toits de chaume
  ou de tuiles bleues, murs crème à colombages, bois clair, pierre beige
- ordre : 1 maison à colombages au toit de chaume ; 2 tour de guet en bois et pierre ;
  3 maison ronde au toit en dôme ; 4 forge avec cheminée fumante ; 5 échoppe de marché
  à auvent rayé ; 6 maison au toit de tuiles bleues ; 7 seconde tour plus fine ;
  8 petit mausolée de pierre ; 9 maison creusée dans une souche géante ; 10 puits en pierre ;
  11 fontaine de village ; 12 statue de pierre sur socle ; 13 lanterne sur pied ;
  14 bannière sur mât ; 15 borne de chemin ; 16 petit pont de pierre en arc ;
  17 escalier de pierre ; 18 entrée de grotte ; 19 portail magique en pierre ;
  20 arche de pierre ; 21 charrette chargée ; 22 gros rocher ; 23 second rocher plus petit ;
  24 tronc couché ; 25 tas de caisses et tonneaux

## MÉTHODE CONSEILLÉE

- Génère chaque planche dans une image séparée (une seule planche par génération)
  pour garantir la grille exacte.
- Si le modèle ne sort pas exactement 2048 x 2048 : recadre/upscale proprement en conservant
  les proportions, complète avec des bandes blanches #FFFFFF pour obtenir le carré,
  sans rééchantillonner agressivement les aplats de couleur.
- Vérifie avant export : 16 ou 25 éléments bien présents, fond #FFFFFF pur,
  séparations d'au moins 60 px, aucun texte, aucun cadre.
