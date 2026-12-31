# Le générateur des matières des villes

Murs, sols et fonds des mondes-villes : chacun est un panneau modelé en vraies mesures dans Blender (sans fenêtre),
moulé par Cycles vu bien de face, vieilli, puis rangé dans `crates/planetgen-render/src/assets/matieres.bin`. Les
trois qui n'y sont pas (bronzes, machines, coques des vaisseaux), le programme les dessine lui-même
(`city_looks.wgsl`). Il ne refait que ce qui a changé.

    python tools/ville/matieres/matieres.py                       la liste
    python tools/ville/matieres/matieres.py dalles --apercu       celle-là, avec ses planches PNG
    python tools/ville/matieres/matieres.py dalles --essai        moulage rapide, pour juger le dessin
    python tools/ville/matieres/matieres.py tout --ranger         toutes, réunies dans matieres.bin

Une matière à la fois, une minute et moins de 2 Go chacune, sur le processeur. Résultats, planches et journaux : `target/ville/matieres`.

| Fichier | Rôle |
|---|---|
| `dessins.py` | un panneau par fonction, et le tableau des matières : couche, côté, d'où vient le jour |
| `pieces.py` | les outils du mouleur : blocs aux arêtes rabattues, moulures, tuyaux coudés, lames, boulons |
| `carreau.py` | ce qui tourne dans Blender : le panneau, ses huit voisins, les signaux que moule Cycles |
| `patine.py` | l'âge : suie, coulures sous les saillies, arêtes usées, pierres d'un même lit, joints |
| `apercu.py` | les planches : 2 x 2 au soleil, de près, la nuit, et pour un sol vu à hauteur d'homme |
| `matieres.py` | ce qu'on lance |

Un style peut avoir des matières à lui, six au plus : `dessins_<style>.py`, avec sa table `MATIERES`, ses `CASES` et, s'il
le faut, `PATINES` (laquelle des patines du tableau vieillit laquelle des siennes). `--style consortium` les fait et les range dans
`matieres-consortium.bin`, aux mêmes couches ; le programme prend les autres dans `matieres.bin`.

## Les cases

Presque tous les panneaux sont faits de cases (`CASES` dans `dessins.py`) que le programme redistribue sur chaque mur et
retourne (`moved` dans `ground_city_tones.wgsl`, mêmes mesures dans `CELL`) : rien n'y revient à distance fixe. Une case
peut donc toucher n'importe quelle autre : ce qui passe de l'une à l'autre y est à la même hauteur dans toutes, le reste
ne quitte pas sa case. Les piliers montent tout droit : leurs cases ne changent que d'étage, au pied des étages que dit `FEET`.

## L'âge

Dans `patine.py`, l'eau part des saillies (`drips`), plus forte à leurs bouts, et s'arrête au rebord suivant ; elle s'efface au pied et aux bords d'une case (`framed`), pour que deux cases se touchent sans coupure.
Chaque pièce a son ton et son poli (`lots`). `CARE` dit combien de saleté garde chaque style : verre et utopie sont lavés, néon et consortium non. Les joints ne coulent presque pas : sinon un mur de planches se couvre de taches.

## Le grain

`grains` : pierre, béton et métal vus à un pas, 2 m de côté, calculés sans modelage. Ils s'ajoutent aux autres quand on
s'approche : pente, teinte et rugosité, comptées autour du milieu.

## À savoir

Le panneau se referme sur lui-même : une pièce qui dépasse revient de l'autre côté, `run` et `ground` font tout le tour.
Une barre continue ne se pose jamais avec `box` d'un bord à l'autre : les voisins s'y superposeraient et l'occlusion serait noire.

## La hauteur, et ce qu'on accroche

Chaque matière a une troisième image, `_h.png` : sa hauteur, de 1 m sous le nu du mur (0) à 0,9 m devant (255). Le programme y fait glisser le regard
et arrête le soleil (`ground_city_relief.wgsl`). `OUT_TO` et `IN_TO` y disent jusqu'où chaque matière sort et rentre, tous styles réunis : à revoir si un panneau devient plus profond.

`equipements` (couche 11, 16 cases de 4 m, murs) et `terrasses` (couche 12, 16 cases de 8 m, toits, hauteurs à la moitié) sont posés sur un nu à z = 0 ;
tout ce qui dépasse est semé par le programme sur les murs sans fenêtre et les toits. Une case ne doit pas toucher ses voisines, sauf 0 à 4 des murs, qui se suivent de bas en haut.
