# -*- coding: utf-8 -*-
"""
Sturmfrei – Flur.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).
"""
import math

from mathutils import Vector

import modelle_lebewesen
from bau import R, T, material, modell, rechteck, ring, rund_rechteck
from modelle_lebewesen import schlauch
from modelle_tueren import rechteck_pfad

HAKEN_X = (-0.36, -0.18, 0.0, 0.18, 0.36)        # Haken der Garderobe; die Jacke passt auf jeden davon


# ------------------------------------------------------------------------------
# Garderobe und Jacke
# ------------------------------------------------------------------------------


@modell("garderobe_wand")
def garderobe_wand(m):
    holz = material("holz", "eiche")
    messing = material("metall", "messing")
    m.quader((-0.45, -0.022, 1.60), (0.45, 0.0, 1.70), holz, fase=0.004, ohne="+y")
    for x in (-0.425, 0.425):
        m.dreh([(0.0055, 0.0), (0.0055, 0.001), (0.0, 0.0025)], 8, messing, M=T(x, -0.022, 1.65) @ R(90, "X"))
    for x in HAKEN_X:
        # Rosette, Arm leicht steigend nach vorne, Spitze nach oben mit Kugel
        m.dreh([(0.013, 0.0), (0.013, 0.003), (0.009, 0.006), (0.0, 0.006)], 10, messing,
               M=T(x, -0.022, 1.668) @ R(90, "X"))
        m.rohr([(x, -0.025, 1.668), (x, -0.06, 1.672), (x, -0.09, 1.677), (x, -0.106, 1.685), (x, -0.113, 1.692)],
               0.0045, 8, messing)
        m.kugel((x, -0.1138, 1.6935), 0.0058, 8, 4, messing)


# Jacke: Querschnitt je Höhe (z, halbe Breite, Tiefe nach vorne, Y der Rückenkante). Unten liegt der Rücken an
# der Wand, oben hängt der Kragen vor der Hakenleiste.
_JACKE = [(0.88, 0.160, 0.082, 0.0), (0.93, 0.164, 0.088, 0.0), (1.10, 0.170, 0.096, 0.0),
          (1.30, 0.172, 0.100, 0.0), (1.44, 0.168, 0.096, 0.0), (1.50, 0.158, 0.088, 0.0),
          (1.545, 0.122, 0.076, -0.008), (1.575, 0.092, 0.062, -0.022), (1.59, 0.078, 0.050, -0.034)]


def _jacke_masse(z):
    for (za, wa, da, ya), (zb, wb, db, yb) in zip(_JACKE, _JACKE[1:]):
        if za - 1e-9 <= z <= zb + 1e-9:
            t = (z - za) / (zb - za)
            return wa + (wb - wa) * t, da + (db - da) * t, ya + (yb - ya) * t
    raise ValueError(z)


def _jacke_u(u, z, ab=0.0):
    """Punkt und Normale auf der Jacke: u = 0 hinten links … 0,5 vorne Mitte … 1 hinten rechts; ab nach außen."""
    w, d, yb = _jacke_masse(z)
    phi = math.pi * u
    c, s = math.cos(phi), math.sin(phi)
    x = -w * math.copysign(abs(c) ** (2.0 / 3.0), c)
    y = yb - d * abs(s) ** (2.0 / 3.0)
    return _mit_normale(x, y, z, w, d, yb, ab)


def _jacke_x(x, z, ab=0.0):
    """Wie _jacke_u, aber über X auf der Vorderseite."""
    w, d, yb = _jacke_masse(z)
    y = yb - d * max(0.0, 1.0 - abs(x / w) ** 3) ** (1.0 / 3.0)
    return _mit_normale(x, y, z, w, d, yb, ab)


def _mit_normale(x, y, z, w, d, yb, ab):
    nx = math.copysign((abs(x) / w) ** 2, x) / w
    ny = -((abs(y - yb) / d) ** 2) / d
    lg = math.hypot(nx, ny) or 1.0
    nx, ny = nx / lg, ny / lg
    return (x + ab * nx, y + ab * ny, z), (nx, ny, 0.0)


