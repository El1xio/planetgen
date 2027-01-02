# Le générateur de bâtiments des villes

Il modèle dans Blender (sans fenêtre) les bâtiments des mondes-villes et les range dans
`crates/planetgen-render/src/assets/`, que le programme embarque : un fichier compressé par style et par famille,
`ville-<style>-<famille>.bin`. Il ne refait que ce qui a changé.

    python tools/ville/generer.py                    la liste des sortes
    python tools/ville/generer.py court deco         ces deux-là
    python tools/ville/generer.py tout --apercu      tout, avec une planche PNG par bâtiment
    python tools/ville/generer.py court --graine 7   un autre tirage : la même graine rend le même bâtiment
    python tools/ville/generer.py court --force      refaire même sans changement
    python tools/ville/generer.py tout --style faille   le style d'architecture (celui de la ville par défaut)
    python tools/ville/generer.py --verifier         les tours des paquets : larges en bas, fines en haut, les mêmes de loin ?

Il faut Blender 5.3 (trouvé dans « Program Files », sinon donner son chemin dans `BLENDER_EXE`) et Python 3.9 ou plus ;
rien d'autre à installer. Résultats, planches et journaux : `target/ville`.

## Il n'étouffe pas le PC

Un bâtiment à la fois (plusieurs générateurs lancés ensemble se partagent deux places, `VILLE_PLACES`), chacun dans son propre Blender, qui rend sa mémoire en partant : 6 fils, 3 Go au plus,
derrière les autres programmes, sans la carte graphique. Il attend tant que la mémoire du PC est au-dessus de 85 %, et
s'arrête à 95 % pour recommencer plus tard (`VILLE_LIBRE` et `VILLE_PLEIN` changent ces seuils). Interrompu, il
reprend où il en était. `python tools/ville/essais.py` le vérifie, sans Blender.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `sortes.py` | le tableau des sortes : numéro dans le programme, taille, budgets de triangles, paramètres |
| `styles.py` | comment on construit : proportions, remplissages, matières, lampes |
| `recettes.py` | une fonction par sorte : la recette |
| `recettes_<style>.py` | les recettes à lui d'un style |
| `paquets.py` | les fichiers que le programme embarque : compressés sans perte, un par famille (`famille` dans `sortes.py`) |
| `recettes_<style>_blocs.py`, `recettes_<style>_tours.py` | ses douze mégablocs, ses dix tours et ses quatre grandes tours de plus |
| `recettes_<style>_quartiers.py` | ses quatorze bâtiments propres aux quartiers |
| `recettes_<style>_plus_blocs.py` | acier et verre : douze mégablocs de plus |
| `recettes_<style>_plus_tours.py` | huit tours et quatre grandes tours de plus, dans tous les styles |
| `recettes_verre_nouvelles_tours.py`, `recettes_acier_nouvelles_tours.py`, `recettes_acier_sculta.py` | verre et acier : encore six tours et deux grandes |
| `sculta_pieces.py`, `sculta/` | des masses taillées avec [sculta](https://github.com/wrong-nebula/sculta) : sources, formes déjà faites (il n'est pas nécessaire pour générer) et de quoi les habiller ; `sculta/faire.py` les refait |
| `sans_vert.py` | retire des bâtiments ce qui pousse, sauf dans les parcs et le style utopie |
| `recettes_<style>_gradins.py` | ses six immeubles d'habitation en gradins, faits de cellules |
| `recettes_acier_dalle_sols.py`, `recettes_acier_dalle_lieux.py`, `recettes_acier_dalle_niveaux.py` | la dalle des quartiers d'affaires (acier seulement) : ses sols, ce qui y est posé, puis les bords de ses parties hautes et basses ; formes de sculta `dalle_*`, `lieu_*` |
| `recettes_<style>_port.py` | son spatioport et la tour de contrôle |
| `recettes_place.py`, `recettes_<style>_place.py`, `recettes_mobilier.py` | les places vues à hauteur d'homme : arêtes adoucies, bancs, étals, garde-corps (néon et consortium : dans leurs recettes, avec `recettes_mobilier.py`) |
| `enseignes.py` | la planche de caractères japonais des enseignes du néon et les douze fausses pubs en français de ses écrans (à relancer après avoir changé `MOTS` ou `PUBS` ; Blender apporte la police) |
| `silhouette.py` | la règle des tours : du plus large, en bas, au plus fin, en haut |
| `grammaire.py` | les mots des recettes : façades, toits, édicules, morceaux de tours |
| `kit.py` | les outils du maçon : solides fermés, matières, uv |
| `finish.py` | booléens, dépliage, normales, coupes là où l'ombre change vite, occlusion par Cycles |
| `atelier.py` | ce qui tourne dans Blender pour un bâtiment |
| `menage.py` | attendre, passer après les autres, arrêter |
| `essais.py` | les essais du générateur |

## Régler un objet à la main (touche K)

Dans le programme, K puis un clic sur un objet l'entoure d'un trait orange et ouvre un petit menu : luminance (mesurée à l'endroit du clic, avant exposition), éclairage de nuit, saturation, température en kelvins. « Valider et envoyer » écrit
`reglages-objets.json` à côté du programme, puis en fait un commit de ce seul fichier sur `main` et l'envoie (jamais de force, sans toucher
aux dossiers de travail : `envoi.rs`). Le fichier à la racine du dépôt est intégré au programme à la compilation ; celui d'à côté passe par-dessus.

- Dans le fichier, `luminance`, `nuit` et `saturation` multiplient ce que l'objet donne déjà (1 : inchangé), parce qu'un objet n'a pas la même luminance partout ; `temperature` : 6500 K, inchangé.
- Une ligne s'appelle `monde/sorte/matière` : `ECP/36/41`, les lampes (41) de la Tour 36 de la ville au plancher. `*` vaut pour toutes les sortes ou
  toutes les matières. Le réglage vaut pour tous les objets de cette sorte dans ce type de monde, pas pour un seul.
- Sortes 0 à 146 : `CityForm` (`flora_city.rs`) ; 150 : le sol (matière 0) et l'eau (1) ; 151 : les balises rouges des tours ; à partir de 160 : les plantes.
  Matières 64 et plus : les ampoules des rues et des boutiques, selon leur teinte.
- Couvert : bâtiments, enseignes, lampes, panneaux et leurs halos, véhicules, passants, mobilier, sol, eau, plantes, rochers.
  Pas couvert : ciel, nuages, fumées, vue de l'espace, et la lumière qu'un objet jette sur les autres (sauf les panneaux volants).
- **Un numéro de sorte ou de matière qui change de sens emporte son réglage** : corriger `reglages-objets.json` en même temps.
- Ajouter un réglage : un champ de `Touch` (`touches.rs`), sa place dans la table, `touches.wgsl`, un curseur dans `edition.rs`.
- `PLANETGEN_DEPOT` : un autre dépôt d'où envoyer, pour un essai.

## La règle des tours

Une tour part du plus large, en bas, et va vers le plus fin, en haut, quel que soit son style ou sa sorte. Le générateur
mesure la largeur de ce qu'il a fait, tranche par tranche, et refuse la tour qui s'élargit de plus de 12 % au-dessus de ce
qu'elle a eu de plus fin (une corniche, un balcon, un collier passent ; une tête, non). Il refuse de même le bâtiment dont
les maillages de loin ont perdu une partie du corps. Une sorte de tour ajoutée dans `sortes.py` y est soumise d'office.

Une tour ne pend jamais dans le vide : si ce qui descend sous elle est plus étroit que son corps, le programme met à la place,
en la chargeant, un socle à son contour (`footed` dans `flora_city.rs`).

Depuis le 30 décembre 2026, une nouvelle tour n'a pas non plus de trou rond : ni œil, ni hublot, ni anneau, ni puits rond ouvert.
Pour l'alléger : fentes droites, retraits, portiques à angles vifs, étages ouverts entre des piliers.

## Des cousins

Les sortes `bloc1` à `bloc12`, `tour1` à `tour10` prennent dans le plan la place d'une ancienne (`cousin` dans `sortes.py` et
dans `flora_city.rs`) : le plan choisit une ancienne sorte, puis tire l'une de celles qui peuvent la remplacer, jamais la même que
sa voisine. `large1` à `large4` couvrent trois ou quatre blocs, au pied des groupes de tours et semées dans la croûte.

