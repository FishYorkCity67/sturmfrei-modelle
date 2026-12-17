# -*- coding: utf-8 -*-
"""
Sturmfrei – Draußen.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Freie Dinge werden beim Bauen mittig gesetzt.
Zaun und Hecke sind genau 2,00 m lang (X −1,00 … +1,00) und lassen sich lückenlos aneinanderreihen.
"""
import math
import random

from mathutils import Vector

from bau import R, T, material, modell, platte3d, rechteck, ring

# Baum: Hauptäste (Azimut °, Steigung °, Ansatz als Anteil der Stammlänge, Länge m, Dicke als Anteil des Stamms)
# und Zufallssaat. Rohgröße und Streckfaktoren landen beim Bauen in BAUM_ROH (nur zur Kontrolle).
# Saat und Azimute so gewählt, dass die Krone schon roh fast 2,5 × 2,5 × 5 misst (Streckung höchstens 8 %).
BAUM_HAUPT = [(0, 84, 0.86, 2.75, 0.80), (80, 60, 0.83, 2.0, 0.66), (170, 58, 0.80, 1.95, 0.62),
              (260, 57, 0.82, 2.05, 0.66), (350, 59, 0.78, 1.9, 0.60), (125, 36, 0.60, 1.25, 0.40)]
BAUM_SAAT = 17
BAUM_ROH = {}


# ------------------------------------------------------------------------------
# Mülltonne
# ------------------------------------------------------------------------------


def _tonnenring(bx, by, r, z, yc):
    return ring(-bx, yc - by, bx, yc + by, r, z, seg=2)


@modell("muelltonne")
def muelltonne(m):
    """240-Liter-Tonne: Räder, Griff und Deckelscharniere hinten (+Y), vorne Griffleiste und Schüttungskamm."""
    korpus = material("plastik", "#4a4e52", "tonne")
    deckel = material("plastik", "#35383b", "tonnendeckel")
    gummi = material("gummi", "tiefschwarz", "rad")
    stahl = material("metall", "stahl")
    etikett = material("schild", "papier", "etikett")
    # Korpus (nach oben weiter) mit umlaufendem Rand; oben offen, der Deckel liegt darauf
    m.loft([_tonnenring(0.215, 0.245, 0.05, 0.04, -0.035), _tonnenring(0.245, 0.285, 0.055, 0.50, -0.025),
            _tonnenring(0.265, 0.315, 0.06, 0.93, -0.015), _tonnenring(0.28, 0.33, 0.06, 0.93, -0.015),
            _tonnenring(0.28, 0.33, 0.06, 0.97, -0.015), _tonnenring(0.265, 0.315, 0.06, 0.97, -0.015)],
           korpus, deckel=(True, False), glatt=40, auto=False)

    def vorne(z):
        """Y der schrägen Vorderwand bei Höhe z, 1,5 mm davor."""
        return -0.31 - 0.02 * (z - 0.50) / 0.43 - 0.0015

    m.poly([(-0.08, vorne(0.70), 0.70), (0.08, vorne(0.70), 0.70), (0.08, vorne(0.80), 0.80),
            (-0.08, vorne(0.80), 0.80)], etikett, (0, -1, 0))
    # Deckel, leicht gewölbt, vorne eine Griffleiste darunter
    m.loft([_tonnenring(0.29, 0.345, 0.065, 0.971, -0.02), _tonnenring(0.29, 0.345, 0.065, 1.003, -0.02),
            _tonnenring(0.275, 0.33, 0.06, 1.02, -0.02), _tonnenring(0.22, 0.27, 0.05, 1.03, -0.02)],
           deckel, deckel=(True, True), glatt=40, auto=False)
    m.quader((-0.16, -0.375, 0.945), (0.16, -0.345, 0.971), deckel, fase=0.004, ohne="+y +z")
    # Griff hinten auf zwei Haltern, dazwischen die Scharniere des Deckels
    m.rohr([(-0.25, 0.345, 1.054), (0.25, 0.345, 1.054)], 0.016, 8, korpus, deckel=(True, True))
    for sx in (-1, 1):
        m.quader((sx * 0.25 - 0.022, 0.29, 0.94), (sx * 0.25 + 0.022, 0.352, 1.054), korpus, fase=0.005)
        m.zyl((sx * 0.20, 0.322, 1.0), (sx * 0.13, 0.322, 1.0), 0.013, 8, deckel)
    # Schüttungskamm vorne, Standfuß vorne
    m.quader((-0.22, -0.358, 0.84), (0.22, -0.31, 0.875), korpus, fase=0.004)
    m.quader((-0.17, -0.27, 0.0), (0.17, -0.20, 0.045), korpus, fase=0.004, kanten="+z")
    # Achse mit Lagerböcken und zwei Rädern (tiefster Punkt genau Z = 0)
    yr, zr = 0.262, 0.10
    for sx in (-1, 1):
        m.quader((sx * 0.18 - 0.03, 0.17, 0.05), (sx * 0.18 + 0.03, 0.28, 0.15), korpus, fase=0.004)
        m.dreh([(0.0, -0.022), (0.07, -0.024), (0.085, -0.026), (0.10, -0.018), (0.10, 0.018), (0.085, 0.026),
                (0.07, 0.024), (0.0, 0.022)], 12, gummi, mats=[deckel, deckel, gummi, gummi, gummi, deckel, deckel],
               M=T(sx * 0.245, yr, zr) @ R(90, "Y"), w0=0.0, glatt=50)
    m.zyl((-0.225, yr, zr), (0.225, yr, zr), 0.012, 8, stahl, deckel=(False, False))