def _aufsatz(m, x0, x1, z0, z1, mat, aussen=0.004, innen=-0.002, n=4):
    """Aufgesetztes Stoffstück (Taschenklappe) auf der Jackenfront zwischen x0 … x1 und z0 … z1."""
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    pkt, nor = [], []
    for ab in (aussen, innen):
        for z in (z0, z1):
            for x in xs:
                p, nn = _jacke_x(x, z, ab)
                pkt.append(p)
                nor.append(nn)
    k = lambda a, b, i: (a * 2 + b) * n + i  # noqa: E731  a: außen/innen, b: unten/oben, i: Spalte
    fl = []
    for i in range(n - 1):
        fl.append(([k(0, 0, i), k(0, 0, i + 1), k(0, 1, i + 1), k(0, 1, i)], nor[k(0, 0, i)]))
        fl.append(([k(0, 1, i), k(0, 1, i + 1), k(1, 1, i + 1), k(1, 1, i)], (0, 0, 1)))
        fl.append(([k(0, 0, i), k(0, 0, i + 1), k(1, 0, i + 1), k(1, 0, i)], (0, 0, -1)))
    fl.append(([k(0, 0, 0), k(0, 1, 0), k(1, 1, 0), k(1, 0, 0)], (-1, 0, 0)))
    fl.append(([k(0, 0, n - 1), k(0, 1, n - 1), k(1, 1, n - 1), k(1, 0, n - 1)], (1, 0, 0)))
    modelle_lebewesen.netz_zu(m, pkt, fl, mat, glatt=40)


@modell("jacke_haengend")
def jacke_haengend(m):
    oliv = material("stoff", "#5b6b4e", "jacke_oliv")
    dunkel = material("stoff", "#33372f", "jacke_dunkel")
    N = 12
    zs = [r[0] for r in _JACKE]
    # Rumpf: vorne und an den Seiten geschlossen, hinten offen (Rückenkanten an der Wand bzw. vor der Leiste)
    pkt, fl, mats = [], [], []
    for z in zs:
        for i in range(N + 1):
            pkt.append(_jacke_u(i / N, z)[0])
    for j in range(len(zs) - 1):
        for i in range(N):
            idx = [j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i]
            nn = _jacke_u((i + 0.5) / N, (zs[j] + zs[j + 1]) / 2)[1]
            fl.append((idx, nn))
            mats.append(dunkel if j == 0 else oliv)                 # Bündchen unten
    # Futter am Saum: innen ein Streifen bis Z 0,93, unten die Saumkante
    b0 = len(pkt)
    for z in (0.88, 0.93):
        for i in range(N + 1):
            pkt.append(_jacke_u(i / N, z, -0.006)[0])
    for i in range(N):
        nn = _jacke_u((i + 0.5) / N, 0.9)[1]
        fl.append(([b0 + i, b0 + i + 1, b0 + N + 1 + i + 1, b0 + N + 1 + i], (-nn[0], -nn[1], 0.0)))
        fl.append(([i, i + 1, b0 + i + 1, b0 + i], (0, 0, -1)))
        mats += [dunkel, dunkel]
    modelle_lebewesen.netz_zu(m, pkt, fl, mats, glatt=45)
    # dunkle Innenseite: unten über dem Saum, oben im Halsausschnitt
    m.poly([_jacke_u(i / N, 0.93, -0.006)[0] for i in range(N + 1)], dunkel, (0, 0, -1))
    m.poly([_jacke_u(i / N, 1.59)[0] for i in range(N + 1)], dunkel, (0, 0, 1))
    # Kragen rundum (hinten vor der Hakenleiste), außen oliv, innen dunkel
    w, d, yb = _jacke_masse(1.59)
    pfad = [(p[0], p[1], 1.585) for p in (_jacke_u(i / N, 1.59)[0] for i in range(N + 1))]
    pfad += [(0.03, yb, 1.585), (-0.03, yb, 1.585)]
    m.sweep(pfad, [(-0.004, 0.0), (0.004, 0.0), (0.002, 0.045), (-0.006, 0.045)], oliv, normale=(0, 0, 1), zu=True,
            mats=[oliv, dunkel, oliv, oliv], glatt=50)
    # Aufhänger über dem Haken (Oberkante genau Z 1,68)
    m.sweep([(0, -0.040, 1.598), (0, -0.040, 1.655), (0, -0.0425, 1.6715), (0, -0.050, 1.6785),
             (0, -0.0575, 1.6715), (0, -0.060, 1.655), (0, -0.060, 1.625)],
            rechteck(-0.0015, -0.006, 0.0015, 0.006), dunkel, normale=(1, 0, 0), glatt=50)
    # Ärmel hängen seitlich vor dem Rumpf, unten dunkle Bündchen
    for sx in (-1, 1):
        schlauch(m, [(sx * 0.110, -0.046, 1.500), (sx * 0.150, -0.056, 1.455), (sx * 0.184, -0.072, 1.330),
                     (sx * 0.197, -0.088, 1.150), (sx * 0.197, -0.098, 1.010), (sx * 0.196, -0.101, 0.962)],
                 [0.034, 0.046, 0.050, 0.048, 0.046, 0.045], 8, oliv, deckel=(False, False), glatt=50)
        schlauch(m, [(sx * 0.196, -0.101, 0.966), (sx * 0.1955, -0.1025, 0.926)], [0.0455, 0.0455], 8, dunkel,
                 deckel=(False, True), glatt=50)
    # Taschenklappen
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.035, sx * 0.145))
        _aufsatz(m, x0, x1, 1.03, 1.075, dunkel)
    # Reißverschluss vorne in der Mitte bis über den Kragen, mit Zipper
    zip_z = [z for z in zs if z <= 1.575]
    vorne = [(z, _jacke_x(0.0, z)[0][1]) for z in zip_z]
    vorne += [(1.59, -0.034 - 0.050 - 0.0045), (1.63, -0.034 - 0.050 - 0.0065)]
    pkt, fl = [], []
    for z, y in vorne:
        pkt += [(-0.006, y + 0.001, z), (-0.006, y - 0.0035, z), (0.006, y - 0.0035, z), (0.006, y + 0.001, z)]
    for j in range(len(vorne) - 1):
        a, b = 4 * j, 4 * (j + 1)
        fl.append(([a + 1, a + 2, b + 2, b + 1], (0, -1, 0)))
        fl.append(([a, a + 1, b + 1, b], (-1, 0, 0)))
        fl.append(([a + 2, a + 3, b + 3, b + 2], (1, 0, 0)))
    modelle_lebewesen.netz_zu(m, pkt, fl, dunkel, glatt=None)
    yz = _jacke_x(0.0, 1.55)[0][1]
    m.quader((-0.005, yz - 0.0075, 1.528), (0.005, yz - 0.0045, 1.556), dunkel, ohne="+y")


