"""Ville d'acier, Articulées : deux corps tenus par un cou creux ou pincés à la taille, de grandes lames qui se plient.
Formes taillées dans Sculta (sculta/articulees), choisies sur planches ; ce qu'elles ne disent pas vient de l'acier."""
from recettes_acier_da import batir, garder
from sculta_pieces import forme


def court(k, p, s):
    """L'Étau : une table épaisse, un joint creux, une masse en biais dessus."""
    batir(k, forme("articulees/etau", 0), 90)


def terrace(k, p, s):
    """La Cour inclinée : un bloc ouvert par une rampe géante, une lame au fond."""
    batir(k, forme("articulees/cour", 0), 100)


def works(k, p, s):
    """La Césure : une masse nue, un seul plan oblique la sépare."""
    batir(k, forme("articulees/cesure", 0), 85)


def vaults(k, p, s):
    """Les Mâchoires : deux masses dépareillées, un joint brisé d'un cheveu."""
    batir(k, forme("articulees/machoires", 0), 95)


def deco(k, p, s):
    """Le Coude : la tour fait un pas de côté, ses nervures la suivent."""
    batir(k, forme("articulees/coude", 0), 900)


def twin(k, p, s):
    """Les Deux Dalles : deux dalles minces, trois agrafes à pans dans le vide."""
    batir(k, forme("articulees/jumeaux", 0), 700)


def fin(k, p, s):
    """Le Diapason : un seul pied, deux branches inégales."""
    batir(k, forme("articulees/diapason", 0), 800)


def arch(k, p, s):
    """La Capuche : la lame du dos se replie par-dessus la tête."""
    batir(k, forme("articulees/capuche", 0), 450)


def lantern_tower(k, p, s):
    """Le Trièdre : un pied en triangle, une tête en triangle retourné."""
    batir(k, forme("articulees/triedre", 0), 550)


def strata(k, p, s):
    """Le Joug : deux piles à lames portent une poutre ; un noyau la traverse."""
    batir(k, forme("articulees/joug", 0), 320)


def cascade(k, p, s):
    """La Clef : porte : deux masses penchées serrent une clef en coin."""
    batir(k, forme("articulees/clef", 0), 300)


def bloc1(k, p, s):
    """La Queue d'aronde : un corps haut entre en coin dans un corps bas."""
    batir(k, forme("articulees/aronde", 0), 90)


def bloc2(k, p, s):
    """La Quille : la façade s'ouvre en sous-face le long de la rue."""
    batir(k, forme("articulees/quille", 0), 90)


def bloc3(k, p, s):
    """Les Contreforts : cinq étais montent d'un seul côté, chacun plus haut."""
    batir(k, forme("articulees/contreforts", 0), 90)


def bloc4(k, p, s):
    """Le Dos : deux pentes inégales, un pli creux du sol au faîte."""
    batir(k, forme("articulees/dos", 0), 100)


def bloc5(k, p, s):
    """La Vallée : tout le toit plonge en V vers une rigole."""
    batir(k, forme("articulees/gouttiere", 0), 100)


def bloc6(k, p, s):
    """L'Agrafe : une grande agrafe à pans enjambe un bloc bas."""
    batir(k, forme("articulees/agrafe", 0), 100)


def bloc7(k, p, s):
    """La Tranchée : une rue creuse coude à 45° entre deux masses nues."""
    batir(k, forme("articulees/tranchee", 0), 85)


def bloc8(k, p, s):
    """Le Peigne : cinq lames traversent le bloc de part en part."""
    batir(k, forme("articulees/traverse", 0), 85)


def bloc9(k, p, s):
    """Le Couvercle : le toit entier se soulève d'un coin sur une béquille."""
    batir(k, forme("articulees/couvercle", 0), 85)


def bloc10(k, p, s):
    """Le Tiroir : un plateau épais tiré hors du corps, sur un joint creux."""
    batir(k, forme("articulees/tiroir", 0), 95)


def bloc11(k, p, s):
    """La Claie : neuf lames montent la façade et se couchent sur le toit."""
    garder(k, forme("articulees/claie", 0), 95)


def bloc12(k, p, s):
    """Le Colimaçon : quatre pentes montent en tournant autour d'un joint en croix."""
    batir(k, forme("articulees/colimacon", 0), 95)


