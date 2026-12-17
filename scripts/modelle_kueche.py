# -*- coding: utf-8 -*-
"""
Sturmfrei – Küche (Möbel und Geräte).
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).
"""
import math

from bau import R, T, material, modell, rechteck, rund_rechteck
from modelle_tueren import rechteck_pfad


def _buegelgriff(m, x0, x1, z, y_front, abstand, mat, d=0.01):
    """Waagrechter Stangengriff vor einer Front (Y = y_front): runde Stange (Ø d) auf zwei Haltern, die Stange
    steht an beiden Seiten 1,5 cm über, Enden gerundet."""
    y = y_front - abstand
    r = d / 2
    for x in (x0, x1):
        m.zyl((x, y_front, z), (x, y + r * 0.5, z), r * 0.8, 8, mat, deckel=(False, False), roh=True)
    m.dreh([(0.0, 0.0), (r * 0.7, 0.0), (r, r * 0.4), (r, x1 - x0 + 0.03 - r * 0.4), (r * 0.7, x1 - x0 + 0.03),
            (0.0, x1 - x0 + 0.03)], 10, mat, M=T(x0 - 0.015, y, z) @ R(90, "Y"), glatt=50, roh=True)


def _becher(m, x, y, z, r, h, mat, seg=8):
    """Becher/Glas mit offener Oberseite (Wand 4 mm, Boden 1 cm)."""
    m.dreh([(r, 0.0), (r, h), (r - 0.004, h), (r - 0.004, 0.01), (0.0, 0.01)], seg, mat, M=T(x, y, z), w0=0.0)


# ------------------------------------------------------------------------------
# Küchenzeile und Hängeschrank
# ------------------------------------------------------------------------------


