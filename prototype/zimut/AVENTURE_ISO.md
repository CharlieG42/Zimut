# Aventure « Iso (bêta) » — vue isométrique façon Wakfu

Nouvelle vue du mode Aventure, à côté de la 2D et de la 3D : **Mes Parties → Choisir un mode de jeu → Iso (bêta)**.
Même monde, même sauvegarde, mêmes combats que les autres vues : seule la présentation change.

## Ce que l'on voit

| Élément | Rendu |
|---|---|
| Sol | les tuiles isométriques 2:1 des combats (`assets/sprites/tiles/<biome>_ground_XX.png`), posées à plat, 2 × 2 tuiles par case ; sentiers en tuiles claires |
| Décor | les sprites illustrés de la Sylve (`assets/sprites/decor/sylve/`) en cartes verticales tournées vers la caméra ; herbes et fleurs semées ; forêt dense autour de la zone et dans les vides |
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
En acceptant, **la grille de combat s'allume au sol** autour du point de rencontre, puis le combat Tactique
habituel se lance (TeamSelection → Main) ; au retour, on revient à la même place (`adventure_view = "iso"`).

## Fichiers

```
scenes/AdventureIso.tscn
scripts/adventure_iso/
  AdventureIso.gd     # scène : hérite d'AdventureOpen3D (logique, HUD, lieux, portes, sauvegarde) ; monde, caméra,
                      # toucher, monstres et PNJ 3D, grille d'entrée en combat
  AdvIsoWorld.gd      # sol (atlas de tuiles, une seule maille) et décor (une MultiMesh par image), ombres rondes
  AdvIsoExplorer.gd   # hérite d'Adv3DExplorer : caméra orthographique fixe, zoom, suivi de chemin (go_to)
  AdvIsoActor.gd      # modèles 3D : héros/PNJ (Hero3D.MODELS + clips), monstres sans squelette (balancement), repli Zimut
assets/ui/modes/mode_iso.png  # vignette du bouton de mode
tests/test_adventure_iso.gd   # headless : routage, monde, modèles, chemin, grille, lancement du combat
tests/shot_adventure_iso.gd   # captures (xvfb)
```

Branchements : `GameSettings.ADVENTURE_SCENES["iso"]`, bouton dans `SaveSlotsUI`, retour direct depuis l'écran
d'équipe (`TeamSelectionUI._adventure_world_back`), temps de jeu compté dans le bucket « openworld » (`PlayTimer`),
voile de chargement (`SceneVeil`), nom de scène (`ProgressionManager`).

## Commandes de test

```bash
godot --headless --path . -s tests/test_adventure_iso.gd
xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-method gl_compatibility --resolution 1920x864 \
  --path . -s tests/shot_adventure_iso.gd -- /tmp/iso
```

## Limites connues (bêta)

- Combat pas encore joué **sur** la carte : la grille s'allume, puis on bascule sur la scène de combat.
- Décor de la Sylve dans toutes les Nations (seules les tuiles de sol suivent le biome).
- Un seul modèle de monstre par biome, quel que soit le nom du groupe.
- HUD repris du monde ouvert 3D (la maquette prévoit des panneaux sombres bordés d'or).
- Non mesuré sur téléphone. Coût attendu modeste : sol en une maille, ≈ 4 000 sprites de décor en ~29 appels de
  dessin, 1 à 3 modèles par groupe de monstres (versions « mobile » des monstres).

Chantiers suivants : `TODO.md`, section « Vue Iso (bêta) ».
