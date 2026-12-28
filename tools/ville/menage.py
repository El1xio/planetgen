"""Ne pas étouffer le PC (Windows) : attendre qu'il y ait de la mémoire, passer après les autres programmes,
s'arrêter si elle vient à manquer. Bibliothèque standard seulement."""
import ctypes as C
import os
import subprocess
import time
from ctypes import wintypes as W

# % de la mémoire du PC : s'arrêter, reprendre.
PLEIN, LIBRE = float(os.environ.get("VILLE_PLEIN", 95)), float(os.environ.get("VILLE_LIBRE", 85))
GO = 3  # de mémoire au plus, pour un bâtiment

if os.name == "nt":
    k, nt, ps = C.WinDLL("kernel32", use_last_error=True), C.WinDLL("ntdll"), C.WinDLL("psapi")
    k.CreateJobObjectW.restype = W.HANDLE
    k.SetInformationJobObject.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD]
    k.QueryInformationJobObject.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD, C.c_void_p]
    k.AssignProcessToJobObject.argtypes = [W.HANDLE, W.HANDLE]
    k.CloseHandle.argtypes = [W.HANDLE]
    nt.NtResumeProcess.argtypes = [W.HANDLE]


class Mem(C.Structure):
    _fields_ = [("n", W.DWORD), ("load", W.DWORD)] + [(x, C.c_ulonglong) for x in "abcdefg"]


class Limites(C.Structure):
    _fields_ = [("t1", C.c_longlong), ("t2", C.c_longlong), ("flags", W.DWORD), ("lo", C.c_size_t), ("hi", C.c_size_t), ("actifs", W.DWORD), ("affinite", C.c_size_t),
                ("priorite", W.DWORD), ("ordre", W.DWORD), ("io", C.c_ulonglong * 6), ("pm", C.c_size_t), ("jm", C.c_size_t), ("ppm", C.c_size_t), ("pjm", C.c_size_t)]


class Taux(C.Structure):
    _fields_ = [("flags", W.DWORD), ("taux", W.DWORD)]


def memoire():
    m = Mem()
    m.n = C.sizeof(m)
    k.GlobalMemoryStatusEx(C.byref(m))
    return float(m.load)


def deja_bride():
    """Quelqu'un (calme.py) tient déjà ce programme : c'est à lui d'attendre et d'arrêter, pas à nous."""
    if os.name != "nt":
        return True
    r = Taux()
    return bool(k.QueryInformationJobObject(None, 15, C.byref(r), C.sizeof(r), None)) and bool(r.flags & 1)


def attendre_la_place():
    dit = False
    while memoire() > LIBRE:
        if not dit:
            print("  la mémoire du PC est pleine : j'attends qu'il y ait de la place...", flush=True)
            dit = True
        time.sleep(5)


def une_place(dossier):
    """Une des places du PC (VILLE_PLACES, 2) : plusieurs générateurs lancés à la fois attendent leur tour. À
    refermer après ; un programme qui finit rend la sienne."""
    if os.name != "nt":
        return open(os.devnull)
    import msvcrt
    while True:
        for n in range(int(os.environ.get("VILLE_PLACES", 2))):
            f = open(os.path.join(dossier, f"place-{n}.lock"), "a+")
            try:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                return f
            except OSError:
                f.close()
        time.sleep(1)


def lancer(cmd, journal):
    """Une commande, quand une place est libre."""
    with une_place(os.path.dirname(journal)):
        return lancer_(cmd, journal)


def lancer_(cmd, journal):
    """Lance une commande, derrière les autres programmes ; rend (code, secondes, pic de mémoire en Mo), ou
    un code None s'il a fallu l'arrêter faute de mémoire : à refaire."""
    seul, debut = not deja_bride(), time.time()
    with open(journal, "w", encoding="utf-8", errors="replace") as f:
        if os.name != "nt":
            return subprocess.call(["nice", "-n", "10", *cmd], stdout=f, stderr=subprocess.STDOUT), time.time() - debut, 0
        # (Dans un lot qui finit avec nous : rien ne nous survit. Démarré en suspens, pour y être dès le début.)
        travail = k.CreateJobObjectW(None, None)
        l = Limites()
        l.flags, l.priorite, l.jm = 0x20 | 0x200 | 0x2000, 0x4000, GO << 30
        k.SetInformationJobObject(travail, 9, C.byref(l), C.sizeof(l))
        p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, creationflags=0x4 | 0x4000 | 0x08000000)
        h = W.HANDLE(int(p._handle))
        k.AssignProcessToJobObject(travail, h)
        nt.NtResumeProcess(h)
        plein = False
        while p.poll() is None:
            if seul and memoire() >= PLEIN:
                plein = True
                p.kill()
                p.wait()
            time.sleep(0.3)
        q = Limites()
        k.QueryInformationJobObject(travail, 9, C.byref(q), C.sizeof(q), None)
        k.CloseHandle(travail)
        return None if plein else p.returncode, time.time() - debut, q.pjm / 2**20