@modell("kuechenzeile")
def kuechenzeile(m):
    front = material("lack", "salbei", rau=0.4)
    platte = material("stein", "#6e6961", "arbeitsplatte", rau=0.35)
    stahl = material("metall", "edelstahl", "spuele", rau=0.3)
    sockel = material("plastik", "#3e3c39", "sockelblende")
    korpus = material("plastik", "#2c2b29", "korpus_dunkel")
    chrom = material("chrom", "chrom")
    griff = stahl
    gruen = material("plastik", "#6f8a63", "spuelmittel")
    schwamm = material("stoff", "#b49a4f", "schwamm")
    B = 1.20
    # Sockelblende 5 cm zurückgesetzt, dunkle Korpuskante hinter den Fugen, Seitenwangen in Frontfarbe
    m.quader((-B + 0.018, -0.53, 0.0), (B - 0.018, -0.51, 0.10), sockel, fase=0.001, kanten="-y", ohne="+y")
    m.rf("-y", -0.555, (-B + 0.018, B - 0.018), (0.10, 0.86), korpus)
    m.rf("-z", 0.10, (-B + 0.018, B - 0.018), (-0.58, -0.53), korpus)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * B, sx * (B - 0.018)))
        m.quader((x0, -0.56, 0.0), (x1, 0.0, 0.86), front, fase=0.002, ohne="+y +z")
    # Arbeitsplatte aus Stein (Oberkante genau 0,90, 4 cm stark) mit Ausschnitt für die Spüle,
    # Vorderkante oben gerundet (Sweep), dahinter vier Stücke um den Ausschnitt
    lx0, ly0, lx1, ly1 = -0.50, -0.50, -0.10, -0.12
    def bogen(cx, cz, r, winkel):
        return [(cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))) for a in winkel]

    # Profil (px = Y relativ, py = Z): unten vorn r 2 mm, oben vorn r 4 mm, Vorderkante bei Y −0,60
    kante = ([(0.0, 0.86)] + bogen(-0.022, 0.862, 0.002, (270, 225, 180))
             + bogen(-0.020, 0.896, 0.004, (180, 150, 120, 90)) + [(0.0, 0.90)])
    with m.trafo(T(0, -0.576, 0)):
        m.sweep([(-B, 0, 0), (B, 0, 0)], kante, platte, normale=(0, 0, 1), offen=True)
    k = "-x&+z +x&+z"
    m.quader((-B, -0.576, 0.86), (lx0, -0.02, 0.90), platte, fase=0.003, kanten=k, ohne="+x -y -z")
    m.quader((lx1, -0.576, 0.86), (B, -0.02, 0.90), platte, fase=0.003, kanten=k, ohne="-x -y -z")
    m.quader((lx0, -0.576, 0.86), (lx1, ly0, 0.90), platte, fase=0, ohne="-x +x -y -z")
    m.quader((lx0, ly1, 0.86), (lx1, -0.02, 0.90), platte, fase=0, ohne="-x +x -z")
    # Wandabschlussleiste hinten (Y −0,02 … 0, 2 cm hoch, gerundet)
    m.sweep([(-B, 0, 0), (B, 0, 0)], [(0.0, 0.90), (-0.02, 0.90), (-0.02, 0.912)] + [
        (-0.012 - 0.008 * math.cos(math.radians(a)), 0.912 + 0.008 * math.sin(math.radians(a))) for a in (30, 60, 90)]
        + [(0.0, 0.92)], platte, normale=(0, 0, 1), offen=True)
    # Spüle: Edelstahlrand (2 cm) um den Ausschnitt, Becken mit gerundeten Ecken (18 cm tief), Ablauf
    m.sweep([(lx0, ly0, 0.90), (lx1, ly0, 0.90), (lx1, ly1, 0.90), (lx0, ly1, 0.90)],
            [(-0.022, 0.0), (-0.022, 0.0015), (-0.019, 0.003), (0.0, 0.003), (0.0, 0.0)], stahl, normale=(0, 0, 1),
            zu=True, offen=True)
    ringe = []
    for z, ein, r in ((0.90, 0.0, 0.03), (0.89, 0.002, 0.03), (0.74, 0.012, 0.028), (0.725, 0.02, 0.022),
                      (0.72, 0.03, 0.015)):
        ringe.append([(x, y, z) for x, y in rund_rechteck(lx0 + ein, ly0 + ein, lx1 - ein, ly1 - ein, r, seg=3,
                                                          fest=True)])
    m.loft(ringe, stahl, deckel=(False, True), glatt=60, auto=False)
    xa, ya = (lx0 + lx1) / 2, (ly0 + ly1) / 2
    m.dreh([(0.035, 0.7205), (0.03, 0.7215), (0.0, 0.7215)], 16, stahl, M=T(xa, ya, 0.0), roh=True)
    m.dreh([(0.022, 0.7218), (0.0, 0.7218)], 16, korpus, M=T(xa, ya, 0.0), roh=True)
    # Abtropffläche rechts neben dem Becken: Edelstahlblech mit 6 erhabenen Rippen
    m.quader((-0.10, -0.50, 0.90), (0.26, -0.12, 0.903), stahl, fase=0.001, kanten="+z", ohne="-z")
    for i in range(6):
        x = -0.07 + i * 0.06
        m.quader((x, -0.46, 0.903), (x + 0.008, -0.16, 0.905), stahl, fase=0.001, kanten="+z", ohne="-z")
    # Fronten mit 3–4 mm Fugen: drei Schubladen | Spülenschrank (2 Türen) | Geschirrspüler | Tür + Schublade
    fronten = [(-1.198, -0.602, 0.103, 0.397), (-1.198, -0.602, 0.401, 0.677), (-1.198, -0.602, 0.681, 0.857),
               (-0.598, -0.302, 0.103, 0.857), (-0.298, -0.002, 0.103, 0.857),
               (0.002, 0.598, 0.103, 0.857),
               (0.602, 1.198, 0.103, 0.677), (0.602, 1.198, 0.681, 0.857)]
    for x0, x1, z0, z1 in fronten:
        m.quader((x0, -0.58, z0), (x1, -0.56, z1), front, fase=0.002, ohne="+y")
        xm = (x0 + x1) / 2
        halb = 0.064 if x1 - x0 < 0.4 else 0.096
        _buegelgriff(m, xm - halb, xm + halb, z1 - 0.04, -0.58, 0.022, griff, d=0.012)
    # Einhebel-Mischbatterie mit Bogenauslauf, Perlator und Hebel
    m.dreh([(0.026, 0.0), (0.026, 0.004), (0.022, 0.008), (0.02, 0.06), (0.016, 0.07), (0.0, 0.07)], 16, chrom,
           M=T(-0.30, -0.06, 0.90), glatt=50, roh=True)
    m.rohr([(-0.30, -0.06, 0.96), (-0.30, -0.06, 1.10), (-0.30, -0.075, 1.155), (-0.30, -0.12, 1.175),
            (-0.30, -0.17, 1.158), (-0.30, -0.195, 1.12)], 0.011, 12, chrom, deckel=(False, False), roh=True)
    m.zyl((-0.30, -0.195, 1.12), (-0.30, -0.198, 1.105), 0.012, 12, chrom, deckel=(False, True), roh=True)
    m.sweep([(-0.30, -0.06, 0.97), (-0.30, 0.005 - 0.06, 1.02), (-0.30, 0.03 - 0.06, 1.08)],
            rund_rechteck(-0.007, -0.004, 0.007, 0.004, 0.003, seg=1), chrom, start_oben=(1, 0, 0),
            deckel=(False, True), glatt=50)
    # Spülmittel und Schwamm rechts neben dem Becken
    m.dreh([(0.026, 0.0), (0.027, 0.01), (0.026, 0.13), (0.012, 0.165), (0.007, 0.165), (0.007, 0.185),
            (0.0, 0.185)], 12, gruen, M=T(0.20, -0.07, 0.90), w0=0.0, roh=True)
    m.kissen(0.07, -0.21, 0.16, -0.15, 0.903, 0.93, 0.006, schwamm, seg=1, wulst=0.002)