# ------------------------------------------------------------------------------
# Schuhregal mit drei Paar Schuhen
# ------------------------------------------------------------------------------

# Leisten des Schuhs: Station t (0 Ferse … 1 Spitze), halbe Breite und Höhe relativ, offen = Einstieg
_SCHUH = [(0.00, 0.40, 0.76, False), (0.05, 0.62, 0.80, False), (0.10, 0.70, 0.80, True), (0.36, 0.82, 0.72, True),
          (0.48, 0.88, 0.86, False), (0.64, 0.98, 0.72, False), (0.80, 1.00, 0.56, False), (0.93, 0.80, 0.42, False)]
_SPANN = 4                                            # Abschnitt zwischen Station 4 und 5: Schnürung bzw. Riemen


def _schuh(m, M, L, B, H, sh, ober, sohle, innen, schnuer=None, band=None, baender=0, riemen=None, akzent=None):
    """Schuh mit der Spitze nach −Y, Ursprung unten in der Mitte. L Länge, B Breite, H Höhe an der Ferse (über dem
    Boden), sh Sohle. Der Einstieg ist eine Mulde bis zur Brandsohle (innen). schnuer: Material des Schnürfelds,
    band/baender: Material und Anzahl der Schnürsenkel, riemen: Material eines Klettriemens, akzent: Seitenstreifen."""
    ringe, info = [], []
    for t, hb, hh, offen in _SCHUH:
        y = L / 2 - t * L
        w = hb * B / 2
        h = max(hh * H, sh + 0.012)
        zs = sh + 0.5 * (h - sh)
        tr, tc = (0.62 * w, sh + 0.012) if offen else (0.45 * w, h + 0.004)
        ringe.append([(0.88 * w, y, 0.0), (w, y, sh), (0.97 * w, y, zs), (tr, y, h), (0.0, y, tc),
                      (-tr, y, h), (-0.97 * w, y, zs), (-w, y, sh), (-0.88 * w, y, 0.0)])
        info.append((y, w, h, offen))
    K = 9
    richt = {0: (1, 0, 0), 1: (1, 0, 0), 2: (1, 0, 0), 3: (0, 0, 1), 4: (0, 0, 1), 5: (-1, 0, 0), 6: (-1, 0, 0),
             7: (-1, 0, 0), 8: (0, 0, -1)}
    pkt = [p for r in ringe for p in r]
    fl, mats = [], []
    for j in range(len(ringe) - 1):
        mulde = info[j][3] or info[j + 1][3]
        for k in range(K):
            idx = [K * j + k, K * j + (k + 1) % K, K * (j + 1) + (k + 1) % K, K * (j + 1) + k]
            fl.append((idx, richt[k]))
            if k in (0, 7, 8):
                mats.append(sohle)
            elif k in (3, 4):
                mats.append(innen if mulde else (schnuer if (j == _SPANN and schnuer is not None) else ober))
            elif k in (1, 6) and akzent is not None and 3 <= j <= 5:
                mats.append(akzent)
            else:
                mats.append(ober)
    # Spitze und Ferse
    spitze = len(pkt)
    y_l, w_l, h_l, _ = info[-1]
    pkt.append((0.0, -L / 2, sh + 0.3 * (h_l - sh)))
    j = len(ringe) - 1
    for k in range(K):
        idx = [K * j + k, K * j + (k + 1) % K, spitze]
        mitte = sum((Vector(pkt[i]) for i in idx), Vector()) / 3
        fl.append((idx, tuple(mitte - Vector((0.0, y_l + 0.02, sh + 0.3 * (h_l - sh))))))
        mats.append(sohle if k in (0, 7, 8) else ober)
    fl.append((list(range(K)), (0, 1, 0)))
    mats.append(ober)
    with m.trafo(M):
        modelle_lebewesen.netz_zu(m, pkt, fl, mats, glatt=50)
        # Schnürsenkel oder Klettriemen quer über dem Spann
        (ya, wa, ha, _), (yb, wb, hb_, _) = info[_SPANN], info[_SPANN + 1]
        teile = [(s, band, 0.0065, 0.003, 0.40) for s in ((0.3, 0.7) if baender == 2 else (0.5,) if baender else ())]
        if riemen is not None:
            teile.append((0.5, riemen, 0.022, 0.004, 0.52))
        for s, mat, breit, dick, anteil in teile:
            y = ya + s * (yb - ya)
            w = wa + s * (wb - wa)
            h = ha + s * (hb_ - ha)
            zs = sh + 0.5 * (h - sh)
            ab = dick / 2 + 0.0005

            def oben(x):                                # Oberfläche: flache Kuppe, dann die Seite hinunter
                ax = abs(x)
                if ax <= 0.45 * w:
                    return h + 0.004 * (1.0 - ax / (0.45 * w)) + ab
                return h - (ax - 0.45 * w) / (0.52 * w) * (h - zs) + ab

            xs = [-anteil * w, 0.0, anteil * w]
            if anteil > 0.45:
                xs = [-anteil * w, -0.45 * w, 0.0, 0.45 * w, anteil * w]
            m.sweep([(x, y, oben(x)) for x in xs], rechteck(-dick / 2, -breit / 2, dick / 2, breit / 2), mat,
                    normale=(0, 1, 0))


