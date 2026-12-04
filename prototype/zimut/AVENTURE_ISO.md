# Aventure « Iso (bêta) » — vue isométrique façon Wakfu

Nouvelle vue du mode Aventure, à côté de la 2D et de la 3D : **Mes Parties → Choisir un mode de jeu → Iso (bêta)**.
Même monde, même sauvegarde, mêmes combats que les autres vues : seule la présentation change.

## Ce que l'on voit

| Élément | Rendu |
|---|---|
| Sol | **sol peint** (shader) à partir des tuiles 2:1 des combats (`assets/sprites/tiles/<biome>_ground_XX.png`) : deux grilles de tuiles décalées et fondues (plus aucun liseré de tuile), sentiers aux bords irréguliers fondus dans l'herbe (terre battue en forêt), ombre de contact au pied des arbres et des lisières, grandes taches de couleur, ombre des nuages qui passe ; vignette douce |
| Décor | les **éléments illustrés de la Nation** (`assets/sprites/decor/<nation>/`, mêmes noms de rôle partout : `arbre`, `rocher`, `buisson`, `herbe`, `maison`, `tour`…) en cartes verticales tournées vers la caméra ; la Forêt mêle la Sylvestre aux sprites de la Sylve ; herbes et fleurs semées ; forêt dense autour de la zone et dans les vides ; **hameaux** autour des lieux (les obstacles les plus proches deviennent maisons, tours, échoppes… sans rien changer au passage ni aux combats) |
| Héros | le **modèle 3D du héros de tête** (`assets/heroes3d/`, clips Idle / Walk), repli sur Zimut |
| PNJ | Aldric, le druide (modèle 3D `druide.glb`), près du départ de la Sylve |
| Monstres | modèles 3D `assets/monstres3d/` (lutin ; yeti en Montagne ; harpie dans les Vents), 1 à 3 par groupe selon l'effectif, étiquette nom · niveau · effectif |
| Lieux, donjons, portes | marqueurs 3D du monde ouvert (inchangés) |
| Caméra | orthographique, lacet 45°, tangage 30° : les tuiles apparaissent exactement comme en combat |

