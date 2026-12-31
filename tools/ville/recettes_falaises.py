"""Ville d'acier, Falaises : des murs aveugles en grands créneaux, des toits pavés, un gris chaud.
Formes taillées dans Sculta (sculta/falaises), choisies sur planches ; ce qu'elles ne disent pas vient de l'acier."""
from recettes_acier_da import batir
from sculta_pieces import forme


def court(k, p, s):
    """Le Damier : deux carrés hauts, deux carrés bas."""
    batir(k, forme("falaises/damier", 0), 90)


def terrace(k, p, s):
    """L'Éventail : huit rayons partent d'un angle."""
    batir(k, forme("falaises/eventail", 0), 100)


def works(k, p, s):
    """La Rigole : une tranchée en biais, le pavage la suit."""
    batir(k, forme("falaises/rigole", 0), 85)


def vaults(k, p, s):
    """Le Peigne : huit barres coupées en biais."""
    batir(k, forme("falaises/peigne", 0), 95)


def deco(k, p, s):
    """L'Échelle : un mur percé de trois grands vides droits."""
    batir(k, forme("falaises/echelle", 0), 900)


def twin(k, p, s):
    """Le Coin : une seule pente du sol jusqu'au ciel."""
    batir(k, forme("falaises/coin", 0), 700)


def fin(k, p, s):
    """Les Étais : un mât massif tenu par des murs obliques."""
    batir(k, forme("falaises/etais", 0), 800)


def arch(k, p, s):
    """Le Moulinet : quatre murs tournent, chacun plus haut."""
    batir(k, forme("falaises/moulinet", 0), 450)


def lantern_tower(k, p, s):
    """L'Encoche : un grand V ouvre la tête en deux."""
    batir(k, forme("falaises/encoche", 0), 550)


def strata(k, p, s):
    """La Porte : deux piles et un toit pavé au-dessus du vide."""
    batir(k, forme("falaises/portique", 0), 320)


def cascade(k, p, s):
    """La Gorge : deux falaises s'emboîtent sans se toucher."""
    batir(k, forme("falaises/gorge", 0), 300)


def bloc1(k, p, s):
    """La Grande Courbe : l'angle mordu, le pavage suit la courbe."""
    batir(k, forme("falaises/courbe", 0), 90)


def bloc2(k, p, s):
    """L'Impluvium : quatre pentes vers un bassin carré."""
    batir(k, forme("falaises/impluvium", 0), 90)


def bloc3(k, p, s):
    """Le Chevron : des murs pliés en flèche."""
    batir(k, forme("falaises/chevron", 0), 90)


def bloc4(k, p, s):
    """Le Pupitre : un seul toit en pente, sept bandes."""
    batir(k, forme("falaises/pupitre", 0), 100)


def bloc5(k, p, s):
    """Les Bandes : le pavage se plie au bord et coule au sol."""
    batir(k, forme("falaises/bandes", 0), 100)


def bloc6(k, p, s):
    """La Cour : un vide carré où descend une rampe."""
    batir(k, forme("falaises/cour", 0), 100)


def bloc7(k, p, s):
    """La Halle : six toits en dents tournés vers le soleil."""
    batir(k, forme("falaises/halle", 0), 85)


def bloc8(k, p, s):
    """Le Carroyage : quatre quartiers séparés par deux tranchées droites."""
    batir(k, forme("falaises/carroyage", 0), 85)


def bloc9(k, p, s):
    """Le Pavé : un bloc nu, seize dalles, une manque."""
    batir(k, forme("falaises/pave", 0), 85)


def tour1(k, p, s):
    """La Vis : une rampe droite s'enroule et monte."""
    batir(k, forme("falaises/vis", 0), 860)


def tour3(k, p, s):
    """Le Livre : un mur bas, un mur haut, ouverts en angle."""
    batir(k, forme("falaises/livre", 0), 760)


def tour4(k, p, s):
    """La Glissée : une moitié a glissé le long de la faille."""
    batir(k, forme("falaises/faille", 0), 600)


def tour7(k, p, s):
    """La Volée : sept pans tournent et montent en arc."""
    batir(k, forme("falaises/hemicycle", 0), 480)


def tour8(k, p, s):
    """La Traverse : deux piles, deux ponts en pente."""
    batir(k, forme("falaises/traverse", 0), 520)


def large1(k, p, s):
    """Les Créneaux : le rempart file du pied jusqu'au ciel."""
    batir(k, forme("falaises/creneaux", 0), 620)


def large2(k, p, s):
    """La Montée : une rampe géante entre dans la falaise."""
    batir(k, forme("falaises/montee", 0), 460)


def large3(k, p, s):
    """L'Entaille : deux falaises fendues d'un seul trait."""
    batir(k, forme("falaises/entaille", 0), 820)


def large4(k, p, s):
    """La Paroi : un mur dressé derrière sa terrasse pavée."""
    batir(k, forme("falaises/paroi", 0), 1000)


def campanile(k, p, s):
    """Le Déversoir : le pied s'évase en une grande courbe."""
    batir(k, forme("falaises/deversoir", 0), 380)


def ruche(k, p, s):
    """Le Barrage : un mur courbe et ses contreforts en pente."""
    batir(k, forme("falaises/barrage", 0), 290)


def palais(k, p, s):
    """La Carrière : un angle taillé à vif, rampes au mur."""
    batir(k, forme("falaises/carriere", 0), 190)


def arene(k, p, s):
    """Le Plateau : bord crénelé, tranchée et grand arc."""
    batir(k, forme("falaises/plateau", 0), 95)


def tour11(k, p, s):
    """Les Trois Versants : trois murs, trois pentes au soleil."""
    batir(k, forme("falaises/versants", 0), 940)


def tour13(k, p, s):
    """Le Versant : la tête est un grand plan incliné."""
    batir(k, forme("falaises/versant", 0), 700)


def tour17(k, p, s):
    """L'Anse : une falaise creusée en cirque, un mur dressé."""
    batir(k, forme("falaises/anse", 0), 300)
