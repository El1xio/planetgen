"""Écuménopole à plancher : des Monolithes à leur vraie taille, du petit bâtiment de ruelle à la tour, posés sur un sol commun.
Formes taillées dans Sculta (sculta/plancher), choisies sur planches ; le mobilier et les vaisseaux viennent de l'acier."""
from kit import ENGINE, LAMP, ROOF, TRIM, UNDER
from recettes_acier import kept
from recettes_acier_da import OWN, WARM, corps, mater, peupler, poser_seul
from recettes_neon import STALL, TUBE, coded, laid
from recettes_verre import raw
from sculta_pieces import forme, pose


def court(k, p, s):
    """La Proue : un triangle à pans, l'étrave ouverte par le haut."""
    peupler(k, mater(k, forme("plancher/p_proue", 0), "toit"), 74.6, (4000, 620, 130))


def terrace(k, p, s):
    """L'Équerre : un L dont le toit monte d'un trait en tournant l'angle."""
    peupler(k, forme("plancher/p_equerre", 0), 53.49, (4000, 620, 200))


def works(k, p, s):
    """Le Trapèze : étroit et haut sur la rue, large et bas derrière."""
    peupler(k, forme("plancher/p_trapeze", 0), 52.1, (4000, 620, 130))


def vaults(k, p, s):
    """Le Carrefour : l'angle de rue abattu, dressé en fronton."""
    peupler(k, forme("plancher/p_carrefour", 0), 50.1, (4000, 620, 130))


def bloc1(k, p, s):
    """Le Genou : de ruelle : le mur nu derrière, la façade qui plie à mi-hauteur."""
    peupler(k, mater(k, forme("plancher/p_genou", 0), "toit"), 76.6, (4000, 620, 130))


def bloc2(k, p, s):
    """Le Pli : de ruelle : mince et haut, la façade pliée comme une feuille."""
    peupler(k, mater(k, forme("plancher/p_pli", 0), "toit"), 86.6, (4000, 620, 130))


def bloc3(k, p, s):
    """La Loge : de ruelle : un grand vide taillé dans l'angle, un bras qui descend."""
    peupler(k, forme("plancher/p_loge", 0), 48.6, (4000, 620, 260))


def bloc4(k, p, s):
    """Le Faîte : un carré dont le faîte court d'un angle à l'autre."""
    peupler(k, forme("plancher/p_faite", 0), 46.1, (4000, 620, 130))


def bloc5(k, p, s):
    """Les Quatre Pans : carré au sol, tourné d'un huitième au sommet."""
    peupler(k, mater(k, forme("plancher/p_pans", 0), "toit"), 81.6, (4000, 620, 130))


def bloc6(k, p, s):
    """Le Gousset : un fût mince, calé par une seule voile de pierre."""
    peupler(k, mater(k, forme("plancher/p_gousset", 0), "toit"), 84.6, (4000, 620, 200))


def bloc7(k, p, s):
    """Le Lingot : long et bas, les deux bouts couchés, le toit strié."""
    peupler(k, forme("plancher/p_lingot", 0), 17.1, (4000, 620, 260))


def bloc8(k, p, s):
    """La Grille : trapu, le toit ouvert sous des poutres en biais."""
    peupler(k, forme("plancher/p_grille", 0), 25.1, (4000, 620, 260))


def bloc9(k, p, s):
    """Le Fourreau : un fût qui sort d'une gaine tranchée de biais."""
    peupler(k, forme("plancher/p_fourreau", 0), 67.1, (4000, 620, 130))


def bloc10(k, p, s):
    """La Traversée : une barre basse, un haut mur qui la traverse."""
    peupler(k, forme("plancher/p_traversee", 0), 60.1, (4000, 620, 230))


def bloc11(k, p, s):
    """Les Cornes : une masse creusée en selle, deux pointes inégales."""
    peupler(k, mater(k, forme("plancher/p_cornes", 0), "toit"), 65.6, (4000, 620, 130))


def bloc12(k, p, s):
    """Les Redents : une longue façade pliée en dents, tournée vers le couchant."""
    peupler(k, forme("plancher/p_redents", 0), 30.1, (4000, 620, 190))


def bloc13(k, p, s):
    """Les Quatre Plis : un trapèze, une façade pliée en paravent."""
    peupler(k, forme("plancher/m_plis", 0), 92.1, (6500, 1100, 200))