## Des quartiers

Chaque lot de la ville, entre deux avenues, a un métier (`Trade` dans `town/plan.rs`, `city_trade.wgsl` pour sa teinte) : affaires,
résidences, industrie, port, siège du pouvoir, jardins, jeux, ou de tout. Il n'y a plus de vieille ville. Leur part dépend du monde (`Temper::trades`).
L'industrie est à part : de rares zones d'un seul tenant, trois quartiers sur deux (`forge` dans town/plan.rs, `plan_forge` dans city_plan.wgsl), rien ailleurs.
`centrale` et `cheminees` sont dessinées grandes, puis réduites à la taille de leur sorte (`dessin` dans sortes.py, `reduire` dans atelier.py).
`port1`, `port2`, `cuves`, `gradin1` à `gradin6`, `parc`, `parc2` y forment la croûte ; `tour_port`, `centrale`, `cheminees`, `campanile`, `ruche`,
`palais` et `arene` y sont posés seuls. Dans les parcs, tout ce qui pousse est en SHELL et rien d'autre : le programme le peint en vert.
Les sortes 64 à 87 n'existent que pour l'acier et le verre (`has_more` dans `flora_city.rs`) ; il y a de la place jusqu'à 255. Pour
en ajouter une : `CITY_KINDS`, `MOST_LISTS` (ground.rs) et les tableaux de même taille des shaders.

