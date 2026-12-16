# planetgen

Générateur de planètes procédural en Rust + wgpu. Toute la génération tourne en compute shaders WGSL sur le GPU.
Une planète tient entièrement dans un preset JSON.

Prototype J0 : relief (fBm + crêtes + torsion de domaine), liquide (eau ou lave émissive), climat et biomes,
calottes glaciaires, nuages avec ombres portées, atmosphère à diffusion simple (Rayleigh + Mie),
géantes gazeuses à bandes, anneaux avec ombres croisées, ciel étoilé.

## Codes planète

Chaque planète a un code comme `TER-2C4D2C02` : le type (TER terrestre, ATO atoll, EXO exotique, DES désert,
GLA glace, LAV lave, LUN lune, MAR marécage, GAZ géante gazeuse, CHA géante chaude) suivi d'une graine.
Le même code redonne exactement la même planète, sur n'importe quelle machine. Un preset JSON enregistré
garde aussi toutes les retouches faites après.

## Windows

`scripts/build-windows.sh` produit `dist/planetgen-<version>-windows.zip` (exe de l'appli, exe en ligne de commande,
presets, LISEZMOI). Le workflow `.github/workflows/windows.yml` fait le même build sur GitHub une fois le dépôt en ligne.

## Lancer

Il faut Rust 1.85 ou plus récent (édition 2024) et un GPU compatible Vulkan, Metal ou DirectX 12.

```sh
# Appli interactive : réglages en direct, glisser pour tourner, molette pour zoomer
cargo run --release -p planetgen-app

# Rendu en PNG sans fenêtre
cargo run --release -p planetgen-cli -- presets/atoll.json -o out/atoll.png
cargo run --release -p planetgen-cli -- TER-2C4D2C02 -o out/terre.png --size 2048
cargo run --release -p planetgen-cli -- --random 9 --grid -o out/hasard.png --size 640
cargo run --release -p planetgen-cli -- presets/*.json --grid -o out/planches.png --size 640

# Preset par défaut en JSON, comme point de départ
cargo run --release -p planetgen-cli -- --print-default
```

Options du CLI : `--size`, `--resolution` (texels par face du cube), `--yaw`, `--pitch`, `--distance`,
`--exposure`, `--seed`, `--ssaa` (suréchantillonnage, 2 par défaut), `--random N`,
`--bench N` (mesure le temps GPU moyen de N images de la vue à `--size`, sans écrire d'image),
`--interactive` (qualité allégée de l'appli pendant que la vue bouge), `--hours` (temps simulé en
heures : rotation, nuages, éruptions), `--anim` (horloge d'animation en secondes, nécessaire aux
éclairs), `--tilt` (remplace l'inclinaison de l'axe du preset, degrés), `--play` (avec `--bench` :
la simulation tourne pendant la mesure), `--layer` (carte du climat simulé sur le globe : `vent`,
`temperature`, `humidite`, `pression`, `nuages`, `pluie`), `--sim-stats` (statistiques de
l'atmosphère simulée), `--sim-spinup H` (durée de mise en route de l'atmosphère, 72 h par défaut).

L'atmosphère des mondes solides est une simulation à état (`crates/planetgen-render/src/shaders/sim.wgsl`) :
une grille de 6 × 128 × 128 cellules avancée sur le GPU, à deux couches d'air (sol et altitude) :
vents des deux couches, température de la colonne, vapeur, eau nuageuse, pression. Les courants-jets
et les dépressions des latitudes moyennes y naissent d'eux-mêmes (instabilité barocline), et la météo
est chaotique. Les nuages et les cartes du menu Affichage en dépendent à chaque pas (≤ 9 min simulées).

## Organisation

| Crate | Rôle |
| --- | --- |
| `planetgen-core` | Presets, bruit, génération GPU des champs (hauteur, normales, albédo, masque de liquide) sur une cube-sphère. Sans fenêtre. |
| `planetgen-render` | Couches de rendu : surface déplacée, liquide, ombres des nuages et des anneaux, puis composition (étoiles, nuages, atmosphère, anneaux, tonemapping ACES). |
| `planetgen-cli` | Rendu de presets en PNG, sans fenêtre. |
| `planetgen-app` | Appli eframe/egui : panneau de réglages, caméra orbitale, chargement et enregistrement de presets. |

Les données de la planète sont des textures à 6 couches (une par face du cube), lisibles comme `texture_cube`.
Les couches de rendu ne font que les lire : on peut ajouter un module de génération sans toucher au rendu.

## Presets

`presets/` : terrestre, atoll, exotique, désert, glace, lave, lune, marécage, géante gazeuse (avec anneaux),
géante chaude. Les champs absents prennent leur valeur par défaut.

## Suite (voir le doc d'architecture)

- J1 : graphe de modules (trait `PlanetModule`), cache incrémental, presets validés par schéma.
- J2 : érosion hydraulique et thermique, cratères, fissures de lave, récifs.
- J3 : nuages volumétriques, atmosphère précalculée, bandes animées.
- J4 : LOD jusqu'au sol, éditeur de nœuds, exports PNG/EXR/glTF, API C, build WebAssembly.