# ------------------------------------------------------------------------------
# Gartenstuhl und Gartentisch
# ------------------------------------------------------------------------------


@modell("gartenstuhl")
def gartenstuhl(m):
    """Holzstuhl mit Lattensitz und Lattenlehne; Lehne hinten (+Y), um 15° geneigt, oben eine breitere Leiste."""
    holz = material("holz", "#8a6a48", "gartenholz")
    stahl = material("metall", "anthrazit")
    xb = 0.235
    d = Vector((0.0, 0.11, 0.41)).normalized()      # Richtung der Lehnenpfosten
    nl = Vector((0.0, -d.z, d.y))                   # senkrecht dazu nach vorne
    for sx in (-1, 1):
        x = sx * xb
        m.quader((x - 0.02, -0.255, 0.0), (x + 0.02, -0.215, 0.44), holz, fase=0.004, kanten="z")
        m.sweep([(x, 0.25, 0.0), (x, 0.20, 0.44), (x, 0.31, 0.85)], rechteck(-0.02, -0.02, 0.02, 0.02, 0.004), holz,
                normale=(1, 0, 0), schnitt=((0, 0, 1), None))
        m.quader((x - 0.012, -0.23, 0.37), (x + 0.012, 0.205, 0.42), holz, fase=0.003)
        m.quader((x - 0.01, -0.22, 0.10), (x + 0.01, 0.235, 0.13), holz, fase=0.002)
        for y in (-0.20, 0.17):
            m.zyl((sx * 0.247, y, 0.395), (sx * 0.252, y, 0.395), 0.009, 8, stahl, deckel=(False, True))
    m.quader((-xb, -0.245, 0.37), (xb, -0.225, 0.42), holz, fase=0.003)
    m.quader((-xb, 0.175, 0.37), (xb, 0.195, 0.42), holz, fase=0.003)
    for j in range(5):
        y0 = -0.27 + 0.09 * j
        m.quader((-0.275, y0, 0.42), (0.275, y0 + 0.075, 0.44), holz, fase=0.004, kanten="+z")
    p0 = Vector((0.0, 0.20, 0.44))
    for s, h in ((0.13, 0.065), (0.215, 0.065), (0.30, 0.065), (0.385, 0.075)):
        mitte = p0 + d * s + nl * 0.029
        m.stab((-0.255, mitte.y, mitte.z), (0.255, mitte.y, mitte.z), 0.018, h, holz, fase=0.003,
               normale=tuple(d))