@modell("haengeschrank")
def haengeschrank(m):
    front = material("lack", "salbei", rau=0.4)
    innen = material("lack", "reinweiss")
    glas = material("glas", "glasblau", "scheibe")
    chrom = material("metall", "edelstahl", "griff_stange", rau=0.25)
    geschirr = material("keramik", "reinweiss")
    z0, z1, TI = 1.45, 2.15, 0.32
    # Korpus außen (vorne und hinten offen)
    m.quader((-0.60, -TI, z0), (0.60, 0.0, z1), front, ohne="+y -y")
    # linkes Fach innen, sichtbar hinter der Glastür, mit Fachboden
    xi0, xi1, yi = -0.582, -0.009, -0.006
    m.rf("-y", yi, (xi0, xi1), (z0 + 0.018, z1 - 0.018), innen)
    m.rf("+x", xi0, (-TI, yi), (z0 + 0.018, z1 - 0.018), innen)
    m.rf("-x", xi1, (-TI, yi), (z0 + 0.018, z1 - 0.018), innen)
    m.rf("+z", z0 + 0.018, (xi0, xi1), (-TI, yi), innen)
    m.rf("-z", z1 - 0.018, (xi0, xi1), (-TI, yi), innen)
    m.quader((xi0, -0.30, 1.79), (xi1, yi, 1.808), innen, ohne="-x +x +y")
    # Glastür links (Rahmen 6 cm), Volltür rechts, Griffe unten zur Mitte hin
    m.sweep(rechteck_pfad(-0.568, z0 + 0.032, -0.032, z1 - 0.032),
            [(-0.03, -TI), (-0.03, -TI - 0.015), (-0.027, -TI - 0.018), (0.027, -TI - 0.018), (0.03, -TI - 0.015),
             (0.03, -TI)], front, normale=(0, 1, 0), zu=True, offen=True)
    m.rf("-y", -TI - 0.009, (-0.538, -0.062), (z0 + 0.062, z1 - 0.062), glas)
    m.quader((0.002, -TI - 0.018, z0 + 0.002), (0.598, -TI, z1 - 0.002), front, fase=0.003, kanten="-y", ohne="+y")
    for xm in (-0.12, 0.12):
        _buegelgriff(m, xm - 0.06, xm + 0.06, z0 + 0.04, -TI - 0.018, 0.015, chrom)
    # Geschirr: Tellerstapel und zwei Becher unten, drei Gläser auf dem Fachboden
    m.dreh([(0.105, 0.0), (0.11, 0.05), (0.0, 0.05)], 10, geschirr, M=T(-0.30, -0.16, z0 + 0.018), w0=0.0)
    for x in (-0.50, -0.10):
        _becher(m, x, -0.15, z0 + 0.018, 0.04, 0.095, geschirr)
    for x in (-0.46, -0.31, -0.16):
        _becher(m, x, -0.15, 1.808, 0.034, 0.11, glas)


