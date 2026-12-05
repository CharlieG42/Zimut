# Lot 2 : bâtiments et vie de village (commandes Mistral)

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
| Sylve — Forêt Sylvestre | [sylvestre.md](sylvestre.md) |
| Brasier — Terres de Cendre | [brasier.md](brasier.md) |
| Brumes — Marais des Brumes | [brumes.md](brumes.md) |
| Montagne — Hauts Pics du Givre | [cimes.md](cimes.md) |
| Vents — Plateau des Vents | [vents.md](vents.md) |
| Ombres — Nécropole d'Ombre | [ombres.md](ombres.md) |
| Désert — Dunes Perdues | [sables.md](sables.md) |
| Marées — Côtes des Marées | [marees.md](marees.md) |
| Cristaux — Caverne de Cristal | [cristaux.md](cristaux.md) |
| Rouages — Ateliers des Rouages | [rouages.md](rouages.md) |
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
