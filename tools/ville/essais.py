"""Essais du générateur, sans Blender et sans remplir la mémoire : python tools/ville/essais.py
La mesure de la mémoire est jouée d'avance ; un petit programme tient la place de Blender."""
import os
import struct
import subprocess
import sys
import tempfile
import time
import unittest

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import generer
import menage
import paquets
import silhouette

BATTEMENT = "import time,sys\nfor i in range(12):\n    open(sys.argv[1],'a').write(f'{time.time()}\\n'); time.sleep(0.25)"


def jouer(suite):
    """Rend l'une après l'autre les charges d'une liste, puis toujours la dernière."""
    reste = list(suite)
    return lambda *_: (time.sleep(0.05), reste.pop(0) if len(reste) > 1 else reste[0])[1]


def trois(nom):
    """Les trois niveaux d'un bâtiment d'un seul triangle."""
    return b"".join(struct.pack("<4I4f", generer.SORTES[nom]["numero"], n, 3, 3, 0, 0, 1, 1) + bytes(range(42)) + struct.pack("<3H", 0, 1, 2) for n in range(3))


class Essais(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.mkdtemp()
        self.garde = {n: getattr(menage, n) for n in ("memoire", "deja_bride")}
        menage.deja_bride = lambda: False
        menage.memoire = lambda: 10.0

    def tearDown(self):
        for n, v in self.garde.items():
            setattr(menage, n, v)

    def chemin(self, nom):
        return os.path.join(self.dossier, nom)

    def test_seuils_de_l_environnement(self):
        """95 et 85, sauf si l'environnement en dit d'autres."""
        code = "import menage; print(menage.PLEIN, menage.LIBRE)"
        base = {n: v for n, v in os.environ.items() if not n.startswith("VILLE_")}
        lire = lambda env: subprocess.run([sys.executable, "-B", "-c", code], cwd=ICI, env=env, capture_output=True, text=True).stdout.split()
        self.assertEqual(lire(base), ["95.0", "85.0"])
        self.assertEqual(lire({**base, "VILLE_PLEIN": "42", "VILLE_LIBRE": "31"}), ["42.0", "31.0"])

    def test_attend_la_place(self):
        """Au-dessus de 85 % on attend, même sous 95."""
        menage.memoire = jouer([90.0, 80.0])
        dodo, menage.time.sleep = menage.time.sleep, lambda s, d=time.sleep: d(min(s, 0.1))
        try:
            debut = time.time()
            menage.attendre_la_place()
        finally:
            menage.time.sleep = dodo
        self.assertGreater(time.time() - debut, 0.1)

    def test_continue_sous_95(self):
        """À 90 % ce qui est commencé va au bout."""
        menage.memoire = lambda: 90.0
        code, _, _ = menage.lancer([sys.executable, "-c", BATTEMENT, self.chemin("t")], self.chemin("journal"))
        self.assertEqual(code, 0)

    def test_memoire_pleine_arrete(self):
        """À 95 % : arrêté tout de suite, à refaire."""
        menage.memoire = jouer([10.0, 10.0, 95.0])
        code, secondes, _ = menage.lancer([sys.executable, "-c", BATTEMENT, self.chemin("t")], self.chemin("journal"))
        self.assertIsNone(code)
        self.assertLess(secondes, 2.5)

    def faux_blender(self, corps):
        """Un programme qui reçoit la tâche comme Blender, et n'en fait que des fichiers."""
        with open(self.chemin("faux.py"), "w", encoding="utf-8") as f:
            f.write(f"import json,os,sys,time\nsys.dont_write_bytecode=True; sys.path.insert(0,{ICI!r})\nfrom essais import trois\nj=json.loads(sys.argv[sys.argv.index('--')+1])\n" + corps)
        generer.commande = lambda travail: [sys.executable, self.chemin("faux.py"), "--", generer.json.dumps(travail)]
        generer.RESERVE, generer.PAQUETS = self.chemin("reserve"), self.chemin("paquets")

    def lancer_tout(self, *options):
        sys.argv = ["generer.py", *options]
        generer.main()

    FAIT = "open(j['sortie']+'.tmp','wb').write(trois(j['nom'])); os.replace(j['sortie']+'.tmp',j['sortie']); open(os.path.dirname(j['sortie'])+'/../faits','a').write(j['nom']+' ')\n"

    def test_refait_apres_memoire_pleine(self):
        """Arrêté faute de mémoire, il attend, recommence le même bâtiment et le finit."""
        self.faux_blender("time.sleep(1.6)\n" + self.FAIT)
        menage.memoire = jouer([10.0, 10.0, 96.0, 90.0, 10.0])
        self.lancer_tout("mast")
        with open(self.chemin("faits")) as f:
            self.assertEqual(f.read().split(), ["mast"])

    def test_reprend_apres_interruption(self):
        """Interrompu au deuxième, il ne refait pas le premier ; ce qui était à moitié écrit ne compte pas."""
        self.faux_blender("if j['nom']=='rail' and not os.path.exists(j['sortie']+'.tmp'):\n    open(j['sortie']+'.tmp','wb').write(b'x'); sys.exit(3)\n" + self.FAIT)
        with self.assertRaises(SystemExit):
            self.lancer_tout("mast", "rail")
        self.lancer_tout("mast", "rail", "bridge")
        with open(self.chemin("faits")) as f:
            self.assertEqual(f.read().split(), ["mast", "rail", "bridge"])

    def test_un_fichier_par_style(self):
        """Chaque style a son fichier : en refaire un ne touche pas à celui de la ville."""
        self.faux_blender(self.FAIT)
        self.lancer_tout("mast")
        self.lancer_tout("rail", "--style", "beton")
        self.assertEqual(sorted(os.listdir(self.chemin("paquets"))), sorted(n for s in ("beton", "faille") for n in paquets.noms(s).values()))
        for style, nom in (("faille", "mast"), ("beton", "rail")):
            with open(self.chemin(f"paquets/ville-{style}-petits.bin"), "rb") as f:
                self.assertEqual(b"".join(m for *_, m in silhouette.maillages(f.read())), trois(nom))

    def test_une_famille_a_la_fois(self):
        """Un mégabloc de plus ne récrit que le fichier des mégablocs ; ce qui n'est plus dans la réserve reste."""
        self.faux_blender(self.FAIT)
        self.lancer_tout("mast", "court")
        generer.RESERVE = self.chemin("autre")
        date = lambda: {n: os.stat(self.chemin(f"paquets/{n}")).st_mtime_ns for n in paquets.noms("faille").values()}
        avant = date()
        time.sleep(0.05)
        self.lancer_tout("bloc1")
        apres = date()
        self.assertEqual([n for n in avant if avant[n] != apres[n]], ["ville-faille-blocs.bin"])
        self.assertEqual(sorted(paquets.lire(self.chemin("paquets"), "faille")), [0, 16, 24])

    def test_serre_sans_perte(self):
        """Serré puis desserré, un maillage revient octet pour octet, petit ou grand."""
        import random
        d = random.Random(1)
        for coins in (3, 500, 70000):
            corps = b"".join(sorted(d.randbytes(14) for _ in range(coins)))
            i = [d.randrange(coins) for _ in range(3 * coins)]
            m = struct.pack("<4I4f", 7, 1, coins, len(i), 0, 0, 1, 1) + corps + struct.pack(f"<{len(i)}{'H' if coins < 65536 else 'I'}", *i)
            m += b"\0" * (-len(m) % 4)
            self.assertTrue(paquets.desserrer(paquets.serrer(m)) == m, coins)

    def test_tue_avec_son_parent(self):
        """Le générateur tué, son Blender ne lui survit pas."""
        code = f"import sys; sys.dont_write_bytecode=True; sys.path.insert(0, {ICI!r}); import menage; menage.lancer([sys.executable, '-c', {BATTEMENT!r}, {self.chemin('t')!r}], {self.chemin('journal')!r})"
        p = subprocess.Popen([sys.executable, "-c", code])
        while not os.path.exists(self.chemin("t")):
            time.sleep(0.05)
        p.kill()
        p.wait()
        time.sleep(0.5)
        with open(self.chemin("t")) as f:
            avant = len(f.readlines())
        time.sleep(0.8)
        with open(self.chemin("t")) as f:
            self.assertEqual(len(f.readlines()), avant)


    def test_large_en_bas_fine_en_haut(self):
        """Une tour qui s'évase est refusée ; une qui s'affine, avec corniche et collier, est gardée."""
        def tour(*etages):
            p, t = [], []
            for w, z0, z1 in etages:
                n = len(p)
                p += [(x * w / 2, y * w / 2, z) for z in (z0, z1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                t += [q for i in range(4) for q in ((n + i, n + (i + 1) % 4, n + 4 + i), (n + (i + 1) % 4, n + 4 + (i + 1) % 4, n + 4 + i))]
            return silhouette.largeurs(p, t, 100.0)
        bonne, evasee = tour((40, -30, 30), (30, 30, 70), (44, 50, 51), (18, 70, 100)), tour((30, -30, 50), (44, 50, 100))
        self.assertEqual(silhouette.reproches(True, [bonne] * 3), [])
        self.assertEqual(len(silhouette.reproches(True, [evasee] * 3)), 1)
        self.assertEqual(silhouette.reproches(False, [evasee] * 3), [])
        # (De loin il n'en reste qu'un bâton.)
        self.assertEqual(len(silhouette.reproches(True, [bonne, bonne, tour((8, -30, 100))])), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