# ------------------------------------------------------------------------------
# Herd und Kühlschrank
# ------------------------------------------------------------------------------


@modell("herd")
def herd(m):
    weiss = material("lack", "reinweiss", "email", rau=0.25)     # Herd: emaillierter Stahl
    feld = material("keramik", "tiefschwarz")
    zone = material("leuchtend", "#4a2a22", "kochzone", emit=0)   # nur die vier Kochzonen
    fenster = material("glas", "#1c1f22", "backofenfenster")
    chrom = material("chrom", "chrom")
    knopf = material("plastik", "schwarz")
    # Korpus auf zurückgesetztem Sockel
    m.quader((-0.30, -0.26, 0.02), (0.30, 0.30, 0.885), weiss, fase=0.004, kanten="z", ohne="-z +z")
    m.quader((-0.28, -0.24, 0.0), (0.28, 0.28, 0.02), knopf, ohne="-z +z")
    # Glaskeramik-Kochfeld mit vier Kochzonen (leuchten, wenn der Herd an ist)
    m.quader((-0.30, -0.26, 0.885), (0.30, 0.30, 0.895), feld, fase=0.003, kanten="+z", ohne="-z")
    for x, y, r in ((-0.14, -0.10, 0.09), (0.14, -0.10, 0.07), (-0.14, 0.15, 0.07), (0.14, 0.15, 0.09)):
        m.dreh([(r, 0.001), (0.0, 0.001)], 10, zone, M=T(x, y, 0.895), w0=0.0)
    # Bedienblende: vier Knebel mit Griffsteg, dunkles Uhrenfeld in der Mitte (leuchtet nicht)
    for x in (-0.23, -0.14, 0.14, 0.23):
        m.dreh([(0.019, 0.0), (0.019, 0.003), (0.017, 0.005), (0.016, 0.014), (0.013, 0.016), (0.0, 0.016)], 16,
               knopf, M=T(x, -0.26, 0.815) @ R(90, "X"), w0=0.0, glatt=50, roh=True)
        m.quader((x - 0.003, -0.285, 0.802), (x + 0.003, -0.276, 0.828), knopf, ohne="+y")
    m.rf("-y", -0.261, (-0.05, 0.05), (0.795, 0.835), knopf)
    # Backofentür mit Fenster und Griffstange, Schublade darunter
    m.quader((-0.295, -0.28, 0.135), (0.295, -0.26, 0.745), weiss, fase=0.003, kanten="-y", ohne="+y")
    m.rf("-y", -0.281, (-0.20, 0.20), (0.30, 0.60), fenster)
    _buegelgriff(m, -0.24, 0.24, 0.705, -0.28, 0.02, chrom, d=0.012)
    m.quader((-0.295, -0.28, 0.025), (0.295, -0.26, 0.128), weiss, fase=0.003, kanten="-y", ohne="+y")
    m.rf("-y", -0.281, (-0.12, 0.12), (0.10, 0.11), knopf)