Les spatioports (`spatioport`, sorte 88, 960 m de côté) sont posés les premiers, au milieu des lots du port assez grands. Chaque style a le
sien dans `recettes_<style>_port.py`, avec une tour de contrôle à part de même dessin (`tour_port`). Aucun vaisseau n'y est visible, ni sur
les pistes voisines : ils sont dessous, derrière des portes fermées. On se pose sur leur sol à 88 m. Pour en juger dans le programme sans le
recompiler : mettre les paquets d'essai dans un dossier, et le nommer dans `PLANETGEN_VILLE` (un paquet peut ne contenir que les sortes à essayer ;
`ville-<style>.bin`, ou `ville.bin` pour la faille, y vaut pour toutes les familles, et l'ancien format `VIL1`, non compressé, s'y lit encore).

Le programme embarque six fichiers par style : `blocs`, `tours`, `quartiers`, `gradins`, `port`, `petits`. Git garde une copie entière
de chaque version d'un fichier : un bâtiment de plus ne renvoie que sa famille. Mieux vaut publier une série finie que chaque essai.

Les quartiers d'habitation en gradins (`Trade::Slopes`) mêlent six immeubles, sortes 53, 54 et 95 à 98 : la vallée, l'arène, la colline, le cadre,
la falaise, le tapis, que chaque style dessine à sa façon. `vary` (`town/plan.rs`) les tire sans jamais mettre le même côte à côte. Une fonction
qui dépend d'une classe n'est pas suivie par la réserve : après avoir changé la classe, `--force`.

Six petites plateformes flottent à côté des grandes tours (`plaque1` à pans coupés, `plaque2` double, `plaque3` hexagone, `plaque4` ronde,
`plaque5` rectangulaire, `plaque6` petite ronde, sortes 89 à 94) : on s'y
pose, une navette mène à la tour. Leurs recettes sont communes, dans `recettes.py` ; chaque style y met ses matières. Leur dos (+y, le quai)
regarde la tour. `landings` (`town/plan.rs`) les place : peu, jamais dans une voie aérienne. Leurs feux rouges viennent de `beacons.rs`.
L'écuménopole au plancher a les siennes, sous les numéros 89 à 92 : le Bec, la Lame pliée (deux ponts, un escalier), la Dague, le Socle (`sculta/plateforme_*.sculta`, `planer`
dans `recettes_plancher.py`). Leurs tailles sont répétées dans `own_size`, leur fréquence et leur quai dans `HOVER` (`town/plan/floored.rs`), la hauteur de leurs ponts dans
`FLOORED` (`town/decks.rs`). Rien sous z = 0 : le programme l'étirerait jusqu'à la rue. Elles sont à taille humaine (20 à 35 m,
un ou deux véhicules de 7 m, rebord de 0,30 m, garde-corps de 1,05 m) et à 16 m au moins de leur tour : ne pas les agrandir d'un bloc.

Pas de verdure dans les villes : elle ne vient que là où la planète en demande (« Parcs et ceintures vertes », zéro d'office sauf pour
la Cité du futur et la Cité-jardin). Les arbres et pelouses d'une recette sont ôtés par `sans_vert.py`.
Un point au cœur de chaque quartier d'un monde :

    AT=ECT-00000001 NEAR=24,176 cargo test --release -p planetgen-render --lib -- plan::tests::trades --ignored --nocapture

## La dalle des quartiers d'affaires

