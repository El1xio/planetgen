# Nuages volumétriques pour les géantes gazeuses — plan (non intégré)

Statut : conception. Rien de ceci n'est dans le code. Ce document dit ce qu'il faut ajouter, où,
et dans quel ordre, pour que la future passe J3 « nuages volumétriques » parte sur des bases saines.

## Pourquoi

Aujourd'hui une géante est une sphère lisse dont la couleur vient de `gas_color()` (generate.wgsl).
Les bandes, filaments et tempêtes sont donc *peints* : pas d'épaisseur, pas d'ombre propre,
pas de relief au terminateur, pas de nuages qui débordent sur le limbe. Sur Jupiter, ce qui rend
l'image vivante, c'est justement le relief des couches nuageuses : zones claires hautes
(courants ascendants, glace d'ammoniac), ceintures sombres plus basses, tours convectives qui
percent, ovales qui dominent leur entourage, et ombres longues près du terminateur.

## Ce qu'on garde de l'existant

`gas_color()` calcule déjà l'écoulement (latitude advectée, cisaillement des jets, tempêtes).
C'est exactement la « carte météo » dont un rendu volumétrique a besoin. On ne refait pas le champ :
on l'écrit en plus dans des canaux aujourd'hui libres.

| Texture | Canal | Contenu proposé |
| --- | --- | --- |
| `material` | `b` | altitude du sommet des nuages, 0..1 (zones et ovales blancs hauts, ceintures basses) |
| `material` | `a` | densité / épaisseur de la couche (forte dans les zones, faible dans les trous des ceintures) |
| `surface` | `xyz` | inutilisé pour une géante : vecteur vent local (est, nord) pour l'advection animée |
| `surface` | `w` | type de nuage : 0 couche stratiforme, 1 convectif (tours), 2 vortex |

`gas_storms()` renvoie déjà `core`, `collar` et `kind` : ils alimentent directement altitude et type
(un grand ovale anticyclonique est un dôme haut ; un cyclone, un creux).

## Modèle de densité

Coquille entre `r0 = 1.0` (base des nuages) et `r1 = 1.0 + H` avec `H` ≈ 0,004–0,01 rayon,
exagéré pour la lisibilité.

```
densité(p) = couverture(dir) × profil_vertical(h, altitude_sommet(dir), type(dir))
           × érosion(bruit_3D(p advecté))
```

- **Profil vertical** : rampe douce à la base, coupure nette au sommet (`altitude_sommet`),
  arrondi pour les tours convectives (cumulonimbus d'ammoniac), aplati en enclume pour les ovales.
- **Bruit 3D** : texture Perlin-Worley 128³ précalculée une fois (R : forme basse fréquence,
  GBA : Worley à 3 fréquences pour l'érosion), répétée. Échantillonnée en coordonnées advectées :
  `p' = rot_y(p, jet(lat) × t)`, avec le même cisaillement que `gas_color` pour que le relief
  suive les filaments peints.
- **Détail** : deuxième texture 32³ Worley pour éroder les bords (mèches, festons).

## Rendu

Nouvelle passe plein écran entre la couche planète et la composition (ou dans `composite.wgsl`,
à la place du calque nuage 2D quand `gas.enabled`) :

1. Intersection rayon / coquille `[r0, r1]`, bornée par la profondeur de la surface.
2. Marche de 48 à 96 pas, pas adaptatif (grands pas dans le vide, petits dans la densité),
   avec un décalage bleu-bruit par pixel contre le banding.
3. Lumière : 6 pas vers le soleil, Beer-Lambert + terme « powder » (bords sombres côté soleil) +
   phase Henyey-Greenstein à deux lobes (g = 0,6 et −0,3).
4. Diffusion multiple approchée par octaves (Wrenninge 2013) : 3 octaves, c'est ce qui donne
   la blancheur laiteuse des zones.
5. La couleur des nuages vient de l'albédo de `gas_color` (teinte du chromophore) multipliée
   par la lumière ; l'atmosphère existante (Rayleigh / Mie) s'applique après.

## Coût et qualité

- Rendu hors ligne (CLI) : pleine résolution, 96 pas, SSAA existant ; quelques centaines de ms.
- Appli temps réel : demi-résolution + reprojection temporelle + upsampling bilatéral
  (profondeur), 48 pas ; viser < 4 ms sur une RTX 4080.
- Repli automatique : loin de la planète (une géante fait < 200 px à l'écran), garder le rendu
  peint actuel ; fondu entre les deux selon la taille apparente.

## Ordre d'intégration proposé

1. Écrire `altitude_sommet` et `densité` dans `material.ba` depuis `gas_color` (aucun effet visuel,
   testable en affichant les canaux).
2. Bruit 3D précalculé (`noise3d.wgsl` en compute, une fois au démarrage).
3. Passe de marche, sans diffusion multiple ni lumière ; valider la forme.
4. Lumière, ombres propres, diffusion multiple.
5. Ombres des nuages sur les couches inférieures et ombre des anneaux à travers le volume
   (réutiliser `ring_hit`).
6. Animation : advection du bruit par le champ de vent, rotation différentielle des bandes.
7. Mêmes outils pour les mondes telluriques (remplacer `cloud_density` 2D).

## Paramètres de preset à prévoir

```json
"gas": {
  "volumetric": true,
  "cloud_thickness": 0.006,
  "convection": 0.5,
  "haze_above": 0.3
}
```

`convection` règle la fréquence des tours dans les zones, `haze_above` une brume photochimique
diffuse au-dessus (aspect « Saturne » adouci quand elle est forte).
