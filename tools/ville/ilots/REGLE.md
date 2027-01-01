# Règle d'emboîtement des modules (ville Plancher)

But : une quarantaine de bâtiments **tous posés au sol**, qui s'encastrent les uns dans les autres comme des pièces, et donnent ensemble une masse dense, un peu bizarre, dans le style actuel de la ville. Pas de bâtiment posé sur un toit.

## Ce que l'assembleur attend 
- Un module = un fichier `modules/<prefixe>_<nom>.sculta`. Ligne 1 : `# Nom français : l'idée en une ligne`. Mots disponibles : `mots.sculta` (ne pas les redéfinir, ne pas modifier ce fichier ; écrire au besoin ses propres `def` dans le module).
- Maille de **12 m** en plan, **6 m** en hauteur. Le corps part de (0, 0, 0) ; largeur et profondeur totales multiples de 12, hauteur multiple de 6. Tout décrochement qui sert d'emboîtement tombe sur un multiple de 12 (6 au besoin) en plan et de **12** (6 au besoin) en hauteur.
- Corps : pièces nommées `a`, `a1`, `a2`... Elles ne se chevauchent pas : souder avec `union([...])` en une seule pièce. Habillage (trappes, coffres, grilles, antennes, lames) : tout autre nom, et jamais hors de l'emprise du corps.
- Pentes : 45 degrés, ou 2 pour 1 (12 de haut pour 6 de large), partant d'un nœud de la maille : ainsi un toit en pente reçoit exactement le dessous en pente d'un voisin. Pans coupés en plan : 45 degrés, 12 ou 24 m, partant d'un nœud.
- Coins des volumes abattus de 1,2 à 2,4 m (`fut`) : c'est ce qui laisse lire chaque bâtiment une fois collé. Acrotère de 1,5 à 2 m, toit creusé de **2,4 m** au plus (sinon ce qui s'y appuie flotterait).
- Surplomb permis, et même voulu, s'il tombe sur la maille : l'assembleur n'accepte la place que si un voisin porte ce surplomb. Au plus 60 % de la surface du pied. Un module qui enjambe un vide en tenant debout seul (deux pieds) porte une ligne `# portique`.
- Pas de fenêtres à écrire : formes.py sème de petites vitres rares sur les faces verticales.

## Style (refus déjà prononcés par l'utilisateur)
- Brutalisme de science-fiction, « Monolithes » : grandes surfaces nues d'un seul gris, grands plans coupés nets, détail rassemblé en **un ou deux endroits** (une rainure verticale profonde, une fente horizontale, une grille, un creux). Pas de bruit, pas d'appareils semés partout.
- Une idée par bâtiment, comprise d'un coup d'œil, et des silhouettes vraiment différentes. Pas de boîte simple, pas d'escalier de cubes façon ruche ou jeu de blocs : il faut des biais, des pentes, des entailles, des têtes penchées.
- Aucun trou rond ni forme ronde. Rien qui pende dans le vide une fois assemblé. Aucun nom de film.
- Partir des bâtiments actuels et les transformer pour la maille est demandé (« module avec ceux qui sont déjà là »).
