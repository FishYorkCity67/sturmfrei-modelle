# -*- coding: utf-8 -*-
"""
Sturmfrei – Dachboden.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Freie Möbel werden beim Bauen mittig gesetzt,
die Leiter nicht (ihr Ursprung liegt auf dem Boden unter dem oberen Ende).
"""
import math
import random

from mathutils import Vector

import spez
from bau import R, T, kreis, material, modell, rechteck, ring


# ------------------------------------------------------------------------------
# Dachbodenleiter
# ------------------------------------------------------------------------------


@modell("dachbodenleiter")
def dachbodenleiter(m):
    """Ausgeklappte Bodentreppe aus drei Teilen. Die Oberkante der Holme (Kletterseite) läuft genau von
    Y −1,30 / Z 0 nach Y 0 / Z 2,50; unten waagrecht, oben senkrecht abgeschnitten."""
    holz = material("holz", "kiefer")
    fuss = material("gummi", "tiefschwarz", "fusskappe")
    stahl = material("metall", "#a7abae", "verzinkt")
    rille = material("plastik", "dunkelgrau")
    H, Y0 = spez.DECKE, -1.30
    L = math.hypot(-Y0, H)
    t = Vector((0.0, -Y0 / L, H / L))                # entlang der Leiter nach oben
    nr = Vector((0.0, -t.z, t.y))                   # senkrecht dazu, zur Kletterseite (vorne oben)
    d, b = 0.09, 0.024                              # Holmtiefe (entlang nr) und Holmdicke (X)
    xa = 0.298                                      # Außenseite der Holme; die Gelenkbleche liegen bis 0,300

    def p(u, s, x):
        """Punkt u Meter entlang der Oberkante ab dem Fuß, s entlang nr (Oberkante: s = 0)."""
        return (x, Y0 + t.y * u + nr.y * s, t.z * u + nr.z * s)

    sm = -d / 2                                     # Mittellinie der Holme
    u_fuss = -nr.z * sm / t.z                       # Mittellinie trifft Z = 0
    u_kopf = (-Y0 - nr.y * sm) / t.y                # Mittellinie trifft Y = 0
    u_kappe = u_fuss + 0.04 / t.z                   # 4 cm hohe Fußkappe

    def u_bei(z):
        return (z - nr.z * sm) / t.z

    fugen = (u_bei(0.795), u_bei(1.70))             # Gelenke zwischen der 3./4. und 7./8. Stufe
    g = 0.004
    stuecke = [(u_kappe, fugen[0] - g / 2, ((0, 0, 1), None)), (fugen[0] + g / 2, fugen[1] - g / 2, (None, None)),
               (fugen[1] + g / 2, u_kopf, (None, (0, 1, 0)))]
    for sx in (-1, 1):
        xm = sx * (xa - b / 2)
        m.stab(p(u_fuss, sm, xm), p(u_kappe, sm, xm), b, d, fuss, normale=tuple(nr),
               schnitt=((0, 0, 1), (0, 0, 1)))
        for u0, u1, schnitt in stuecke:
            m.stab(p(u0, sm, xm), p(u1, sm, xm), b, d, holz, fase=0.003, normale=tuple(nr), schnitt=schnitt)
        # Gelenkbleche außen und Gelenkbolzen innen
        for uf in fugen:
            m.stab(p(uf - 0.075, sm, sx * 0.299), p(uf + 0.075, sm, sx * 0.299), 0.002, 0.072, stahl,
                   normale=tuple(nr))
            x0 = sx * (xa - b)
            m.zyl(p(uf, sm, x0), p(uf, sm, x0 - sx * 0.006), 0.009, 6, stahl, deckel=(False, True))
        # Beschlag oben innen, hinten senkrecht 3 mm vor Y = 0 abgeschnitten
        u_b = (-Y0 - 0.003 - nr.y * sm) / t.y
        m.stab(p(u_b - 0.15, sm, sx * (xa - b - 0.001)), p(u_b, sm, sx * (xa - b - 0.001)), 0.002, 0.06, stahl,
               normale=tuple(nr), schnitt=(None, (0, 1, 0)))
    # Stufen: waagrecht, Vorderkante knapp hinter der Holmoberkante, Rillen auf der Trittfläche
    xi = xa - b + 0.006
    for k in range(1, 11):
        z = 0.227 * k
        yv = Y0 + (-Y0 / H) * z + 0.006
        m.quader((-xi, yv, z - 0.024), (xi, yv + 0.082, z), holz, fase=0.003, kanten="-y&+z", ohne="-x +x")
        for j in range(3):
            y = yv + 0.016 + 0.022 * j
            m.rf("+z", z + 0.001, (-xi + 0.012, xi - 0.012), (y, y + 0.008), rille)


