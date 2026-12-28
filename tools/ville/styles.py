"""The styles of the city worlds: what the words of grammaire.py are to be said with. A kind (sortes.py) says
what is built, a style says how. The first is the city's own: great masses split by a bronze cleft, slabs slid
over one another, ribs that leave the wall. Its number goes with each mesh into ville.bin."""
from kit import BANDS, PIERS, PLATES, STONE, TRIM
import style_aile, style_beton, style_serre  # proposals, with their own recipes; pictures: etalage.py

STYLES = {
    "faille": dict(
        numero=0,
        mur=STONE,  # the great masses
        fonds=(BANDS, PIERS),  # what is behind their hollows: low, high
        caissons=(BANDS, BANDS, PLATES),  # boxes hung on them
        metal=TRIM,  # ribs, spans, linings
        panneaux=("slots", "loft", "grid", "oriel", "screen", "cleft"),  # fillings of the sides of blocks
        pilier=(2.5, 2.4),  # between them: width, how far it stands out
        nervures=2,  # to a side, those that go on over the roof
        cannelure=(0.54, 0.26),  # grooves of towers: share of their pitch, depth in pitches
        crete=1.0,  # how high piers rise over the roofs
        biseau=0.12,  # planed corners, in pitches
        # What stands on roofs, up to which share of the lots: slabs, sheds, fans, louvres, halls, ducts, tanks.
        toits=(0.24, 0.42, 0.52, 0.68, 0.80, 0.90, 1.0),
        lampes=1.0,  # share of the clefts that are lit
    ),
    "beton": style_beton.TABLE,
    "aile": style_aile.TABLE,
    "serre": style_serre.TABLE,
    "neon": dict(numero=2, mur=PLATES, fonds=(BANDS, PIERS), caissons=(BANDS, PLATES), metal=TRIM, panneaux=("slots",), pilier=(2.5, 2.4), nervures=0, cannelure=(0.54, 0.26), crete=1.0, biseau=0.12, toits=(0.24, 0.42, 0.52, 0.68, 0.80, 0.90, 1.0), lampes=1.0, tons={30: (.20, .19, .185), 31: (.13, .16, .17), 32: (.30, .24, .19), 33: (.12, .12, .13), 34: (.11, .10, .11), 35: (.10, .10, .108), 36: (.36, .15, .07), 37: (.06, .062, .07), 40: (.08, .22, .23)}),  # recettes_neon.py says all its kinds itself
    "consortium": dict(numero=3, mur=STONE, fonds=(BANDS, PIERS), caissons=(BANDS, PLATES), metal=TRIM, panneaux=("slots",), pilier=(2.5, 2.4), nervures=0, cannelure=(0.54, 0.26), crete=1.0, biseau=0.12, toits=(0.24, 0.42, 0.52, 0.68, 0.80, 0.90, 1.0), lampes=1.0, tons={30: (.07, .066, .062), 31: (.135, .128, .122), 32: (.30, .285, .262), 33: (.12, .114, .108), 34: (.09, .085, .08), 35: (.42, .13, .07), 36: (.66, .31, .022), 37: (.07, .062, .055), 40: (.34, .33, .31)}),  # recettes_consortium.py says all its kinds itself
}