@modell("schuhregal")
def schuhregal(m):
    holz = material("holz", "eiche_hell")
    leder = material("leder", "lederbraun")
    dunkel = material("stoff", "#2a2624", "schuh_innen")
    stoff = material("stoff", "hellgrau")
    weiss = material("plastik", "reinweiss")
    kind = material("stoff", "petrol")
    # Seiten, Deckplatte und zwei Lattenböden
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.40, sx * 0.382))
        m.quader((x0, -0.15, 0.0), (x1, 0.15, 0.482), holz, fase=0.003, kanten="z", ohne="+z")
    m.quader((-0.40, -0.15, 0.482), (0.40, 0.15, 0.50), holz, fase=0.004, kanten="+z")
    for z in (0.03, 0.25):
        for y0, y1 in ((-0.15, -0.09), (-0.07, -0.01), (0.01, 0.07), (0.09, 0.15)):
            m.quader((-0.382, y0, z), (0.382, y1, z + 0.018), holz, fase=0.002, kanten="+z", ohne="-x +x")
    # unten: Halbschuhe aus Leder (Ferse nach vorne) und Kinderschuhe mit Klettriemen
    for x, w in ((-0.29, 176), (-0.165, 183)):
        _schuh(m, T(x, -0.002, 0.048) @ R(w, "Z"), 0.29, 0.105, 0.10, 0.022, leder, leder, dunkel, schnuer=dunkel)
    for x, w in ((0.135, 6), (0.235, -2)):
        _schuh(m, T(x, -0.045, 0.048) @ R(w, "Z"), 0.19, 0.072, 0.08, 0.016, kind, weiss, dunkel, riemen=stoff)
    # Mitte: Turnschuhe mit dicker weißer Sohle, weißen Schnürsenkeln und farbigem Seitenstreifen
    for x, w in ((0.10, -8), (0.215, 4)):
        _schuh(m, T(x, -0.01, 0.268) @ R(w, "Z"), 0.265, 0.098, 0.095, 0.03, stoff, weiss, dunkel, band=weiss,
               baender=2, akzent=kind)