def bloc14(k, p, s):
    """Le Chevron : deux ailes ouvertes sur la rue, qui montent vers l'arête."""
    peupler(k, forme("plancher/m_chevron", 0), 107.32, (6500, 1100, 200))


def bloc15(k, p, s):
    """L'Équerre : une aile haute, une aile basse, un angle ouvert sur la rue."""
    peupler(k, forme("plancher/m_equerre", 0), 118.1, (6500, 1100, 200))


def bloc16(k, p, s):
    """La Quille : un losange tronqué, une pointe qui plonge jusqu'à la rue."""
    peupler(k, forme("plancher/m_quille", 0), 98.1, (6500, 1100, 200))


def bloc17(k, p, s):
    """Le Berceau : deux têtes hautes et une vallée entre elles."""
    peupler(k, forme("plancher/m_berceau", 0), 108.1, (6500, 1100, 280))


def bloc18(k, p, s):
    """Le Faîte : une maison géante au faîte décalé, fendu d'un bout à l'autre."""
    peupler(k, forme("plancher/m_faite", 0), 100.1, (6500, 1100, 310))


def bloc19(k, p, s):
    """Le Peigne : quatre dents biseautées tenues par une échine."""
    peupler(k, forme("plancher/m_peigne", 0), 86.1, (6500, 1100, 200))


def bloc20(k, p, s):
    """Les Trois Losanges : un hexagone partagé en trois, trois hauteurs."""
    peupler(k, forme("plancher/m_trio", 0), 124.1, (6500, 1100, 200))


def bloc21(k, p, s):
    """La Croisée : un plan en croix, quatre bras inégaux coupés en biseau."""
    peupler(k, mater(k, forme("plancher/m_croisee", 0), "toit"), 148.6, (6500, 1100, 340))


def bloc22(k, p, s):
    """La Voile : un large pied qui se redresse en lame."""
    peupler(k, mater(k, forme("plancher/m_voile", 0), "toit"), 142.6, (6500, 1100, 200))


def bloc23(k, p, s):
    """Le Coup de Hache : une seule entaille dans l'arête, à mi-hauteur."""
    peupler(k, forme("plancher/m_hache", 0), 122.1, (6500, 1100, 200))


def bloc24(k, p, s):
    """La Baïonnette : une longue barre d'habitation, deux fois pliée."""
    peupler(k, forme("plancher/m_baionnette", 0), 91.1, (6500, 1100, 440))


def port1(k, p, s):
    """Le Taillé : carré au sol, carré tourné au ciel : huit grands triangles."""
    peupler(k, forme("plancher/m_taille", 0), 116.1, (6500, 1100, 200))


def port2(k, p, s):
    """La Forge : une halle presque aveugle et deux conduits en lame."""
    peupler(k, forme("plancher/m_forge", 0), 114.1, (6500, 1100, 400))


def cuves(k, p, s):
    """L'Îlot Pointu : un triangle, la proue plus haute que la poupe."""
    peupler(k, forme("plancher/m_ilot", 0), 96.01, (6500, 1100, 200))


def large1(k, p, s):
    """La Selle : une longue barre dont le dos se creuse entre deux cornes."""
    peupler(k, mater(k, forme("plancher/g_selle", 0), "faisceau"), 195.6, (9000, 1800, 420))


def large2(k, p, s):
    """Le Peigne : une longue échine, cinq étraves inégales, une ruelle entre deux."""
    peupler(k, mater(k, forme("plancher/g_peigne", 0), "toit"), 143.6, (9000, 1800, 420))


def large3(k, p, s):
    """Les Deux Dalles : deux dalles appuyées l'une sur l'autre, la première dépasse."""
    peupler(k, mater(k, forme("plancher/g_comble", 0), "toit"), 203.6, (9000, 1800, 420))


def large4(k, p, s):
    """La Spirale : un seul mur qui tourne autour d'un vide et monte sans s'arrêter."""
    peupler(k, mater(k, forme("plancher/g_spirale", 0), "treillis"), 203.6, (9000, 1800, 420))


def large5(k, p, s):
    """Les Trois Branches : trois rampes habitées montent vers un même noyau."""
    peupler(k, mater(k, forme("plancher/g_etoile", 0), "treillis"), 216.6, (9000, 1800, 420))


