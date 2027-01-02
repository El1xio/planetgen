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

[Télécharger](#télécharger) · [Nouveautés](#nouveautés-de-la-v070) · [Relief HD](#relief-simulé-hd) · [Au sol](#descendre-jusquau-sol) · [Systèmes stellaires](#systèmes-stellaires) ·
[Écuménopolis](#écuménopolis) · [Météo](#météo-et-océans) · [Compiler](#compiler-et-lancer) · [Fonctionnement](#comment-ça-marche)

</div>

## Télécharger

Pour Windows : prends le zip de la [dernière release](https://github.com/El1xio/planetgen/releases/latest), dézippe-le, puis double-clique sur `planetgen.exe` (`planetgen-app.exe` jusqu'à la v0.7.0).
Il faut une carte graphique compatible DirectX 12 ou Vulkan (la plupart des PC depuis 2016).
L'exe n'est pas signé : Windows SmartScreen peut afficher un avertissement la première fois.

![L'éditeur de planète : menu des types à vignettes et réglages à gauche, fiche physique à droite, système en médaillon](docs/images/app.png)

## Nouveautés de la v0.7.0

| | |
| --- | --- |
| 🏙️ **Planètes-villes refaites** | [une vraie ville](#écuménopolis), de l'orbite à la rue : sept styles, dont trois nouveaux types (Métropole de verre, Cité du futur, Cité d'acier) |
| 🚶 **À hauteur d'homme partout** | on se pose à 1,80 m du sol sur [toutes les planètes habitables](#descendre-jusquau-sol), et le bouton « Se poser » trouve l'endroit tout seul |
| 🎨 **Vue au sol refaite** | textures, feuillages, écorces, nuages en volume, crépuscules et nuits |
| 🏔️ **Montagnes** | leur vraie hauteur au sol, et des chaînes lisibles depuis l'espace |
| 🌲 **5 mondes froids refaits** | [Boréale, Neigeuse, Hautes terres, Forêt des dunes et Fjords](#mondes-froids--huit-mondes-de-neige-de-forêts-et-de-lacs), de l'orbite au sol. Neigeuse gagne la vue au sol |
| 🌳 **Arbres jusqu'à 260 km** | la végétation s'arrêtait à 14 km ; plus de bande sans arbres dans les forêts denses |
| 🪐 **Vue Système en 3D** | tout le système à l'échelle ; double-clic pour centrer un astre, triple-clic pour voler jusqu'à lui |
| 📷 **Caméra et captures** | clic droit pour regarder jusqu'au zénith, Ctrl + glisser pour se décaler, F2 pour masquer l'interface, F3 pour régler en direct la lumière ambiante de toutes les planètes, la nuit |
| ⚡ **Plus fluide** | descente vers le sol jusqu'à quatre fois plus fluide, planètes ouvertes presque deux fois plus vite |

**Tes planètes d'avant** : codes, presets et systèmes redonnent les mêmes mondes, avec les mêmes côtes, le même relief et les
mêmes fleuves. Ce qui change est l'aspect : les cinq types froids refaits, les planètes-villes (carte de relief comprise), l'ombrage des montagnes
vues de l'espace, et la vue au sol de tous les mondes habitables.

Toutes les versions : [releases](https://github.com/El1xio/planetgen/releases).

## Relief simulé (HD)

![Relief simulé : Rouille, lune glacée, désert et volcanique](docs/images/hd.png)

Les nouveaux mondes solides créés dans l'appli ont un relief **simulé** : une érosion calculée sur toute la
planète (écoulement de l'eau, creusement, éboulis, sédiments, couches de roche dures et tendres). Vallées,
crêtes, strates et plaines de poussière en découlent, ainsi que les couleurs du sol.

- **Les anciennes planètes gardent leur relief** : un code ou un preset d'avant redonne la même image. Seule exception,
  le sol des [mondes habitables](#biomes-des-mondes-habitables), mis à jour pour tous.
- Pour en améliorer une : case « Relief simulé (HD) » de l'éditeur, « Passer en HD » pour un système entier,
  ou `--hd` en ligne de commande. Côtes et fleuves restent en place ; le code retient le choix.
- La simulation tourne une fois par planète, sur le GPU (environ 0,3 s sur une RTX 4080 SUPER) ; ensuite
  l'affichage ne coûte rien de plus.

## Biomes des mondes habitables

Sur les mondes habitables, la végétation suit le climat au lieu d'un bruit aléatoire :

- **La pluie vient des vents** : alizés, vents d'ouest et vents polaires prennent l'eau des mers et la perdent en
  montant sur les reliefs. Versants au vent boisés, déserts derrière les chaînes et au cœur des continents.
- **Les saisons comptent** : là où la pluie s'arrête une partie de l'année, la forêt cède la place à la savane.
- **Le terrain partage l'eau** : berges, fonds de vallée et versants à l'ombre sont plus verts que les crêtes.
- **Une douzaine de milieux** : forêts tropicale, tempérée et boréale, savane, prairie, steppe, toundra, tourbières,
  marais et mangroves, déserts de sable et de pierre, salines, roche nue. Leurs couleurs viennent de la palette du monde.

Les planètes habitables déjà créées en profitent aussi : continents, côtes et fleuves restent en place, le sol change
d'aspect. Les autres mondes (déserts, glaces, mondes toxiques, villes, lunes, géantes...) restent identiques.

### Mondes humides continentaux : une flore par monde

![Les onze mondes humides continentaux au ras du sol](docs/images/flores.png)

Ces onze types ont chacun leur écosystème, de l'orbite jusqu'au sol :

| Monde | Ce qui le couvre |
| --- | --- |
| Rétinienne | forêts en réseau de vaisseaux ramifiés, clairières pâles entre les mailles |
| Forestière | forêt presque continue : conifères, feuillus et grands arbres selon le climat |
| Lacustre | milliers de lacs glaciaires, tourbières rousses, roselières, blocs erratiques |
| Tiède | bosquets de peupliers, pins parasols et oliviers dans des prairies fleuries |
| Champignonnière | champignons géants, colonies en anneaux, filaments de mycélium |
| Sakura | cerisiers blancs à rose vif, pétales au sol, quelques conifères |
| Moussue | mosaïque de mousses en coussins, fougères, presque aucun arbre |
| Marais | chenaux et mares d'eau sombre, cyprès, roseaux, arbres morts |
| Carotène | forêts or, orange et rouille sur un tapis de feuilles |
| Mégaflore | arbres de 100 à 300 m au-dessus d'une forêt ordinaire |
| Bois pétrifiés | troncs de pierre aux couleurs d'agate, cristaux, couches minérales |

Les planètes de ces types déjà créées en profitent aussi, sans que leur code, leurs côtes, leur relief ni leurs fleuves
changent.

### Mondes humides océaniques : une île et une mer par monde

![Les onze mondes humides océaniques au ras du sol](docs/images/flores-oceaniques.png)

Ici la mer change autant que la terre :

| Monde | Terres | Mer |
| --- | --- | --- |
| Cascadienne | forêt pluviale de conifères géants, mousses, fougères, torrents blancs | aiguilles rocheuses, varech le long des rochers |
| Escarpée | landes de bruyère, dalles nues, arbres couchés par le vent | familles d'aiguilles rocheuses, écume au pied des côtes |
| Marécageuse | vasières, chenaux, roselières, bois inondés | panaches de vase, radeaux de plantes flottantes |
| Brumes | forêt de nuages, fougères arborescentes, lichens | bancs de brouillard posés sur l'eau et dans les bois |
| Varech | dunes, laisses de mer, bosquets courbés | forêts de varech grandes comme des pays |
| Algues roses | bois prune et rose, pelouses roses | tapis d'algues étirés par les courants |
| Colonnaire | pavages de basalte, colonnades d'orgues | orgues dressées dans l'eau, pavages submergés |
| Flaques de marée | estrans immenses, mares, prés salés à salicorne | bancs de sable à fleur d'eau, peignés par le jusant |
| Bernacles | plages de coquilles, coquillages géants, steppe maigre | bancs de coquillages, eau laiteuse |
| Récifs | plages de corail, palmiers, jungle | barrière, lagon et pâtés de corail |
| Archipel | palmeraies, jungle dense | récifs frangeants, pitons couverts d'herbe |

Les planètes de ces types déjà créées en profitent aussi ; leur code, leurs côtes, leur relief et leurs fleuves ne
changent pas.

### Mondes humides tropicaux : un milieu par monde

![Les onze mondes humides tropicaux au ras du sol](docs/images/flores-tropicales.png)

| Monde | Terres | Mer et eaux |
| --- | --- | --- |
| Atoll tropical | cocoteraies, sable de corail, couloirs couchés par les cyclones | des milliers d'atolls : anneaux, lagons, passes, îlots à palmiers |
| Mangrove | palétuviers sur leurs échasses, vasières, chenaux, tannes | la forêt continue dans la mer, eaux chargées de limon |
| Tepuys | tables de grès aux parois verticales de plusieurs centaines de mètres, forêt profonde, savanes | rivières noires, cascades |
| Cénotes | forêt basse sur calcaire, dalles nues | puits d'eau turquoise et bleue en contrebas, trous bleus au large |
| Fongique tropicale | forêts de chapeaux et de pagodes, réseaux de moisissures | traînées de spores rousses |
| Aérienne | arbres pâles, ballons amarrés, jardins qui flottent dans les airs | radeaux vivants au-dessus des vagues |
| Nénuphars | prairies noyées, papyrus, arbres inondés | colonies rondes de nénuphars géants et leurs fleurs |
| Obsidienne | coulées de verre noir hérissées de lames, jungle sur les anciennes | coulées sous l'eau, sable noir |
| Orageuse | forêts peignées par le vent, troncs couchés, plaines inondées, pluie | panaches de boue, écume en longues traînées |
| Géothermique | sources chaudes cerclées d'arc-en-ciel, geysers, terrasses blanches, sols ocre | sources sous-marines laiteuses |
| Bioluminescente | bois sarcelle et violets, lanternes ; tout luit la nuit, jusqu'au sol | efflorescences de plancton |

Comme pour les deux autres familles, les planètes déjà créées en profitent et gardent leur code, leurs côtes, leurs
altitudes et leurs fleuves. Au ras du sol seulement, les tables des Tepuys et les puits des Cénotes prennent du volume.

Au lancement, l'application prépare tous ses programmes graphiques en même temps, derrière un écran de chargement :
moins d'une seconde quand ils sont dans `cache-shaders`, jusqu'à une minute la première fois après une mise à jour.

La première visite d'un de ces mondes demande jusqu'à une trentaine de secondes de préparation à la carte graphique ; le résultat est gardé
dans `cache-shaders`, à côté du programme (ce dossier peut être supprimé sans risque).

### Déserts habitables : un paysage par monde

![Dunes, Oasis et Outback au ras du sol](docs/images/deserts.png)

| Monde | Vu d'orbite | Au sol |
| --- | --- | --- |
| Dunes | mers de sable, chacune sous son vent : croissants, longues crêtes, étoiles ; massifs sombres, plaines de pierre, argiles pâles | grandes dunes de 200 m et leurs rides, arêtes taillées par le vent, touffes au pied du sable |
| Oasis | sources bleues cerclées de vert, vallées, steppes, croûtes de sel | palmeraies autour de l'eau, roseaux, jardins, acacias, dunes basses |
| Outback | terre rouge, dunes parallèles, lacs de sel roses et blancs, cicatrices de feux, rivières à sec | spinifex, mulga en bandes, gommiers blancs, termitières, amas de blocs, grands rochers isolés |

Les dunes sont les mêmes de l'orbite au sol. Les planètes de ces trois types déjà créées en profitent et gagnent la vue
au sol ; leur code, leurs côtes, leur relief et leurs fleuves ne changent pas (les dunes et les rochers isolés ne
prennent du volume que dans la vue au sol).

### Terres arides : neuf mondes, neuf paysages

![Méditerranéenne au ras du sol : lavandes, maquis, falaise, lagune et criques](docs/images/mediterraneenne.png)

![Les huit autres terres arides au ras du sol](docs/images/arides.png)

| Monde | Vu d'orbite | Au sol |
| --- | --- | --- |
| Mésa | plaines rouges et orangées, plateaux boisés, lits de sable | tables de grès en gradins de 390 m, strates, cheminées de fées, genévriers, sauge |
| Désert de brouillard | graviers et dunes pâles, ceinture de lichens le long des côtes, plancton | bancs de brume, croûtes de lichens orange, welwitschias, grandes dunes |
| Méditerranéenne | forêts, maquis, garrigues, herbes dorées, crêtes blanches, incendies, mer bleu profond | pins parasols, oliviers, cyprès, chênes verts, genêts, lavandes, falaises et bancs de calcaire, lagunes bleues ou roses, herbiers |
| Badlands | prairies dévorées par des argiles grises, roses ou dorées | collines rayées, ravins jusqu'au plus petit, troncs pétrifiés |
| Succulentes | mosaïque jade, grise et rouge, plaines en fleurs, salines | forêts de cactus et d'euphorbes, agaves, tapis de couleurs, dômes de granite |
| Striée | bandes plissées sur des pays entiers | terrasses de strates, canyons, cheminées de fées |
| Améthyste | sables lilas, roche violette, veines blanches | géodes ouvertes, champs de cristaux, bois prune |
| Primordiale | coulées noires, plaines rouille, voiles verts, mer verte de fer | sources chaudes en anneaux, geysers, cônes, orgues, stromatolites |
| Corallienne | anneaux de récifs, bassins de craie, mer turquoise | coraux pétrifiés, dalles à méandres, terrasses |

Les planètes de ces neuf types déjà créées en profitent et gagnent la vue au sol ; leur code, leurs côtes, leurs altitudes
et leurs fleuves ne changent pas (mésas, ravins et falaises ne prennent du volume que dans la vue au sol). La palette
de la planète teinte toujours son sol et ses plantes. Le ciel de la Méditerranéenne devient bleu.

### Savanes et prairies : douze mondes d'herbe

![Steppe, lac salé, prairie en fleurs, veld, semi-aride et trembles au ras du sol](docs/images/savanes.png)

| Monde | Vu d'orbite | Au sol |
| --- | --- | --- |
| Steppe | plaines argentées et dorées, vallées vertes qui se ramifient, bosquets, lacs salés cerclés de rouge | herbes plumeuses, armoise, tulipes, chênes et peupliers, lacs bleus ou roses |
| Prairie | mosaïque verte, or et rousse, mares rondes, champs de fleurs, cicatrices de feux | herbes plus hautes qu'un homme, fleurs par milliers, vieux chênes, roseaux |
| Veld | plateaux fauves en gradins, terre rouge, mares et cuvettes d'argile | acacias parasols, amas de granite et leurs aloès, termitières, falaises en blocs |
| Semi-aride | pâturages maigres, tables de roche rouille, rivières à sec, anciens rivages et sel | baobabs, acacias, brousse en bandes, argile craquelée |
| Trembles | forêts où chaque clone a sa couleur : or, citron, vert, orange | troncs blancs, tapis de feuilles, étangs sombres, sapins, prairies en fleurs |
| Grès | roche rouge et ocre rayée de murailles parallèles, couloirs boisés, lits de sable | arches, tours, cheminées de fées, strates, genévriers, sauge, pins |
| Turquoise | collines vertes et bleues de cuivre, taches de rouille, bassins turquoise | croûtes de malachite, filons, herbe et arbres bleu-vert, agaves |
| Calcite | terres blanches, vallées sèches boisées, sources bleues | dallages fendus, champs d'aiguilles, falaises de craie, fleurs |
| Mousson | plaines vertes inondées, rivières à plusieurs bras, forêts, savane dorée | eau brune, tecks, palmiers, banians, roseaux, dômes de granite |
| Herbes d'argent | plaines d'argent moirées par le vent, dos d'ardoise | herbe métallique, bois bleu-gris, lames d'ardoise, linaigrettes, lacs noirs |
| Dolines | pâturages et forêts criblés de puits ronds, lacs bleus | parois de calcaire, forêts englouties, fougères arborescentes, fleurs |
| Supercontinent | forêts sombres sur les bords, cœur rouge, dunes et salines | conifères géants, prêles, cycas, grès en gradins, grandes dunes |

![Grès, Turquoise, Calcite, Mousson et Herbes d'argent](docs/images/savanes-2.png)

Les planètes de ces douze types déjà créées en profitent ; leur code, leurs côtes, leurs altitudes et leurs fleuves ne
changent pas (gradins, collines et amas de rochers ne prennent du volume que dans la vue au sol). Ce qui était forêt,
herbe ou terre sèche le reste pour l'essentiel, et la palette de la planète teinte toujours son sol et ses plantes.

### Mondes froids : huit mondes de neige, de forêts et de lacs

![Dolines, Supercontinent, Pics de glace, Crevasses et Travertin au ras du sol](docs/images/froids.png)

| Monde | Au sol |
| --- | --- |
| Pics de glace | cornes de glace bleue et de roche noire, champs de lames de glace, mousse et fleurs près de l'équateur |
| Crevasses | crevasses bleues par centaines, rivières et lacs de fonte, îlots de mousse |
| Travertin | terrasses et bassins turquoise ou verts, fumerolles, mélèzes, toundra |
| Boréale | épicéas à perte de vue, bouleaux, longs lacs sombres, tourbières rousses en lanières, lichens pâles, brûlis roses d'épilobes |
| Neigeuse | congères, sapins ensevelis, lacs de glace bleue, crêtes noires ; toundra rouge et sapins près de l'équateur |
| Hautes terres | herbe paille, gorges aux strates colorées, collines peintes, lacs salés bleus ou rouges, tourbières en coussins, séneçons géants, bois à l'écorce rouge |
| Forêt des dunes | dunes fixées par les pins, étangs et bruyère dans les creux, sable nu, arbres morts, îlots de forêt |
| Fjords | vallées glaciaires aux parois à pic, lacs turquoise, bouleaux et sapins, prairies de lupins, plateaux de lande et de vieille neige |

![Boréale, Neigeuse, Hautes terres, Forêt des dunes et Fjords au ras du sol](docs/images/froids-2.png)

Pics de glace, Crevasses, Travertin et Neigeuse gagnent la vue au sol, qui leur manquait. Les planètes déjà créées de ces huit types en profitent ; leur code, leurs côtes,
leurs altitudes et leurs fleuves ne changent pas. Les autres mondes glacés restent comme ils étaient.

### Provençale : des calanques, jusqu'au galet

![Provençale : calanque vue d'avion, crique, plage et pinède à hauteur d'homme](docs/images/provencale.png)

Un type à part (codes `PRV-…`). Ses côtes de calcaire sont entaillées dans le relief même : vallées noyées, criques émeraude,
petites plages au fond des anses, îlots, falaises, quelques côtes de roche rouge ; derrière, maquis, garrigue et pinèdes.

On y descend à hauteur d'homme (1,80 m) : feuilles et aiguilles une à une,
écorce, lichens, galets, herbes, fond de l'eau et ses reflets. Le relief y est taillé après coup : la roche ne monte pas plus raide qu'elle ne tient, d'où des falaises, des
corniches et des versants (`carve.wgsl`). La mer est calculée en profondeur : sable, herbiers et rochers vus à travers une
eau qui absorbe la lumière. L'image finale ajoute les creux sombres, le lissage des bords et le halo du soleil.

Des grottes marines s'ouvrent au pied des falaises, et des arches là où un cap ou un îlot est assez mince pour être percé
de part en part. On y entre au ras de l'eau (`ground_dig.wgsl`, `ground_caves.wgsl`).

Ajouter un type ne change aucun code : ceux sans préfixe continuent de tirer parmi les types d'avant, et les systèmes
stellaires ne placent pas de Provençale d'eux-mêmes.

### Les mers

![Neuf mers vues de 900 m : chacune garde sa couleur](docs/images/mers.png)

Tous les mondes à eau partagent la même mer (`ground_sea.wgsl`) : houle et clapot, risées, fonds vus à travers une
eau de la couleur du monde, reflets des falaises et du ciel, écume. Depuis l'orbite, le soleil s'y étale en nappe.

Les vagues viennent d'un spectre de mer du vent (JONSWAP, directions de Hasselmann) : des milliers d'ondes, chacune à sa
vitesse selon la gravité du monde, sommées à chaque image par une transformée de Fourier sur le GPU (`waves.rs`, `waves.wgsl`)
en trois carreaux de 613, 97 et 17 m. L'écume naît sur les crêtes les plus serrées, d'autant plus que le vent est fort, et traîne
derrière elles. Seul l'aspect de l'eau en dépend : ni les côtes, ni le relief, ni les codes.

## Descendre jusqu'au sol

![Le même monde habitable depuis 400 km, puis au ras du sol : savane, forêt boréale, aube](docs/images/sol.png)

Sur tous les mondes solides (lunes, déserts, glaces et laves compris), la molette descend sans coupure de l'orbite à 1,80 m du sol, et « Se poser » y va tout seul. Le terrain est recalculé autour de
la caméra, de plus en plus fin, et la vue se penche vers l'horizon en approchant.

- **Végétation par climat** : conifères, feuillus, géants tropicaux, acacias et buissons, là où le biome les place, aux
  couleurs de la flore du monde. Ils projettent leurs ombres.
- **Terrain** : collines, dunes, éboulis, falaises, mares, vagues et écume, neige, ciel de jour et brume.
- **Ciel étoilé** : la nuit, des dizaines de milliers d'étoiles de toutes teintes et une Voie lactée avec son cœur doré,
  ses poussières et ses nébuleuses ; le même ciel pour tous les mondes, au sol, en orbite et dans la vue « Système ».
- **Commandes** : ZQSD pour se déplacer, Ctrl + molette pour régler la vitesse, molette seule pour monter ou descendre.
  Glisser déplace aussi la vue, clic droit glissé pour regarder autour et jusqu'au ciel, double-clic pour revenir en orbite.
  Depuis l'orbite, le clic droit glissé tourne la caméra sur elle-même et Ctrl + glisser la fait glisser de côté ; le clic molette recentre la vue.
  ZQSD marche aussi depuis l'orbite, autour de toutes les planètes.
- **Mode contemplatif** : la touche C (ou « Contempler ») laisse la caméra se promener toute seule. Elle regarde de droite à
  gauche, marche, bondit de toit en toit dans les villes, survole le paysage, fait des pauses, puis change d'endroit. Autour des
  mondes sans sol où se poser, elle tourne et s'approche. C, Échap, la souris ou ZQSD pour reprendre la main.
- **Recherche dans les villes** : sur une écuménopole, la touche X ouvre un petit panneau à droite. Quartier d'affaires, esplanade,
  quartier industriel, astroport, palais ou modèle de tour précis : il donne les douze plus proches, un clic y vole.
  Ce que la recherche sait trouver est listé dans `town/plan/seek.rs` ; les futurs points d'intérêt s'y ajouteront.
- **Toujours le même endroit** : chaque arbre et chaque rocher dépend de la graine du monde, on les retrouve en revenant.

En ligne de commande : `--altitude 300 --lat -10 --lon 40`, avec `--heading` et `--lean` pour orienter la caméra.
Plusieurs vues d'un coup, de jour : `planetgen rendu COL-0000002A@-5.9,175.67,130,320 REC-0000002A@-4.37,144.69,500` (latitude, longitude, altitude, cap).
Les autres types de mondes gardent leur zoom habituel.

## Failles et canyons creusés

![Lune glacée et monde rouillé, failles et canyons creusés](docs/images/failles.png)

Fractures et canyons sont taillés dans le relief au lieu d'être dessinés dessus (`shaders/faults.wgsl`) :

- **Mondes rocheux** : fossés d'effondrement et escarpements parallèles, en segments qui se relaient.
- **Lunes glacées** : doubles crêtes, cycloïdes et bandes à la manière d'Europe, tachées de sels par endroits.
- **Canyons** : grands rifts à parois ravinées, vallées latérales, glissements de terrain au fond.

Comme pour le relief simulé, un ancien code ou preset garde son aspect. Pour le mettre à jour : case « Failles et
canyons creusés » de l'éditeur, « Creuser les failles » pour un système entier, ou `--faults` en ligne de commande.

## Ce qu'il fait

| | |
| --- | --- |
| 🏔️ **Relief** | fBm, crêtes, torsion de domaine, plaques tectoniques, rivières et lacs, détail local jusqu'à 4096 texels |
| 🌊 **Liquides** | océans et leurs courants, mers intérieures, lave émissive, atolls |
| 🌦️ **Climat vivant** | atmosphère simulée à deux couches : vents, courants-jets, dépressions, cyclones, nuages, pluie, éclairs, saisons |
| 🌍 **Biomes** | climat et biomes déduits des vents, des pluies et du relief, calottes glaciaires, neige et banquise saisonnières |
| ☁️ **Atmosphère** | diffusion Rayleigh + Mie, brume, nuages avec ombres portées |
| 🪐 **Géantes** | bandes animées, tempêtes, anneaux avec ombres croisées |
| 🏙️ **Écuménopolis** | mondes-villes bâtis sur les continents ou sur toute la planète, mégastructures dorées, pavage hexagonal, lumières la nuit jusque sous les nuages |
| 🌌 **Systèmes stellaires** | étoile, planètes, lunes, ceintures et nuage de comètes, placés par la physique : zone habitable, ligne des glaces, orbites stables, verrouillage de marée |
| ⭐ **Catalogue** | des dizaines de types : telluriques, océans, déserts, mondes de lave, lunes glacées, géantes, naines brunes, étoiles… avec leurs données physiques |
| 🗺️ **Cartes** | export en Mercator ou équirectangulaire : satellite, relief ou plaques |

![Une planète terrestre vue de près](docs/images/terrestre.png)

## Systèmes stellaires

![Planche d'un système stellaire : tailles à l'échelle, distances, mondes et lunes](docs/images/systeme.png)

L'appli s'ouvre sur un système tiré au hasard (`--system CODE` en impose un). La vue relative le montre en trois
onglets-dossiers : tailles à l'échelle, distances à l'étoile, mondes et leurs lunes. On y attrape une planète pour la
faire glisser sur l'axe des distances (une fiche montre sa température, sa zone, son année), on renomme un corps, on
retouche son orbite ; Ctrl+Z défait le dernier changement.

L'onglet « Système » montre tout en 3D, l'étoile au centre. **Double-clic** sur un astre (ou son nom) : la vue se centre
sur lui, sans bouger la caméra ; **triple-clic** : elle vole jusqu'à lui. « Vue d'ensemble » recule jusqu'au système entier.

Les réglages de l'astre au centre sont à gauche, **sans le sortir de son système** :
l'éditeur suit l'horloge du système (la lecture fait avancer orbites et lunes, jusqu'à ×3 000 000, un mois par
seconde). La saison vient de la position sur l'orbite et la lumière de la distance à l'étoile ; l'étoile, les autres
mondes et les lunes sont dans le ciel à leur vraie place, éclairés avec leur phase. Leurs ombres tombent : une lune
qui passe devant l'étoile projette la sienne sur la planète (sol, nuages, air, anneaux), une lune entre dans l'ombre
de la planète. « Prochaine éclipse » avance l'horloge jusqu'à la suivante ; le système complet tourne en médaillon
dans un coin, sur la même horloge. « Appliquer au système » remet le corps tel qu'il est, avec sa saison et sa
lumière propres : ouvrir puis appliquer sans retouche ne change pas son code.

![Une géante à anneaux éditée dans son système : orbites, noms des mondes, médaillon](docs/images/editeur-systeme.png)

Tout y est à l'échelle 1:1 : la molette recule sans limite jusqu'à voir la planète mère, ses lunes, puis tout le système
(triple-clic : y revenir). Le voisin le plus proche (la planète d'une lune, la lune d'une planète) est rendu en 3D par la même
caméra, avec ses anneaux et les ombres dans les deux sens ; la planète mère éclaire la nuit
de sa lune, selon sa couleur et sa phase ; l'orbite d'une lune est tracée autour de sa planète.

« Orbites et mouvement » fait sentir le voyage : l'orbite est tracée (le chemin parcouru plus clair), la planète
traverse une fine poussière et, pendant la lecture, la caméra reste immobile dans l'espace, si bien que l'étoile et la
lumière font le tour de la planète en une année. « Suivre l'orbite » règle la vitesse pour qu'une année dure trois
minutes, ou le tour d'une lune une minute. « Repères et noms » pose un point et un nom sur les autres planètes, au bord
de la vue si elles en sortent.

Un code comme `SYS-STG-0000B99A` (ou `SYS-0000B99A` pour une étoile tirée au hasard)
recrée tout le système, et chaque changement s'ajoute au code : `SYS-STG-0000B99A~+0BADCAFE~r3+00000007~x5`
ajoute une planète, tire à nouveau le corps 3, retire le corps 5.

### Systèmes binaires et ternaires

![Un monde devant ses deux soleils](docs/images/double-soleil.png)

Le réglage « Nombre d'étoiles » choisit ce qui est tiré. Au hasard : une seule étoile 80 % du temps, deux soleils au
centre 11 %, une binaire quelconque 5 %, une ternaire 4 %, et une naine brune une fois sur 500. Les codes des binaires et ternaires commencent par `SYS2-` et `SYS3-`
(`SYS2-STG-00000001`, `SYS3-00000003`…). **Les codes `SYS-` d'avant ne changent pas** : une étoile, les mêmes mondes.

- **Deux soleils au centre** (`SYSC-00000003`) : deux étoiles de masses voisines, bien séparées, et toutes les planètes
  autour des deux.
- **Naine brune** (`SYSN-00000003`) : pas une étoile, un astre qui rougeoie en refroidissant (types L, T, Y selon sa masse
  et son âge), et quelques mondes serrés tout près, presque tous verrouillés.
- **Paire serrée** : deux étoiles tournent l'une autour de l'autre en quelques jours ou semaines, et les mondes font
  le tour des deux.
- **Compagne lointaine** : les mondes tournent autour de l'étoile principale, l'autre passe au loin.
- **Ternaires** : une paire serrée et une troisième étoile au loin, ou une étoile et une paire lointaine.

Les orbites restent dans le domaine stable de Holman et Wiegert (1999), marqué sur les vues. Zone habitable, ligne des
glaces, températures et marées tiennent compte de toutes les étoiles. Dans l'éditeur, chaque soleil a son disque, sa
couleur et son éclat ; le deuxième éclaire aussi le sol, les nuages, l'air et les anneaux, et les étoiles s'éclipsent
entre elles. Les ombres portées et l'annonce « Prochaine éclipse » suivent l'étoile principale. On peut déplacer,
retirer ou tirer à nouveau une compagne ; les mondes tournent toujours autour du centre, jamais d'une compagne lointaine.

![Un système ternaire : une étoile, ses mondes, et une paire lointaine](docs/images/systeme-ternaire.png)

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
planetgen rendu --system SYS-STG-0000B99A            # étoile, zones, et chaque corps : orbite, période, température…
planetgen rendu --system SYS-STG-0000B99A --system-json > systeme.json
planetgen --system SYS-STM-00000002 --mode complet --screenshot systeme.png --size 1920x1080
planetgen --zoom 0:5 --screenshot tailles.png   # une tranche de la planche zoomée (0 tailles, 1 distances, 2 mondes)
planetgen --system CODE --mode planete --select 7 --eclipse --cap -0.95 --hauteur 0.28 --screenshot eclipse.png
                                                    # le corps 7 dans son système, à sa prochaine éclipse (--jour D : à ce jour)
planetgen --system CODE --lumiere-relative --screenshot mondes.png
planetgen --chargement 0.6 --screenshot chargement.png   # l'écran de chargement, rempli à 60 %
                                                    # tous les mondes sous la lumière de la Terre (bouton « Lumière relative »)
```

## Écuménopolis

![Six planètes-villes vues de près](docs/images/villes.png)

<sub>De gauche à droite, puis en dessous : écuménopolis totale, forge industrielle, cité des néons, Métropole de verre,
Cité du futur, Cité d'acier.</sub>

Deux types de mondes-villes, et leurs variantes du catalogue (capitale galactique, ruche, forge industrielle, néons,
cité-jardin, cité des glaces, mégalopoles, métropole de verre, cité du futur, cité d'acier). Une écuménopolis apparaît aussi, rarement, dans la zone habitable d'un système.

| Code | Monde | |
| --- | --- | --- |
| `ECU` | écuménopolis continentale | chaque continent est bâti, les mers restent libres |
| `ECT` | écuménopolis totale | une seule ville : mégablocs, tours, canyons sans fond et files de vaisseaux |

**Une seule ville, de 330 km d'altitude jusqu'à la rue.** Quartiers, avenues, grappes de tours, places, files de vaisseaux,
et des canyons sans fond sur 4 km de profondeur. Le plan de la ville se lit déjà depuis l'orbite.

| Style | Mondes |
| --- | --- |
| Faille | `ECU`, `ECT` et les autres : failles éclairées, nervures de bronze, bassins et lanternes |
| Consortium | `ECI`, la forge : plaques d'acier, proues ocre, grues et hauts fourneaux |
| Néons | `ECN` : logements empilés, places mouillées, et de rares pâtés de maisons couverts d'enseignes au néon |
| Béton | `ECM`, les mégalopoles : brutalisme, et une campagne autour |
| Verre | `ECV` : ville basse et régulière d'une seule teinte, rares forêts de gratte-ciel de verre, brume bleue |
| Utopie | `ECF` : colosses clairs, toits-jardins, gorges éclairées |
| Acier | `ECA` : tours aveugles de tôle grise, brume froide |
| Acier, autres villes | `ACM` monolithes, `ACA` articulées, `ACB` bastions, `ACF` falaises : au menu, sous « Cité d'acier » |
| Plancher | `ECP`, Écuménopolis plancher : un sol commun sous toute la ville, des monolithes entassés, des groupes de tours, de vieilles rues, des îlots en relief où ruelles et escaliers couverts descendent vers une ville basse, et de rares failles en gradins au-dessus du vide |

**Une dalle à pied** relie les grandes tours dans environ un quartier d'affaires sur deux des villes d'acier : boutiques, places à
monuments, bassins, bancs, et des passerelles par-dessus les avenues.

**Des spatioports** de près d'un kilomètre de côté s'étendent au milieu des quartiers portuaires, un dessin par style : grandes
dalles, portes de hangar fermées, terminal, lignes de lumière, et une tour de contrôle assortie, aussi posée à part parmi les pistes.

**Des quartiers d'habitation en gradins** couvrent les mégablocs : des logements en cellules, empilés en terrasses, chaque toit servant de balcon
au suivant. Six immeubles par style (vallée, arène, colline, cadre, falaise, tapis), jamais deux pareils côte à côte.

**Les bâtiments sont solides** : en vol bas on bute contre les murs ou on glisse le long, on passe sous les ponts et les arches, et la molette pose sur n'importe quel toit, du plus bas
à la pointe des tours. (Le mode contemplatif et la descente automatique suivent leur propre chemin.)

**Des plateformes flottent** à côté de quelques grandes tours : une petite dalle de béton, de métal ou d'acier (ronde, rectangulaire, à pans coupés) où se poser, un quai du côté
de la tour pour la navette, et des feux rouges anticollision aux coins et sous la coque. Elles sont solides : la caméra qui veut en
traverser une, d'en haut, de côté ou d'en dessous, s'y pose à hauteur d'homme ; on y marche, et l'on repart en montant ou
par-dessus le bord. Elle ralentit d'elle-même à leur approche.

Chaque style a de quatre-vingts à cent sortes de bâtiments, modelés et texturés dans Blender par un générateur (`tools/ville`). Une ville
posée au sol demande environ 4,8 Go de mémoire vidéo.

**Les mégastructures**, dorées le jour, lumineuses la nuit, forment un réseau : anneaux concentriques autour de phares,
reliés à leurs voisins par des liaisons droites, un port à chaque raccord (les grands nœuds en ossature, les petits
en maillage), arcs géants. Les nœuds peuvent être des cercles, des triangles, des carrés, des hexagones emboîtés ou un
mélange : les liaisons partent alors de leurs sommets, et leurs satellites se posent sur leurs coins.

**Le pavage hexagonal** découpe toute la planète : les cellules d'un icosaèdre subdivisé (10 n² + 2, dont les douze
pentagones qu'exige une sphère), murées d'or, une tour à chaque jonction et un phare au centre de chaque cellule.

**La nuit**, de vastes nappes métropolitaines aux contours fractals brûlent en orange sur un étalement rouge sombre,
jamais noir, semées de points blanc-jaune ; la couleur suit l'intensité. La lumière des villes éclaire le dessous des nuages.

<details>
<summary>Les plans à rues</summary>

Dans l'éditeur, la planète peut aussi être découpée en mégadistricts (cellules de Voronoï sur la sphère), chacun avec son plan :
anneaux concentriques autour d'une mégastructure en gradins, avenues rayonnantes qui se dédoublent vers l'extérieur ;
ruche d'îlots hexagonaux autour de tours rondes ; damier de longs îlots, boulevards en diagonale, parc central ;
vieille ville aux îlots irréguliers. Quatre niveaux (avenues, rues, ruelles, bâtiments) apparaissent avec le zoom,
filtrés sur le texel : la teinte moyenne le jour et la lumière moyenne la nuit ne changent pas d'une distance à l'autre.
Entre les districts courent des corridors de transport, des canaux entre deux quais éclairés ou des ceintures vertes.

</details>

Réglages (section « Ville » de l'éditeur, valable aussi sur une planète ordinaire) : urbanisation des terres,
mers bâties, plan des districts, taille des districts, densité des tours, parcs, lumières, gros galets colorés,
mégastructures et leur forme, nombre de cellules du pavage hexagonal et épaisseur de ses murs, dômes de verre (taches bleu pâle, aucune par défaut), néons allumés le jour (part de l'intensité de nuit, éteints par défaut), relief des niveaux (îlots découpés en blocs de toutes tailles, murs, cours sombres et toits clairs,
lumières le long des rues et des façades), taille des blocs, profondeur des tranchées (les mégastructures — anneaux, liaisons, pavage
hexagonal — sont des tranchées à murs verticaux, l'or au fond ; le rendu y fait descendre le regard, si bien
qu'en vue rasante on voit leurs parois, l'une au soleil, l'autre à l'ombre, leurs étages allumés la nuit), couleurs des toits et des lumières.

## Météo et océans

![Calques « Vent » et « Courants marins » sur la planète terrestre](docs/images/meteo.png)

Sur les mondes solides, l'atmosphère est une simulation qui tourne sur le GPU pendant qu'on regarde :

- **Les nuages viennent de la simulation**, au-dessus des terres comme des mers : dépressions et anticyclones mobiles
  en virgule, cyclones tropicaux nés sur mer chaude qui s'affaiblissent en touchant terre, fronts, pluie au vent des
  reliefs et foehn sous le vent, cumulus de l'après-midi, amas orageux, cirrus d'enclume.
- **Transportés par les vents**, ils s'enroulent dans les dépressions et s'étirent le long des jets, sans saut.
- **Les vents tournent** : dépressions, anticyclones et ondes planétaires les font changer d'un jour à l'autre aux
  latitudes moyennes ; seuls les alizés restent réguliers, comme sur Terre. Les alizés soufflent à contresens de la rotation, les courants-jets dans son sens.
- **Les températures vivent** : après-midi chauds et nuits froides (surtout dans les déserts, moins sous les nuages),
  coups de froid et de chaud apportés par les vents, mers plus douces que les terres.
- **Les courants marins naissent des vents** : de grandes boucles remplissent les bassins, avec des courants étroits et
  rapides le long de leurs rives ouest, comme le Gulf Stream ; s'y ajoutent la dérive d'Ekman et des remontées d'eau
  froide. L'air y prend sa chaleur et son humidité : orages sur les courants chauds, brumes sur les eaux froides.
- **Une grande boucle relie les océans** (circulation thermohaline) : l'eau froide et salée plonge près des glaces, longe
  le fond d'un bassin à l'autre, remonte au loin et revient en surface, chaude. Elle adoucit les mers froides où elle
  arrive. Chaque planète a la sienne, d'après la forme de ses mers ; les mondes sans mer froide n'en ont pas.
- **Les saisons défilent** au rythme de l'orbite ; la limite des neiges descend les pentes en hiver, la banquise
  couvre les mers polaires puis se disloque en été. La lumière reçue dépend de la distance à l'étoile.

Le menu Affichage superpose les calques : vent (lignes de courant animées), température, humidité, pression, nuages,
pluie, courants marins, circulation océanique (la grande boucle : en orange l'eau de surface, en bleu celle du fond).

## Codes planète

Chaque planète a un code comme `TER-2C4D2C02` : trois lettres pour le type (TER terrestre, ATO atoll, DES désert,
GLA glace, LAV lave, LUN lune, GAZ géante gazeuse, CHA géante chaude…) puis une graine.
**Le même code redonne exactement la même planète, sur n'importe quelle machine.**
Une fois des réglages retouchés, le code s'allonge et les garde tous. Un preset JSON enregistré garde aussi chaque retouche.

## Cartes du monde

```sh
planetgen rendu presets/terrestre.json --map cartes --projection equirect --map-width 4096
```

![Carte équirectangulaire de la planète terrestre](docs/images/carte.png)

## Compiler et lancer

Il faut Rust 1.85 ou plus récent (édition 2024) et un GPU compatible Vulkan, Metal ou DirectX 12.

```sh
# Appli interactive : réglages en direct, glisser ou ZQSD pour tourner, molette pour zoomer
cargo run --release -p planetgen-app

# Rendu en PNG sans fenêtre
cargo run --release -p planetgen-app -- rendu presets/atoll.json -o out/atoll.png
cargo run --release -p planetgen-app -- rendu TER-2C4D2C02 -o out/terre.png --size 2048
cargo run --release -p planetgen-app -- rendu --random 9 --grid -o out/hasard.png --size 640
cargo run --release -p planetgen-app -- rendu presets/*.json --grid -o out/planches.png --size 640

# Preset par défaut en JSON, comme point de départ
cargo run --release -p planetgen-app -- rendu --print-default
```

<details>
<summary>Toutes les options du CLI</summary>

`--size`, `--resolution` (texels par face du cube), `--yaw`, `--pitch`, `--distance`, `--rotation`,
`--exposure`, `--seed`, `--ssaa` (suréchantillonnage, 2 par défaut), `--random N`, `--grid`,
`--map DOSSIER`, `--map-width`, `--projection` (`mercator` ou `equirect`), `--map-mode` (`satellite`, `relief`, `plates`),
`--altitude M` (vol au-dessus du sol d'un monde habitable, avec `--lat`, `--lon`, `--heading`, `--lean`),
`--graticule`, `--facts` (données physiques), `--detail` (patch de détail local),
`--bench N` (mesure le temps GPU moyen de N images de la vue à `--size`, sans écrire d'image),
`--hd [K]` (relief simulé, force K de 0 à 1, 1 par défaut), `--faults` (failles et canyons creusés),
`--interactive` (qualité allégée de l'appli pendant que la vue bouge), `--hours` (temps simulé en
heures : rotation, nuages, éruptions), `--anim` (horloge d'animation en secondes, nécessaire aux
éclairs), `--tilt` (remplace l'inclinaison de l'axe du preset, degrés), `--play` (avec `--bench` :
la simulation tourne pendant la mesure), `--layer` (carte du climat simulé sur le globe : `vent`,
`temperature`, `humidite`, `pression`, `nuages`, `pluie`, `courants`, `circulation`), `--sim-stats` (statistiques de
l'atmosphère simulée), `--sim-spinup H` (durée de mise en route de l'atmosphère, 72 h par défaut),
`--frames N --frame-step H` (N images d'une même simulation, espacées de H heures, avec l'écart
entre deux images successives : pour repérer les sauts ; avec `--still-ground`, la caméra suit le sol,
pour ne voir bouger que la météo ; avec `--sim-stats`, un bilan de l'évolution par latitude au lieu des images :
constance des vents, part immobile des nuages, températures, courants ; pas de 3 h au plus), `--no-clouds` (sol, neige
et banquise sans les nuages).

</details>

Pour produire le zip Windows : `scripts/build-windows.sh` (exe de l'appli, exe en ligne de commande, presets, LISEZMOI).
Le workflow `.github/workflows/windows.yml` compile et teste à chaque push.

## Comment ça marche

Les données de la planète sont des textures à 6 couches (une par face d'une cube-sphère), lisibles comme `texture_cube`.
Les couches de rendu ne font que les lire : on peut ajouter un module de génération sans toucher au rendu.

Le relief simulé (`geology.rs`, `erode.wgsl`, `geology.wgsl`) part du relief d'origine et l'érode sur des grilles
de 128 à 1024 cellules par face, chacune partant du résultat de la précédente ; les miniatures s'arrêtent à 512.
Il rend l'écart de hauteur, le drainage et les sédiments, que le relief fin et les matériaux relisent à toutes
les échelles. Ses shaders forment un module à part : ceux des anciennes planètes restent les mêmes.

Le climat des mondes habitables (`climate.rs`) est calculé sur 6 × 128 × 128 cellules : l'air transporte l'eau des mers
sur deux saisons. `biomes.wgsl` compare cette pluie à l'évaporation pour savoir ce qui pousse ; c'est aussi un module à
part (`no_life.wgsl` le remplace ailleurs).

L'atmosphère des mondes solides est une simulation à état (`crates/planetgen-render/src/shaders/sim.wgsl`) :
une grille de 6 × 128 × 128 cellules avancée sur le GPU, à deux couches d'air (sol et altitude) :
vents des deux couches, température de la colonne, vapeur, eau nuageuse, pression. Les courants-jets
et les dépressions des latitudes moyennes y naissent d'eux-mêmes (instabilité barocline), et la météo
est chaotique. Les courants marins de surface suivent une fonction de courant, relaxée à chaque pas vers l'équilibre
entre le rotationnel de la poussée moyenne des vents, la rotation de la planète et le frottement (Sverdrup, Stommel).
La grande boucle des océans, qui met un millier d'années à faire un tour, est calculée à l'équilibre pour chaque
planète (`conveyor.rs`) : lieux de plongée et de remontée, chemins de moindre effort entre eux, puis courants et chaleur
transportée, que la simulation lit. Elle ne touche ni au relief ni aux textures. Les nuages et les cartes du menu Affichage en dépendent à chaque pas (≤ 9 min simulées).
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
| `planetgen-cli` | Rendu de presets et de codes en PNG, cartes du monde, mesures : `planetgen rendu`. Sans fenêtre. |
| `planetgen-app` | Appli eframe/egui : vues du système (planche relative, 3D à l'échelle avec réglages de chaque astre, plan), caméra orbitale, variantes, presets ; captures hors écran (`--screenshot`). |

## Rapports de crash

L'application écrit ses rapports dans `crashs/`, à côté de l'exécutable (`crates/planetgen-app/src/crash.rs`) ; rien n'est envoyé :

- **panic, erreur GPU, carte graphique perdue, échec au démarrage** : `crash-DATE.txt` (erreur, pile d'appels, carte graphique et pilote,
  mémoire, derniers évènements, codes exacts du système et de la planète ouverts) ;
- **crash natif** (pilote, DLL, débordement de pile) : le même rapport, avec un minidump `crash-DATE.dmp` ;
- **arrêt brutal** (processus tué, gel, mémoire épuisée) : le journal de la session, tenu sur le disque, devient
  `crash-DATE-arret-brutal.txt` au lancement suivant ;
- **fermeture normale** : ce journal est gardé dans `derniere-session.txt`, pour une application qui se fermerait sans rien dire.

Pour les essayer : `planetgen --test-crash panic|fil|gpu|natif|pile|brutal` (`PG_QUIET=1` : sans message à l'écran).

Variables d'environnement pour la mise au point, sans effet si elles manquent :

- `PG_SYNC=1`, avec `--screenshot` : le temps de carte graphique de chaque image ; `PG_SKY=1` : ce qu'il y a dans le ciel du corps ouvert ;
- `PGLOD=2` : au sol des villes, les bâtiments changent de niveau de détail deux fois plus tôt (`ground_city_sow.wgsl`) ;
- `PGX=...` : au sol, saute des passes de dessin pour mesurer ce qu'elles coûtent (`s0`, `s1`… l'ombre d'une cascade, `r0`, `r1`… un rang de
  modèles, `p` la passe de profondeur, `L` les pans de terrain).

## Presets

`presets/` contient 31 planètes prêtes à rendre : terrestre, écuménopolis continentale et totale, atoll, jungle, océan, désert, glace, lave, fournaise,
rouille, toxique, vénusienne, brumeuse, carbone, chthonienne, hycéenne, verrouillée, lune, lune glacée, astéroïde,
naine glacée, jovienne, géante gazeuse, géante de glace, géante chaude, étoile G… Les champs absents prennent leur valeur par défaut.

## Feuille de route

- **J1** : graphe de modules (trait `PlanetModule`), cache incrémental, presets validés par schéma.
- **J2** : érosion hydraulique et thermique (faite : relief simulé), failles et canyons (faits), cratères, fissures de lave, récifs.
- **J3** : nuages volumétriques, atmosphère précalculée, bandes animées.
- **J4** : LOD jusqu'au sol, éditeur de nœuds, exports PNG/EXR/glTF, API C, build WebAssembly.

## Licence

Au choix : [MIT](LICENSE-MIT) ou [Apache 2.0](LICENSE-APACHE).