# ------------------------------------------------------------------------------
# Flurkommode
# ------------------------------------------------------------------------------


def _knauf(m, x, y, z, mat):
    m.dreh([(0.0045, 0.0), (0.0045, 0.010), (0.011, 0.013), (0.0135, 0.018), (0.011, 0.023), (0.0, 0.024)], 8, mat,
           M=T(x, y, z) @ R(90, "X"))


@modell("kommode_flur")
def kommode_flur(m):
    holz = material("holz", "eiche_hell")
    front = material("lack", "salbei")
    fuge = material("holz", "dunkelholz")
    messing = material("metall", "messing")
    for x in (-0.40, 0.40):
        for y in (-0.10, 0.14):
            m.zyl((x, y, 0.0), (x, y, 0.15), 0.012, 8, holz, r1=0.018, deckel=(True, False))
    m.quader((-0.44, -0.132, 0.15), (0.44, 0.175, 0.78), holz, fase=0.003, kanten="z", ohne="-y")
    m.rf("-y", -0.131, (-0.44, 0.44), (0.15, 0.78), fuge)
    m.quader((-0.45, -0.16, 0.78), (0.45, 0.175, 0.80), holz, fase=0.004, kanten="+z")
    yf = -0.15
    for x0, x1 in ((-0.438, -0.002), (0.002, 0.438)):
        # Schublade oben
        m.quader((x0, yf, 0.622), (x1, -0.132, 0.776), front, fase=0.003, kanten="-y", ohne="+y")
        _knauf(m, (x0 + x1) / 2, yf, 0.699, messing)
        # Tür mit Rahmen und vertiefter Füllung
        b = 0.045
        m.quader((x0, yf, 0.154), (x0 + b, -0.132, 0.618), front, fase=0.003, kanten="-y", ohne="+y")
        m.quader((x1 - b, yf, 0.154), (x1, -0.132, 0.618), front, fase=0.003, kanten="-y", ohne="+y")
        m.quader((x0 + b, yf, 0.154), (x1 - b, -0.132, 0.154 + b), front, fase=0.003, kanten="-y", ohne="+y -x +x")
        m.quader((x0 + b, yf, 0.618 - b), (x1 - b, -0.132, 0.618), front, fase=0.003, kanten="-y", ohne="+y -x +x")
        m.rf("-y", -0.142, (x0 + b, x1 - b), (0.154 + b, 0.618 - b), front)
        _knauf(m, x1 - 0.035 if x0 < 0 else x0 + 0.035, yf, 0.52, messing)


# ------------------------------------------------------------------------------
# Festnetztelefon
# ------------------------------------------------------------------------------


def _wendel(achse, r, windungen, pro=6):
    """Punkte einer Wendel (Spiralkabel) um den Polygonzug achse."""
    A = [Vector(p) for p in achse]
    laengen = [0.0]
    for a, b in zip(A, A[1:]):
        laengen.append(laengen[-1] + (b - a).length)
    n = windungen * pro + 1

    def an(s):
        for i in range(len(A) - 1):
            if s <= laengen[i + 1] or i == len(A) - 2:
                t = (s - laengen[i]) / max(laengen[i + 1] - laengen[i], 1e-9)
                return A[i].lerp(A[i + 1], min(max(t, 0.0), 1.0))

    P = [an(laengen[-1] * i / (n - 1)) for i in range(n)]
    tang = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]
    nn = Vector((0, 0, 1)).cross(tang[0]).normalized()
    out = []
    for i in range(n):
        if i > 0:
            nn = tang[i - 1].rotation_difference(tang[i]) @ nn
        bb = tang[i].cross(nn)
        a = 2 * math.pi * windungen * i / (n - 1)
        out.append(tuple(P[i] + r * (nn * math.cos(a) + bb * math.sin(a))))
    return out