def large6(k, p, s):
    """Le Paravent : un mur mince plié cinq fois, qui monte d'un bout à l'autre."""
    peupler(k, mater(k, forme("plancher/g_paravent", 0), "hampe"), 181.68, (9000, 1800, 420))


def large7(k, p, s):
    """La Mâchoire : une masse ouverte d'un coup de coin, la ville dans la bouche."""
    peupler(k, mater(k, forme("plancher/g_machoire", 0), "faisceau"), 162.6, (9000, 1800, 420))


def deco(k, p, s):
    """La Fourche : la rainure monte du pied et finit par ouvrir la tour en deux."""
    peupler(k, mater(k, forme("plancher/g_fourche", 0), "hampe"), 345.6, (8000, 1600, 520))


def twin(k, p, s):
    """L'Alcôve : une niche haute comme la tour, la lumière au fond du pli."""
    peupler(k, mater(k, forme("plancher/g_alcove", 0), "faisceau"), 290.6, (8000, 1600, 560))


def fin(k, p, s):
    """Le Tremplin : une seule courbe brisée, du trottoir jusqu'à la tête."""
    peupler(k, mater(k, forme("plancher/g_tremplin", 0), "hampe"), 272.6, (8000, 1600, 540))


def arch(k, p, s):
    """Le Menhir : une pierre dressée, tranchée deux fois."""
    peupler(k, mater(k, forme("plancher/g_menhir", 0), "treillis"), 201.48, (8000, 1600, 380))


def needle(k, p, s):
    """Le Grand Fût : un seul retrait, un corps bas au flanc, une saignée du pied à la tête."""
    peupler(k, mater(k, forme("plancher/tr_aiguille", 0), "faisceau"), 959.4, (8000, 1600, 380))


def lantern_tower(k, p, s):
    """L'Obélisque : une aiguille effilée d'un trait, et son contrefort."""
    peupler(k, mater(k, forme("plancher/tr_obelisque", 0), "treillis"), 859.4, (8000, 1600, 480))


def strata(k, p, s):
    """Le Coin : une hache debout : un flanc droit, une longue pente nervurée."""
    peupler(k, mater(k, forme("plancher/tr_coin", 0), "faisceau"), 646.4, (8000, 1600, 380))


def cascade(k, p, s):
    """Le Couvercle : une tête massive en cuvette, posée sur un joint creux."""
    peupler(k, mater(k, forme("plancher/tr_couvercle", 0), "treillis"), 548.4, (8000, 1600, 520))


def tour1(k, p, s):
    """Le Grand Panneau : une dalle nue, un seul rectangle en creux, une épaule."""
    peupler(k, mater(k, forme("plancher/tr_panneau", 0), "hampe"), 694.4, (8000, 1600, 560))


def tour2(k, p, s):
    """Le Biseau : la tête tranchée d'un seul coup oblique."""
    peupler(k, mater(k, forme("plancher/tr_biseau", 0), "treillis"), 596.4, (8000, 1600, 380))


def tour3(k, p, s):
    """Le Diptyque : deux demi-monolithes et le vide entre eux."""
    peupler(k, mater(k, forme("plancher/tr_diptyque", 0), "hampe"), 811.4, (8000, 1600, 380))


def tour4(k, p, s):
    """La Porte : une masse à l'échelle du quartier, percée de part en part."""
    peupler(k, mater(k, forme("plancher/tr_porte", 0), "treillis"), 516.4, (8000, 1600, 560))


def tour5(k, p, s):
    """L'Étrave : un plan en triangle, l'arête vers la rue."""
    peupler(k, mater(k, forme("plancher/tr_etrave", 0), "faisceau"), 729.1, (8000, 1600, 380))


def tour6(k, p, s):
    """Le Faisceau : quatre fûts serrés, chacun plus haut que le précédent."""
    peupler(k, mater(k, forme("plancher/tr_faisceau", 0), "hampe"), 944.1, (8000, 1600, 560))


def tour7(k, p, s):
    """L'Équerre : deux dalles minces à angle droit, qui se resserrent en montant."""
    peupler(k, mater(k, forme("plancher/tr_equerre", 0), "hampe"), 790.1, (8000, 1600, 600))


def tour8(k, p, s):
    """Le Chas : une haute fenêtre traverse la tête de part en part."""
    peupler(k, mater(k, forme("plancher/tr_chas", 0), "hampe"), 774.1, (8000, 1600, 480))