@modell("gartentisch")
def gartentisch(m):
    """Runder Lattentisch (Ø 0,90) auf vier Beinen mit H-Strebe, in der Mitte ein Stopfen fürs Schirmloch."""
    holz = material("holz", "#8a6a48", "gartenholz")
    dunkel = material("plastik", "anthrazit")
    r, zt, dk = 0.45, 0.72, 0.025
    for j in range(7):
        y0 = -0.449 + 0.13 * j
        y1 = y0 + 0.118
        ys = [y0 + (y1 - y0) * k / 3 for k in range(4)]
        rechts = [(math.sqrt(max(r * r - y * y, 0.0)), y) for y in ys]
        umriss = rechts + [(-x, y) for x, y in reversed(rechts)]
        platte3d(m, [(x, y, zt - dk / 2) for x, y in umriss], dk, holz, oben=(0, 0, 1))
    m.dreh([(0.024, 0.0), (0.024, 0.002), (0.02, 0.004), (0.0, 0.004)], 10, dunkel, M=T(0.0, 0.0, zt), glatt=40)
    # Zarge direkt unter den Latten, zwei Querleisten durch die Zarge, Beine, Fußstreben
    zu = zt - dk
    a = 0.27
    for x in (-0.20, 0.20):
        m.quader((x - 0.025, -0.38, zu - 0.02), (x + 0.025, 0.38, zu), holz, fase=0.003, kanten="y")
    for s in (-1, 1):
        m.quader((-a, s * a - 0.01, zu - 0.07), (a, s * a + 0.01, zu), holz, fase=0.003, kanten="x")
        m.quader((s * a - 0.01, -a, zu - 0.07), (s * a + 0.01, a, zu), holz, fase=0.003, kanten="y")
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.quader((sx * a - 0.022, sy * a - 0.022, 0.0), (sx * a + 0.022, sy * a + 0.022, zu), holz, fase=0.004,
                     kanten="z", ohne="+z")
        m.quader((sx * a - 0.01, -a, 0.11), (sx * a + 0.01, a, 0.15), holz, fase=0.003, kanten="y")
    m.quader((-a, -0.012, 0.115), (a, 0.012, 0.145), holz, fase=0.003, kanten="x")


# ------------------------------------------------------------------------------
# Außenlampe und Briefkasten (an der Wand)
# ------------------------------------------------------------------------------


@modell("aussenlampe")
def aussenlampe(m):
    """Laterne an einem Arm mit Zierstrebe: nach oben weiter werdende Scheiben, Dach mit Kamin und Knauf.
    Nur die Scheiben sind `leuchtend` (emit 0); die Rückwand zur Mauer ist Metall."""
    metall = material("metall", "#2b2c2e", "laternenmetall")
    glas = material("leuchtend", "#f3e2b8", "lampenglas", emit=0)
    yc = -0.128
    zu, zo, hu, ho = 1.926, 2.110, 0.052, 0.066
    # Wandplatte, Arm und geschwungene Strebe (offene Enden stecken in Platte bzw. Laterne)
    m.quader((-0.04, -0.014, 2.0), (0.04, 0.0, 2.14), metall, fase=0.004, kanten="-y", ohne="+y")
    m.stab((0.0, -0.014, 2.08), (0.0, yc + 0.06, 2.08), 0.024, 0.018, metall, fase=0.003, deckel=(False, False))
    m.rohr([(0.0, -0.012, 2.025), (0.0, -0.03, 2.036), (0.0, -0.048, 2.052), (0.0, yc + 0.058, 2.07)], 0.005, 6,
           metall, schnitt=((0, 1, 0), None))
    # Fuß: umgedrehter Pyramidenstumpf
    fuss = [[(x, yc + y, z) for x, y in rechteck(-a, -a, a, a)]
            for a, z in ((0.03, 1.90), (0.058, 1.918), (0.058, zu))]
    m.loft(fuss, metall, deckel=(True, True), auto=False)

    # Scheiben (Trapeze) und Eckstreben; Ecken gegen den Uhrzeigersinn von oben
    def ecke(c, z):
        h = hu + (ho - hu) * (z - zu) / (zo - zu)
        return Vector((c[0] * h, yc + c[1] * h, z))

    ecken = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    seiten = [((0, -1, 0), glas), ((1, 0, 0), glas), ((0, 1, 0), metall), ((-1, 0, 0), glas)]
    for i, (richt, mat) in enumerate(seiten):
        a, b = ecken[i], ecken[(i + 1) % 4]
        pts = []
        for z, umk in ((zu, False), (zo, True)):
            p, q = ecke(a, z), ecke(b, z)
            e = 0.006 / (q - p).length
            paar = [p + (q - p) * e, p + (q - p) * (1 - e)]
            pts += list(reversed(paar)) if umk else paar
        m.poly([tuple(p) for p in pts], mat, richt)
        m.stab(tuple(ecke(a, zu)), tuple(ecke(a, zo)), 0.012, 0.012, metall, normale=(0, 1, 0))
    # Deckplatte, Dach mit Kamin, Knauf
    m.quader((-0.072, yc - 0.072, zo), (0.072, yc + 0.072, 2.12), metall)
    dach = [[(x, yc + y, z) for x, y in rechteck(-a, -a, a, a)]
            for a, z in ((0.09, 2.12), (0.09, 2.128), (0.026, 2.172), (0.018, 2.172), (0.018, 2.186))]
    m.loft(dach, metall, deckel=(True, True), auto=False)
    m.kugel((0.0, yc, 2.193), 0.007, 8, 3, metall)