@modell("kuehlschrank")
def kuehlschrank(m):
    weiss = material("lack", "reinweiss")
    innen = material("plastik", "reinweiss")
    glas = material("glas", "#c9d6dc", "kuehlglas", alpha=0.5)
    grau = material("plastik", "hellgrau")
    dunkel = material("plastik", "schwarz")
    pack = material("schild", "#dfe4e2", "verpackung")
    W, TI, H = 0.30, 0.325, 1.80
    # Gehäuse (vorne offen, die Tür ist ein eigenes Modell)
    m.quader((-W, -TI, 0.0), (W, TI, H), weiss, fase=0.005, kanten="+z z", ohne="-y -z")
    m.rf("-y", -TI, (-W, -0.26), (0.0, H), weiss)
    m.rf("-y", -TI, (0.26, W), (0.0, H), weiss)
    m.rf("-y", -TI, (-0.26, 0.26), (1.76, H), weiss)
    m.rf("-y", -TI, (-0.26, 0.26), (0.0, 0.06), weiss)
    m.rf("-y", -TI - 0.001, (-0.24, 0.24), (0.005, 0.016), dunkel)
    # Innenraum
    m.rf("-y", 0.285, (-0.26, 0.26), (0.06, 1.76), innen)
    m.rf("+x", -0.26, (-TI, 0.285), (0.06, 1.76), innen)
    m.rf("-x", 0.26, (-TI, 0.285), (0.06, 1.76), innen)
    m.rf("-z", 1.76, (-0.26, 0.26), (-TI, 0.285), innen)
    m.rf("+z", 0.06, (-0.26, 0.26), (-TI, 0.285), innen)
    # drei Glasböden mit Kante, darunter zwei geschlossene Gemüseschubladen
    for z in (0.62, 0.95, 1.28):
        m.quader((-0.26, -0.22, z), (0.26, 0.285, z + 0.006), glas, ohne="-x +x +y")
        m.quader((-0.26, -0.23, z - 0.006), (0.26, -0.22, z + 0.012), grau, ohne="-x +x +y")
    for x0, x1 in ((-0.255, -0.005), (0.005, 0.255)):
        m.quader((x0, -0.27, 0.062), (x1, 0.28, 0.29), grau, fase=0.004, kanten="-y", ohne="-z +y")
        xm = (x0 + x1) / 2
        m.quader((xm - 0.05, -0.276, 0.25), (xm + 0.05, -0.27, 0.265), dunkel, ohne="+y")
    # Inhalt: Dose (auf den Schubladen), Milch, Joghurts, Käse, Reste, Saftflasche
    m.quader((-0.20, -0.10, 0.291), (0.0, 0.05, 0.385), grau, fase=0.004, kanten="+z z", ohne="-z")
    m.sweep([(0.10, -0.12, 0.626), (0.10, -0.12, 0.80)], rechteck(-0.035, -0.035, 0.035, 0.035), pack,
            normale=(0, 1, 0), deckel=(False, False))
    m.sweep([(0.065, -0.12, 0.80), (0.135, -0.12, 0.80)], [(-0.035, 0.0), (0.035, 0.0), (0.0, 0.03)], pack,
            normale=(0, 0, 1))
    for x in (-0.18, -0.09):
        m.zyl((x, -0.10, 0.626), (x, -0.10, 0.696), 0.035, 8, pack, deckel=(False, True))
    m.quader((-0.20, -0.05, 0.956), (-0.02, 0.07, 1.016), pack, ohne="-z")
    m.quader((0.02, -0.12, 1.286), (0.20, 0.03, 1.366), grau, fase=0.004, kanten="+z z", ohne="-z")
    m.dreh([(0.035, 0.0), (0.035, 0.17), (0.016, 0.21), (0.016, 0.235), (0.0, 0.235)], 8, glas,
           M=T(-0.14, 0.12, 1.286), w0=0.0)
    # Tür: Scharnier unten links an der Gehäusevorderkante
    m.punkt("kuehlschrank_tuer", (-W, -TI, 0.02))


@modell("kuehlschrank_tuer")
def kuehlschrank_tuer(m):
    weiss = material("lack", "reinweiss")
    dichtung = material("gummi", "#8f8c86", "kuehlschrankdichtung")
    innen = material("plastik", "reinweiss")
    chrom = material("metall", "edelstahl", "griff_stange", rau=0.25)
    B, H = 0.597, 1.78
    m.quader((0.0, -0.055, 0.0), (B, -0.02, H), weiss, fase=0.006, kanten="-y", ohne="+y")
    # Rückseite: Dichtungsrahmen, Innenverkleidung, drei Abstellfächer mit Kante
    r = 0.03
    for a, b in (((0.0, 0.0), (r, H)), ((B - r, 0.0), (B, H)), ((r, 0.0), (B - r, r)), ((r, H - r), (B - r, H))):
        m.quader((a[0], -0.02, a[1]), (b[0], 0.0, b[1]), dichtung, ohne="-y")
    m.rf("+y", -0.02, (r, B - r), (r, H - r), innen)
    for z in (0.30, 0.75, 1.20):
        m.quader((0.05, -0.02, z), (B - 0.05, -0.005, z + 0.008), innen, ohne="-y +y")
        m.quader((0.05, -0.005, z), (B - 0.05, -0.001, z + 0.07), innen, ohne="-z")
    # Griffstange an der freien Seite
    m.sweep([(B - 0.04, -0.055, 0.85), (B - 0.04, -0.08, 0.87), (B - 0.04, -0.08, 1.43), (B - 0.04, -0.055, 1.45)],
            rund_rechteck(-0.006, -0.012, 0.006, 0.012, 0.004, seg=1), chrom, normale=(1, 0, 0),
            deckel=(False, False), glatt=40, schnitt=((0, 1, 0), (0, 1, 0)))