def tour9(k, p, s):
    """La Voile : une dalle mince, l'épaule abattue d'un long pan."""
    peupler(k, mater(k, forme("plancher/tr_voile", 0), "faisceau"), 725.1, (8000, 1600, 380))


def tour10(k, p, s):
    """La Facette : carrée au pied, en losange à la tête : huit longs pans."""
    peupler(k, mater(k, forme("plancher/tr_facette", 0), "treillis"), 804.1, (8000, 1600, 380))


def tour11(k, p, s):
    """La Béquille : un fût droit, étayé par un mur incliné."""
    peupler(k, forme("plancher/tr_bequille", 0), 806.1, (8000, 1600, 560))


def tour12(k, p, s):
    """L'Entaille : un seul coup de hache au flanc, à mi-hauteur."""
    peupler(k, mater(k, forme("plancher/tr_entaille", 0), "treillis"), 743.6, (8000, 1600, 380))


def tour13(k, p, s):
    """Le Donjon : trapu, quatre rainures d'angle, un toit pyramidal tranché net."""
    peupler(k, mater(k, forme("plancher/tr_trapu", 0), "hampe"), 436.1, (8000, 1600, 520))


def tour14(k, p, s):
    """La Fracture : un fût tranché en biais, et l'ombre dans la coupe."""
    peupler(k, mater(k, forme("plancher/tr_fracture", 0), "faisceau"), 793.6, (8000, 1600, 380))


def tour15(k, p, s):
    """Le Pignon : deux versants raides, une arête fendue."""
    peupler(k, mater(k, forme("plancher/tr_pignon", 0), "faisceau"), 709.1, (8000, 1600, 380))


def tour16(k, p, s):
    """L'Empennage : une aiguille, quatre voiles de pierre pour la tenir."""
    peupler(k, mater(k, forme("plancher/tr_empennage", 0), "faisceau"), 958.1, (8000, 1600, 380))


def gradin1(k, p, s):
    """La Cuvette : un bloc plein, creusé d'un toit profond."""
    peupler(k, mater(k, forme("plancher/br_cuvette", 0), "toit"), 106.6, (6500, 1100, 480))


def gradin2(k, p, s):
    """Le Porche : une seule ouverture, haute comme la rue."""
    peupler(k, mater(k, forme("plancher/br_porche", 0), "toit"), 134.6, (6500, 1100, 290))


def gradin3(k, p, s):
    """La Pente : un toit d'un seul plan, de la rue au faîte."""
    peupler(k, mater(k, forme("plancher/br_pente", 0), "toit"), 132.6, (6500, 1100, 400))


def gradin4(k, p, s):
    """Le Bloc Fendu : une masse à talus, ouverte par une faille en biais."""
    peupler(k, mater(k, forme("plancher/br_fendu", 0), "toit"), 117.6, (6500, 1100, 370))


def gradin5(k, p, s):
    """La Dalle : la plus sobre : une masse, une fente de jour."""
    q = forme("plancher/br_dalle", 0)
    # (Ici « masse » n'est que la rive et le coffre du toit : la vraie masse s'appelle « corps ». Les deux sont unies.)
    toit, q["masse"] = q["masse"], q.pop("corps")
    with k.heap("add"):
        pose(k, toit, True)
    peupler(k, q, 59.6, (6500, 1100, 200))


def gradin6(k, p, s):
    """L'Angle Abattu : un cube, un seul grand pan coupé."""
    peupler(k, forme("plancher/br_angle", 0), 96.1, (6500, 1100, 200))


def parc(k, p, s):
    """Les Sheds : quatre dents de scie, leurs verrières au couchant."""
    peupler(k, forme("plancher/br_sheds", 0), 90.1, (6500, 1100, 200))


def parc2(k, p, s):
    """Le Glacis : un toit à quatre pans, une entaille carrée au sommet."""
    peupler(k, forme("plancher/br_glacis", 0), 70.1, (6500, 1100, 200))


def large8(k, p, s):
    """Le Barrage : un mur à fruit, ses contreforts, une seule bouche."""
    peupler(k, forme("plancher/br_barrage", 0), 236.1, (9000, 1800, 420))


