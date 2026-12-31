"""Ville d'acier, Bastions : des masses arrondies serrées comme des remparts, une lumière verte.
Formes taillées dans Sculta (sculta/bastions), choisies sur planches ; ce qu'elles ne disent pas vient de l'acier."""
from recettes_acier_da import batir, garder
from sculta_pieces import forme


def court(k, p, s):
    """Les Terrasses : trois plateaux courbes aux lèvres minces."""
    garder(k, forme("bastions/terrasses", 0), 90)


def terrace(k, p, s):
    """Le Barrage : une voûte nervurée, bombée entre deux culées."""
    garder(k, forme("bastions/barrage", 0), 100)


def works(k, p, s):
    """Les Vagues : deux longues barres, une rue sinueuse."""
    batir(k, forme("bastions/vagues", 0), 85)


def vaults(k, p, s):
    """La Carapace : un front bombé sous un toit à grands pans."""
    batir(k, forme("bastions/carapace", 0), 95)


def deco(k, p, s):
    """L'Éventail : six lames soudées, de plus en plus basses."""
    batir(k, forme("bastions/eventail", 0), 900)


def twin(k, p, s):
    """Le Portique : deux fûts tenus par un linteau massif."""
    batir(k, forme("bastions/portique", 0), 700)


def fin(k, p, s):
    """La Défense : une seule corne qui s'effile en se courbant."""
    batir(k, forme("bastions/defense", 0), 800)


def arch(k, p, s):
    """Le Glissement : deux masses séparées par un joint en biais."""
    batir(k, forme("bastions/glissement", 0), 450)


def lantern_tower(k, p, s):
    """La Voile : un grand bord courbe gonflé contre un mât droit."""
    batir(k, forme("bastions/voile", 0), 550)


def strata(k, p, s):
    """La Citadelle : un rempart en talus serre six tours de hauteurs différentes."""
    batir(k, forme("bastions/citadelle", 0), 320)


def cascade(k, p, s):
    """La Porte : deux culées géantes, deux remparts qui s'abaissent."""
    batir(k, forme("bastions/porte", 0), 300)


def bloc1(k, p, s):
    """Les Éperons : une muraille à quatre lobes adossée à une barre."""
    batir(k, forme("bastions/eperons", 0), 90)


def bloc2(k, p, s):
    """Le Canyon : un bloc tranché par une rue droite en biais."""
    batir(k, forme("bastions/canyon", 0), 90)


def bloc3(k, p, s):
    """La Pente : un seul toit incliné, deux longs caniveaux."""
    batir(k, forme("bastions/pente", 0), 90)


def bloc4(k, p, s):
    """Le Bastion : une pointe d'étoile en talus, un donjon dans la cour."""
    batir(k, forme("bastions/etoile", 0), 100)


def bloc5(k, p, s):
    """Les Tambours : trois fûts larges emboîtés."""
    batir(k, forme("bastions/tambours", 0), 100)


def bloc6(k, p, s):
    """L'Équerre : une barre pliée autour d'un fût bas."""
    batir(k, forme("bastions/equerre", 0), 100)


def bloc7(k, p, s):
    """Le Fer à cheval : un U épais aux bouts ronds, une cour ouverte."""
    batir(k, forme("bastions/fer", 0), 85)


def bloc8(k, p, s):
    """La Dalle : un carré très arrondi, une lèvre, une rigole."""
    batir(k, forme("bastions/dalle", 0), 85)


def tour1(k, p, s):
    """Le Trône : un haut dossier bombé, un siège, deux accoudoirs."""
    batir(k, forme("bastions/trone", 0), 860)


def tour2(k, p, s):
    """Les Épaules : un corps bombé entre deux épaules rondes."""
    batir(k, forme("bastions/epaules", 0), 720)


def tour3(k, p, s):
    """Le Quart : un quart de cylindre fendu, un mât dans la fente."""
    batir(k, forme("bastions/quart", 0), 760)


def tour4(k, p, s):
    """La Rampe : un rempart qui monte en spirale autour du fût."""
    batir(k, forme("bastions/rampe", 0), 600)


def tour6(k, p, s):
    """L'Écorce : une coque ouverte, coupée en biais, sur un noyau nervuré."""
    batir(k, forme("bastions/ecorce", 0), 700)


def tour7(k, p, s):
    """Le Cintre : un mur en croissant qui serre un fût."""
    batir(k, forme("bastions/cintre", 0), 480)


def tour8(k, p, s):
    """La Fente : deux demi-fûts séparés par un trait de lumière."""
    batir(k, forme("bastions/fente", 0), 520)


def large1(k, p, s):
    """La Crête : un mur-tour en talus, la crête en longs créneaux."""
    batir(k, forme("bastions/crete", 0), 620)


def large2(k, p, s):
    """L'Amphithéâtre : neuf tours en demi-cercle autour d'une cour."""
    batir(k, forme("bastions/amphi", 0), 460)


def large3(k, p, s):
    """La Niche : une façade creusée d'une haute alcôve nervurée."""
    batir(k, forme("bastions/niche", 0), 820)


def large4(k, p, s):
    """Les Orgues : six fûts ronds soudés qui descendent en tournant."""
    batir(k, forme("bastions/orgues", 0), 1000)


def campanile(k, p, s):
    """La Proue : une étrave aiguë au toit incliné."""
    batir(k, forme("bastions/proue", 0), 380)


def ruche(k, p, s):
    """Le Grand Arc : un rempart courbe dont la crête plonge."""
    batir(k, forme("bastions/arc", 0), 290)


def tour11(k, p, s):
    """Les Écailles : trois boucliers en ogive, l'un derrière l'autre."""
    batir(k, forme("bastions/ecailles", 0), 940)


def tour13(k, p, s):
    """Le Contrefort : un fût tenu par deux voiles courbes."""
    batir(k, forme("bastions/contrefort", 0), 700)


def tour16(k, p, s):
    """Le Bouclier : deux coques bombées adossées à un dos plat."""
    batir(k, forme("bastions/bouclier", 0), 480)


def tour17(k, p, s):
    """Les Trois Étraves : trois longues coques côte à côte, proues décalées."""
    batir(k, forme("bastions/flotte", 0), 300)