@modell("briefkasten")
def briefkasten(m):
    """Wandbriefkasten: Einwurfklappe oben mit Überstand und leichtem Gefälle, Entnahmetür mit Scharnieren,
    Namensschild, Sichtschlitzen und Schloss."""
    lack = material("lack", "#3e4a40", "briefkastengruen")
    dunkel = material("plastik", "tiefschwarz")
    schild = material("schild", "papier", "namensschild")
    chrom = material("chrom", "chrom")
    m.quader((-0.148, -0.092, 1.10), (0.148, 0.0, 1.465), lack, fase=0.004, ohne="+y")
    # Klappe als Profil (Y, Z) entlang X; die Rückkante bei Y = 0 bleibt offen (keine Fläche zur Wand)
    m.sweep([(-0.152, 0.0, 0.0), (0.152, 0.0, 0.0)],
            [(0.0, 1.465), (-0.096, 1.465), (-0.10, 1.469), (-0.10, 1.484), (-0.095, 1.489), (0.0, 1.50)], lack,
            offen=True)
    m.rf("-y", -0.093, (-0.12, 0.12), (1.44, 1.462), dunkel)
    m.quader((-0.135, -0.095, 1.12), (0.135, -0.092, 1.42), lack, fase=0.002, kanten="-y", ohne="+y")
    m.rf("-y", -0.096, (-0.07, 0.07), (1.37, 1.40), schild)
    for k in range(5):
        x = -0.06 + 0.03 * k
        m.rf("-y", -0.096, (x - 0.004, x + 0.004), (1.24, 1.31), dunkel)
    for z in (1.15, 1.355):
        m.zyl((-0.138, -0.097, z), (-0.138, -0.097, z + 0.035), 0.005, 8, lack)
    m.zyl((0.105, -0.095, 1.17), (0.105, -0.101, 1.17), 0.009, 10, chrom, deckel=(False, True))
    m.rf("-y", -0.102, (0.103, 0.107), (1.164, 1.176), dunkel)


# ------------------------------------------------------------------------------
# Gartenzaun und Hecke (Stücke zum Aneinanderreihen)
# ------------------------------------------------------------------------------


@modell("gartenzaun_stueck")
def gartenzaun_stueck(m):
    """Lattenzaun: zwei Pfosten bei X ±0,50 (auch über die Stücke hinweg 1 m Abstand), zwei Querriegel über die
    ganze Länge mit offenen Enden, 20 Spitzlatten im Raster 0,10 m mit halber Lücke an beiden Enden."""
    holz = material("holz", "#8f6f4e", "zaunholz")
    for x in (-0.5, 0.5):
        m.quader((x - 0.03, -0.012, 0.0), (x + 0.03, 0.03, 0.96), holz, fase=0.004, kanten="z", ohne="-z +z")
        m.loft([[(x + px, py, 0.96) for px, py in rechteck(-0.03, -0.012, 0.03, 0.03)], [(x, 0.009, 1.0)]], holz,
               auto=False)
    for z0 in (0.22, 0.72):
        m.quader((-1.0, -0.012, z0), (1.0, 0.01, z0 + 0.07), holz, fase=0.003, kanten="x", ohne="-x +x")
    for k in range(20):
        x0 = -1.0 + 0.10 * k + 0.015
        x1 = x0 + 0.07
        ecken = [(x0, -0.021, 0.06), (x1, -0.021, 0.06), (x1, -0.021, 0.94), ((x0 + x1) / 2, -0.021, 1.0),
                 (x0, -0.021, 0.94)]
        platte3d(m, ecken, 0.018, holz, oben=(0, -1, 0))


_HECKE_VORNE = [(-0.26, 0.0), (-0.262, 0.2), (-0.265, 0.4), (-0.266, 0.6), (-0.265, 0.8), (-0.262, 1.0),
                (-0.255, 1.18), (-0.24, 1.33), (-0.205, 1.45), (-0.14, 1.525), (-0.05, 1.555)]
_HECKE_PROFIL = _HECKE_VORNE + [(-y, z) for y, z in reversed(_HECKE_VORNE)]