# ------------------------------------------------------------------------------
# Geräte
# ------------------------------------------------------------------------------


@modell("mikrowelle")
def mikrowelle(m):
    gehaeuse = material("metall", "alu")
    tuer = material("plastik", "schwarz")
    fenster = material("glas", "#1c1f22", "backofenfenster")
    blende = material("plastik", "anthrazit")
    anzeige = material("plastik", "lcd")
    m.quader((-0.23, -0.16, 0.012), (0.23, 0.175, 0.28), gehaeuse, fase=0.006, kanten="+z z")
    # Tür mit Sichtfenster und Griffleiste
    m.quader((-0.225, -0.17, 0.02), (0.095, -0.16, 0.272), tuer, fase=0.003, kanten="-y", ohne="+y")
    m.rf("-y", -0.171, (-0.19, 0.03), (0.06, 0.232), fenster)
    m.quader((0.07, -0.18, 0.07), (0.085, -0.17, 0.222), tuer, ohne="+y")
    # Bedienfeld: Anzeige, Drehknopf, zwei Tasten
    m.rf("-y", -0.161, (0.10, 0.222), (0.02, 0.272), blende)
    m.rf("-y", -0.162, (0.125, 0.20), (0.222, 0.25), anzeige)
    m.dreh([(0.022, 0.0), (0.022, 0.012), (0.0, 0.012)], 8, tuer, M=T(0.1625, -0.161, 0.15) @ R(90, "X"), w0=0.0)
    for z in (0.08, 0.05):
        m.quader((0.13, -0.165, z), (0.195, -0.161, z + 0.018), tuer, ohne="+y")
    # Füße
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.zyl((sx * 0.19, sy * 0.12, 0.0), (sx * 0.19, sy * 0.12, 0.012), 0.012, 8, tuer, deckel=(True, False))


@modell("wasserkocher")
def wasserkocher(m):
    stahl = material("metall", "edelstahl")
    schwarz = material("plastik", "schwarz")
    fenster = material("glas", "#9fb6c4", "wasserfenster")
    # Sockel, Kanne (unten schwarzer Ring, oben eingezogen) mit Deckel und Knauf
    m.dreh([(0.0, 0.0), (0.078, 0.0), (0.078, 0.012), (0.0, 0.012)], 12, schwarz, w0=0.0)
    m.dreh([(0.075, 0.012), (0.078, 0.022), (0.077, 0.05), (0.07, 0.17), (0.06, 0.205), (0.056, 0.212)], 12, stahl,
           w0=0.0, glatt=40, mats=[schwarz, stahl, stahl, stahl, stahl])
    m.dreh([(0.056, 0.212), (0.052, 0.222), (0.0, 0.226)], 12, schwarz, w0=0.0, glatt=40)
    m.quader((-0.012, -0.02, 0.226), (0.012, 0.02, 0.236), schwarz, fase=0.003, kanten="+z", ohne="-z")
    # Griff hinten (+Y) mit Schalter, Ausgießer vorne
    m.sweep([(0.0, 0.045, 0.195), (0.0, 0.10, 0.205), (0.0, 0.112, 0.17), (0.0, 0.112, 0.07), (0.0, 0.10, 0.04),
             (0.0, 0.062, 0.04)], rund_rechteck(-0.012, -0.015, 0.012, 0.015, 0.006, seg=1), schwarz,
            normale=(1, 0, 0), deckel=(False, False), glatt=40)
    m.quader((-0.008, 0.10, 0.022), (0.008, 0.115, 0.04), schwarz, ohne="-y")
    m.loft([[(-0.022, -0.05, 0.165), (0.022, -0.05, 0.165), (0.022, -0.05, 0.198), (-0.022, -0.05, 0.198)],
            [(-0.011, -0.10, 0.196), (0.011, -0.10, 0.196), (0.011, -0.10, 0.208), (-0.011, -0.10, 0.208)]],
           stahl, deckel=(False, True))
    # Wasserstandsfenster rechts, folgt der Schräge der Kanne
    aussen = [(0.0785, -0.012, 0.05), (0.0785, 0.012, 0.05), (0.0727, 0.012, 0.15), (0.0727, -0.012, 0.15)]
    innen_ = [(x - 0.0075, y, z) for x, y, z in aussen]
    m.loft([innen_, aussen], fenster, deckel=(False, True))