@modell("festnetztelefon")
def festnetztelefon(m):
    gehaeuse = material("plastik", "creme")
    tasten = material("plastik", "hellgrau")
    dunkel = material("plastik", "dunkelgrau")
    anzeige = material("leuchtend", "lcd", emit=0.4)
    x0, x1, y0, y1 = -0.085, 0.10, -0.10, 0.10
    steig = 0.026

    def zt(y):
        return 0.032 + (y - y0) / (y1 - y0) * steig

    def umriss(e, z, oben):
        return [(x, y, zt(y) + z if oben else z) for x, y in rund_rechteck(x0 + e, y0 + e, x1 - e, y1 - e, 0.02 - e, 2)]

    m.loft([umriss(0.003, 0.0, False), umriss(0.0, 0.004, False), umriss(0.0, -0.004, True), umriss(0.004, 0.0, True)],
           gehaeuse, deckel=(False, True), glatt=50, auto=False)
    alpha = math.degrees(math.atan2(steig, y1 - y0))
    with m.trafo(T(0, 0, zt(0.0)) @ R(alpha, "X")):
        # Tastenfeld 3 × 4 und Anzeige im dunklen Rahmen
        for u in (0.033, 0.059, 0.085):
            for v in (-0.078, -0.058, -0.038, -0.018):
                m.quader((u - 0.010, v - 0.007, 0.0), (u + 0.010, v + 0.007, 0.005), tasten, fase=0.0015,
                         kanten="+z", ohne="-z")
        m.quader((0.020, 0.001, 0.0), (0.098, 0.039, 0.002), dunkel, ohne="-z")
        m.rf("+z", 0.003, (0.026, 0.092), (0.007, 0.033), anzeige)
        # Hörer: Sprech- und Hörmuschel, dazwischen der gebogene Griff
        for v in (-0.07, 0.07):
            m.dreh([(0.0, 0.0), (0.021, 0.0), (0.026, 0.005), (0.026, 0.017), (0.021, 0.024), (0.0, 0.024)], 8,
                   gehaeuse, M=T(-0.042, v, 0.0), glatt=50)
        m.sweep([(-0.042, -0.085, 0.024), (-0.042, -0.045, 0.031), (-0.042, 0.0, 0.034), (-0.042, 0.045, 0.029),
                 (-0.042, 0.085, 0.022)], rechteck(-0.009, -0.019, 0.009, 0.019, 0.005), gehaeuse,
                normale=(1, 0, 0), glatt=50)
    # Spiralkabel vom Hörer an der linken Seite entlang ins Gehäuse
    achse = [(-0.060, -0.090, 0.040), (-0.080, -0.097, 0.024), (-0.092, -0.090, 0.010), (-0.093, -0.060, 0.008),
             (-0.093, -0.030, 0.008), (-0.087, -0.012, 0.012)]
    m.rohr(_wendel(achse, 0.005, 6), 0.0015, 4, gehaeuse)


# ------------------------------------------------------------------------------
# Schlüsselbrett, Wanduhr, Bilderrahmen
# ------------------------------------------------------------------------------


@modell("schluesselbrett")
def schluesselbrett(m):
    holz = material("holz", "nuss")
    messing = material("metall", "messing")
    with m.trafo(T(0, 0, 1.50) @ R(90, "X")):
        m.loft([ring(-0.15, -0.10, 0.15, 0.10, 0.025, 0.0, seg=3), ring(-0.15, -0.10, 0.15, 0.10, 0.025, 0.0115, seg=3),
                ring(-0.15, -0.10, 0.15, 0.10, 0.025, 0.0145, seg=3, einzug=0.003)], holz, deckel=(False, True),
               glatt=50, auto=False)
    for x in (-0.125, 0.125):
        m.dreh([(0.004, 0.0), (0.004, 0.001), (0.0, 0.002)], 8, messing, M=T(x, -0.0145, 1.575) @ R(90, "X"),
               roh=True)
    for x in (-0.105, -0.035, 0.035, 0.105):
        m.dreh([(0.0055, 0.0), (0.0055, 0.0015), (0.0035, 0.003), (0.0, 0.003)], 8, messing,
               M=T(x, -0.0145, 1.445) @ R(90, "X"))
        m.rohr([(x, -0.016, 1.445), (x, -0.0245, 1.445), (x, -0.028, 1.449), (x, -0.028, 1.458)], 0.0025, 6, messing,
               deckel=(False, True), roh=True)