def large9(k, p, s):
    """Le Canyon : deux murs immenses, une rue au fond."""
    peupler(k, mater(k, forme("plancher/br_canyon", 0), "treillis"), 420.1, (9000, 1800, 640))


def large10(k, p, s):
    """L'Enceinte : un carré de murs, un obélisque au centre du vide."""
    peupler(k, mater(k, forme("plancher/br_enceinte", 0), "hampe"), 400.1, (9000, 1800, 560))


def niveau_mur(k, p, s):
    poser_seul(k, forme("plancher/grille", k.lod), 33, False)


def niveau_marches(k, p, s):
    poser_seul(k, forme("plancher/escalier", k.lod), 31.2, False)


def niveau_assises(k, p, s):
    poser_seul(k, forme("plancher/lampe", k.lod), 7.6, False)


def socle1(k, p, s):
    peindre(k, forme("plancher/rue_foule1", k.lod))


def socle2(k, p, s):
    peindre(k, forme("plancher/rue_foule2", k.lod))


def sol_uni(k, c):
    k.cap = 90
    with k.heap("body"):
        k.box(-c, c, -c, c, -31.5, 90, UNDER, ROOF)


def dalle1(k, p, s):
    # (Tout uni : ses plaques, ses joints et ses caniveaux sont dessinés par le shader, `steel_paving`.)
    sol_uni(k, 80)


def dalle3(k, p, s):
    # (Tout uni : ses plaques, ses joints et ses caniveaux sont dessinés par le shader, `steel_paving`.)
    sol_uni(k, 20)


# ---- Les scènes de rue (sculta/plancher/rue_*, taillées par rue.py : voir out/ecumenopolis-plancher/source) ----

def peindre(k, q, corps_a=0):
    """Une scène, un objet par pièce : ceux d'acier, puis les peints, `peint_<code>_<n>`, dont la matière est dite par STREET_PAINTS
    (flora_city.rs). `corps_a` : où cacher le corps d'une scène qui flotte. Leur uv : des mètres depuis leur milieu et leur pied ; une image (codes 59 à 63) va d'un bord à l'autre."""
    acier = [x for n, x in q.items() if n.startswith("acier")]
    with k.heap("body"):
        # (Il faut un corps au générateur, même là où tout est peint.)
        k.box(-.1, .1, -.1, .1, corps_a, corps_a + .004, TRIM)
    with laid(k), kept(k):
        for x in acier:
            pose(k, x, True)
        for n, x in q.items():
            if n.startswith("acier"):
                continue
            code = int(n.split("_")[1])
            lo, hi = ([f(v[j] for v in x.v) for j in range(3)] for f in (min, max))
            mx, my = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
            f = []
            for c, _ in x.f:
                a, b, d = (x.v[i] for i in c)
                w = (b - a).cross(d - a)
                if 59 <= code < 64:
                    uv = [((x.v[i].x - lo[0]) / (hi[0] - lo[0]), (x.v[i].z - lo[2]) / (hi[2] - lo[2])) for i in c]
                elif code in (64, 65):
                    # (La face du dos se lit de son côté.)
                    uv = [((x.v[i].x - lo[0]) / (hi[0] - lo[0]) if w.y < 0 else (hi[0] - x.v[i].x) / (hi[0] - lo[0]), (x.v[i].z - lo[2]) / (hi[2] - lo[2])) for i in c]
                elif abs(w.z) > .7 * w.length:
                    uv = [(x.v[i].x - mx, x.v[i].y - my) for i in c]
                elif abs(w.x) > abs(w.y):
                    uv = [((x.v[i].y - my) * (1 if w.x > 0 else -1), x.v[i].z - lo[2]) for i in c]
                else:
                    uv = [((x.v[i].x - mx) * (1 if w.y < 0 else -1), x.v[i].z - lo[2]) for i in c]
                f.append((c, ENGINE, 1, coded(code, uv)))
            raw(k, [tuple(p) for p in x.v], f)


def kiosque(k, p, s):
    """Le café : son pavillon, sa vitrine (une vraie boutique du programme), sa terrasse."""
    peindre(k, forme("plancher/rue_cafe", k.lod))
    with laid(k), kept(k):
        raw(k, [(-6.2, .38, .42), (.1, .38, .42), (.1, .38, 3.12), (-6.2, .38, 3.12)], [((0, 1, 2, 3), ENGINE, 1, coded(STALL * 17 + 3, [(0, 0), (6.3, 0), (6.3, 2.7), (0, 2.7)]))])


