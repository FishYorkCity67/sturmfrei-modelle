# -*- coding: utf-8 -*-
"""
Sturmfrei – Keller.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Freie Möbel werden beim Bauen mittig gesetzt.
"""
import math

import modelle_lebewesen
from bau import R, T, material, modell, platte3d, rechteck


# ------------------------------------------------------------------------------
# Hilfen
# ------------------------------------------------------------------------------


def _platte_rundloch(m, x0, x1, z0, z1, y, cx, cz, r, seg, mat):
    """Senkrechte Platte bei y, sichtbar von −Y, mit rundem Loch um (cx, cz). Die Lochecken liegen bei den Winkeln
    k · 360°/seg (wie ein Drehkörper mit w0 = 0), die vier Plattenecken kommen in die passenden Felder."""
    ecken = [(x1, z1), (x0, z1), (x0, z0), (x1, z0)]
    ewinkel = [math.atan2(ez - cz, ex - cx) % (2 * math.pi) for ex, ez in ecken]

    def strahl(a):
        dx, dz = math.cos(a), math.sin(a)
        t = min(v for v in ((x1 - cx) / dx if dx > 1e-9 else None, (x0 - cx) / dx if dx < -1e-9 else None,
                            (z1 - cz) / dz if dz > 1e-9 else None, (z0 - cz) / dz if dz < -1e-9 else None)
                if v is not None)
        return (cx + t * dx, cz + t * dz)

    punkte, flaechen = [], []
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        ring_ = [(cx + r * math.cos(a0), cz + r * math.sin(a0)), strahl(a0)]
        ring_ += [ecken[i] for i in sorted(range(4), key=lambda i: ewinkel[i]) if a0 < ewinkel[i] < a1]
        ring_ += [strahl(a1), (cx + r * math.cos(a1), cz + r * math.sin(a1))]
        b = len(punkte)
        punkte += [(px, y, pz) for px, pz in ring_]
        flaechen.append((list(range(b, b + len(ring_))), (0, -1, 0)))
    modelle_lebewesen.netz_zu(m, punkte, flaechen, mat, glatt=None)


def _karton(m, M, B, TI, H, pappe, band, etikett=None, griff=None, wulst=0.002):
    """Zugeklappter Karton B × TI × H, Ursprung unten in der Mitte: Wände leicht gewölbt, Klebeband in H-Form,
    vorne optional ein Etikett (schild), an den Schmalseiten optional Grifflöcher."""
    bx, by = B / 2, TI / 2
    with m.trafo(M):
        m.loft([[(x, y, z) for x, y in rechteck(-bx - w, -by - w, bx + w, by + w)]
                for z, w in ((0.0, 0.0), (H / 2, wulst), (H, 0.0))], pappe, deckel=(True, True), glatt=30, auto=False)
        # Band über die Naht der Deckelklappen und an den Stirnseiten herunter
        m.rf("+z", H + 0.001, (-bx - 0.002, bx + 0.002), (-0.024, 0.024), band)
        for sx in (-1, 1):
            m.rf("+x" if sx > 0 else "-x", sx * (bx + 0.002), (-0.024, 0.024), (H - 0.06, H + 0.001), band)
            # quer über die Klappenenden und vorne/hinten herunter (H-Form)
            xc = sx * (bx - 0.03)
            m.rf("+z", H + 0.002, (xc - 0.024, xc + 0.024), (-by - 0.002, by + 0.002), band)
            for sy in (-1, 1):
                m.rf("+y" if sy > 0 else "-y", sy * (by + 0.002), (xc - 0.024, xc + 0.024), (H - 0.06, H + 0.002), band)
        if etikett is not None:
            m.rf("-y", -by - 0.003, (-bx + 0.05, -bx + 0.05 + min(0.15, B * 0.4)), (H * 0.42, H * 0.68), etikett)
        if griff is not None:
            zg = H - 0.095
            for sx in (-1, 1):
                m.poly([(sx * (bx + 0.003), y, zg + z) for y, z in
                        ((-0.035, -0.015), (0.035, -0.015), (0.048, -0.007), (0.048, 0.007), (0.035, 0.015),
                         (-0.035, 0.015), (-0.048, 0.007), (-0.048, -0.007))], griff, (sx, 0, 0))