@modell("toaster")
def toaster(m):
    stahl = material("metall", "edelstahl")
    schwarz = material("plastik", "schwarz")
    schlitz = material("plastik", "tiefschwarz")
    prof = rund_rechteck(-0.085, 0.0, 0.085, 0.19, 0.03, seg=3)
    m.sweep([(-0.122, 0, 0), (0.122, 0, 0)], prof, stahl, normale=(0, 0, 1), deckel=(False, False), glatt=50)
    m.sweep([(-0.134, 0, 0), (-0.122, 0, 0)], prof, schwarz, normale=(0, 0, 1), deckel=(True, False), glatt=50)
    m.sweep([(0.122, 0, 0), (0.134, 0, 0)], prof, schwarz, normale=(0, 0, 1), deckel=(False, True), glatt=50)
    for y0, y1 in ((-0.048, -0.016), (0.016, 0.048)):
        m.rf("+z", 0.191, (-0.095, 0.095), (y0, y1), schlitz)
    # Hebel und Bräunungsregler auf der Stirnseite (+X), Krümelschublade vorne
    m.quader((0.134, -0.014, 0.115), (0.146, 0.014, 0.132), schwarz, fase=0.003, kanten="+x", ohne="-x")
    m.dreh([(0.013, 0.0), (0.013, 0.01), (0.0, 0.01)], 8, schwarz, M=T(0.134, 0.0, 0.055) @ R(90, "Y"), w0=0.0)
    m.rf("-y", -0.086, (-0.10, 0.10), (0.034, 0.046), schwarz)


# ------------------------------------------------------------------------------
# Esstisch, Stuhl, Mülleimer, Napf
# ------------------------------------------------------------------------------


@modell("esstisch")
def esstisch(m):
    holz = material("holz", "eiche")
    laeufer = material("stoff", "#a99d86", "laeufer_leinen")
    m.quader((-0.80, -0.45, 0.71), (0.80, 0.45, 0.75), holz, fase=0.005, kanten="+z z")
    # leicht verjüngte Beine mit Fase
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 0.70, sy * 0.35
            oben = [(cx + dx, cy + dy, 0.71) for dx, dy in rechteck(-0.035, -0.035, 0.035, 0.035, 0.006)]
            unten = [(cx + dx, cy + dy, 0.0) for dx, dy in rechteck(-0.025, -0.025, 0.025, 0.025, 0.005)]
            m.loft([unten, oben], holz, deckel=(False, False))
    # Zargen
    for sy in (-1, 1):
        y0, y1 = sorted((sy * 0.335, sy * 0.355))
        m.quader((-0.665, y0, 0.62), (0.665, y1, 0.71), holz, ohne="-x +x +z")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.685, sx * 0.705))
        m.quader((x0, -0.315, 0.62), (x1, 0.315, 0.71), holz, ohne="-y +y +z")
    # Tischläufer, an den Enden herabhängend
    m.quader((-0.80, -0.18, 0.75), (0.80, 0.18, 0.752), laeufer, ohne="-z -x +x")
    for sx in (-1, 1):
        m.rf("+x" if sx > 0 else "-x", sx * 0.802, (-0.18, 0.18), (0.65, 0.752), laeufer)