@modell("hecke_stueck")
def hecke_stueck(m):
    """Geschnittene Hecke mit unregelmäßiger, facettierter Oberfläche in zwei Grüntönen. Die Unregelmäßigkeit
    wiederholt sich alle 2,00 m: Die Ecken bei X −1,00 und +1,00 sind gleich, so schließen aneinandergereihte
    Stücke ohne Kante."""
    dunkel = material("pflanze", "#3f5b34", "hecke")
    hell = material("pflanze", "#4b663b", "hecke_hell")
    zufall = random.Random(5)
    NX, NP = 20, len(_HECKE_PROFIL)
    tabelle = [[zufall.random() for _ in range(NP)] for _ in range(NX)]
    phasen = [zufall.uniform(0, 2 * math.pi) for _ in range(NP)]
    punkte = []
    for i in range(NX + 1):
        x = -1.0 + 2.0 * i / NX
        for j, (y, z) in enumerate(_HECKE_PROFIL):
            a, c = _HECKE_PROFIL[max(j - 1, 0)], _HECKE_PROFIL[min(j + 1, NP - 1)]
            ty, tz = c[0] - a[0], c[1] - a[1]
            lg = math.hypot(ty, tz)
            ny, nz = -tz / lg, ty / lg                  # nach außen (Profil läuft vorne hoch, hinten runter)
            v = 0.5 * math.sin(2 * math.pi * 3 * i / NX + phasen[j]) + (tabelle[i % NX][j] * 2 - 1) * 0.5
            if z == 0.0:
                amp, nz = 0.0, 0.0
            else:
                amp = 0.05 if z > 1.4 else 0.04
            punkte.append((x, y + ny * amp * v, z + nz * amp * v))
    flaechen, mats = [], []
    for i in range(NX):
        for j in range(NP - 1):
            a = i * NP + j
            flaechen.append([a, a + NP, a + NP + 1, a + 1])
            mats.append(hell if tabelle[i][j] + tabelle[(i + 1) % NX][j] > 1.1 else dunkel)
    # Stirnseiten bei X −1,00 und +1,00 (nur sichtbar am Ende einer Reihe)
    flaechen.append(list(range(NP)))
    mats.append(dunkel)
    flaechen.append([NX * NP + j for j in reversed(range(NP))])
    mats.append(dunkel)
    m.netz(punkte, flaechen, mats, glatt=None)


# ------------------------------------------------------------------------------
# Kahler Baum
# ------------------------------------------------------------------------------


def _ast(m, pts, radien, seg, mat, boden=False):
    """Ast als Röhre mit Spitze: Ringe senkrecht zum Pfad (Rahmen wird mitgedreht), am Ende ein Punkt.
    boden: erster Ring waagrecht auf Z = 0 (Stammfuß). Der offene Anfang muss im Elternast stecken."""
    P = [Vector(p) for p in pts]
    t = (P[1] - P[0]).normalized()
    ref = Vector((0.0, 0.0, 1.0)) if abs(t.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    n = ref.cross(t).normalized()
    b = t.cross(n)
    ringe = []
    t_alt = t
    for i in range(len(P) - 1):
        if i > 0:
            t_neu = ((P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()).normalized()
            q = t_alt.rotation_difference(t_neu)
            n, b = q @ n, q @ b
            t_alt = t_neu
        rg = []
        for k in range(seg):
            w = 2 * math.pi * k / seg
            p = P[i] + (n * math.cos(w) + b * math.sin(w)) * radien[i]
            if boden and i == 0:
                p.z = 0.0
            rg.append(tuple(p))
        ringe.append(rg)
    ringe.append([tuple(P[-1])])
    m.loft(ringe, mat, glatt=100, auto=False)


def _pfad(start, richtung, laenge, zufall, teile, hebung):
    p, d = Vector(start), Vector(richtung).normalized()
    pts = [p.copy()]
    for _ in range(teile):
        d = (d + Vector((zufall.uniform(-0.2, 0.2), zufall.uniform(-0.2, 0.2), hebung))).normalized()
        p = p + d * (laenge / teile)
        pts.append(p.copy())
    return pts


def _richtung(azimut, hoehe):
    a, e = math.radians(azimut), math.radians(hoehe)
    return Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))