# ------------------------------------------------------------------------------
# Waschmaschine
# ------------------------------------------------------------------------------


@modell("waschmaschine")
def waschmaschine(m):
    weiss = material("lack", "reinweiss")
    blende = material("plastik", "hellgrau")
    dunkel = material("plastik", "anthrazit")
    glas = material("glas", "#c9d6dc", "bullauge", alpha=0.35)
    chrom = material("chrom", "chrom")
    trommel = material("metall", "edelstahl")
    yv, cz, rl = -0.26, 0.42, 0.165          # Gehäusefront, Mitte des Bullauges, Radius des Einstiegs
    M = T(0.0, yv, cz) @ R(90, "X")           # lokale Z-Achse zeigt nach vorne (−Y)
    for x in (-0.25, 0.25):
        for y in (-0.22, 0.25):
            m.zyl((x, y, 0.0), (x, y, 0.015), 0.02, 8, blende, deckel=(True, False))
    # Gehäuse, Front mit Einstiegsloch, Deckplatte, Bedienblende
    m.quader((-0.30, yv, 0.015), (0.30, 0.30, 0.835), weiss, fase=0.006, kanten="z", ohne="-y +z")
    _platte_rundloch(m, -0.30, 0.30, 0.015, 0.735, yv, 0.0, cz, rl, 12, weiss)
    m.quader((-0.30, yv - 0.005, 0.835), (0.30, 0.30, 0.85), weiss, fase=0.004, kanten="+z")
    m.quader((-0.30, yv - 0.005, 0.735), (0.30, yv + 0.01, 0.835), blende, ohne="+y +z")
    # Waschmittelschublade, Anzeige, Tasten, Programmwahlknopf mit Markierungen
    m.quader((-0.285, yv - 0.01, 0.748), (-0.10, yv - 0.005, 0.825), blende, fase=0.002, kanten="-y", ohne="+y")
    m.rf("-y", yv - 0.011, (-0.27, -0.20), (0.758, 0.772), dunkel)
    m.rf("-y", yv - 0.006, (-0.04, 0.09), (0.775, 0.81), dunkel)
    for x in (-0.025, 0.025, 0.075):
        m.quader((x - 0.015, yv - 0.009, 0.75), (x + 0.015, yv - 0.005, 0.762), dunkel, ohne="+y")
    m.dreh([(0.034, 0.0), (0.034, 0.012), (0.03, 0.018), (0.0, 0.02)], 12, chrom, mats=[chrom, chrom, blende],
           M=T(0.19, yv - 0.005, 0.785) @ R(90, "X"), glatt=40)
    m.quader((0.188, yv - 0.027, 0.792), (0.192, yv - 0.023, 0.812), dunkel)
    for k in range(7):
        a = math.radians(15 + 25 * k)
        x, z = 0.19 + 0.047 * math.cos(a), 0.785 + 0.044 * math.sin(a)
        m.rf("-y", yv - 0.006, (x - 0.003, x + 0.003), (z - 0.003, z + 0.003), dunkel)
    # Tür: Ring mit Chromrand, gewölbtes Glas, Scharniere links, Griff rechts
    m.dreh([(0.205, 0.0), (0.205, 0.016), (0.197, 0.031), (0.184, 0.038), (0.166, 0.038), (0.156, 0.032)], 12,
           blende, mats=[blende, blende, blende, chrom, chrom], M=M, w0=0.0, glatt=40)
    m.dreh([(0.156, 0.032), (0.12, 0.040), (0.0, 0.046)], 12, glas, M=M, w0=0.0, glatt=40)
    for dz in (0.06, -0.10):
        m.quader((-0.222, yv - 0.03, cz + dz), (-0.198, yv, cz + dz + 0.04), blende, fase=0.003, ohne="+y")
    m.quader((0.195, yv - 0.045, cz - 0.05), (0.226, yv - 0.02, cz + 0.05), blende, fase=0.005)
    # hinter dem Glas: Gummimanschette und Trommel. Die Ringe laufen von vorne nach hinten, dadurch zeigen die
    # Flächen zur Achse und sind durch das Bullauge zu sehen; dazu drei Mitnehmerrippen.
    prof = [(rl, 0.0), (0.15, -0.03), (0.17, -0.06), (0.23, -0.07), (0.23, -0.40)]
    ringe = [[(r * math.cos(math.pi * k / 6), r * math.sin(math.pi * k / 6), z) for k in range(12)] for r, z in prof]
    m.loft(ringe + [[(0.0, 0.0, -0.40)]], blende, mats=[blende, blende, trommel, trommel, trommel], glatt=40, M=M,
           auto=False)
    for w in (90, 210, 330):
        with m.trafo(M @ R(w, "Z")):
            m.quader((0.20, -0.018, -0.36), (0.23, 0.018, -0.10), trommel, fase=0.004, kanten="-x", ohne="+x")
    # Klappe für das Flusensieb unten rechts
    m.quader((0.17, yv - 0.003, 0.04), (0.27, yv, 0.11), weiss, fase=0.002, kanten="-y", ohne="+y")