def tour1(k, p, s):
    """Les Quatre Piles : quatre piles plient, se rapprochent et portent un fût."""
    batir(k, forme("articulees/piles", 0), 860)


def tour2(k, p, s):
    """Le Cadre : un corps tenu en l'air dans un cadre ouvert."""
    batir(k, forme("articulees/cadre", 0), 720)


def tour3(k, p, s):
    """L'Assemblage : deux corps en L emboîtés comme deux poutres de charpente."""
    batir(k, forme("articulees/assemblage", 0), 760)


def tour4(k, p, s):
    """Le Cou : deux corps, un cou creux, sept lames arrêtées en biseau."""
    batir(k, forme("articulees/cou", 0), 600)


def tour5(k, p, s):
    """Le Fourreau : trois corps coulissent l'un dans l'autre, bouches en biais."""
    batir(k, forme("articulees/fourreau", 0), 900)


def tour6(k, p, s):
    """Les Entailles : deux entailles à 45° décalées, de part et d'autre d'une lame."""
    batir(k, forme("articulees/epaules", 0), 700)


def tour7(k, p, s):
    """La Taille : le corps se pince, revient ; un noyau plat file devant."""
    batir(k, forme("articulees/taille", 0), 480)


def tour8(k, p, s):
    """Les Lames pliées : six grandes lames plient l'une après l'autre."""
    batir(k, forme("articulees/lames", 0), 520)


def tour9(k, p, s):
    """La Béquille : une tour mince calée par une jambe inclinée géante."""
    batir(k, forme("articulees/bequille", 0), 360)


def tour10(k, p, s):
    """Le Haut Conseil : siège du pouvoir : deux pylônes taillés en V, une lame entre eux."""
    batir(k, forme("articulees/couronne", 0), 320)


def large1(k, p, s):
    """Le Manteau : une chape épaisse au bas en biais, des lames s'en échappent."""
    batir(k, forme("articulees/manteau", 0), 620)


def large2(k, p, s):
    """Le Paravent : trois grands pans pliés, tenus par deux charnières géantes."""
    batir(k, forme("articulees/paravent", 0), 460)


def large3(k, p, s):
    """Le Pivot : un corps tourné de biais sur le col d'un socle énorme."""
    batir(k, forme("articulees/pivot", 0), 820)


def large4(k, p, s):
    """Le Glissement : un joint en diagonale, la moitié haute a glissé."""
    batir(k, forme("articulees/glissement", 0), 1000)


def tour_port(k, p, s):
    """L'Enjambée : deux jambes se rejoignent dans un nœud et portent un seul corps."""
    batir(k, forme("articulees/enjambee", 0), 260)


def campanile(k, p, s):
    """La Croisée : un corps bas en long, un corps haut en travers."""
    batir(k, forme("articulees/croisee", 0), 380)


def ruche(k, p, s):
    """Le Livre : habitations : deux ailes ouvertes autour d'un dos, longues loggias."""
    batir(k, forme("articulees/livre", 0), 290)


def palais(k, p, s):
    """La Travée : pont : une moitié se pose sur le talon de l'autre."""
    batir(k, forme("articulees/travee", 0), 190)


def arene(k, p, s):
    """La Centrale : deux tours à taille pincée au-dessus d'une halle en dents."""
    batir(k, forme("articulees/centrale", 0), 95)


def tour11(k, p, s):
    """Les Lames d'angle : les lames tournent l'angle et montent en vis."""
    garder(k, forme("articulees/angle", 0), 940)


def tour12(k, p, s):
    """La Vigie : tour de port : un pied évasé, un cou fin, une tête à visière."""
    batir(k, forme("articulees/vigie", 0), 640)


def tour13(k, p, s):
    """La Gerbe : sept lames écartées au pied se serrent en montant."""
    batir(k, forme("articulees/gerbe", 0), 700)


def tour14(k, p, s):
    """Le Grand Biais : du large au mince, par une seule pente immense."""
    batir(k, forme("articulees/pli", 0), 980)


def tour15(k, p, s):
    """La Bague : cinq fûts se serrent dans une bague, puis s'écartent."""
    batir(k, forme("articulees/bague", 0), 420)


def tour16(k, p, s):
    """Le Grand Creux : un fût fendu jusqu'au ciel, fond incliné, noyau dedans."""
    batir(k, forme("articulees/niche", 0), 480)
