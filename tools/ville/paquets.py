"""Les paquets que le programme embarque : un fichier par style et par famille de bâtiments, compressés sans perte.
Bibliothèque standard seulement. `packed` et `found` (flora_city.rs) les relisent.

"VIL2", le nombre de maillages, puis chacun : ses 32 octets d'en-tête comme l'atelier les écrit (numéro, niveau + 256 x style,
coins, indices, uv), la longueur de ce qui suit, et un flux zlib. Dedans, les coins sont dans l'ordre où les triangles les
prennent, et tout est rangé par colonne pour que les octets qui se ressemblent se suivent :
- x, y, z, u, v : l'écart au coin d'avant, en zigzag ; les octets bas des cinq colonnes, puis leurs octets hauts ;
- normale (2), matière, lumière : tels quels, une colonne après l'autre ;
- indices : l'écart au premier coin pas encore vu (0 : c'est lui), sur trois octets, tous les bas d'abord.
À la lecture les coins sont remis dans l'ordre de leurs octets, celui de l'atelier : le maillage revient tel quel.
"VIL1", l'ancien format, est la même suite de maillages tels que l'atelier les écrit ; il se lit toujours."""
import os
import struct
import zlib
from array import array
from itertools import accumulate

from sortes import FAMILLES, SORTES, famille

COIN = 14


def noms(style):
    """famille -> nom de son fichier."""
    return {f: f"ville-{style}-{f}.bin" for f in FAMILLES}


def serrer(maillage):
    """Un maillage de l'atelier, comme il est dans un paquet VIL2."""
    coins, indices = struct.unpack_from("<2I", maillage, 8)
    milieu, large = 32 + coins * COIN, 2 if coins < 65536 else 4
    if coins >= 1 << 24:
        raise ValueError(f"{coins} coins : trop pour trois octets")
    lus = memoryview(maillage)[milieu: milieu + indices * large].cast("H" if large == 2 else "I")
    rang, ordre, ecarts = [-1] * coins, [], array("I")
    for i in lus:
        r = rang[i]
        if r < 0:
            ecarts.append(0)
            rang[i] = len(ordre)
            ordre.append(i)
        else:
            ecarts.append(len(ordre) - r)
    # (Les coins d'aucun triangle restent, à la fin.)
    ordre += [i for i, r in enumerate(rang) if r < 0]
    corps = maillage[32:milieu]
    bas, haut = [], []
    for k in range(0, 10, 2):
        col = bytearray(2 * coins)
        col[0::2], col[1::2] = corps[k::COIN], corps[k + 1::COIN]
        col, avant, zigzag = memoryview(col).cast("H"), 0, array("H")
        for i in ordre:
            x = col[i]
            d = (x - avant) & 0xFFFF
            zigzag.append((d << 1 & 0xFFFF) ^ (0xFFFF if d & 0x8000 else 0))
            avant = x
        o = zigzag.tobytes()
        bas.append(o[0::2])
        haut.append(o[1::2])
    reste = [bytes(map(corps[k::COIN].__getitem__, ordre)) for k in range(10, COIN)]
    o = ecarts.tobytes()
    flux = zlib.compress(b"".join(bas + haut + reste + [o[k::4] for k in range(3)]), 9)
    return maillage[:32] + struct.pack("<I", len(flux)) + flux


def desserrer(morceau):
    """L'inverse : le maillage tel que l'atelier l'écrit, octet pour octet."""
    coins, indices = struct.unpack_from("<2I", morceau, 8)
    o = zlib.decompress(morceau[36:])
    if len(o) != coins * COIN + indices * 3:
        raise ValueError("maillage abîmé")
    corps = bytearray(coins * COIN)
    for k in range(5):
        z = bytearray(2 * coins)
        z[0::2], z[1::2] = o[k * coins: (k + 1) * coins], o[(k + 5) * coins: (k + 6) * coins]
        col = array("H", accumulate(((x >> 1) ^ (0xFFFF if x & 1 else 0) for x in memoryview(z).cast("H")), lambda a, b: (a + b) & 0xFFFF)).tobytes()
        corps[2 * k::COIN], corps[2 * k + 1::COIN] = col[0::2], col[1::2]
    for k in range(10, COIN):
        corps[k::COIN] = o[k * coins: (k + 1) * coins]
    e = bytearray(4 * indices)
    for k in range(3):
        e[k::4] = o[coins * COIN + k * indices: coins * COIN + (k + 1) * indices]
    corps = bytes(corps)
    tries = sorted((corps[k * COIN: (k + 1) * COIN], k) for k in range(coins))
    rang = [0] * coins
    for r, (_, k) in enumerate(tries):
        rang[k] = r
    vus, sortie = 0, array("H" if coins < 65536 else "I")
    for x in memoryview(e).cast("I"):
        sortie.append(rang[vus - x])
        vus += not x
    corps = b"".join(c for c, _ in tries) + sortie.tobytes()
    return morceau[:32] + corps + b"\0" * (-len(corps) % 4)


def morceaux(octets):
    """Les maillages d'un paquet VIL2, encore serrés."""
    at = 8
    for _ in range(struct.unpack_from("<I", octets, 4)[0]):
        fin = at + 36 + struct.unpack_from("<I", octets, at + 32)[0]
        yield octets[at:fin]
        at = fin


def lire(dossier, style):
    """numéro -> ses maillages serrés, de près à loin, de tous les fichiers d'un style."""
    out = {}
    for nom in noms(style).values():
        ou = os.path.join(dossier, nom)
        if os.path.exists(ou):
            with open(ou, "rb") as f:
                for m in morceaux(f.read()):
                    out.setdefault(struct.unpack_from("<I", m)[0], []).append(m)
    return out


def ecrire(dossier, style, faits):
    """L'inverse de `lire`. Ne touche qu'aux fichiers qui changent : Git garde une copie de chaque version."""
    changes = []
    for f, nom in noms(style).items():
        m = [m for n, s in SORTES.items() if famille(n) == f for m in faits.get(s["numero"], [])]
        octets, ou = b"VIL2" + struct.pack("<I", len(m)) + b"".join(m), os.path.join(dossier, nom)
        if os.path.exists(ou):
            with open(ou, "rb") as g:
                if g.read() == octets:
                    continue
        with open(ou + ".tmp", "wb") as g:
            g.write(octets)
        os.replace(ou + ".tmp", ou)
        changes.append(nom)
    return changes