# ------------------------------------------------------------------------------
# Kellerregal
# ------------------------------------------------------------------------------


def _dose(m, x, y, z, r, h, blech, etikett):
    """Farbdose aus Blech mit Etikett rundum und eingedrücktem Deckel."""
    m.dreh([(r, 0.0), (r, 0.015), (r, h - 0.02), (r - 0.003, h), (0.0, h - 0.003)], 8, blech,
           mats=[blech, etikett, blech, blech], M=T(x, y, z), glatt=50)


def _glas(m, x, y, z, r, h, glas, inhalt, deckel):
    """Einmachglas mit Inhalt und Schraubdeckel."""
    m.zyl((x, y, z), (x, y, z + h - 0.012), r, 8, glas, deckel=(False, False))
    m.zyl((x, y, z + 0.003), (x, y, z + (h - 0.012) * 0.82), r - 0.004, 8, inhalt, deckel=(False, True))
    m.zyl((x, y, z + h - 0.013), (x, y, z + h), r + 0.002, 8, deckel, deckel=(False, True))


@modell("kellerregal")
def kellerregal(m):
    stahl = material("metall", "#a7abae", "verzinkt")
    pappe = material("papier", "pappe", rau=0.85)
    band = material("plastik", "#a4794a", "packband")
    etikett = material("schild", "papier", "etikett")
    glas = material("glas", "#c9d6dc", "einmachglas", alpha=0.35)
    inhalt = material("plastik", "#b4462e", "eingemachtes")
    gummi = material("gummi", "schwarz")
    # vier Winkelpfosten (L-Profil) auf Kunststofffüßen, fünf Blechböden, Kreuzverband hinten
    for sx in (-1, 1):
        for sy in (-1, 1):
            prof = [(0.0, 0.0), (0.035, 0.0), (0.035, 0.003), (0.003, 0.003), (0.003, 0.035), (0.0, 0.035)]
            m.sweep([(sx * 0.60, sy * 0.20, 0.008), (sx * 0.60, sy * 0.20, 1.80)],
                    [(-sx * a, -sy * b) for a, b in prof], stahl, normale=(0, 1, 0), deckel=(False, True))
            xa, xb = sorted((sx * 0.60, sx * 0.563))
            ya, yb = sorted((sy * 0.20, sy * 0.163))
            m.quader((xa, ya, 0.0), (xb, yb, 0.008), gummi, fase=0.0, ohne="-z")
    # Böden aus Blech: Oberseite, ringsum 30 mm nach unten gekantet, unten 12 mm Rücklauf nach innen
    kante = [(0.0, 0.0), (0.0, -0.03), (0.012, -0.03), (0.012, -0.0285), (0.0015, -0.0285), (0.0015, -0.0015)]
    x0, x1, y0, y1 = -0.597, 0.597, -0.197, 0.197
    for zt in (0.10, 0.52, 0.94, 1.36, 1.80):
        m.rf("+z", zt, (x0, x1), (y0, y1), stahl)
        m.sweep([(x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)], kante, stahl, normale=(0, 0, 1), zu=True,
                offen=True)
        m.rf("-z", zt - 0.0015, (x0 + 0.0015, x1 - 0.0015), (y0 + 0.0015, y1 - 0.0015), stahl)
        # Schrauben an den Pfosten: außen an der Seite, vorne zusätzlich an der Front
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.dreh([(0.0045, 0.0), (0.0045, 0.002), (0.0035, 0.003), (0.0, 0.003)], 6, stahl, roh=True,
                       M=T(sx * 0.60, sy * 0.182, zt - 0.015) @ R(sx * 90, "Y"))
            m.dreh([(0.0045, 0.0), (0.0045, 0.002), (0.0035, 0.003), (0.0, 0.003)], 6, stahl, roh=True,
                   M=T(sx * 0.582, -0.20, zt - 0.015) @ R(90, "X"))
    m.stab((-0.58, 0.201, 0.12), (0.58, 0.201, 1.32), 0.02, 0.002, stahl, normale=(0, 1, 0))
    m.stab((0.58, 0.204, 0.12), (-0.58, 0.204, 1.32), 0.02, 0.002, stahl, normale=(0, 1, 0))
    # unten zwei Umzugskartons und eine große Farbdose
    _karton(m, T(-0.33, 0.0, 0.10) @ R(3, "Z"), 0.40, 0.30, 0.30, pappe, band, etikett)
    _karton(m, T(0.14, 0.01, 0.10) @ R(-4, "Z"), 0.34, 0.28, 0.26, pappe, band, etikett)
    _dose(m, 0.47, -0.02, 0.10, 0.09, 0.20, stahl, etikett)
    # zweiter Boden: Farbdosen und ein flacher Karton
    for x, r, h in ((-0.46, 0.085, 0.19), (-0.27, 0.085, 0.19), (-0.10, 0.06, 0.13), (0.03, 0.06, 0.13)):
        _dose(m, x, -0.03, 0.52, r, h, stahl, etikett)
    _karton(m, T(0.34, 0.0, 0.52) @ R(2, "Z"), 0.38, 0.30, 0.22, pappe, band, etikett)
    # dritter Boden: Einmachgläser, vorne kleine, hinten große
    for i, x in enumerate((-0.49, -0.38, -0.27, -0.16)):
        _glas(m, x, -0.09, 0.94, 0.045, 0.14, glas, inhalt, stahl)
    for x in (-0.43, -0.30):
        _glas(m, x, 0.06, 0.94, 0.055, 0.18, glas, inhalt, stahl)
    _karton(m, T(0.30, 0.0, 0.94) @ R(-3, "Z"), 0.40, 0.30, 0.30, pappe, band, etikett)
    # vierter Boden: zwei Kartons
    _karton(m, T(-0.30, 0.0, 1.36) @ R(2, "Z"), 0.40, 0.30, 0.30, pappe, band, etikett)
    _karton(m, T(0.20, 0.0, 1.36) @ R(-2, "Z"), 0.36, 0.30, 0.22, pappe, band, etikett)