@modell("wanduhr")
def wanduhr(m):
    holz = material("holz", "nuss")
    blatt = material("schild", "creme", "ziffernblatt")
    zm = 1.95
    m.dreh([(0.15, 0.0), (0.15, 0.044), (0.146, 0.05), (0.134, 0.05), (0.13, 0.046), (0.13, 0.022)], 24, holz,
           M=T(0, 0, zm) @ R(90, "X"), w0=0.0, glatt=40, roh=True)
    m.poly([(0.13 * math.cos(2 * math.pi * k / 24), -0.021, zm + 0.13 * math.sin(2 * math.pi * k / 24))
            for k in range(24)], blatt, (0, -1, 0))


def _bilderrahmen(m, x0, x1, z0, z1, breite, leiste, bild, pp_mat=None, pp=0.0):
    """Bilderrahmen an der Wand: Außenmaß x0 … x1, z0 … z1, Leiste breite × 3 cm, Bild bei Y −0,012."""
    h = breite / 2
    profil = [(-h, -0.012), (-h, -0.025), (-h + 0.005, -0.03), (h - 0.003, -0.03), (h, -0.027), (h, 0.0)]
    m.sweep(rechteck_pfad(x0 + h, z0 + h, x1 - h, z1 - h), profil, leiste, normale=(0, 1, 0), zu=True, offen=True)
    a0, a1, b0, b1 = x0 + breite, x1 - breite, z0 + breite, z1 - breite
    if pp > 0:
        for xa, za in (((a0, a1), (b0, b0 + pp)), ((a0, a1), (b1 - pp, b1)), ((a0, a0 + pp), (b0 + pp, b1 - pp)),
                       ((a1 - pp, a1), (b0 + pp, b1 - pp))):
            m.rf("-y", -0.013, xa, za, pp_mat)
        a0, a1, b0, b1 = a0 + pp, a1 - pp, b0 + pp, b1 - pp
    m.rf("-y", -0.012, (a0, a1), (b0, b1), bild)


@modell("bilderrahmen")
def bilderrahmen(m):
    _bilderrahmen(m, -0.20, 0.20, 1.35, 1.85, 0.035, material("holz", "eiche"), material("schild", "#8a9a8c", "bild"),
                  material("papier", "papier", "passepartout"), pp=0.04)


@modell("bilderrahmen_quer")
def bilderrahmen_quer(m):
    _bilderrahmen(m, -0.30, 0.30, 1.40, 1.80, 0.025, material("lack", "anthrazit"),
                  material("schild", "#8a9a8c", "bild"))


# ------------------------------------------------------------------------------
# Fußmatte
# ------------------------------------------------------------------------------


@modell("fussmatte")
def fussmatte(m):
    gummi = material("gummi", "#3a3836", "gummirand")
    kokos = material("teppich", "#9a7a4f", "kokos")
    linie = material("teppich", "#5e4a34", "kokos_dunkel")
    m.loft([ring(-0.30, -0.20, 0.30, 0.20, 0.03, 0.0, seg=2), ring(-0.30, -0.20, 0.30, 0.20, 0.03, 0.006, seg=2,
                                                                     einzug=0.01)], gummi, deckel=(False, True),
           glatt=None, auto=False)
    m.quader((-0.27, -0.17, 0.006), (0.27, 0.17, 0.015), kokos, ohne="-z +z")
    # Oberseite aus Rand, dunkler Linie und Feld
    for (ax, ay, ix, iy, mat) in ((0.27, 0.17, 0.24, 0.14, kokos), (0.24, 0.14, 0.228, 0.128, linie)):
        m.rf("+z", 0.015, (-ax, ax), (-ay, -iy), mat)
        m.rf("+z", 0.015, (-ax, ax), (iy, ay), mat)
        m.rf("+z", 0.015, (-ax, -ix), (-iy, iy), mat)
        m.rf("+z", 0.015, (ix, ax), (-iy, iy), mat)
    m.rf("+z", 0.015, (-0.228, 0.228), (-0.128, 0.128), kokos)
