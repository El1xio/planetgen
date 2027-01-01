"""Ville d'acier, Monolithes : un seul volume aux pans coupés, la tête en cuvette, de fins mâts.
Formes taillées dans Sculta (sculta/monolithes), choisies sur planches ; ce qu'elles ne disent pas vient de l'acier."""
from recettes_acier_da import batir, mater
from sculta_pieces import forme


def court(k, p, s):
    """La Cuvette : un bloc plein, creusé d'un toit profond."""
    batir(k, mater(k, forme("monolithes/cuvette", 0), "toit"), 90)


def terrace(k, p, s):
    """Le Porche : une seule ouverture, haute comme la rue."""
    batir(k, mater(k, forme("monolithes/porche", 0), "toit"), 100)


def works(k, p, s):
    """La Cour : un anneau épais autour d'un vide, un angle ouvert."""
    batir(k, forme("monolithes/cour", 0), 85)


def vaults(k, p, s):
    """Les Trois Barres : trois dalles parallèles et deux tranchées."""
    batir(k, forme("monolithes/barres", 0), 95)


def deco(k, p, s):
    """L'Empennage : une aiguille, quatre voiles de pierre pour la tenir."""
    batir(k, mater(k, forme("monolithes/empennage", 0), "hampe"), 900)


def twin(k, p, s):
    """Le Biseau : la tête tranchée d'un seul coup oblique."""
    batir(k, mater(k, forme("monolithes/biseau", 0), "hampe"), 700)


def fin(k, p, s):
    """Le Grand Fût : un seul retrait, un corps bas au flanc, une saignée du pied à la tête."""
    batir(k, mater(k, forme("monolithes/aiguille", 0), "treillis"), 800)


def arch(k, p, s):
    """L'Équerre : deux dalles minces à angle droit, qui se resserrent en montant."""
    batir(k, mater(k, forme("monolithes/equerre", 0), "toit"), 450)


def lantern_tower(k, p, s):
    """Le Chas : une haute fenêtre traverse la tête de part en part."""
    batir(k, mater(k, forme("monolithes/chas", 0), "treillis"), 550)


def strata(k, p, s):
    """La Porte : une masse à l'échelle du quartier, percée de part en part."""
    batir(k, mater(k, forme("monolithes/porte", 0), "hampe"), 320)


def cascade(k, p, s):
    """L'Enceinte : un carré de murs, un obélisque au centre du vide."""
    batir(k, mater(k, forme("monolithes/enceinte", 0), "faisceau"), 300)


def bloc1(k, p, s):
    """L'Angle Abattu : un cube, un seul grand pan coupé."""
    batir(k, forme("monolithes/angle", 0), 90)


def bloc2(k, p, s):
    """Le Sillon : deux versants rentrés vers une rigole de lumière."""
    batir(k, forme("monolithes/sillon", 0), 90)


def bloc3(k, p, s):
    """Les Sheds : quatre dents de scie, leurs verrières au couchant."""
    batir(k, forme("monolithes/sheds", 0), 90)


def bloc4(k, p, s):
    """La Pente : un toit d'un seul plan, de la rue au faîte."""
    batir(k, mater(k, forme("monolithes/pente", 0), "toit"), 100)


def bloc5(k, p, s):
    """La Croix en Creux : un bloc, une croix de tranchées dans le toit."""
    batir(k, mater(k, forme("monolithes/croix", 0), "toit"), 100)


def bloc6(k, p, s):
    """Le Bloc Fendu : une masse à talus, ouverte par une faille en biais."""
    batir(k, mater(k, forme("monolithes/fendu", 0), "toit"), 100)


def bloc7(k, p, s):
    """Le Glacis : un toit à quatre pans, une entaille carrée au sommet."""
    batir(k, forme("monolithes/glacis", 0), 85)


def bloc8(k, p, s):
    """La Dalle : la plus sobre : une masse, une fente de jour."""
    batir(k, forme("monolithes/dalle", 0), 85)


def tour1(k, p, s):
    """La Fracture : un fût tranché en biais, et l'ombre dans la coupe."""
    batir(k, mater(k, forme("monolithes/fracture", 0), "hampe"), 860)


def tour3(k, p, s):
    """Le Diptyque : deux demi-monolithes et le vide entre eux."""
    batir(k, mater(k, forme("monolithes/diptyque", 0), "treillis"), 760)


def tour4(k, p, s):
    """La Béquille : un fût droit, étayé par un mur incliné."""
    batir(k, forme("monolithes/bequille", 0), 600)


def tour5(k, p, s):
    """Le Faisceau : quatre fûts serrés, chacun plus haut que le précédent."""
    batir(k, mater(k, forme("monolithes/faisceau", 0), "treillis"), 900)


def tour6(k, p, s):
    """L'Étrave : un plan en triangle, l'arête vers la rue."""
    batir(k, mater(k, forme("monolithes/etrave", 0), "hampe"), 700)


def tour7(k, p, s):
    """Le Pignon : deux versants raides, une arête fendue."""
    batir(k, mater(k, forme("monolithes/pignon", 0), "treillis"), 480)


def tour8(k, p, s):
    """La Voile : une dalle mince, l'épaule abattue d'un long pan."""
    batir(k, mater(k, forme("monolithes/voile", 0), "treillis"), 520)


def large1(k, p, s):
    """Le Donjon : trapu, quatre rainures d'angle, un toit pyramidal tranché net."""
    batir(k, mater(k, forme("monolithes/trapu", 0), "faisceau"), 620)


def large2(k, p, s):
    """Le Canyon : deux murs immenses, une rue au fond."""
    batir(k, mater(k, forme("monolithes/canyon", 0), "faisceau"), 460)


def large3(k, p, s):
    """Le Couvercle : une tête massive en cuvette, posée sur un joint creux."""
    batir(k, mater(k, forme("monolithes/couvercle", 0), "faisceau"), 820)


def large4(k, p, s):
    """Le Grand Panneau : une dalle nue, un seul rectangle en creux, une épaule."""
    batir(k, mater(k, forme("monolithes/panneau", 0), "faisceau"), 1000)


def campanile(k, p, s):
    """L'Obélisque : une aiguille effilée d'un trait, et son contrefort."""
    batir(k, mater(k, forme("monolithes/obelisque", 0), "toit"), 380)


def ruche(k, p, s):
    """Le Soc : une seule rampe, de la rue jusqu'au ciel."""
    batir(k, forme("monolithes/soc", 0), 290)


def palais(k, p, s):
    """Le Barrage : un mur à fruit, ses contreforts, une seule bouche."""
    batir(k, forme("monolithes/barrage", 0), 190)


def tour11(k, p, s):
    """L'Entaille : un seul coup de hache au flanc, à mi-hauteur."""
    batir(k, mater(k, forme("monolithes/entaille", 0), "treillis"), 940)


def tour13(k, p, s):
    """Le Coin : une hache debout : un flanc droit, une longue pente nervurée."""
    batir(k, mater(k, forme("monolithes/coin", 0), "hampe"), 700)


def tour14(k, p, s):
    """La Facette : carrée au pied, en losange à la tête : huit longs pans."""
    batir(k, mater(k, forme("monolithes/facette", 0), "faisceau"), 980)