Une fois sur deux, en acier, les tours d'un centre d'affaires sortent d'un grand sol où l'on marche, à la place des blocs et du vide (`slab` dans
`town/plan.rs` ; `SLABS` : combien ; `Style::has_slab` : quels styles). Sortes 115 à 131 : carreaux (`dalle1` à `dalle3`) et promenade du bord (`quai`, le
vide en -y), qui descendent dans le noir comme les blocs et ont leur dessus à 90 m ; puis ce qui est posé dessus, z = 0 au pavé :
`passerelle` d'une dalle à l'autre (marchable à 6 m), `socle1` et `socle2` au pied des tours, `boutiques1` à `3`, `monument1` à `4`, `mobilier`, `kiosque`, `bouche`.
Une partie du sol est 2,0 à 2,8 m plus haut ou plus bas (`levels` ; `UNEVEN` : combien au plus). Trois pièces de 40 m la bordent, sortes 132 à 134, le côté bas en -y :
`niveau_mur` (parapet, siège), `niveau_marches` (au moins un escalier par côté), `niveau_assises` (gradins) ; `edges_of` les choisit.
Pour un autre style : ces vingt recettes, puis `has_slab`. Le test `slabs_hold` dit où en voir (`AT=ECA-00000001`).
Les sortes 107 à 114 sont gardées pour les spatioports en étoile.

## Les cinq villes d'acier

Le type « Cité d'acier » en ouvre cinq : la conservatrice (`ECA`, style « acier ») et quatre autres, avec leurs blocs et leurs tours à elles :
monolithes (`ACM`), articulées (`ACA`), bastions (`ACB`), falaises (`ACF`). Dans le programme ce sont des `Style::Steel(Make)` ; pour les shaders, un seul style, le 9.
Ce qu'elles n'ont pas (ports, places, dalle, vaisseaux, usines) vient de la conservatrice (`borrows`, `makes`) ; `stands_in` met leurs blocs à la place des gradins.
Leur gris est la couleur de leur planète (`color` dans `catalogue.json`), leur lumière froide `light_cool` : aucune couleur à elles dans les shaders.

Un bâtiment y est une forme de sculta d'un seul tenant, déjà à la taille de sa sorte : `sculta/<style>/<nom>-0.obj`. La source `.sculta` à côté est celle de la planche,
à sa taille d'origine ; `sculta/mots_acier.txt` se met devant. `batir` (`recettes_acier_da.py`) la pose et en tire seul les versions de loin ; `garder` y laisse
aussi les pièces sombres, là où la silhouette en dépend. Ces tours-là peuvent se pincer et se rouvrir : la règle des tours ne leur est pas appliquée (choisi sur planches le 31 décembre 2026).

Les antennes des monolithes et de l'écuménopole au plancher : `sculta/antenne_*.sculta` (treillis, hampe, faisceau pour les tours ; toit pour les immeubles ; fouet à côté d'une plus haute),
aux trois niveaux, refaites par `faire.py`. Dans les formes des bâtiments il n'y a que des mâts nus (pièces `a`, `a1`, `m`...) : `mater` (`recettes_acier_da.py`) pose l'antenne nommée à leur pied et à leur hauteur.


## L'écuménopole au plancher (ECP)

Un seul sol pour toute la ville (`Style::Steel(Make::Floored)`, style 10 des shaders, numéro 14 des paquets), dessiné par `town/plan/floored.rs` : cases de 20 m,
avenues, tranchées, failles en gradins, vieilles rues, coeurs de tours. Sous les ouvertures, rien pour l'instant : le niveau -1 viendra plus tard.
Les pièces (73 bâtiments, les passants et les scènes de rue) sont dans `sculta/plancher`, leurs tailles dans `plancher_tailles.py`, à répéter dans la table `HOUSES`. Leur z = 0 est au sol :
le plan leur compte 90 m de plus, comme aux blocs des autres villes, et `on_deck` (shaders) et `is_raised` (`flora_city.rs`) les remettent sur le plancher.
Leur pied (`plancher_pied.py`) est creusé dans leurs murs : trottoir, halls, locaux techniques, contreforts, et quelques devantures (`BOUTIQUES`, au plus `PETIT` mètres de haut,
jamais sur les tours). Ses 9 premiers mètres gardent leur vraie hauteur même quand le plan étire la maison (`settled` dans `town.rs`) ; `shops.rs` habille les vitrines.
Leurs fenêtres (`encastrer` dans `recettes_acier_da.py`, `floor_window` dans `ground_city_towns.wgsl`) sont au ras du mur, le creux et la vitre teintée sont dessinés :
une seule vitre, sans montant ni pièce derrière, bien plus large que haute. `notched` (`town.rs`) coupe les murs à 9 m, sinon ceux qui penchent quittent leurs fenêtres.
Les scènes de rue (café, livraison, bornes, portique...) sont des formes `rue_*` ; `life` les sème (pas de marchés : l'utilisateur n'en veut pas), `STREET_PAINTS` (`flora_city.rs`) dit leurs couleurs.
Les numéros peints (« G 2980 » : lettre du quartier, rang du bâtiment, un seul par bâtiment) ne sont pas dans les pièces : `painted_number` (`ground_city_marks.wgsl`) les dessine, aux places que
`numeros.py` cherche sur les murs et les toits nus. **À relancer quand un bâtiment du plancher change.** Taille, jaune orangé et part des « deux lignes » se règlent dans `painted_number`.
Les îlots en relief en ont un par bâtiment emboîté : `numeros.py` leur trouve une place à chacun d'après leurs plans, et dit à la fin `ISLE_HOUSES`, à recopier dans `floored.rs`. **À relancer aussi après `ilots/faire.py`.**

