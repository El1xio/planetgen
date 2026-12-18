<div align="center">

# 🪐 planetgen

**Générateur de planètes procédural, entièrement sur le GPU.**

Rust · wgpu · compute shaders WGSL — une planète tient dans un code de 12 caractères, un système stellaire aussi.

[![Windows build](https://github.com/El1xio/planetgen/actions/workflows/windows.yml/badge.svg)](https://github.com/El1xio/planetgen/actions/workflows/windows.yml)
[![Release](https://img.shields.io/github/v/release/El1xio/planetgen?include_prereleases&label=t%C3%A9l%C3%A9charger)](https://github.com/El1xio/planetgen/releases/latest)
![Rust](https://img.shields.io/badge/Rust-2024-orange?logo=rust)
![wgpu](https://img.shields.io/badge/GPU-wgpu%20%C2%B7%20WGSL-blueviolet)
[![Licence](https://img.shields.io/badge/licence-MIT%20%2F%20Apache--2.0-blue)](#licence)

![Douze presets rendus par planetgen](docs/images/planches.png)

</div>

## Télécharger

Pour Windows : prends le zip de la [dernière release](https://github.com/El1xio/planetgen/releases/latest), dézippe-le, puis double-clique sur `planetgen-app.exe`.
Il faut une carte graphique compatible DirectX 12 ou Vulkan (la plupart des PC depuis 2016).
L'exe n'est pas signé : Windows SmartScreen peut afficher un avertissement la première fois.

## Ce qu'il fait

| | |
| --- | --- |
| 🏔️ **Relief** | fBm, crêtes, torsion de domaine, plaques tectoniques, rivières et lacs, détail local jusqu'à 4096 texels |
| 🌊 **Liquides** | océans, mers intérieures, lave émissive, atolls |
| 🌦️ **Climat vivant** | atmosphère simulée à deux couches : vents, courants-jets, dépressions, nuages, pluie, éclairs |
| 🌍 **Biomes** | climat et biomes déduits de la température et de l'humidité, calottes glaciaires |
| ☁️ **Atmosphère** | diffusion Rayleigh + Mie, brume, nuages avec ombres portées |
| 🪐 **Géantes** | bandes animées, tempêtes, anneaux avec ombres croisées |
| 🏙️ **Écuménopolis** | mondes-villes : continents ou planète entière bâtis, nappes de lumière fractales, mégastructures dorées en réseau (anneaux, triangles, carrés, hexagones), pavage hexagonal de la sphère, districts en anneaux, ruches hexagonales, damiers ou vieilles villes, lumières la nuit jusque sous les nuages |
| 🌌 **Systèmes stellaires** | étoile, planètes, lunes, ceintures et nuage de comètes, placés par la physique : zone habitable, ligne des glaces, orbites stables, verrouillage de marée |
| ⭐ **Catalogue** | des dizaines de types : telluriques, océans, déserts, mondes de lave, lunes glacées, géantes, naines brunes, étoiles… avec leurs données physiques |
| 🗺️ **Cartes** | export en Mercator ou équirectangulaire : satellite, relief ou plaques |

![Une planète terrestre vue de près](docs/images/terrestre.png)

## Systèmes stellaires

![Planche d'un système stellaire : tailles à l'échelle, distances, mondes et lunes](docs/images/systeme.png)

L'appli s'ouvre sur un système. Un code comme `SYS-STG-0000B99A` (ou `SYS-0000B99A` pour une étoile tirée au hasard)
recrée tout le système, et chaque changement s'ajoute au code : `SYS-STG-0000B99A~+0BADCAFE~r3+00000007~x5`
ajoute une planète, tire à nouveau le corps 3, retire le corps 5.

Ce que la graine décide, et comment :

- **L'étoile** : type spectral (naines rouges et oranges, soleils, plus rarement A, B, O), puis masse, rayon et
  luminosité cohérents avec sa température (séquence principale), âge borné par sa durée de vie, métallicité.
- **Les zones** : zone habitable de Kopparapu et al. (2013), bords conservateurs et optimistes ; ligne des glaces.
- **Les orbites** : du bord intérieur du disque vers l'extérieur, espacées de 14 à 28 rayons de Hill mutuels
  (des orbites stables), avec parfois un vide ; excentricités et inclinaisons faibles, des géantes parfois excentriques.
- **Ce qui s'y forme** : selon la lumière reçue — mondes de lave au ras de l'étoile, mondes vénusiens, déserts au bord
  intérieur de la zone habitable, mondes tempérés au milieu, glaciaires au bord extérieur ; géantes au-delà de la
  ligne des glaces (plus souvent autour des étoiles massives et riches en métaux), géantes de glace plus loin,
  planètes naines au bout ; rarement un Jupiter chaud qui a migré.
- **Les lunes** : entre la limite de Roche (et les anneaux) et un tiers de la sphère de Hill, sur l'équateur de leur
  planète ; volcaniques au plus près des géantes, glacées au-delà de la ligne des glaces, parfois une lune capturée
  rétrograde, rarement une lune habitable autour d'une géante tempérée.
- **Rotation et marées** : chaque corps est freiné par les marées de ce qu'il orbite, dω/dt = 3k₂GM²R⁵/(Qa⁶I)
  (Gladman et al. 1996), avec k₂, Q et I selon sa nature (roche, glace, gaz), sur l'âge du système. Résultat :
  verrouillé (une face vers l'étoile : les mondes de la zone habitable des naines rouges, les Jupiter chauds),
  pris en résonance 3:2 sur une orbite excentrique (Mercure, Hut 1981), freiné, ou libre. Une atmosphère épaisse
  peut le tenir hors du verrouillage par ses marées thermiques (Vénus, Leconte et al. 2015) : jour lent, souvent
  rétrograde. Une lune lourde peut verrouiller sa planète (Pluton et Charon) : moment cinétique conservé, état
  doublement synchrone de Darwin et temps de migration de la lune. Une planète qui tourne trop lentement (dont les
  mondes verrouillés) ne garde pas de lune. Un monde verrouillé a une face jour et une face nuit calculées selon la
  pression de son atmosphère (Cowan & Agol 2011). Les anneaux sont dans le plan de l'équateur.
- **Ceintures** : d'astéroïdes là où une géante a empêché une planète de se former, un disque glacé au-delà des planètes,
  le nuage de comètes jusqu'à près d'une année-lumière ; une errante sur une longue ellipse de temps en temps.

En quelques lignes de Rust :

```rust
use planetgen_core::StarSystem;

let mut sys = StarSystem::from_code("SYS-STG-0000B99A")?;
let id = sys.add_planet(0xCAFE).expect("une orbite stable libre");
sys.add_moon(id, 7);
println!("{}", sys.code()); // recrée le système tel qu'il est

// Ou à la main :
let mut s = StarSystem::empty(42, Some("STG"));
let terre = s.insert_planet("TER-00000001", 1.0)?;   // à 1 UA
s.insert_moon(terre, "LUN-00000002", 384_400.0)?;    // à 384 400 km
```

```sh
planetgen --system SYS-STG-0000B99A            # étoile, zones, et chaque corps : orbite, période, température…
planetgen --system SYS-STG-0000B99A --system-json > systeme.json
planetgen-app --system SYS-STM-00000002 --mode complet --screenshot systeme.png --size 1920x1080
planetgen-app --zoom 0:5 --screenshot tailles.png   # une tranche de la planche zoomée (0 tailles, 1 distances, 2 mondes)
```

## Écuménopolis

![Écuménopolis : face nocturne, districts au soleil, capitale au terminateur](docs/images/ecumenopolis.png)

Deux types de mondes-villes, `ECU` (écuménopolis continentale : chaque continent est bâti, les mers restent libres)
et `ECT` (écuménopolis totale, comme Coruscant : mers, lacs et fleuves bâtis, ni eau ni parc), et leurs variantes
du catalogue : capitale galactique, ruche, forge industrielle, néons, cité-jardin, cité des glaces, mégalopoles.
Une écuménopolis apparaît aussi, rarement, dans la zone habitable d'un système.

Vue d'orbite, la ville est un gravier de constructions sans rues visibles : des cailloux de quatre tailles, chacun
de sa nuance (rouille, pêche, métal sombre, or, verre pâle), des failles d'ombre entre eux, chacun éclairé à sa
façon la nuit, sous des voiles de nuances à toutes les échelles. Des gratte-ciel en sortent, groupés en quartiers
d'affaires : des flèches qui s'affinent en gradins vers le sommet, une façade au soleil et une à l'ombre, des étages,
une balise à la pointe et leur ombre portée au sol. C'est le plan par défaut. Les mondes-villes sont toujours générés
au détail maximal (4096 texels par face, 8192 au zoom) ; plus près encore, le gravier est dessiné au pixel. Les tailles de galets trop
fines pour les texels comptent par leur moyenne (teinte, crevasses, lumières) : la ville a de loin l'aspect du gravier fin
vu de près, zoomer ne fait que l'affiner. L'option « Gros galets colorés » donne à la place un gravier de gros galets contrastés,
chacun de sa couleur, lui aussi identique de l'orbite au sol.
Le patch de détail se calcule par bandes, quelques lignes par image, puis apparaît en fondu : la vue ne se fige jamais. Les plans à rues restent
disponibles dans l'éditeur : la planète est alors découpée en mégadistricts (cellules de Voronoï sur la sphère), chacun avec son plan :
anneaux concentriques autour d'une mégastructure en gradins, avenues rayonnantes qui se dédoublent vers l'extérieur ;
ruche d'îlots hexagonaux autour de tours rondes ; damier de longs îlots, boulevards en diagonale, parc central ;
vieille ville aux îlots irréguliers. Quatre niveaux (avenues, rues, ruelles entre les lots, bâtiments) apparaissent
avec le zoom, filtrés sur le texel : la teinte moyenne le jour et la lumière moyenne la nuit ne changent pas d'une
distance à l'autre. Entre les districts courent des corridors de transport, des canaux entre deux quais éclairés
ou des ceintures vertes. La nuit, de vastes nappes métropolitaines aux contours fractals brûlent en orange sur un étalement rouge sombre
jamais noir, semées de points blanc-jaune ; la couleur suit l'intensité (rouge profond, orange, blanc). Par-dessus,
des mégastructures en réseau : anneaux concentriques autour de phares, reliés à leurs voisins d'anneau à anneau
par des liaisons droites, un port à chaque raccord (les grands nœuds en ossature, les petits en maillage), arcs géants,
dorés le jour, lumineux la nuit. Les nœuds peuvent aussi être des triangles, des carrés ou des hexagones emboîtés
(ou un mélange) : leurs liaisons partent alors de leurs sommets, et leurs satellites se posent sur leurs coins.
Un pavage hexagonal peut découper toute la planète : les cellules d'un icosaèdre subdivisé (10 n² + 2, dont les
douze pentagones qu'exige une sphère, un à chaque pôle), murées d'or, une tour à chaque jonction et un phare au
centre de chaque cellule. La lumière des villes éclaire le dessous des nuages.

Réglages (section « Ville » de l'éditeur, valable aussi sur une planète ordinaire) : urbanisation des terres,
mers bâties, plan des districts, taille des districts, densité des tours, parcs, lumières, mégastructures et leur
forme, nombre de cellules du pavage hexagonal et épaisseur de ses murs, couleurs des toits et des lumières.

## Codes planète

Chaque planète a un code comme `TER-2C4D2C02` : trois lettres pour le type (TER terrestre, ATO atoll, DES désert,
GLA glace, LAV lave, LUN lune, GAZ géante gazeuse, CHA géante chaude…) puis une graine.
**Le même code redonne exactement la même planète, sur n'importe quelle machine.**
Une fois des réglages retouchés, le code s'allonge et les garde tous. Un preset JSON enregistré garde aussi chaque retouche.

## Cartes du monde

```sh
planetgen presets/terrestre.json --map cartes --projection equirect --map-width 4096
```

![Carte équirectangulaire de la planète terrestre](docs/images/carte.png)

## Compiler et lancer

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

<details>
<summary>Toutes les options du CLI</summary>

`--size`, `--resolution` (texels par face du cube), `--yaw`, `--pitch`, `--distance`, `--rotation`,
`--exposure`, `--seed`, `--ssaa` (suréchantillonnage, 2 par défaut), `--random N`, `--grid`,
`--map DOSSIER`, `--map-width`, `--projection` (`mercator` ou `equirect`), `--map-mode` (`satellite`, `relief`, `plates`),
`--graticule`, `--facts` (données physiques), `--detail` (patch de détail local),
`--bench N` (mesure le temps GPU moyen de N images de la vue à `--size`, sans écrire d'image),
`--interactive` (qualité allégée de l'appli pendant que la vue bouge), `--hours` (temps simulé en
heures : rotation, nuages, éruptions), `--anim` (horloge d'animation en secondes, nécessaire aux
éclairs), `--tilt` (remplace l'inclinaison de l'axe du preset, degrés), `--play` (avec `--bench` :
la simulation tourne pendant la mesure), `--layer` (carte du climat simulé sur le globe : `vent`,
`temperature`, `humidite`, `pression`, `nuages`, `pluie`), `--sim-stats` (statistiques de
l'atmosphère simulée), `--sim-spinup H` (durée de mise en route de l'atmosphère, 72 h par défaut),
`--frames N --frame-step H` (N images d'une même simulation, espacées de H heures, avec l'écart
entre deux images successives : pour repérer les sauts ; avec `--still-ground`, la caméra suit le sol,
pour ne voir bouger que la météo).

</details>

Pour produire le zip Windows : `scripts/build-windows.sh` (exe de l'appli, exe en ligne de commande, presets, LISEZMOI).
Le workflow `.github/workflows/windows.yml` compile et teste à chaque push.

## Comment ça marche

Les données de la planète sont des textures à 6 couches (une par face d'une cube-sphère), lisibles comme `texture_cube`.
Les couches de rendu ne font que les lire : on peut ajouter un module de génération sans toucher au rendu.

L'atmosphère des mondes solides est une simulation à état (`crates/planetgen-render/src/shaders/sim.wgsl`) :
une grille de 6 × 128 × 128 cellules avancée sur le GPU, à deux couches d'air (sol et altitude) :
vents des deux couches, température de la colonne, vapeur, eau nuageuse, pression. Les courants-jets
et les dépressions des latitudes moyennes y naissent d'eux-mêmes (instabilité barocline), et la météo
est chaotique. Les nuages et les cartes du menu Affichage en dépendent à chaque pas (≤ 9 min simulées).
Les nuages sont transportés par les vents simulés (`sim_lag.wgsl`) : pour chaque point, on remonte
la trajectoire de l'air jusqu'aux deux dernières images clés de la météo (toutes les 3 h), et on y lit
les nuages. Ils s'enroulent dans les dépressions et s'étirent le long des jets, sans saut d'une image clé
à l'autre. Chaque image clé est la précédente transportée par le vent, renouvelée par plaques par la
météo fraîche (davantage là où le vent est fort) : les nuages continuent leur route d'une image clé à la
suivante au lieu de revenir à leur place. La carte « Vent » trace des lignes de courant animées.

| Crate | Rôle |
| --- | --- |
| `planetgen-core` | Presets, codes, bruit, tectonique, rivières, génération GPU des champs (hauteur, normales, albédo, masque de liquide), systèmes stellaires (`system.rs`). Sans fenêtre. |
| `planetgen-render` | Rendu : surface déplacée, liquide, ombres des nuages et des anneaux, simulation météo, composition (étoiles, nuages, atmosphère, anneaux, tonemapping ACES). |
| `planetgen-cli` | Rendu de presets et de codes en PNG, cartes du monde, mesures. Sans fenêtre. |
| `planetgen-app` | Appli eframe/egui : vues du système (planche relative, système complet), éditeur de planète avec réglages, caméra orbitale, variantes, presets ; captures hors écran (`--screenshot`). |

## Presets

`presets/` contient 31 planètes prêtes à rendre : terrestre, écuménopolis continentale et totale, atoll, jungle, océan, désert, glace, lave, fournaise,
rouille, toxique, vénusienne, brumeuse, carbone, chthonienne, hycéenne, verrouillée, lune, lune glacée, astéroïde,
naine glacée, jovienne, géante gazeuse, géante de glace, géante chaude, étoile G… Les champs absents prennent leur valeur par défaut.

## Feuille de route

- **J1** : graphe de modules (trait `PlanetModule`), cache incrémental, presets validés par schéma.
- **J2** : érosion hydraulique et thermique, cratères, fissures de lave, récifs.
- **J3** : nuages volumétriques, atmosphère précalculée, bandes animées.
- **J4** : LOD jusqu'au sol, éditeur de nœuds, exports PNG/EXR/glTF, API C, build WebAssembly.

## Licence

Au choix : [MIT](LICENSE-MIT) ou [Apache 2.0](LICENSE-APACHE).