Rendu « peint » partout : sol et décor sans éclairage, personnages avec le shader des combats et de la
cinématique (ombrage calculé, indépendant de l'appareil). Ombres rondes au sol.

## Commandes

| Action | Tactile | PC |
|---|---|---|
| Se déplacer | toucher le sol (chemin de cases calculé) ; stick en bas à gauche | clic gauche ; ZQSD / flèches |
| Aller vers un monstre / le PNJ | le toucher | clic |
| Zoomer | pincer | molette |

Toucher un groupe de monstres : on s'en approche, la fenêtre « Combattre / Plus tard » s'ouvre (comme en 3D).

## Combat façon Wakfu : sur la carte

En acceptant, **le combat se joue sur la carte, à l'endroit de la rencontre** (scène `IsoCombat`, sans passer
par l'écran d'équipe : l'équipe de la partie part au combat, hors héros retenus en Conquête).

- Plateau 10 × 10 découpé dans la carte autour de la rencontre, une case de combat = une tuile de sol (1,5 m).
  Arbres et rochers de la carte deviennent des obstacles, le hors-zone et les vides des cases « void » ; seule la
  plus grande région connexe reste jouable (plateau dégagé si elle fait moins de 40 cases).
- Héros placés du côté du joueur, monstres du côté du groupe rencontré.
- Combattants en **modèles 3D** (héros, boss, monstres de biome) avec leurs clips (marche, attaque, sort, coup
  reçu, mort) ; invocations et ennemis sans modèle : leur sprite de combat en carte verticale.
- Cases allumées au sol comme dans Wakfu : déplacement (vert), trajet, portée du sort (bleu), cibles valides,
  zone d'effet (orange), menace d'un ennemi (appui long) ; aperçu des dégâts au-dessus des cibles.
- Le décor qui masque un combattant devient ajouré.
- **Mêmes règles, même IA, même HUD, mêmes récompenses** que le combat Tactique : GameManager, TurnManager et
  UIManager sont repris tels quels, seule la vue change (`IsoGridView` remplace `GridManager`). La fenêtre de
  résultat ramène sur la carte iso, au même endroit.

## Fichiers

```
scenes/AdventureIso.tscn
scripts/adventure_iso/
  AdventureIso.gd     # scène : hérite d'AdventureOpen3D (logique, HUD, lieux, portes, sauvegarde) ; monde, caméra,
                      # toucher, monstres et PNJ 3D, grille d'entrée en combat
  AdvIsoWorld.gd      # sol (atlas de tuiles, une seule maille) et décor (une MultiMesh par image), ombres rondes
  AdvIsoExplorer.gd   # hérite d'Adv3DExplorer : caméra orthographique fixe, zoom, suivi de chemin (go_to)
  AdvIsoActor.gd      # modèles 3D : héros/PNJ (Hero3D.MODELS + clips), monstres sans squelette (balancement), repli Zimut
  IsoCombat.gd        # combat sur la carte : plateau tiré de la carte, placement, GameManager + UIManager + TurnManager
  IsoGridView.gd      # vue du combat (remplace GridManager) : cases au sol, unités 3D, animations des événements
scenes/IsoCombat.tscn         # racine nommée « Main » (GameManager / UIManager / TurnManager cherchent /root/Main/GridManager)
assets/ui/modes/mode_iso.png  # vignette du bouton de mode
tests/test_adventure_iso.gd   # headless : routage, monde, modèles, chemin, grille, lancement du combat
tests/test_iso_combat.gd      # headless : combat sur la carte complet (plateau, placement, modèles, auto → résultat)
tests/shot_adventure_iso.gd   # captures de la carte (xvfb)
tests/shot_iso_combat.gd      # captures du combat sur la carte (xvfb)
```

Branchements : `GameSettings.ADVENTURE_SCENES["iso"]`, bouton dans `SaveSlotsUI`, retour direct depuis l'écran
d'équipe (`TeamSelectionUI._adventure_world_back`), temps de jeu compté dans le bucket « openworld » (`PlayTimer`),
voile de chargement (`SceneVeil`), nom de scène (`ProgressionManager`).

## Commandes de test

```bash
godot --headless --path . -s tests/test_adventure_iso.gd
godot --headless --path . -s tests/test_iso_combat.gd
xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-method gl_compatibility --resolution 1920x864 \
  --path . -s tests/shot_adventure_iso.gd -- /tmp/iso
xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-method gl_compatibility --resolution 1280x720 \
  --path . -s tests/shot_iso_nations.gd -- /tmp/iso        # une zone par biome
```

## Éléments de décor des Nations

| Biome | Dossier | Biome | Dossier |
|---|---|---|---|
| Forêt | `sylvestre` (+ `sylve`) | Ombres | `ombres` |
| Brasier | `brasier` | Désert | `sables` |
| Brumes | `brumes` | Marées | `marees` |
| Montagne | `cimes` | Cristaux | `cristaux` |
| Vents | `vents` | Rouages | `rouages` |

Les éléments sont redécoupés depuis les planches `prompts_sprites/biome_<nation>_elements.png` par
`tools/decor_nations.py` (renommage par rôle, fond uni de la planche retiré, reflets clairs gardés opaques, halos
lumineux en fondu). Les planches ne sont pas copiées dans le jeu ; les PNG sont importés en WebP avec perte
(≈ 20 Mo → 4 Mo dans l'APK). Familles → rôles : `AdvIsoWorld.NATION_FAMILY`, largeurs : `ROLE_WIDTH`.

## Limites connues (bêta)

- Le combat sur la carte recharge la scène (même cadrage, même décor) ; HUD du combat Tactique.
- Décor des Nations : un seul visuel par rôle (une herbe, une fleur…) — la variété vient des tailles et des miroirs.
- Un seul modèle de monstre par biome, quel que soit le nom du groupe.
- HUD repris du monde ouvert 3D (la maquette prévoit des panneaux sombres bordés d'or).
- Non mesuré sur téléphone. Coût attendu modeste : sol en une maille, ≈ 4 000 sprites de décor en ~29 appels de
  dessin, 1 à 3 modèles par groupe de monstres (versions « mobile » des monstres).

Chantiers suivants : `TODO.md`, section « Vue Iso (bêta) ».

## Îles peintes à la main (prototype : Terres de Cendre)

Une Nation peut remplacer sa carte générée par **une île peinte** (illustration isométrique), seulement dans la
vue Iso (`BoardArt.PAINTED_BOARDS`, planche `data/boards/<zone>_peint.json`). Première île : les Terres de Cendre,
d'après `prompts_sprites/biome_cendres.png`.

- **Sol** : l'illustration détourée (fond blanc transparent), reprojetée sur le sol. La caméra prend l'inclinaison
  de l'illustration (36,87° ici) : vue de la caméra, l'image est exactement celle qui a été peinte, falaises comprises.
- **Passer derrière les bâtiments et les arbres** : chaque élément haut est un calque détouré posé debout à son pied ;
  la profondeur décide qui est devant. Un élément qui cache un personnage s'ajoure.
- **Marche** : masque fin (4 points par mètre) — contour du plateau, eau, emprise au sol de chaque élément ;
  cases de 3 m pour la logique d'Aventure (monstres, lieux, chemins).
- **Lieux** : posés devant les bâtiments peints (forge, dôme, grottes, portail, arche, église…), sans bâtiment 3D.
- **Combat sur la carte** conservé : le plateau 10 × 10 se découpe dans la peinture, à l'endroit le plus dégagé
  autour de la rencontre (`IsoCombat.best_center`) ; les combattants passent derrière les maisons comme en exploration.

### Fabriquer une île

```bash
python3 tools/painted_biome.py tools/painted/brasier_cendres.json --preview /tmp/apercu.png
```

Le fichier de description donne l'échelle, l'inclinaison, le contour du plateau, les zones d'eau, chaque élément
(cadre, pied, largeur d'emprise), le départ et les lieux. L'outil produit `assets/boards/<dossier>/` (sol, calques,
masque de marche) et la planche. Prototype : les calques sont détourés automatiquement (GrabCut) dans l'illustration
complète ; avec un **sol seul** et des **éléments séparés** (même angle, même échelle), il suffira de remplacer le
découpage par ces images.

Tests : `tests/test_iso_peint.gd` ; captures : `tests/shot_iso_peint.gd -- <dossier> [combat]`.