**Les affiches de l'empire** (panneaux de secteur du plancher) : `affiches.py` fabrique `plancher-affiches.png` (lettres romaines, aigle, devises, soleil, soldat) à partir des emblèmes de `affiches/`. `ground_city_posters.wgsl` les dessine : l'aigle devant le drapeau, l'armée, le matricule, 12 secondes chacune (`POSTED`), décalées d'un panneau à l'autre. Les devises se changent dans `DEVISES`, puis relancer `affiches.py`. La lumière de nuit se règle dans `ground_city_shops.wgsl` (sorte 17) et doit rester basse.
La Lame (`rue_lame`, sorte 128) est le panneau de 4 m aux quatre coins de chaque grand carré (4 x 4 quartiers) et de loin en loin dans ses rues (`signs`, `SIGNS_APART` dans `floored.rs`), avec son nom (`label` dans `floored.rs`, `poster` pour le dessin).
Le panneau volant (`rue_volant`, sorte 122, à la place de l'ancien marché) flotte au-dessus des avenues, à 8,5 à 13 m du sol (`flyers`, `FLYERS_APART`, `FLYERS_HIGH` dans `floored.rs`) : les mêmes affiches, couchées en 16/9 (`poster_wide`). Son balancement est dans `sow_city`. Son cadre suit un croquis de l'utilisateur : deux montants de métal, un globe chaud à mi-hauteur de chacun, un projecteur blanc sous chaque pied (la nuit seulement), douze suspenseurs bleus. Leurs lumières (halo, faisceau, tache au sol, petits jets) sont dans `shine` (`ground_city_plumes.wgsl`), à des places répétées dans `mouths` (`plumes.rs`).
De chaque terrasse de faille, des escaliers de 30 m montent à celle du dessus (`stairs`, forme `escalier`, sorte 133 ; `STAIRS_APART` : un tous les 320 m) ; un morceau de terrasse
qu'aucun ne peut desservir est relevé ou ouvert.
Le test `stands_on_its_floor` vérifie le plan (et qu'aucune terrasse n'est sans escalier) et dit où voir une terrasse, des passants ou une porte.

Les néons des rainures (`neons` dans `recettes_acier_da.py`) sont posés seuls sur les tours et les grandes masses : la plus longue rainure libre d'une face, deux faces au plus.
Leur teinte et leur force, de jour et de nuit, sont dans `town_shine` (`ground_city_towns.wgsl`, codes 5 à 7).

### Les îlots en relief

Un tiers environ de la ville au plancher est fait d'îlots de 240 m, chacun d'un seul tenant (sortes 135 à 146, `Isle1`..`Isle12`) : une centaine de bâtiments emboîtés, des terrasses, des ruelles
serrées, des passages sous les maisons, et des descentes qui mènent à une ville basse, 36 m plus bas. Tout est tiré par des règles, à partir d'un numéro (`ilots/`) :

- `plan.py` : le plan d'un îlot (relief, ruelles, `descentes.py`, place des bâtiments en haut et en bas). `REGLE.md` : ce que respectent les 50 formes de `modules/` ; `formes.py` les taille
  (sculta) dans `formes.npz`, à relancer si l'une change.
- `acces.py` : aucune terrasse sans accès. Une fois les bâtiments posés, ce que les ruelles laissent hors d'atteinte reçoit une volée de marches ou se met de plain-pied ; les bâtiments ne bougent
  pas. Restent des cours fermées de murs. `python ilots/acces.py target/ville/ilots/plan-*.pkl` dit ce qui manque, en m².
- `sol.py` : la géométrie, à partir des vides de chaque colonne de 3 m. `atelier_ilot.py` (Blender) : devantures, portes, lumières, et la lumière cuite, celle du ciel et celle des lampes à part.
- `python ilots/faire.py [0 1 ...]` refait tout ou quelques îlots (45 s chacun) et le paquet `ville-plancher-ilots.bin`. Pour en avoir d'autres, supprimer les `plan-N.pkl` de
  `target/ville/ilots` et changer les graines.

Pour que les îlots se raccordent, une rue de 6 m fait le tour de chacun au niveau 0, et les rues basses sortent toujours aux mêmes endroits (`PORTES`), pareils une fois l'îlot tourné. `isles` (`town/plan/floored.rs`)
les pose en groupes entre les avenues, bord à bord ; là où un îlot n'a pas de voisin, une grille ferme sa rue basse (`gates`, forme `grille`, sorte 132).
Leur sol (matière DECK) est le pavé de la ville, un peu plus clair au fond (`isle` dans `house`, `ground_city_tones.wgsl`). `storeys` (`town/walls.rs`) permet de marcher sous les maisons ; trois tests vérifient qu'on
descend partout à pied et qu'aucune rue basse ne donne sur le vide. Les lampes se règlent dans `isle_lamps` (`ground_city_tones.wgsl`). Pour voir la ville basse : `planetgen.exe rendu ECP-...@lat,lon,1.8,cap --sous 36`.

### Les statues de Malitia

Trois statues d'or, sortes 147 à 149, pour cette ville seulement : la Sentinelle, l'Appel, le Linceul. Les sources sont dans `sculta/malitia` (`kit.sculta` : couronnes,
tête, cheveux, lance). `python tools/ville/sculta/statues.py` en fait les trois niveaux de détail et dit leurs mesures, à reporter dans `STATUES` (`sortes.py`) et dans
`natural` (`flora_city.rs`) ; puis `generer.py --style plancher statue_…`. `facettes=True` garde chaque facette plate. L'or est `golden` (`ground_city_shops.wgsl`), sans
lumière à lui. Où elles vont, de 2,8 à 42 m de haut : `statues` (`town/plan/floored.rs`).

Les petites, d'un mètre soixante environ avec leur socle, sont des autels creusés dans les murs des ruelles, des passages et des rues basses des îlots, treize par îlot : `autel`, `percer` et
`AUTELS` (`ilots/atelier_ilot.py`, qui dit aussi où ils sont). Leur ligne de lumière et leurs cierges sont de vraies sources (`ALTAR_LAMP`, `town/glows.rs`).

## Ajouter une sorte

Une ligne dans `sortes.py`, une fonction du même nom dans `recettes.py` :

    def tour(k, p, s):
        with k.heap("body"):
            k.mass(-20, 20, -20, 20, -0.35 * 300, 20, PIERS, foot=0.0)
        fluted(k, 0, 0, 34, 34, 15, 280, p["pas"], oriels=2, seed=s)
        aerials(k, 279, 5, 300, 4)

`k` construit en mètres, z vers le haut ; `k.near`, `k.far` et `k.by(près, moyen, loin)` disent ce que garde chacun
des trois niveaux ; `s` est la graine, `k.style` le style. Trop riche pour son budget, un bâtiment perd ses plus petits
détails. Cinq tas : `body` - `cut` + `add` - `carve` + `last`. Le journal dit pour chaque
maillage ses triangles, ses côtés restés ouverts, ses faces à l'envers et ses uv hors d'échelle : tout doit être à zéro.

## Ajouter un style

Une entrée dans `styles.py`, avec les mêmes clés que « faille » et un numéro à elle. Les mots de `grammaire.py` y
prennent leurs proportions, leurs remplissages et leurs matières. S'il construit autrement, ses recettes à lui vont dans
`recettes_<style>.py`, sous les noms de `sortes.py`, aux mêmes tailles et aux mêmes niveaux ; une sorte qui n'y est pas
est prise dans `recettes.py`. `--style <style>` range ses bâtiments dans `ville-<style>-<famille>.bin` ;
changer ou ajouter un style ne fait pas refaire les autres.

Dans le programme, `Style` (`flora_city.rs`) dit quel monde bâtit comment et où sont ses fichiers ; ses couleurs et ses
lampes sont dans `ground_city_styles.wgsl`. Une matière qu'il n'a pas vient de `matieres.bin`.

Les toits de deux styles changent de quartier en quartier : ces couleurs-là sont dans `city_taste.wgsl`, que lisent le
sol et la carte vue de haut, pour que l'un ne démente pas l'autre.

Le style « neon » a des enseignes. Une face de matière `ENGINE` y est un signe : `board` et `tube`
(`recettes_neon.py`) disent lequel (tube, lettres, caisson, écran, étal), son numéro et ses mesures ; `atelier.py`
l'écrit à la place de la lumière du coin, et `neon_sign` (`ground_city_neon.wgsl`) le dessine. L'écriture est inventée,
tirée au hasard : elle ne doit jamais se lire. Les flaques sont dans `city_wet.wgsl` : le sol y est mouillé, et
`low_city.wgsl` y renvoie ce que montre l'image. Les lumières de la place sont dites deux fois, dans la recette et dans
`ground_city_neon.wgsl` (`SOURCES`) : changer l'une, c'est changer l'autre.

Trois styles vont ensemble, avec les mêmes enseignes codées et leurs lumières dans `ground_city_towns.wgsl` : « verre »
(`ECV`, tours de verre sur des quartiers serrés), « utopie » (`ECF`, coques claires et toits-jardins) et « acier » (`ECA`, tours
aveugles de tôle grise). Tout n'y brille pas : une face `ENGINE` peut aussi être du feuillage (tube 15 en verre, 16 en utopie), un
terrain de sport, une piste d'atterrissage ou un hologramme (utopie : tube 15, écrans 12 à 15 et 8 à 11), une façade de
points de lumière (verre : écrans 8 à 11). Terrains, pistes et hologrammes ont des uv de 0 à 16 sur tout le panneau : plus
petits, `finish.py` les prendrait pour des uv ratés et les referait. En verre, `WATER` est un mur-rideau lisse, dessiné par
`glass_wall` : vitres, étages et bureaux éclairés sans aucune texture. Les arbres de la place y sont découpés feuille à
feuille par un programme à part (`fs_leafy`) : le faire partout coûterait un tiers de la vitesse.

Une recette peut aussi poser des détails sans les souder à la masse : tout ce qu'elle met dans `k.laid` (voir `laid` et
`less` dans `recettes_consortium.py`) garde ses seuls triangles, une boîte sans son dos en a dix. C'est ce qui permet
treillis, coffrets et caisses par centaines. Au-delà du budget, les plus petits restent dehors.