def _entlang(pts, radien, f):
    """Punkt und Radius bei Anteil f (0 … 1) der Pfadlänge."""
    lg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    s = f * sum(lg)
    for i, l in enumerate(lg):
        if s <= l or i == len(lg) - 1:
            u = min(s / l, 1.0)
            return pts[i] + (pts[i + 1] - pts[i]) * u, radien[i] + (radien[i + 1] - radien[i]) * u
        s -= l
    return pts[-1], radien[-1]


def _verjuengt(r0, teile):
    return [r0 * (1 - i / teile) for i in range(teile + 1)]


@modell("baum")
def baum(m):
    """Kahler Laubbaum im Herbst: Stamm mit Wurzelansätzen, ein Mitteltrieb und vier Hauptäste, daran
    Seitenäste und feine Zweige. Jeder Ast beginnt im Inneren seines Elternasts (dünner als dieser an der
    Stelle). Die Krone wird so gestreckt, dass sie genau 2,50 × 2,50 × 5,00 m einnimmt, der Stamm bleibt in
    der Mitte."""
    rinde = material("holz", "#5e5044", "baumrinde")
    zufall = random.Random(BAUM_SAAT)
    aeste = []                                      # (Pfad, Radien, Segmente)
    stamm = [Vector((0, 0, 0)), Vector((0.03, 0.01, 0.7)), Vector((0.05, 0.03, 1.4)), Vector((0.06, 0.05, 2.05)),
             Vector((0.06, 0.06, 2.3))]
    r_stamm = [0.17, 0.14, 0.125, 0.105, 0.0]
    aeste.append((stamm, r_stamm, 8))

    def kind(pfad, radien, f, az, el, laenge, teile, anteil, hebung, seg):
        start, r_eltern = _entlang(pfad, radien, f)
        neu = _pfad(start, _richtung(az, el), laenge, zufall, teile, hebung)
        r = _verjuengt(r_eltern * anteil, teile)
        aeste.append((neu, r, seg))
        return neu, r

    for az, el, f, laenge, anteil in BAUM_HAUPT:
        pfad, r = kind(stamm, r_stamm, f, az, el, laenge, 3, anteil, 0.06, 6)
        for g, dw, lf in ((0.32, -55, 0.55), (0.52, 50, 0.45), (0.72, -35, 0.35)):
            az2 = az + dw + zufall.uniform(-12, 12)
            el2 = max(el - 18 + zufall.uniform(-8, 8), 20)
            p2, r2 = kind(pfad, r, g, az2, el2, laenge * lf + zufall.uniform(-0.1, 0.1), 2, 0.72, 0.08, 4)
            for g3, dz in ((0.3, 35), (0.55, -30), (0.8, 10)):
                kind(p2, r2, g3, az2 + dz + zufall.uniform(-15, 15), el2 + zufall.uniform(5, 20),
                     zufall.uniform(0.25, 0.42), 1, 0.6, 0.0, 3)
        for g3, dz in ((0.86, 40), (0.88, -40)):
            kind(pfad, r, g3, az + dz, el + 8, zufall.uniform(0.3, 0.45), 1, 0.7, 0.0, 3)
    # Wurzelansätze
    for k in range(4):
        a = math.radians(20 + 90 * k + zufall.uniform(-15, 15))
        aeste.append(([Vector((0.0, 0.0, 0.22)), Vector((0.40 * math.cos(a), 0.40 * math.sin(a), 0.0))],
                      [0.07, 0.0], 5))
    # Krone auf 2,50 × 2,50 × 5,00 strecken: jede Seite für sich, damit der Stamm in der Mitte bleibt
    alle = [p for pfad, _, _ in aeste for p in pfad]
    BAUM_ROH["min"] = [round(min(p[i] for p in alle), 3) for i in range(3)]
    BAUM_ROH["max"] = [round(max(p[i] for p in alle), 3) for i in range(3)]
    gr = {}
    for ax in (0, 1):
        gr[ax] = (1.25 / max(p[ax] for p in alle), 1.25 / -min(p[ax] for p in alle))
    sz = 5.0 / max(p.z for p in alle)
    BAUM_ROH["faktoren"] = [round(v, 3) for v in (*gr[0], *gr[1], sz)]

    def strecken(p):
        return Vector((p.x * (gr[0][0] if p.x > 0 else gr[0][1]), p.y * (gr[1][0] if p.y > 0 else gr[1][1]),
                       p.z * sz))

    for i, (pfad, radien, seg) in enumerate(aeste):
        _ast(m, [strecken(p) for p in pfad], radien, seg, rinde, boden=(i == 0))