@modell("stuhl_kueche")
def stuhl_kueche(m):
    holz = material("holz", "buche")
    polster = material("stoff", "salbei")
    # Sitz mit Polsterauflage
    m.quader((-0.22, -0.24, 0.425), (0.22, 0.20, 0.46), holz, fase=0.004, kanten="+z")
    m.kissen(-0.20, -0.22, 0.20, 0.17, 0.459, 0.485, 0.03, polster, seg=1, wulst=0.004)
    # Vorderbeine, Hinterbeine als durchgehende Lehnenpfosten (unten und oben waagrecht abgeschnitten)
    prof = rechteck(-0.0175, -0.0175, 0.0175, 0.0175, 0.004)
    for sx in (-1, 1):
        x = sx * 0.19
        m.sweep([(x, -0.20, 0.0), (x, -0.20, 0.425)], prof, holz, normale=(0, 1, 0), deckel=(False, False))
        m.sweep([(x, 0.215, 0.0), (x, 0.17, 0.425), (x * 0.95, 0.22, 0.90)], prof, holz, normale=(1, 0, 0),
                deckel=(False, True), schnitt=((0, 0, 1), (0, 0, 1)))
    # Lehne: gebogenes oberes Brett, schmale Sprosse
    m.sweep([(-0.172, 0.212, 0.83), (0.0, 0.232, 0.83), (0.172, 0.212, 0.83)], rechteck(-0.01, -0.05, 0.01, 0.05),
            holz, normale=(0, 0, 1), deckel=(False, False))
    m.quader((-0.175, 0.183, 0.60), (0.175, 0.199, 0.65), holz, ohne="-x +x")
    # Zargen unter dem Sitz und Fußstreben
    m.quader((-0.1725, -0.21, 0.37), (0.1725, -0.19, 0.425), holz, ohne="-x +x +z")
    m.quader((-0.1725, 0.165, 0.37), (0.1725, 0.185, 0.425), holz, ohne="-x +x +z")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.18, sx * 0.20))
        m.quader((x0, -0.1825, 0.37), (x1, 0.165, 0.425), holz, ohne="-y +y +z")
        m.stab((sx * 0.19, -0.1825, 0.13), (sx * 0.19, 0.195, 0.13), 0.018, 0.018, holz, normale=(0, 0, 1),
               deckel=(False, False))


@modell("muelleimer_kueche")
def muelleimer_kueche(m):
    stahl = material("metall", "edelstahl")
    schwarz = material("plastik", "schwarz")
    m.dreh([(0.0, 0.0), (0.13, 0.0), (0.138, 0.015)], 12, schwarz, w0=0.0)
    m.dreh([(0.138, 0.015), (0.145, 0.03), (0.145, 0.55), (0.141, 0.558)], 12, stahl, w0=0.0, glatt=40)
    m.dreh([(0.146, 0.553), (0.146, 0.565), (0.12, 0.59), (0.0, 0.60)], 12, stahl, w0=0.0, glatt=40)
    # Scharnier hinten, Pedal vorne
    m.quader((-0.04, 0.135, 0.535), (0.04, 0.152, 0.57), schwarz, fase=0.003, ohne="-y")
    m.quader((-0.05, -0.16, 0.012), (0.05, -0.125, 0.035), schwarz, fase=0.003, kanten="+z -y", ohne="+y")


@modell("fressnapf")
def fressnapf(m):
    napf = material("keramik", "altrosa")
    futter = material("pflanze", "#7a5233", "trockenfutter")
    m.dreh([(0.0, 0.0), (0.088, 0.0), (0.09, 0.004), (0.072, 0.058), (0.068, 0.06), (0.064, 0.058), (0.055, 0.012),
            (0.0, 0.012)], 12, napf, w0=0.0, glatt=40)
    # Trockenfutter als flacher Hügel
    m.dreh([(0.061, 0.038), (0.04, 0.045), (0.015, 0.05), (0.0, 0.051)], 12, futter, w0=0.0, glatt=60)