def boutiques1(k, p, s):
    """Le panneau volant des avenues."""
    peindre(k, forme("plancher/rue_volant", k.lod), .38)


def boutiques2(k, p, s):
    peindre(k, forme("plancher/rue_livraison", k.lod))


def boutiques3(k, p, s):
    peindre(k, forme("plancher/rue_bornes", k.lod))


def bouche(k, p, s):
    peindre(k, forme("plancher/rue_ascenseur", k.lod))


def monument1(k, p, s):
    peindre(k, forme("plancher/rue_engins", k.lod))


def mobilier(k, p, s):
    peindre(k, forme("plancher/rue_banc", k.lod))


def monument2(k, p, s):
    peindre(k, forme("plancher/rue_chantier", k.lod))


def monument3(k, p, s):
    peindre(k, forme("plancher/rue_portique", k.lod))


def monument4(k, p, s):
    peindre(k, forme("plancher/rue_lame", k.lod))


# ---- Les plateformes qui flottent près des tours (sculta/plateforme_*) : sortes 89 à 92, à leur taille à elles (plancher_tailles.py) ----

def planer(k, q):
    """Une plateforme : sa masse, puis ce qui est posé dessus ; de moins près, sans ses petites choses, et de loin sans dessins."""
    de_pres, dessins = ("balises", "balises2", "rampes", "garde", "garde2", "malle", "borne"), ("cible", "bas", "haut", "fleche", "lueur")
    for v in (v for x in q.values() for v in x.v):
        # (Le programme étire vers le bas ce qui est sous zéro : les lampes de la quille n'y vont pas.)
        v.z += .11
    plein, *autres = corps(q["corps"])
    with k.heap("body"):
        pose(k, plein, True)
    with laid(k), kept(k):
        for x in autres:
            pose(k, x, True)
        for n, x in q.items():
            if n == "corps" or not k.near and n in de_pres or k.far and n in dessins:
                continue
            if not {m for _, m in x.f} & {ENGINE, LAMP}:
                pose(k, x, True)
                continue
            f = []
            for c, m in x.f:
                a, b, d = (x.v[i] for i in c)
                w = (b - a).cross(d - a).normalized()
                plat = abs(w.z) > .9
                f.append((c, ENGINE, 1, coded(TUBE * 17 + (OWN if m == ENGINE else WARM), [(v.x if plat else v.y * w.x - v.x * w.y, v.y if plat else v.z) for v in (x.v[i] for i in c)])))
            raw(k, [tuple(v) for v in x.v], f)


def plaque1(k, p, s):
    """Le Bec : une pointe lancée vers le vide, on roule de la pointe jusqu'à la tour."""
    q = forme("plateforme_bec", k.lod)
    for v in (v for x in q.values() for v in x.v):
        # (Au milieu de son carré.)
        v.y += 2.5
    planer(k, q)


def plaque2(k, p, s):
    """La Lame pliée : une seule pièce, deux postes à deux hauteurs, un escalier de toute la largeur entre eux."""
    planer(k, forme("plateforme_lame", k.lod))


def plaque3(k, p, s):
    """La Dague : un menhir à l'envers, un poste pour un seul appareil."""
    planer(k, forme("plateforme_dague", k.lod))


def plaque4(k, p, s):
    """Le Socle : une dalle épaisse à pans coupés, la quille en pointe de diamant."""
    planer(k, forme("plateforme_socle", k.lod))


# ---- Les statues de la déesse Malitia (sculta/malitia, allégées par sculta/statues.py) : l'or, et la pierre sombre de leur socle ----

def dorer(k, q):
    peindre(k, {f"peint_{17 if x.f[0][1] == ENGINE else 47}_{i}": x for i, x in enumerate(q.values())})


def statue_sentinelle(k, p, s):
    """Colonne d'avenue, la lance plantée à son côté."""
    dorer(k, forme("plancher/statue_sentinelle", k.lod))


def statue_appel(k, p, s):
    """Les mains au ciel."""
    dorer(k, forme("plancher/statue_appel", k.lod))


def statue_linceul(k, p, s):
    """Adossée à sa dalle."""
    dorer(k, forme("plancher/statue_linceul", k.lod))