# ------------------------------------------------------------------------------
# Heizkessel
# ------------------------------------------------------------------------------


@modell("heizkessel")
def heizkessel(m):
    weiss = material("lack", "reinweiss")
    dunkel = material("plastik", "anthrazit")
    anzeige = material("leuchtend", "#7fc3e8", "kesselanzeige", emit=0.5)
    kupfer = material("metall", "kupfer")
    alu = material("metall", "alu")
    rot = material("plastik", "rot")
    for x in (-0.25, 0.25):
        for y in (-0.23, 0.15):
            m.zyl((x, y, 0.0), (x, y, 0.02), 0.02, 8, alu, deckel=(True, False))
    # Gehäuse mit Fronttür, Griffmulde und Lüftungsschlitzen
    m.quader((-0.30, -0.28, 0.02), (0.30, 0.20, 1.22), weiss, fase=0.01)
    m.quader((-0.285, -0.285, 0.06), (0.285, -0.28, 1.00), weiss, fase=0.003, kanten="-y", ohne="+y")
    m.rf("-y", -0.286, (-0.10, 0.10), (0.962, 0.974), dunkel)
    for z in (0.10, 0.125, 0.15, 0.175):
        m.rf("-y", -0.286, (-0.20, 0.20), (z, z + 0.009), dunkel)
    # Bedienfeld: Anzeige, Hauptschalter, Tasten, zwei Drehknöpfe
    m.quader((-0.27, -0.288, 1.03), (0.27, -0.28, 1.19), dunkel, fase=0.004, kanten="-y", ohne="+y")
    m.rf("-y", -0.289, (-0.21, -0.08), (1.115, 1.165), anzeige)
    m.quader((-0.05, -0.295, 1.06), (-0.015, -0.288, 1.09), rot, fase=0.002, ohne="+y")
    for x in (-0.205, -0.165, -0.125):
        m.quader((x - 0.012, -0.292, 1.065), (x + 0.012, -0.288, 1.08), alu, ohne="+y")
    for x in (0.08, 0.19):
        m.dreh([(0.026, 0.0), (0.026, 0.014), (0.021, 0.02), (0.0, 0.021)], 10, alu,
               M=T(x, -0.288, 1.11) @ R(90, "X"), glatt=40)
        m.quader((x - 0.002, -0.311, 1.118), (x + 0.002, -0.306, 1.132), dunkel)
    # Rohre oben: drei Kupferleitungen und die Gasleitung mit Kugelhähnen, zur Wand (+Y) abgebogen
    for x, mat in ((-0.21, kupfer), (-0.14, kupfer), (-0.07, kupfer), (0.0, alu)):
        m.rohr([(x, 0.05, 1.20), (x, 0.05, 1.33), (x, 0.075, 1.372), (x, 0.11, 1.385), (x, 0.30, 1.385)], 0.011, 8, mat,
               deckel=(False, True))
        m.zyl((x, 0.05, 1.262), (x, 0.05, 1.298), 0.017, 8, alu)
        m.quader((x - 0.006, -0.022, 1.284), (x + 0.006, 0.04, 1.293), rot, fase=0.002)
    # Abgasrohr mit Manschette
    m.zyl((0.17, 0.0, 1.22), (0.17, 0.0, 1.245), 0.058, 10, alu, deckel=(False, True))
    m.rohr([(0.17, 0.0, 1.21), (0.17, 0.0, 1.27), (0.17, 0.04, 1.335), (0.17, 0.10, 1.345), (0.17, 0.30, 1.345)],
           0.05, 10, alu, deckel=(False, True))