## Des styles proposés, en images

Trois autres villes, comme elles ont été proposées : `style_neon.py` (cyberpunk, depuis dans le programme :
`recettes_neon.py`), `style_consortium.py` (chantier industriel, de même : `recettes_consortium.py`) et `style_orgue.py` (néo-gothique). Chacun a ses matières, ses lumières, ses recettes et ses vues ;
`vitrine.py` les photographie avec Cycles, sur la carte graphique :

    blender --background --factory-startup --python tools/ville/vitrine.py -- neon bloc,tour,couronne,jour,nuit sortie-%.png --large 1600 --grains 200

Les solides y sont seulement posés les uns dans les autres : ni booléens, ni dépliage définitif, ni maillages de loin.

Trois autres encore, de la même façon : `style_beton.py`, `style_aile.py` (coques et pétales) et `style_serre.py`
(terrasses et serres), que met en scène `etalage.py` ; la commande est en tête du fichier. Le béton est depuis dans le
programme : `recettes_beton.py`.

## À hauteur d'homme

- `ronds=True` dans `sortes.py` donne aux courbes proches assez de côtés pour qu'on ne les compte pas ; `de(nom, style)` lit une sorte avec ce que son style y change.
- Le programme ajoute lui-même, au chargement, ce qui sert à ceux qui y travaillent (`town/dress.rs`) : couvertines, garde-corps, échelles, portes,
  descentes d'eau, chemins de câbles. Rien à dessiner dans les recettes ; au-delà de 125 m ils disparaissent. Les places, la dalle et les ports n'en ont pas.
