# Évaluation du générateur planetgen — 16 décembre 2026

Base : 42 types rendus sur trois planches (`out/eval_habitables.png`, `out/eval_extremes.png`,
`out/eval_geantes_etoiles.png`), mesures de temps en ligne de commande, relecture des modèles.
146 types au catalogue, ~9 400 lignes (Rust + WGSL), 24 tests automatiques.

## Ce qui fonctionne bien

- **Diversité** : 146 types, palettes par catégorie, styles de couleur au choix, fiches explicatives.
- **Mondes en fusion et volcans** : lave en corps noir, croûtes fissurées, volcans en vrai relief.
- **Géantes et étoiles** : bandes de largeurs variées, lueur interne, granulation, classes spectrales
  lisibles d'un coup d'œil (planche 3).
- **Corps glacés** : linéaments à la Europe, palettes tholins / bleu / gris.
- **Cartes** : Mercator et équirectangulaire jusqu'à 16 384 px, vues satellite / relief / plaques.
- **Performances** : génération 26 ms (1024), ~90 ms (2048), 350-460 ms (4096) ; zone de détail
  quasi gratuite ; rendu ~45 ms pour 2048² pixels. Largement assez pour l'interactif.

## Faiblesses constatées, par priorité

### P1 — Ce qui se voit le plus

1. **Nuages des mondes habitables.** C'est le point faible n°1 sur les planches : des plaques blanches
   aux bords nets, qui se ressemblent, comme de la peinture. Il manque les voiles fins, les bords
   effilochés, les rues de nuages, les ombres portées marquées et la transparence des cirrus.
   Piste : une carte météo à plusieurs couches (bas, moyen, haut) au lieu d'une seule, une densité
   qui décroît progressivement vers les bords, et du bruit de détail à l'échelle du pixel dans le volume.
2. **Cohérence étoile ↔ planète.** La couleur et l'intensité de l'étoile sont tirées au hasard,
   indépendamment de la température de la planète ; un monde « tempéré » peut tourner autour
   d'une naine rouge pâle ou d'une étoile bleue sans que rien ne change. Piste : un petit modèle de
   système (classe de l'étoile + distance orbitale → flux reçu → températures, couleur de la lumière,
   verrouillage de marée probable), affiché dans la fiche.
3. **Calottes et banquises.** De grandes surfaces blanches uniformes. Piste : banquise fragmentée
   en plaques et chenaux près de sa limite, glaciers qui s'écoulent des montagnes, neige qui suit le
   relief (versants, altitude) plutôt qu'un seuil de température.

### P2 — Réalisme du terrain et robustesse

4. **Hydrologie.** Les rivières sont des lignes de bruit : elles ne descendent pas vers la mer,
   forment parfois des boucles et traversent des reliefs. Piste : calcul d'écoulement sur la carte de
   hauteur (directions de pente, accumulation) en passe GPU, puis creusement des vallées.
5. **Érosion.** Montagnes et collines restent du bruit fractal ; il manque les vallées en V,
   les cônes de déjection, les piémonts. Piste : quelques itérations d'érosion hydraulique simplifiée
   sur la carte de hauteur (le coût reste raisonnable sur GPU).
6. **Codes de planète fragiles.** Les codes « exacts » (partie après le point) cassent à chaque ajout
   de réglage, car ils numérotent les champs. Piste : coder les réglages par nom (ou par identifiant
   stable), pour que les anciens codes restent valides.
7. **Pas de tests visuels.** Chaque changement est vérifié à l'œil. Piste : un script qui rend une
   planche de référence par famille et signale les écarts (diff d'image), pour attraper les régressions.

### P3 — Finitions

8. **Biomes en « camouflage ».** Sur les jungles et mondes Gaïa, les biomes forment des taches
   arrondies juxtaposées. Piste : transitions guidées par l'altitude, la distance aux côtes et le
   vent dominant (ombre pluviométrique derrière les montagnes).
9. **Brume colorée.** La diffusion de Mie est blanche ; Titan, Vénus et les mondes toxiques ne peuvent
   pas avoir de vrai voile teinté. Piste : une couleur de brume dans le préréglage.
10. **Anneaux.** Fréquents (6 % des mondes rocheux, 55 % des géantes) et tous du même style. Piste :
    divisions et lacunes variées, anneaux fins ou diffus, couleurs glacées ou poussiéreuses.
11. **Face nocturne.** Rien hors des mondes en fusion. Piste : lumières de villes optionnelles,
    aurores près des pôles, lueur de l'atmosphère au terminateur.
12. **Maintenance.** `generate.wgsl` dépasse 1 500 lignes et `main.rs` de l'appli 1 000 : à
    découper (relief, climat, glace, lave, géantes ; panneaux de l'appli) avant d'y ajouter encore.
13. **Presets du dossier `presets/`** : copies figées, plus en phase avec les types intégrés.

## Recommandation

Commencer par les **nuages (P1-1)**, le gain visuel le plus fort sur la majorité des planètes,
puis le **modèle étoile-planète (P1-2)**, qui rend tout le reste cohérent (températures, lumière,
fiche). Les codes stables (P2-6) et les tests visuels (P2-7) sont courts à faire et protègent
les étapes suivantes.