# ------------------------------------------------------------------------------
# Werkbank
# ------------------------------------------------------------------------------


def _schraubendreher(m, M, griff, stahl):
    with m.trafo(M):
        m.dreh([(0.0, 0.0), (0.012, 0.004), (0.015, 0.02), (0.015, 0.085), (0.011, 0.1), (0.006, 0.105)], 8, griff,
               M=T(0, 0, 0.015) @ R(90, "Y"), glatt=50)
        m.zyl((0.105, 0, 0.015), (0.215, 0, 0.015), 0.003, 6, stahl, deckel=(False, True))


@modell("werkbank")
def werkbank(m):
    buche = material("holz", "buche")
    kiefer = material("holz", "kiefer")
    blau = material("metall", "#4a7ab5", "schraubstock")
    stahl = material("metall", "stahl")
    rot = material("plastik", "rot")
    gelb = material("plastik", "gelb")
    # Platte, Beine, Zargen, Schublade, unten Streben und Ablage
    m.quader((-0.75, -0.30, 0.86), (0.75, 0.30, 0.90), buche, fase=0.004)
    for x in (-0.70, 0.70):
        for y in (-0.25, 0.25):
            m.quader((x - 0.03, y - 0.03, 0.0), (x + 0.03, y + 0.03, 0.86), buche, fase=0.003, kanten="z", ohne="+z")
        m.quader((x - 0.01, -0.22, 0.76), (x + 0.01, 0.22, 0.86), buche, ohne="+z")
        m.quader((x - 0.01, -0.22, 0.12), (x + 0.01, 0.22, 0.17), buche)
    for y in (-0.255, 0.255):
        m.quader((-0.67, y - 0.01, 0.76), (0.67, y + 0.01, 0.86), buche, ohne="+z")
        m.quader((-0.67, y - 0.01, 0.12), (0.67, y + 0.01, 0.17), buche)
    m.quader((0.15, -0.272, 0.77), (0.55, -0.265, 0.85), buche, fase=0.003, kanten="-y", ohne="+y")
    for x in (0.31, 0.39):
        m.zyl((x, -0.272, 0.81), (x, -0.287, 0.81), 0.005, 6, stahl, deckel=(False, False))
    m.zyl((0.30, -0.287, 0.81), (0.40, -0.287, 0.81), 0.006, 8, stahl)
    m.quader((-0.68, -0.22, 0.17), (0.68, 0.22, 0.188), buche, fase=0.002, kanten="+z")
    # Schraubstock vorne links, Spindel zur Vorderkante, eine Leiste eingespannt
    xs = -0.50
    m.zyl((xs, 0.02, 0.90), (xs, 0.02, 0.912), 0.065, 12, blau, deckel=(False, True))
    m.quader((xs - 0.05, -0.04, 0.912), (xs + 0.05, 0.10, 0.975), blau, fase=0.006)
    m.quader((xs - 0.06, -0.06, 0.94), (xs + 0.06, -0.03, 0.99), blau, fase=0.004)
    m.quader((xs - 0.055, -0.065, 0.955), (xs + 0.055, -0.06, 0.99), stahl, ohne="+y")
    m.quader((xs - 0.025, -0.18, 0.925), (xs + 0.025, -0.04, 0.95), blau, fase=0.003)
    m.quader((xs - 0.06, -0.13, 0.93), (xs + 0.06, -0.09, 0.99), blau, fase=0.004)
    m.quader((xs - 0.055, -0.09, 0.955), (xs + 0.055, -0.085, 0.99), stahl, ohne="-y")
    m.quader((xs - 0.13, -0.085, 0.945), (xs + 0.11, -0.065, 0.995), kiefer, fase=0.002)
    m.zyl((xs, -0.13, 0.95), (xs, -0.262, 0.95), 0.009, 8, stahl, deckel=(False, False))
    m.zyl((xs, -0.258, 0.95), (xs, -0.284, 0.95), 0.016, 8, blau)
    m.zyl((xs - 0.10, -0.272, 0.95), (xs + 0.10, -0.272, 0.95), 0.006, 8, stahl, deckel=(False, False))
    for dx in (-0.10, 0.10):
        m.kugel((xs + dx, -0.272, 0.95), 0.011, 8, 3, stahl)
    # Werkzeug auf der Platte: Hammer, zwei Schraubendreher, Maulschlüssel
    with m.trafo(T(0.05, -0.10, 0.90) @ R(25, "Z")):
        m.stab((-0.15, 0.0, 0.014), (0.125, 0.0, 0.014), 0.022, 0.028, kiefer, fase=0.006)
        m.quader((0.12, -0.05, 0.0), (0.148, 0.06, 0.028), stahl, fase=0.003)
    _schraubendreher(m, T(0.30, -0.06, 0.90) @ R(-112, "Z"), rot, stahl)
    _schraubendreher(m, T(0.40, -0.02, 0.90) @ R(-98, "Z"), gelb, stahl)
    with m.trafo(T(0.58, -0.14, 0.90) @ R(12, "Z")):
        m.stab((-0.07, 0.0, 0.003), (0.07, 0.0, 0.003), 0.016, 0.006, stahl, fase=0.002)
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.quader((sx * 0.07 - 0.012, sy * 0.011 - 0.005, 0.0), (sx * 0.07 + 0.012, sy * 0.011 + 0.005, 0.006),
                         stahl)
    # auf der Ablage: Werkzeugkasten und ein paar Bretter
    m.quader((-0.45, -0.16, 0.188), (-0.07, 0.06, 0.35), rot, fase=0.006)
    m.sweep([(-0.33, -0.05, 0.345), (-0.33, -0.05, 0.385), (-0.19, -0.05, 0.385), (-0.19, -0.05, 0.345)],
            rechteck(-0.012, -0.007, 0.012, 0.007), gelb, normale=(0, 1, 0), deckel=(False, False))
    for x in (-0.38, -0.14):
        m.quader((x - 0.02, -0.164, 0.31), (x + 0.02, -0.158, 0.335), gelb)
    for i, (y0, y1) in enumerate(((-0.19, -0.05), (-0.17, -0.04), (-0.18, -0.06))):
        m.quader((0.02 + 0.03 * i, y0, 0.188 + 0.022 * i), (0.64 - 0.02 * i, y1, 0.21 + 0.022 * i), kiefer,
                 fase=0.002, kanten="+z")