- Les courbes proches sont lissées au chargement (`town/rounds.rs`) : une suite d'au moins quatre pans qui tournent pareil, de moins de 41° chacun (neuf côtés ou plus),
  devient un arc ; un octogone reste un octogone. Le biseau à 45° d'un toit y reçoit la moulure de son style (`moulding`). Budget : `MORE`, finesse : `LEAVES`.
- Les murs plats au pied d'un toit ou d'une terrasse reçoivent des façades en relief (`town/fronts.rs`) : fenêtres en retrait, piliers, balcons, grilles, selon le style.
  Leurs sommets disent travée, étage et décalage en mètres ; `hung_front` (ground_trees.wgsl) les pose sur la grille de 4 m, quelle que soit la taille du lot.
- Ordre au chargement (`Town::new`) : courbes, plantes, `dress`, toits (`terraces`), façades, boutiques. Tout ce qui s'ajoute n'est dessiné qu'à moins de 200 m (premier des cinq niveaux, `LODS`).
- Les arêtes vives sont arrondies à l'image (`edges_worn` dans low_city.wgsl), de 5,5 cm : ne pas ajouter de chanfrein pour cela.
- Néon : `town/signs.rs` mesure chaque enseigne et chaque écran au chargement. Une recette n'a qu'à poser `board(...)` avec LETTERS, SHEET ou SCREEN :
  les mots s'ajustent au nombre de lettres, et un écran montre deux ou trois pubs à tour de rôle, ou les fait défiler s'il est très long.