# ------------------------------------------------------------------------------
# Alter Koffer
# ------------------------------------------------------------------------------


@modell("alter_koffer")
def alter_koffer(m):
    koffer = material("leder", "lederbraun", rau=0.6)
    leder = material("leder", "cognac")
    messing = material("metall", "messing")
    zettel = material("schild", "#dccb9c", "kofferaufkleber")
    zettel2 = material("schild", "#9e3a2c", "kofferaufkleber_rot")
    X, Y, Z = 0.34, 0.21, 0.246                     # Korpus liegt flach, Griffseite nach vorne (−Y)
    r = 0.03

    def rr(z, aussen=0.0, ein=0.0):
        return ring(-X - aussen, -Y - aussen, X + aussen, Y + aussen, r + aussen, z, seg=2, einzug=ein)

    # Korpus aus Unter- und Oberschale mit umlaufendem Keder dazwischen
    m.loft([rr(0.0, ein=0.012), rr(0.012), rr(0.144), rr(0.144, 0.002), rr(0.158, 0.002), rr(0.158), rr(Z - 0.012),
            rr(Z, ein=0.012)], koffer, deckel=(True, True), glatt=50, auto=False,
           mats=[koffer, koffer, leder, leder, leder, koffer, koffer])
    # Eckkappen aus Messing
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.022, Z - 0.022):
                m.kugel((sx * (X - 0.02), sy * (Y - 0.02), z), 0.024, 8, 3, messing, rz=0.022)
    # zwei Riemen über Vorderseite, Deckel und Rückseite, vorne mit Schnalle und Schlaufe
    ys, zs = Y + 0.0035, Z + 0.0015
    for xs in (-0.25, 0.25):
        pfad = [(xs, -ys, 0.010), (xs, -ys, Z - 0.013), (xs, -ys + 0.014, zs), (xs, ys - 0.014, zs),
                (xs, ys, Z - 0.013), (xs, ys, 0.010)]
        m.sweep(pfad, rechteck(-0.0015, -0.0175, 0.0015, 0.0175), leder, normale=(1, 0, 0))
        m.sweep([(xs - 0.024, -0.2165, 0.175), (xs + 0.024, -0.2165, 0.175), (xs + 0.024, -0.2165, 0.215),
                 (xs - 0.024, -0.2165, 0.215)], rechteck(-0.0015, -0.0015, 0.0015, 0.0015), messing,
                normale=(0, 1, 0), zu=True)
        m.quader((xs - 0.021, -0.218, 0.12), (xs + 0.021, -0.212, 0.132), leder, ohne="+y")
    # Schlösser links und rechts, Griff in der Mitte (hängt nach unten)
    for xl in (-0.15, 0.15):
        m.quader((xl - 0.026, -0.216, 0.128), (xl + 0.026, -0.212, 0.176), messing, fase=0.002, kanten="-y",
                 ohne="+y")
        m.quader((xl - 0.016, -0.219, 0.16), (xl + 0.016, -0.216, 0.17), messing, ohne="+y")
        m.rf("-y", -0.217, (xl - 0.003, xl + 0.003), (0.138, 0.152), koffer)
    for xm in (-0.065, 0.065):
        m.quader((xm - 0.014, -0.216, 0.13), (xm + 0.014, -0.212, 0.166), messing, fase=0.002, kanten="-y",
                 ohne="+y")
    m.sweep([(-0.065, -0.221, 0.148), (-0.056, -0.226, 0.118), (0.0, -0.229, 0.104), (0.056, -0.226, 0.118),
             (0.065, -0.221, 0.148)], kreis(0.006, 8, rx=0.011), leder, normale=(0, 1, 0), glatt=60)
    # Reiseaufkleber auf dem Deckel
    def aufkleber(mitte, a, b, w, mat, z, rund=False):
        if rund:
            pts = [(mitte[0] + a * math.cos(2 * math.pi * k / 12), mitte[1] + b * math.sin(2 * math.pi * k / 12))
                   for k in range(12)]
        else:
            c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
            pts = [(mitte[0] + c * x - s * y, mitte[1] + s * x + c * y)
                   for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
        m.poly([(x, y, z) for x, y in pts], mat, (0, 0, 1))
    aufkleber((-0.10, 0.04), 0.06, 0.06, 0, zettel2, Z + 0.001, rund=True)
    aufkleber((0.08, -0.06), 0.065, 0.042, 12, zettel, Z + 0.001)
    aufkleber((0.10, 0.10), 0.05, 0.03, -8, zettel2, Z + 0.001)


# ------------------------------------------------------------------------------
# Schaukelstuhl
# ------------------------------------------------------------------------------


@modell("schaukelstuhl")
def schaukelstuhl(m):
    holz = material("holz", "nuss")
    polster = material("stoff", "salbei")
    R0, bk, dk, xr = 1.40, 0.055, 0.028, 0.255      # Kufen: Radius unten, Höhe, Dicke, Lage
    w = math.asin(0.45 / R0)
    for sx in (-1, 1):
        pts = [(sx * xr, (R0 - bk / 2) * math.sin(w * k / 5), R0 - (R0 - bk / 2) * math.cos(w * k / 5))
               for k in range(-5, 6)]
        m.sweep(pts, rechteck(-bk / 2, -dk / 2, bk / 2, dk / 2), holz, normale=(1, 0, 0), glatt=20)

    def kufe_oben(y):
        return R0 - math.sqrt((R0 - bk) ** 2 - y * y)

    beta = math.radians(16)                         # Neigung der Lehne nach hinten
    yl, zl = 0.16, 0.42                             # Lehne unten (Hinterkante Sitz)

    def lehne_y(z):
        return yl + (z - zl) * math.tan(beta)

    # Vorderbeine (gedrechselt), hintere Pfosten bis zur Kopfleiste
    yf = -0.17
    for sx in (-1, 1):
        zb = kufe_oben(yf) - 0.01
        hb = 0.594 - zb                             # bis in die Armlehne
        m.dreh([(0.0, 0.0), (0.017, 0.0), (0.019, 0.12), (0.016, 0.30), (0.021, 0.33), (0.016, 0.36),
                (0.015, hb), (0.0, hb)], 8, holz, M=T(sx * xr, yf, zb), glatt=50)
        m.sweep([(sx * xr, 0.14, kufe_oben(0.14) - 0.012), (sx * xr, yl, zl), (sx * 0.235, lehne_y(1.03), 1.03)],
                rechteck(-0.016, -0.016, 0.016, 0.016, 0.004), holz, normale=(1, 0, 0), glatt=20)
        m.kugel((sx * 0.235, lehne_y(1.03) + 0.004, 1.034), 0.018, 8, 3, holz)
        # Armlehne
        ya = lehne_y(0.62)
        m.stab((sx * 0.266, ya, 0.611), (sx * 0.266, -0.255, 0.598), 0.064, 0.022, holz, fase=0.005)
    m.zyl((-xr, yf, 0.17), (xr, yf, 0.17), 0.011, 8, holz, deckel=(False, False))
    # Sitz, Leiste für die Sprossen, Kopfleiste (nach hinten gebogen), Sprossen
    m.quader((-0.243, -0.205, 0.39), (0.243, 0.175, 0.42), holz, fase=0.006, kanten="+z")
    m.stab((-0.24, yl, 0.425), (0.24, yl, 0.425), 0.03, 0.03, holz, fase=0.004, normale=(0, 0, 1))

    def kopf_y(x, z):
        return lehne_y(z) + 0.03 * (1 - (x / 0.235) ** 2)

    kopf = [(x, kopf_y(x, 0.99), 0.99) for x in (-0.235, -0.12, 0.0, 0.12, 0.235)]
    m.sweep(kopf, rechteck(-0.011, -0.042, 0.011, 0.042, 0.004), holz, normale=(0, math.sin(beta), math.cos(beta)),
            glatt=30)
    for x in (-0.15, -0.09, -0.03, 0.03, 0.09, 0.15):
        m.zyl((x, lehne_y(0.43), 0.43), (x, kopf_y(x, 0.955), 0.955), 0.009, 8, holz, deckel=(False, False))
    # Sitzkissen und Rückenkissen
    m.kissen(-0.225, -0.195, 0.225, 0.15, 0.42, 0.47, 0.03, polster, seg=2, wulst=0.006)
    m.kissen(-0.17, -0.016, 0.17, 0.016, 0.0, 0.36, 0.02, polster, seg=1, wulst=0.006, boden=True,
             M=T(0.0, lehne_y(0.48) - 0.028, 0.48) @ R(-16, "X"))


# ------------------------------------------------------------------------------
# Möbel unter einem Laken
# ------------------------------------------------------------------------------

# Querschnitte eines Ohrensessels unter dem Laken: Höhe, Ankerpunkte der rechten Hälfte (vorne Mitte → Ecke →
# rechte Seite → hinten Mitte) und Faltentiefe. Zwischen den Ankern liegen immer gleich viele Punkte, so passen
# die Ringe zueinander: Sitzfläche, Armlehnen und Ohren entstehen dort, wo Anker zwischen zwei Höhen weit wandern.
_LAKEN_TEILE = (4, 3, 2, 2, 5, 2, 3)
_LAKEN = [
    (0.000, [(0, -0.385), (0.30, -0.385), (0.39, -0.383), (0.462, -0.362), (0.485, -0.29), (0.485, 0.30),
             (0.44, 0.385), (0, 0.385)], 0.015),
    (0.100, [(0, -0.372), (0.30, -0.372), (0.38, -0.370), (0.452, -0.350), (0.472, -0.28), (0.472, 0.29),
             (0.43, 0.374), (0, 0.374)], 0.012),
    (0.400, [(0, -0.362), (0.30, -0.362), (0.37, -0.360), (0.44, -0.342), (0.462, -0.27), (0.462, 0.28),
             (0.42, 0.366), (0, 0.366)], 0.005),
    (0.455, [(0, -0.33), (0.31, -0.33), (0.325, -0.338), (0.43, -0.34), (0.458, -0.27), (0.458, 0.28),
             (0.418, 0.364), (0, 0.364)], 0.002),
    (0.475, [(0, 0.10), (0.28, 0.10), (0.32, -0.32), (0.42, -0.345), (0.458, -0.27), (0.458, 0.28),
             (0.418, 0.364), (0, 0.364)], 0.0),
    (0.620, [(0, 0.11), (0.29, 0.11), (0.33, -0.31), (0.42, -0.34), (0.458, -0.27), (0.458, 0.28), (0.418, 0.364),
             (0, 0.364)], 0.0),
    (0.670, [(0, 0.115), (0.31, 0.115), (0.35, -0.27), (0.415, -0.30), (0.45, -0.25), (0.452, 0.28),
             (0.414, 0.362), (0, 0.362)], 0.0),
    (0.690, [(0, 0.12), (0.37, 0.12), (0.395, -0.07), (0.425, -0.09), (0.452, -0.06), (0.452, 0.28),
             (0.414, 0.362), (0, 0.362)], 0.0),
    (0.970, [(0, 0.125), (0.37, 0.125), (0.39, -0.085), (0.42, -0.105), (0.45, -0.075), (0.45, 0.28),
             (0.41, 0.36), (0, 0.36)], 0.0),
    (1.080, [(0, 0.13), (0.355, 0.13), (0.38, 0.0), (0.41, -0.02), (0.44, 0.01), (0.44, 0.27), (0.40, 0.355),
             (0, 0.355)], 0.0),
    (1.150, [(0, 0.15), (0.32, 0.15), (0.35, 0.10), (0.38, 0.085), (0.41, 0.11), (0.41, 0.27), (0.37, 0.34),
             (0, 0.34)], 0.0),
]


def _laken_ring(anker):
    halb = []
    for j in range(7):
        (x0, y0), (x1, y1) = anker[j], anker[j + 1]
        for k in range(_LAKEN_TEILE[j]):
            f = k / _LAKEN_TEILE[j]
            halb.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
    halb.append(anker[7])
    return halb + [(-x, y) for x, y in reversed(halb[1:-1])]


@modell("laken_moebel")
def laken_moebel(m):
    """Nur das Laken: eine Hülle aus waagrechten Ringen über einem gedachten Ohrensessel, unten mit Falten auf
    dem Boden (Saum genau bei Z = 0)."""
    laken = material("stoff", "#e6e2d8", "laken")
    zufall = random.Random(11)
    ringe = []
    for z, anker, falte in _LAKEN:
        pts = _laken_ring(anker)
        n = len(pts)
        neu = []
        for i, (x, y) in enumerate(pts):
            a, c = pts[i - 1], pts[(i + 1) % n]
            tx, ty = c[0] - a[0], c[1] - a[1]
            lg = math.hypot(tx, ty) or 1.0
            nx, ny = ty / lg, -tx / lg              # nach außen (Ring läuft gegen den Uhrzeigersinn)
            f = falte * math.sin(2 * math.pi * 9 * i / n + 0.7) if falte else 0.0
            f += 0.003 * (zufall.random() - 0.5) if 0.0 < z else 0.0
            neu.append((x + nx * f, y + ny * f, z))
        ringe.append(neu)
    # oben flach zusammenziehen (Oberkante der Rückenlehne)
    letzte = ringe[-1]
    for z, s in ((1.19, 0.72), (1.20, 0.38)):
        ringe.append([(x * s, 0.245 + (y - 0.245) * s, z) for x, y, _ in letzte])
    m.loft(ringe, laken, deckel=(False, True), glatt=60, auto=False)