# ------------------------------------------------------------------------------
# Umzugskarton
# ------------------------------------------------------------------------------


@modell("karton")
def karton(m):
    pappe = material("papier", "pappe", rau=0.85)
    band = material("plastik", "#a4794a", "packband")
    etikett = material("schild", "papier", "etikett")
    griff = material("papier", "#3a2c1f", "griffloch")
    _karton(m, T(), 0.40, 0.30, 0.30, pappe, band, etikett, griff)


# ------------------------------------------------------------------------------
# Kinderfahrrad
# ------------------------------------------------------------------------------


def _rad(m, y, gummi, alu):
    """Laufrad 0,50 m: Reifen und Felge als ein Drehkörper (Ecke genau unten bei Z = 0), Nabe, acht Speichen."""
    m.dreh([(0.205, -0.011), (0.214, -0.016), (0.233, -0.021), (0.25, 0.0), (0.233, 0.021), (0.214, 0.016),
            (0.205, 0.011), (0.205, -0.011)], 12, gummi, mats=[alu, gummi, gummi, gummi, gummi, alu, alu],
           M=T(0.0, y, 0.25) @ R(90, "Y"), w0=0.0, glatt=50)
    m.zyl((-0.045, y, 0.25), (0.045, y, 0.25), 0.02, 8, alu)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        sx = 1 if k % 2 else -1
        m.stab((sx * 0.035, y + 0.02 * math.cos(a), 0.25 + 0.02 * math.sin(a)),
               (sx * 0.006, y + 0.205 * math.cos(a), 0.25 + 0.205 * math.sin(a)), 0.003, 0.003, alu,
               normale=(1, 0, 0), deckel=(False, False))