## Les boutiques

- `etals.py` modèle dans Blender quarante métiers (modules `etals_table`, `_rue`, `_cafe`, `_gourmand`, `_loisirs`, `_mode`) et seize boutiques tirées au sort, les photographie de face
  en trois plans, dessine enseignes et affiches, et écrit `assets/etals-*` par huit métiers : `python tools/ville/etals.py` (13 minutes). Un essai, sans rien écrire dans les assets :
  `--seul 16,40 --grains 32 --planche apercu.jpg`. Les enseignes seules : `--enseignes`.
- **Au hasard** : `etals_hasard.py` marie deux ou trois métiers qui s'accordent (`ACCORDS`) avec leurs pièces d'un mètre (`MODULES` : mur, comptoir, vitrine, plafond, vendeur), une palette,
  une lumière, un nom. `--graine 7` en donne seize autres. `python tools/ville/etals_hasard.py` liste les tirages.
- Les objets sculptés sont dans `sculta/boutiques/` ; `python tools/ville/sculta/faire.py nom` les refait, `sculpte("nom", x, y, z)` les pose.
- `shaders/ground_city_shops.wgsl` remet ces plans en profondeur derrière toute vitre `STALL` (néon, verre, acier). Chaque boutique y tire son métier, puis ses murs et son étalage
  chez elle ou chez ses cousins (`SHOP_KIN`), sa profondeur, sa lumière, son sol, son plafond, son nom. Un métier de plus : `TRADES` dans ce shader et dans `city_shops.rs` (qui comprime les images en BC7).
- `town/shops.rs` pose au chargement ce qui est devant (façade en boiserie, carreaux, bois ou plaques ; enseignes, stores, câbles, terrasses, caisses, distributeurs…), matières 44 et suivantes, dessinées par `ware`.
  Une recette n'a qu'à poser une feuille `STALL` avec un sol devant ; sans sol, elle devient un étage éclairé.
- Budgets : `MOST`, `MOST_WARE` et `EACH` dans shops.rs. Voir une vitrine : `ECA-00000001@12.74319,18.15809,2,180 --lean 88 --sun 150`.

## Speeders

Huit modèles par style : `speeder` (le premier, propre à chaque style) et `speeder2` à `speeder8` (fourgon, moto, limousine, ailée, catamaran, police, ambulance), communs à tous.
- Carrosseries : `sculta/v_<nom>_net.sculta` (anguleuses) et `_rond` (néon, verre, utopie), refaites par `sculta/faire.py`. Recettes dans `recettes.py` ; `parure` y met la marque de chaque style, `carrosse` ses matières.
- Leurs numéros (1000 et plus) ne sont pas des sortes de ville : le programme en fait des listes du speeder, près et moyen (`MODELS` dans `flora_city.rs`, `SPEEDERS` dans `town.rs`). De loin, tous ont le maillage du premier. Quand `CITY_KINDS` change, `SPEEDERS` de `ground_city_sow.wgsl` doit valoir cinq fois autant (un test le dit).
- Qui est quoi, et combien de chacun : `speeder_model` dans `ground_city.wgsl` (police 3,5 %, ambulance 2,5 %). Livrées et gyrophares : `ground_city_tones.wgsl` (`speeder_flash`) ; un gyrophare est ce qui brille en ENGINE au-dessus de 1,47 m.

## Plantes et toits de près

- Utopie : arbres, cyprès, haies et retombées des recettes (`tree`, `blob`, `trail`, `bed`…) ne disent que l'endroit. `town/greens.rs` les retrouve au chargement et,
  à moins de 135 m, met à leur place les plantes de `flora.rs` (tri sur la carte graphique : `city_greens.wgsl`) ; `ALL` : formes, nombres, portée.
- `town/terraces.rs` meuble les toits des sept styles à moins de 122 m (édicules, gaines, ventilateurs, citernes, verrières, bancs, dalles le long des bords) et habille
  les boîtes de machines nues. `chosen` : ce que pose chaque style. Le test `where_to_look` donne des lieux d'où voir chaque objet.