@modell("fahrrad")
def fahrrad(m):
    rahmen = material("lack", "#3a86c8", "fahrradblau")
    gummi = material("gummi", "#262524", "reifen")
    alu = material("metall", "alu")
    rot = material("plastik", "rot")
    yr, yf = 0.49, -0.49
    _rad(m, yr, gummi, alu)
    _rad(m, yf, gummi, alu)
    # Rahmen: Oberrohr, Unterrohr, Sitzrohr, Steuerrohr, Ketten- und Sitzstreben
    for p0, p1, r in (((0, -0.37, 0.61), (0, 0.16, 0.53), 0.016), ((0, -0.385, 0.56), (0, 0.08, 0.235), 0.017),
                      ((0, 0.08, 0.235), (0, 0.17, 0.58), 0.016)):
        m.rohr([p0, p1], r, 8, rahmen)
    m.zyl((0, -0.394, 0.525), (0, -0.36, 0.64), 0.018, 8, rahmen)
    for sx in (-1, 1):
        m.rohr([(sx * 0.03, 0.10, 0.235), (sx * 0.045, yr, 0.25)], 0.008, 8, rahmen)
        m.rohr([(sx * 0.025, 0.165, 0.555), (sx * 0.045, yr, 0.25)], 0.008, 8, rahmen)
        # Gabel
        m.rohr([(sx * 0.03, -0.398, 0.515), (sx * 0.045, -0.445, 0.40), (sx * 0.045, yf, 0.25)], 0.009, 8, rahmen)
    m.stab((-0.055, -0.398, 0.522), (0.055, -0.398, 0.522), 0.028, 0.02, rahmen, fase=0.004, normale=(0, 0, 1))
    m.zyl((-0.04, 0.08, 0.235), (0.04, 0.08, 0.235), 0.02, 8, rahmen)
    # Vorbau, Lenker mit Griffen
    m.rohr([(0, -0.36, 0.63), (0, -0.345, 0.80), (0, -0.34, 0.85)], 0.012, 8, alu)
    m.rohr([(-0.25, -0.265, 0.93), (-0.15, -0.29, 0.93), (-0.07, -0.335, 0.855), (0.07, -0.335, 0.855),
            (0.15, -0.29, 0.93), (0.25, -0.265, 0.93)], 0.011, 8, alu, deckel=(False, False))
    for sx in (-1, 1):
        m.zyl((sx * 0.165, -0.2865, 0.93), (sx * 0.28, -0.258, 0.93), 0.017, 8, gummi)
    # Sattelstütze, Sattel, Rückstrahler
    m.zyl((0, 0.17, 0.57), (0, 0.19, 0.70), 0.012, 8, alu, deckel=(False, False))
    umriss = [(0.0, 0.08), (0.025, 0.10), (0.04, 0.16), (0.07, 0.24), (0.075, 0.28), (0.05, 0.31), (0.0, 0.315),
              (-0.05, 0.31), (-0.075, 0.28), (-0.07, 0.24), (-0.04, 0.16), (-0.025, 0.10)]
    ym = 0.20
    ringe = [[(x * s, ym + (y - ym) * s, z) for x, y in umriss] for s, z in ((0.86, 0.695), (1.0, 0.712), (0.93, 0.728))]
    ringe.append([(0.0, 0.225, 0.736)])
    m.loft(ringe, gummi, deckel=(True, False), glatt=60)
    m.quader((-0.025, 0.205, 0.625), (0.025, 0.213, 0.655), rot, fase=0.003, kanten="+y", ohne="-y")
    # Tretkurbeln mit Pedalen, Kettenschutz rechts
    m.stab((0.05, 0.08, 0.235), (0.065, -0.03, 0.235), 0.022, 0.012, alu, fase=0.003, normale=(1, 0, 0))
    m.stab((-0.05, 0.08, 0.235), (-0.065, 0.19, 0.235), 0.022, 0.012, alu, fase=0.003, normale=(1, 0, 0))
    for sx, y in ((1, -0.03), (-1, 0.19)):
        x0, x1 = sorted((sx * 0.07, sx * 0.15))
        m.quader((x0, y - 0.03, 0.223), (x1, y + 0.03, 0.247), gummi, fase=0.003, kanten="x")
    huelle = [(0.08 + 0.075 * math.cos(math.radians(a)), 0.235 + 0.075 * math.sin(math.radians(a)))
              for a in (80, 120, 160, 200, 240, 280)]
    huelle += [(yr - 0.02 + 0.038 * math.cos(math.radians(a)), 0.25 + 0.038 * math.sin(math.radians(a)))
               for a in (-80, -30, 20, 70)]
    platte3d(m, [(0.068, y, z) for y, z in huelle], 0.004, gummi, oben=(1, 0, 0))
