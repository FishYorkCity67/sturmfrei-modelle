# -*- coding: utf-8 -*-
"""
Sturmfrei – Kram (Teil B): Schlafzimmer, Bad und Gäste-WC, Arbeitszimmer, Keller, Dachboden.
Ursprung unten in der Mitte; was an der Wand hängt oder lehnt, liegt mit der Rückseite auf Y = 0.
"""
import math
import random

from mathutils import Vector

from bau import R, S, T, V, kreis, material, modell, rechteck, ring, rund_rechteck
from modelle_kram_a import _bogen, _klumpen
from modelle_tueren import rechteck_pfad


# ------------------------------------------------------------------------------
# Schlafzimmer
# ------------------------------------------------------------------------------


@modell("waeschekorb")
def waeschekorb(m):
    korb = material("plastik", "#b9b3a6", "waeschekorb", rau=0.6)
    dunkel = material("plastik", "#4a4640", "korb_luecke")
    w1 = material("stoff", "#8d9aa3", "waesche_blau")
    w2 = material("stoff", "#cfc9bc", "waesche_hell")
    # ovaler Korb, oben etwas weiter, mit Griffmulden und Lüftungsschlitzen; Wäsche schaut heraus
    ringe = []
    for z, s in ((0.0, 0.92), (0.01, 0.95), (0.45, 1.0), (0.47, 1.02), (0.47, 0.98)):
        ringe.append([(x * s, y * s, z) for x, y in rund_rechteck(-0.21, -0.155, 0.21, 0.155, 0.11, seg=3)])
    m.loft(ringe, korb, deckel=(True, False), glatt=60, auto=False)
    innen = [[(x * 0.96, y * 0.96, z) for x, y in rund_rechteck(-0.21, -0.155, 0.21, 0.155, 0.11, seg=3)]
             for z in (0.47, 0.02)]
    m.loft(innen, korb, deckel=(False, True), glatt=60, auto=False)
    for k in range(9):
        x = -0.14 + k * 0.035
        for z in (0.12, 0.24):
            m.rf("-y", -0.1555, (x, x + 0.012), (z, z + 0.08), dunkel)
    for sx in (-1, 1):
        m.rf("+x" if sx > 0 else "-x", sx * 0.2105, (-0.05, 0.05), (0.38, 0.42), dunkel)
    _klumpen(m, -0.05, 0.0, 0.36, 0.13, 0.1, 0.16, w1, 7)
    _klumpen(m, 0.07, 0.03, 0.38, 0.1, 0.09, 0.14, w2, 8)
    m.rohr([(0.1, -0.06, 0.44), (0.17, -0.13, 0.42), (0.2, -0.16, 0.3)], 0.022, 6, w2, roh=True, deckel=(False, True),
           glatt=70)
    m.ausrichten(z="unten")


@modell("bademantel")
def bademantel(m):
    frottee = material("stoff", "#cfc8ba", "bademantel", rau=1.0)
    kragen = material("stoff", "#c2baab", "bademantel_kragen", rau=1.0)
    # hängt an seiner Schlaufe an einem Haken: Rücken an der Wand (Y = 0), Ärmel seitlich, Gürtel hängt vorn
    ringe = []
    for z, b, t in ((0.0, 0.27, 0.07), (0.25, 0.26, 0.075), (0.6, 0.24, 0.08), (0.88, 0.22, 0.075), (0.98, 0.15, 0.055),
                    (1.02, 0.05, 0.03)):
        ringe.append([(b * math.cos(2 * math.pi * k / 16) * (1 + 0.03 * math.sin(5 * k + z * 7)),
                       -t - t * math.sin(2 * math.pi * k / 16) * (1 if math.sin(2 * math.pi * k / 16) < 0 else 0.15),
                       z) for k in range(16)])
    m.loft(ringe, frottee, deckel=(True, True), glatt=65)
    # Schalkragen als dicker Wulst, Ärmel, Gürtel
    m.rohr([(-0.12, -0.085, 0.4), (-0.09, -0.095, 0.7), (-0.06, -0.09, 0.9), (0.0, -0.07, 0.99), (0.06, -0.09, 0.9),
            (0.09, -0.095, 0.7), (0.12, -0.085, 0.4)], 0.022, 8, kragen, roh=True, deckel=(True, True), glatt=70)
    for sx in (-1, 1):
        m.loft([[(sx * 0.26 + 0.06 * math.cos(a), -0.08 + 0.05 * math.sin(a), 0.92) for a in
                 [2 * math.pi * k / 10 for k in range(10)]],
                [(sx * 0.29 + 0.075 * math.cos(a), -0.09 + 0.06 * math.sin(a), 0.45) for a in
                 [2 * math.pi * k / 10 for k in range(10)]]], frottee, deckel=(False, True), glatt=65)
    for x in (-0.04, 0.05):
        m.quader((x - 0.025, -0.105, 0.12), (x + 0.025, -0.09, 0.5), frottee, fase=0.003)
    m.rohr([(0.0, -0.03, 1.0), (0.0, -0.03, 1.08), (0.0, -0.02, 1.1)], 0.006, 6, kragen, roh=True)
    m.ausrichten(y="hinten", z="unten")


@modell("buch_offen")
def buch_offen(m):
    einband = material("stoff", "#5b4a3e", "buch_leinen")
    seiten = material("papier", "papier", "buchseiten")
    # aufgeschlagen mit dem Rücken nach oben hingelegt: zwei Deckel schräg, darunter die Seitenblöcke
    D = 0.10
    for sx in (-1, 1):
        a0 = (0.0, 0.03)
        a1 = (sx * 0.15, 0.002)
        pts = [(a0[0], -D, a0[1]), (a1[0], -D, a1[1]), (a1[0], D, a1[1]), (a0[0], D, a0[1])]
        m.poly(pts, einband, (sx * 0.15, 0, 0.12))
        m.poly([(x, y, z - 0.002) for x, y, z in pts], einband, (-sx * 0.15, 0, -0.12))
        # Seitenblock: Keil unter dem Deckel
        keil = [(sx * 0.004, 0.026), (sx * 0.146, 0.0), (sx * 0.004, 0.0)]
        for y, r_ in ((-D + 0.003, (0, -1, 0)), (D - 0.003, (0, 1, 0))):
            m.poly([(x, y, z) for x, z in keil], seiten, r_)
        m.poly([(sx * 0.146, -D + 0.003, 0.0), (sx * 0.146, D - 0.003, 0.0), (sx * 0.004, D - 0.003, 0.026),
                (sx * 0.004, -D + 0.003, 0.026)], seiten, (sx, 0, 1))
    m.rohr([(0.0, -D, 0.03), (0.0, D, 0.03)], 0.004, 6, einband, roh=True)
    m.ausrichten(z="unten")


@modell("brille")
def brille(m):
    rahmen = material("plastik", "#2d2a28", "brillengestell", rau=0.3)
    glas = material("glas", "#c9d6dc", "brillenglas", alpha=0.3)
    buegel = material("metall", "#5d5f61", "brillenbuegel")
    # zusammengeklappt, liegt auf den Bügeln; Front leicht schräg
    M = T(0, 0, 0.012) @ R(-70, "X")
    with m.trafo(M):
        for sx in (-1, 1):
            pts = [(sx * 0.033 + 0.026 * math.cos(2 * math.pi * k / 12), 0.0, 0.018 * math.sin(2 * math.pi * k / 12))
                   for k in range(12)]
            m.sweep(pts, rechteck(-0.0025, -0.002, 0.0025, 0.002), rahmen, normale=(0, 1, 0), zu=True)
            m.poly([(sx * 0.033 + 0.024 * math.cos(2 * math.pi * k / 12), 0.0,
                     0.016 * math.sin(2 * math.pi * k / 12)) for k in range(12)], glas, (0, -1, 0))
            m.poly([(sx * 0.033 + 0.024 * math.cos(2 * math.pi * k / 12), 0.001,
                     0.016 * math.sin(2 * math.pi * k / 12)) for k in range(12)], glas, (0, 1, 0))
        m.rohr([(-0.008, 0.0, 0.006), (0.0, -0.002, 0.009), (0.008, 0.0, 0.006)], 0.002, 4, rahmen, roh=True)
    for sx in (-1, 1):
        m.stab((sx * 0.058, 0.0, 0.004), (-sx * 0.02, 0.05 + 0.006 * sx, 0.004), 0.003, 0.003, buegel, fase=0)
    m.ausrichten(z="unten")


# ------------------------------------------------------------------------------
# Bad und Gäste-WC
# ------------------------------------------------------------------------------


def _zahnbuerste(m, fuss, oben, griff, borsten):
    d = (Vector(oben) - Vector(fuss)).normalized()
    m.stab(fuss, oben, 0.012, 0.007, griff, fase=0.002, normale=(0, 1, 0))
    kopf = Vector(oben) + d * 0.025
    m.stab(tuple(oben), tuple(kopf), 0.009, 0.005, griff, fase=0.001, normale=(0, 1, 0))
    b0 = Vector(oben) + d * 0.004
    m.stab(tuple(b0 + Vector((0, -0.006, 0))), tuple(b0 + d * 0.02 + Vector((0, -0.006, 0))), 0.008, 0.008, borsten,
           fase=0.001, normale=(0, 1, 0))


@modell("zahnputzbecher")
def zahnputzbecher(m):
    becher = material("keramik", "#a9b5b3", "zahnbecher")
    g1 = material("plastik", "#3f6a8a", "zahnbuerste_blau")
    g2 = material("plastik", "#9a5a4a", "zahnbuerste_rot")
    borsten = material("plastik", "#d6d3cc", "borsten")
    m.dreh([(0.0, 0.0), (0.032, 0.0), (0.036, 0.006), (0.04, 0.1), (0.037, 0.101), (0.034, 0.012), (0.0, 0.012)], 16,
           becher, glatt=55, roh=True)
    _zahnbuerste(m, (-0.01, 0.0, 0.014), (-0.03, 0.01, 0.17), g1, borsten)
    _zahnbuerste(m, (0.01, 0.005, 0.014), (0.032, -0.012, 0.165), g2, borsten)
    m.ausrichten(z="unten")


@modell("seifenspender")
def seifenspender(m):
    koerper = material("keramik", "#cfc9bc", "seifenspender")
    pumpe = material("chrom", "chrom")
    seife = material("plastik", "#c9b48a", "seife_im_spender")
    m.dreh([(0.0, 0.0), (0.03, 0.0), (0.034, 0.006), (0.034, 0.11), (0.026, 0.13), (0.012, 0.135)], 16, koerper,
           glatt=55, roh=True)
    m.dreh([(0.012, 0.135), (0.014, 0.142), (0.006, 0.145), (0.006, 0.16), (0.018, 0.162), (0.018, 0.172),
            (0.0, 0.174)], 12, pumpe, glatt=50, roh=True)
    m.rohr([(0.0, 0.0, 0.167), (0.0, -0.025, 0.167), (0.0, -0.032, 0.16)], 0.0035, 6, pumpe, roh=True,
           deckel=(False, True))
    m.rf("-y", -0.0345, (-0.012, 0.012), (0.02, 0.07), seife)
    m.ausrichten(z="unten")


@modell("shampoo")
def shampoo(m):
    f1 = material("plastik", "#6d8a8c", "shampoo_petrol", rau=0.3)
    f2 = material("plastik", "#c8c1b2", "duschgel_weiss", rau=0.3)
    f3 = material("plastik", "#8c6a7a", "spuelung_mauve", rau=0.3)
    kappe = material("plastik", "#2f2e2d", "kappen")
    etikett = material("schild", "#d6d0bf", "shampoo_etiketten")
    # drei Flaschen nebeneinander: hohe ovale, mittlere, Tube auf dem Kopf
    for x, fl, h, b in ((-0.07, f1, 0.2, 0.034), (0.0, f2, 0.16, 0.03)):
        m.dreh([(0.0, 0.0), (b - 0.004, 0.0), (b, 0.006), (b, h - 0.03), (b * 0.6, h - 0.008), (0.012, h)], 16, fl,
               M=T(x, 0, 0) @ S(1, 0.62, 1), glatt=55, roh=True)
        m.dreh([(0.0125, h), (0.0125, h + 0.02), (0.0, h + 0.021)], 10, kappe, M=T(x, 0, 0), roh=True)
        m.rf("-y", -b * 0.62 - 0.001, (x - b * 0.6, x + b * 0.6), (0.03, h * 0.65), etikett)
    # Tube steht auf dem Deckel
    ringe = []
    for z, rx, ry in ((0.0, 0.016, 0.016), (0.02, 0.022, 0.018), (0.12, 0.028, 0.014), (0.175, 0.032, 0.004)):
        ringe.append([(0.075 + rx * math.cos(2 * math.pi * k / 12), ry * math.sin(2 * math.pi * k / 12), z + 0.018)
                      for k in range(12)])
    m.loft(ringe, f3, deckel=(False, True), glatt=55)
    m.dreh([(0.0, 0.0), (0.016, 0.0), (0.016, 0.018), (0.0, 0.018)], 10, kappe, M=T(0.075, 0, 0), roh=True)
    m.ausrichten(z="unten")


@modell("klopapierhalter")
def klopapierhalter(m):
    chrom = material("chrom", "chrom")
    papier = material("papier", "#d8d4ca", "klopapier", rau=0.95)
    pappe = material("papier", "pappe", "klorolle_innen")
    # Wandrosette, Arm nach vorn, Rolle (Ø 12 cm) mit losem Blatt vorn
    m.dreh([(0.03, 0.0), (0.03, 0.006), (0.024, 0.01), (0.0, 0.01)], 16, chrom, M=T(0.06, 0.0, 0.11) @ R(90, "X"),
           glatt=50, roh=True, w0=0.0)
    m.rohr([(0.06, -0.008, 0.11), (0.06, -0.06, 0.11), (0.05, -0.07, 0.11), (-0.06, -0.07, 0.11)], 0.006, 10, chrom,
           roh=True, deckel=(False, True))
    m.dreh([(0.022, -0.05), (0.06, -0.05), (0.06, 0.05), (0.022, 0.05)], 20, papier, M=T(0.0, -0.07, 0.11) @ R(90, "Y"),
           glatt=60, roh=True)
    m.dreh([(0.022, 0.05), (0.02, 0.05), (0.02, -0.05), (0.022, -0.05)], 12, pappe, M=T(0.0, -0.07, 0.11) @ R(90, "Y"),
           roh=True)
    pkt = [(x, -0.13 - 0.004 * math.sin(z * 30), z) for z in (0.11, 0.07, 0.04, 0.0) for x in (-0.049, 0.049)]
    fl = [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(3)]
    m.netz(pkt, fl, papier, glatt=60)
    m.netz(pkt, [list(reversed(f)) for f in fl], papier, glatt=60)
    m.ausrichten(y="hinten", z="unten")


@modell("badematte")
def badematte(m):
    flor = material("teppich", "#8d9a94", "badematte_salbei")
    rand = material("teppich", "#7a8780", "badematte_rand")
    x0, y0, x1, y1 = -0.40, -0.25, 0.40, 0.25
    m.loft([ring(x0, y0, x1, y1, 0.06, 0.0, 3, einzug=0.004), ring(x0, y0, x1, y1, 0.06, 0.006, 3),
            ring(x0, y0, x1, y1, 0.06, 0.013, 3, einzug=0.006)], rand, deckel=(True, False), glatt=50)
    m.loft([ring(x0, y0, x1, y1, 0.06, 0.013, 3, einzug=0.006), ring(x0, y0, x1, y1, 0.06, 0.015, 3, einzug=0.03),
            ring(x0, y0, x1, y1, 0.06, 0.015, 3, einzug=0.05)], flor, deckel=(False, True), glatt=60)


@modell("handtuch_gefaltet")
def handtuch_gefaltet(m):
    t1 = material("stoff", "#8d9a94", "handtuch_salbei", rau=1.0)
    t2 = material("stoff", "#cfc8ba", "handtuch_creme", rau=1.0)
    # zwei Handtücher, je zweimal gefaltet: gerundete Faltkante vorn, Lagen leicht versetzt
    z = 0.0
    for mat, h, dy in ((t1, 0.05, 0.0), (t2, 0.045, 0.006)):
        prof = ([(0.125 + dy, z + h)] + _bogen(-0.125 + dy + h / 2, z + h / 2, h / 2, 90, 270, 6)
                + [(0.125 + dy, z), (0.128 + dy, z + h / 2)])
        m.sweep([(-0.15, 0, 0), (0.15, 0, 0)], prof, mat, normale=(0, 0, 1), deckel=(True, True), glatt=60)
        m.rf("+z", z + h + 0.001, (-0.14, 0.14), (-0.10 + dy, 0.11 + dy), mat)
        z += h + 0.002
    m.ausrichten(z="unten")


# ------------------------------------------------------------------------------
# Arbeitszimmer
# ------------------------------------------------------------------------------


@modell("drucker")
def drucker(m):
    gehaeuse = material("plastik", "#3a3938", "drucker", rau=0.4)
    hell = material("plastik", "#58575a", "drucker_deckel", rau=0.35)
    papier = material("papier", "papier", "druckerpapier", rau=0.7)
    anzeige = material("plastik", "#1c2125", "drucker_display")
    # Korpus, Scannerdeckel mit Fuge, Papiereinzug hinten schräg, Ausgabefach vorn mit Blatt, Bedienfeld
    m.loft([ring(-0.21, -0.15, 0.21, 0.15, 0.02, 0.0, 2), ring(-0.21, -0.15, 0.21, 0.15, 0.02, 0.12, 2)], gehaeuse,
           deckel=(True, False), glatt=45)
    m.loft([ring(-0.21, -0.15, 0.21, 0.15, 0.02, 0.121, 2), ring(-0.21, -0.15, 0.21, 0.15, 0.02, 0.15, 2),
            ring(-0.21, -0.15, 0.21, 0.15, 0.02, 0.155, 2, einzug=0.006)], hell, deckel=(False, True), glatt=45)
    with m.trafo(T(0, 0.15, 0.12) @ R(-25, "X")):
        m.quader((-0.12, -0.004, 0.0), (0.12, 0.004, 0.17), gehaeuse, fase=0.002)
        m.quader((-0.105, -0.012, 0.01), (0.105, -0.004, 0.16), papier, fase=0)
    m.quader((-0.15, -0.19, 0.03), (0.15, -0.15, 0.036), gehaeuse, fase=0.002, ohne="+y")
    m.quader((-0.105, -0.185, 0.036), (0.105, -0.15, 0.038), papier, fase=0, ohne="+y")
    m.quader((0.08, -0.151, 0.07), (0.18, -0.149, 0.11), anzeige, fase=0)
    for x in (0.1, 0.13, 0.16):
        m.zyl((x, -0.15, 0.06), (x, -0.155, 0.06), 0.006, 8, hell, roh=True, deckel=(False, True))
    m.ausrichten(z="unten")


@modell("laptop")
def laptop(m):
    alu = material("metall", "#9fa2a5", "laptop_alu", rau=0.35)
    tasten = material("plastik", "#262626", "laptop_tasten")
    rahmen = material("plastik", "#1d1d1d", "laptop_rahmen")
    bild = material("leuchtend", "#cfd8e3", "laptop_bild", emit=1.2)
    W, D, h = 0.33, 0.23, 0.017
    m.loft([ring(-W / 2, -D, W / 2, 0.0, 0.01, 0.0, 2, einzug=0.003), ring(-W / 2, -D, W / 2, 0.0, 0.01, 0.003, 2),
            ring(-W / 2, -D, W / 2, 0.0, 0.01, h, 2)], alu, deckel=(True, True), glatt=50)
    # Tastatur: sechs Reihen Tasten als flache Leisten, Touchpad
    for r_ in range(6):
        y0 = -0.035 - r_ * 0.019
        for k in range(4):
            x0 = -0.135 + k * 0.0675
            m.quader((x0, y0 - 0.016, h), (x0 + 0.064, y0, h + 0.0012), tasten, fase=0, ohne="-z")
    m.rf("+z", h + 0.0006, (-0.05, 0.05), (-0.215, -0.158), rahmen)
    # Deckel um 100° geöffnet, Rand und Bildschirm (UV 0–1)
    with m.trafo(T(0, -0.004, h) @ R(-10, "X")):
        m.quader((-W / 2, 0.0, 0.0), (W / 2, 0.006, 0.215), alu, fase=0.002)
        m.quader((-W / 2 + 0.002, -0.002, 0.004), (W / 2 - 0.002, 0.0, 0.212), rahmen, fase=0)
        m.rf("-y", -0.003, (-0.152, 0.152), (0.016, 0.2), bild)
    m.ausrichten(z="unten")


@modell("ordner_reihe")
def ordner_reihe(m):
    farben = [material("papier", "#3e5878", "ordner_blau", rau=0.5), material("papier", "#8c3f33", "ordner_rot", rau=0.5),
              material("papier", "#5b6a3b", "ordner_gruen", rau=0.5), material("papier", "#2f2f2e", "ordner_schwarz",
                                                                                rau=0.5)]
    schild = material("schild", "#d6d0bf", "ordner_etikett")
    loch = material("plastik", "#1e1e1e", "griffloch_ordner")
    # fünf Ordner, Rücken nach −Y, der letzte lehnt schräg
    for i in range(5):
        x = -0.16 + i * 0.081
        mat = farben[i % 4]
        M = T(x, 0, 0) @ (R(-9, "Y") if i == 4 else T(0, 0, 0))
        with m.trafo(M):
            m.quader((-0.039, -0.145, 0.0), (0.039, 0.145, 0.318), mat, fase=0.003)
            m.rf("-y", -0.146, (-0.028, 0.028), (0.17, 0.27), schild)
            m.dreh([(0.013, 0.0), (0.013, 0.004), (0.0, 0.004)], 10, loch, M=T(0, -0.145, 0.08) @ R(90, "X") @ S(1, 1, -1),
                   roh=True)
    m.ausrichten(z="unten")


@modell("papierstapel")
def papierstapel(m):
    papier = material("papier", "papier", "papierstapel", rau=0.85)
    text = material("schild", "#d6d2c8", "bedrucktes_blatt")
    klammer = material("metall", "#8a8c8e", "bueroklammer")
    z = 0.0
    rnd = random.Random(4)
    for i in range(6):
        h = 0.008
        with m.trafo(T(rnd.uniform(-0.004, 0.004), rnd.uniform(-0.004, 0.004), z) @ R(rnd.uniform(-3, 3), "Z")):
            m.quader((-0.105, -0.1485, 0.0), (0.105, 0.1485, h), papier, fase=0)
            if i == 5:
                m.rf("+z", h + 0.001, (-0.105, 0.105), (-0.1485, 0.1485), text)
                m.quader((0.06, 0.13, h + 0.001), (0.07, 0.155, h + 0.002), klammer, fase=0)
        z += h
    m.ausrichten(z="unten")


@modell("schreibtischlampe")
def schreibtischlampe(m):
    metall = material("metall", "#3a3c3e", "lampe_anthrazit", rau=0.35)
    gelenk = material("metall", "#8a8c8e", "lampe_gelenk", rau=0.3)
    birne = material("leuchtend", "#f4e6c6", "lampe_birne", emit=0)
    m.dreh([(0.0, 0.0), (0.075, 0.0), (0.078, 0.004), (0.074, 0.018), (0.02, 0.024), (0.0, 0.024)], 20, metall,
           glatt=45, roh=True)
    p0, p1, p2 = Vector((0.0, 0.05, 0.03)), Vector((0.0, 0.08, 0.30)), Vector((0.0, -0.17, 0.40))
    for dx in (-0.012, 0.012):
        m.zyl(tuple(p0 + Vector((dx, 0, 0))), tuple(p1 + Vector((dx, 0, 0))), 0.0045, 8, metall, roh=True)
        m.zyl(tuple(p1 + Vector((dx, 0, 0))), tuple(p2 + Vector((dx, 0, 0))), 0.0045, 8, metall, roh=True)
    for p in (p0, p1, p2):
        m.zyl(tuple(p + Vector((-0.02, 0, 0))), tuple(p + Vector((0.02, 0, 0))), 0.008, 10, gelenk, roh=True)
    # Feder am unteren Arm (Zickzack)
    feder = [tuple(p0 + (p1 - p0) * (0.2 + 0.6 * k / 10) + Vector((0, 0.01 * (1 if k % 2 else -1), 0))) for k in
             range(11)]
    m.rohr(feder, 0.0012, 4, gelenk, roh=True)
    # Kopf: Schirm (Kegel) nach unten vorn, Birne darin
    with m.trafo(T(*p2) @ R(-35, "X")):
        m.dreh([(0.018, 0.0), (0.022, -0.02), (0.06, -0.09), (0.057, -0.092), (0.019, -0.022)], 20, metall, glatt=50,
               roh=True)
        m.kugel((0.0, 0.0, -0.05), 0.025, 12, 6, birne, roh=True)
    m.ausrichten(z="unten")


@modell("stiftebecher")
def stiftebecher(m):
    becher = material("metall", "#5d5f61", "stiftebecher", rau=0.4)
    farben = [material("plastik", "#3e5878", "stift_blau"), material("plastik", "#8c3f33", "stift_rot"),
              material("holz", "#c2a26f", "bleistift"), material("plastik", "#2a2a2a", "stift_schwarz")]
    spitze = material("plastik", "#1e1e1e", "minen")
    m.dreh([(0.0, 0.0), (0.035, 0.0), (0.037, 0.004), (0.037, 0.1), (0.034, 0.1), (0.034, 0.008), (0.0, 0.008)], 16,
           becher, glatt=55, roh=True)
    rnd = random.Random(9)
    for k in range(6):
        a = 2 * math.pi * k / 6
        fuss = (0.012 * math.cos(a), 0.012 * math.sin(a), 0.01)
        kopf = (0.03 * math.cos(a) + rnd.uniform(-0.01, 0.01), 0.03 * math.sin(a), 0.15 + rnd.uniform(-0.015, 0.02))
        m.zyl(fuss, kopf, 0.004, 6, farben[k % 4], roh=True, deckel=(True, False))
        d = (Vector(kopf) - Vector(fuss)).normalized()
        m.zyl(kopf, tuple(Vector(kopf) + d * 0.012), 0.004, 6, spitze, r1=0.001, roh=True, deckel=(False, True))
    m.ausrichten(z="unten")


# ------------------------------------------------------------------------------
# Keller
# ------------------------------------------------------------------------------


@modell("werkzeugwand")
def werkzeugwand(m):
    platte = material("holz", "#a68660", "lochwand")
    loch = material("plastik", "#2a2522", "lochwand_loecher")
    stahl = material("metall", "stahl")
    griff_rot = material("plastik", "#8c3f33", "griff_rot")
    griff_gelb = material("plastik", "#b8973f", "griff_gelb")
    holz = material("holz", "buche")
    # Lochplatte auf Latten (2 cm vor der Wand), Lochraster 5 cm
    for z in (0.05, 0.55):
        m.quader((-0.48, -0.02, z - 0.02), (0.48, 0.0, z + 0.02), holz, fase=0.002, ohne="+y")
    m.quader((-0.5, -0.026, 0.0), (0.5, -0.02, 0.6), platte, fase=0, ohne="+y")
    for i in range(19):
        for j in range(11):
            m.rf("-y", -0.0265, (-0.452 + i * 0.05, -0.448 + i * 0.05), (0.048 + j * 0.05, 0.052 + j * 0.05), loch)
    # Haken und Werkzeug: Hammer, zwei Schraubendreher, Maulschlüssel, Säge, Zange
    for x, z in ((-0.4, 0.45), (-0.25, 0.45), (-0.15, 0.45), (0.0, 0.45), (0.25, 0.5), (0.25, 0.5)):
        m.rohr([(x, -0.026, z), (x, -0.05, z), (x, -0.055, z + 0.012)], 0.002, 4, stahl, roh=True)
    m.stab((-0.4, -0.05, 0.44), (-0.4, -0.05, 0.14), 0.024, 0.018, holz, fase=0.004, normale=(0, 1, 0))
    m.quader((-0.445, -0.065, 0.42), (-0.355, -0.035, 0.445), stahl, fase=0.003)
    for x, g in ((-0.25, griff_rot), (-0.15, griff_gelb)):
        m.zyl((x, -0.045, 0.44), (x, -0.045, 0.34), 0.012, 8, g, roh=True)
        m.zyl((x, -0.045, 0.34), (x, -0.045, 0.2), 0.0035, 6, stahl, roh=True, deckel=(False, True))
    m.stab((0.0, -0.042, 0.45), (0.0, -0.042, 0.22), 0.016, 0.005, stahl, fase=0.001, normale=(0, 1, 0))
    m.poly([(0.17, -0.04, 0.48), (0.42, -0.04, 0.48), (0.42, -0.04, 0.42), (0.17, -0.04, 0.38)], stahl, (0, -1, 0))
    m.quader((0.14, -0.05, 0.38), (0.19, -0.03, 0.49), holz, fase=0.004)
    m.stab((0.26, -0.045, 0.3), (0.2, -0.045, 0.14), 0.012, 0.008, griff_rot, fase=0.002, normale=(0, 1, 0))
    m.stab((0.28, -0.045, 0.3), (0.34, -0.045, 0.14), 0.012, 0.008, griff_rot, fase=0.002, normale=(0, 1, 0))
    m.quader((0.255, -0.05, 0.3), (0.285, -0.04, 0.34), stahl, fase=0.002)
    m.ausrichten(y="hinten", z="unten")


@modell("farbeimer")
def farbeimer(m):
    eimer = material("plastik", "#d3cfc6", "farbeimer", rau=0.4)
    etikett = material("schild", "#c9bda2", "farbeimer_etikett")
    farbe = material("lack", "#cdc8bc", "farbe_weiss", rau=0.3)
    buegel = material("metall", "#6f7173", "eimerbuegel")
    m.dreh([(0.0, 0.0), (0.12, 0.0), (0.125, 0.006), (0.145, 0.3), (0.152, 0.305), (0.152, 0.322), (0.146, 0.325)],
           20, eimer, glatt=55, roh=True)
    m.dreh([(0.146, 0.322), (0.15, 0.33), (0.0, 0.333)], 20, eimer, roh=True, glatt=40)
    m.rf("-y", -0.1385, (-0.06, 0.06), (0.08, 0.22), etikett)
    # Farbläufe am Rand
    for x, l in ((0.07, 0.06), (-0.04, 0.1)):
        m.quader((x - 0.006, -0.1465, 0.32 - l), (x + 0.006, -0.144, 0.325), farbe, fase=0.001)
    bg = [(0.149 * math.cos(math.radians(a)), -0.098 * math.sin(math.radians(a)), 0.335 + 0.018 * math.sin(math.radians(a)))
          for a in range(0, 181, 30)]
    m.rohr(bg, 0.0022, 4, buegel, roh=True)
    m.ausrichten(z="unten")


@modell("klappleiter")
def klappleiter(m):
    alu = material("metall", "#b3b6b8", "leiter_alu", rau=0.4)
    gummi = material("gummi", "#2a2826", "leiter_fuesse")
    plastik = material("plastik", "#3a3c3e", "leiter_kappe")
    # Stufenleiter mit drei Stufen und Plattform (0,64 m), Haltebügel bis 1,20 m
    H = 0.64
    for sx in (-1, 1):
        x = sx * 0.2
        m.stab((x, -0.30, 0.0), (x * 0.9, -0.05, H), 0.025, 0.06, alu, fase=0.003, normale=(1, 0, 0))
        m.stab((x * 0.9, -0.05, H), (x * 0.9, 0.0, 1.20), 0.022, 0.022, alu, fase=0.003, normale=(1, 0, 0))
        m.stab((x, 0.35, 0.0), (x * 0.9, 0.02, H - 0.02), 0.02, 0.035, alu, fase=0.003, normale=(1, 0, 0))
        for y in (-0.30, 0.35):
            m.quader((x - 0.016, y - 0.035, 0.0), (x + 0.016, y + 0.035, 0.02), gummi, fase=0.003)
    m.stab((-0.18, -0.02, 1.2), (0.18, -0.02, 1.2), 0.025, 0.025, plastik, fase=0.004, normale=(0, 0, 1))
    for i, t in enumerate((0.25, 0.5, 0.75)):
        y = -0.30 + 0.25 * t
        z = H * t
        m.quader((-0.18, y - 0.04, z - 0.025), (0.18, y + 0.04, z), alu, fase=0.003)
        for k in range(4):
            m.quader((-0.17, y - 0.03 + k * 0.018, z), (0.17, y - 0.026 + k * 0.018, z + 0.0015), plastik, fase=0)
    m.quader((-0.19, -0.13, H - 0.03), (0.19, 0.03, H), alu, fase=0.004)
    for sx in (-1, 1):
        m.stab((sx * 0.19, 0.2, 0.3), (sx * 0.19, -0.15, 0.3), 0.012, 0.003, alu, fase=0, normale=(1, 0, 0))
    m.ausrichten(z="unten")


@modell("waeschestaender")
def waeschestaender(m):
    rahmen = material("lack", "#cfcbc2", "waeschestaender", rau=0.4)
    handtuch = material("stoff", "#8d9a94", "waesche_handtuch")
    shirt = material("stoff", "#7d8794", "waesche_shirt")
    socke = material("stoff", "#3a3632", "waesche_socke")
    # X-Gestell, oben 10 Stangen (1,10 × 0,55), darauf Handtuch, Shirt und Socken
    z0 = 0.88
    for sx in (-1, 1):
        x = sx * 0.5
        m.stab((x, -0.25, 0.0), (x, 0.25, z0), 0.02, 0.01, rahmen, fase=0.002, normale=(1, 0, 0))
        m.stab((x, 0.25, 0.0), (x, -0.25, z0), 0.02, 0.01, rahmen, fase=0.002, normale=(1, 0, 0))
    for y in (-0.25, 0.25):
        m.zyl((-0.55, y, z0), (0.55, y, z0), 0.009, 8, rahmen, roh=True)
    for k in range(10):
        y = -0.225 + k * 0.05
        m.zyl((-0.52, y, z0), (0.52, y, z0), 0.0025, 6, rahmen, roh=True)
    # Wäsche: über eine Stange gelegt, beidseitig herunterhängend
    def tuch(x0, x1, y, lang_v, lang_h, mat):
        pkt = []
        for i in range(7):
            x = x0 + (x1 - x0) * i / 6
            for dy, dz in ((-0.012, -lang_v), (-0.008, -lang_v * 0.5), (-0.003, -0.002), (0.0, 0.004), (0.003, -0.002),
                           (0.008, -lang_h * 0.5), (0.012, -lang_h)):
                pkt.append((x, y + dy + 0.004 * math.sin(i * 1.7 + dz * 20), z0 + dz))
        fl = []
        for i in range(6):
            for j in range(6):
                a = i * 7 + j
                fl.append([a, a + 7, a + 8, a + 1])
        m.netz(pkt, fl, mat, glatt=70)
        m.netz(pkt, [list(reversed(f)) for f in fl], mat, glatt=70)
    tuch(-0.45, 0.0, -0.075, 0.35, 0.3, handtuch)
    tuch(0.08, 0.42, 0.075, 0.28, 0.25, shirt)
    for x in (0.2, 0.3):
        tuch(x, x + 0.06, -0.175, 0.14, 0.1, socke)
    m.ausrichten(z="unten")


@modell("eimer_mopp")
def eimer_mopp(m):
    eimer = material("plastik", "#5b6f80", "putzeimer", rau=0.4)
    presse = material("plastik", "#b9b3a6", "mopp_presse")
    stiel = material("metall", "#9a9c9e", "mopp_stiel")
    faser = material("stoff", "#a8a398", "mopp_fasern")
    wasser = material("glas", "#6d7c74", "putzwasser")
    # ovaler Eimer mit Presse, Mopp steckt schräg im Eimer
    ringe = []
    for z, s in ((0.0, 0.92), (0.01, 0.95), (0.27, 1.0), (0.28, 1.02)):
        ringe.append([(x * s, y * s, z) for x, y in rund_rechteck(-0.17, -0.13, 0.17, 0.13, 0.07, seg=2)])
    ringe.append([(x * 0.96, y * 0.96, 0.28) for x, y in rund_rechteck(-0.17, -0.13, 0.17, 0.13, 0.07, seg=2)])
    ringe.append([(x * 0.94, y * 0.94, 0.02) for x, y in rund_rechteck(-0.17, -0.13, 0.17, 0.13, 0.07, seg=2)])
    m.loft(ringe, eimer, deckel=(True, True), glatt=55, auto=False)
    m.rf("+z", 0.18, (-0.15, 0.15), (-0.11, 0.11), wasser)
    m.quader((0.0, -0.12, 0.2), (0.16, 0.12, 0.29), presse, fase=0.004)
    m.zyl((-0.06, 0.0, 0.08), (0.05, 0.12, 1.2), 0.0115, 10, stiel, roh=True)
    rnd = random.Random(6)
    for k in range(10):
        a = 2 * math.pi * k / 10
        m.rohr([(-0.06, 0.0, 0.08), (-0.06 + 0.05 * math.cos(a), 0.05 * math.sin(a), 0.1),
                (-0.06 + 0.07 * math.cos(a + 0.3), 0.07 * math.sin(a + 0.3), 0.16 + rnd.uniform(0, 0.03))], 0.008, 5,
               faser, roh=True, deckel=(True, True), glatt=60)
    m.ausrichten(z="unten")


@modell("staubsauger")
def staubsauger(m):
    gehaeuse = material("plastik", "#5d3f3a", "staubsauger_rot", rau=0.35)
    dunkel = material("plastik", "#262524", "staubsauger_dunkel")
    rohr = material("metall", "#a7aaad", "saugrohr", rau=0.3)
    schlauch = material("plastik", "#3a3836", "saugschlauch")
    # Bodenstaubsauger in Parkposition: Rohr senkrecht am Gerät, Schlauch im Bogen
    ringe = []
    for y, b, h in ((-0.2, 0.08, 0.05), (-0.17, 0.13, 0.13), (-0.05, 0.15, 0.2), (0.1, 0.15, 0.2), (0.2, 0.12, 0.16)):
        ringe.append([(b * math.cos(2 * math.pi * k / 14), y + 0.01 * math.sin(2 * math.pi * k / 14),
                       0.04 + h / 2 + h / 2 * math.sin(2 * math.pi * k / 14)) for k in range(14)])
    m.loft(ringe, gehaeuse, deckel=(True, True), glatt=55)
    for sx in (-1, 1):
        m.zyl((sx * 0.15, 0.12, 0.06), (sx * 0.17, 0.12, 0.06), 0.06, 16, dunkel, roh=True)
    m.zyl((0.0, -0.15, 0.02), (0.0, -0.15, 0.0), 0.02, 8, dunkel, roh=True)
    m.zyl((0.0, 0.16, 0.24), (0.0, 0.16, 0.85), 0.017, 10, rohr, roh=True)
    m.quader((-0.13, 0.12, 0.0), (0.13, 0.2, 0.035), dunkel, fase=0.004)
    pfad = [(0.0, -0.19, 0.12), (0.0, -0.26, 0.2), (0.0, -0.2, 0.4), (0.0, 0.0, 0.55), (0.0, 0.14, 0.68),
            (0.0, 0.16, 0.8)]
    m.rohr(pfad, 0.018, 10, schlauch, roh=True, glatt=70)
    m.ausrichten(z="unten")


@modell("getraenkekiste")
def getraenkekiste(m):
    kiste = material("plastik", "#3f5a4a", "getraenkekiste", rau=0.5)
    luecke = material("plastik", "#1e2620", "kiste_luecke")
    flasche = material("glas", "#4a3420", "flasche_braun")
    kronkorken = material("metall", "#b3a066", "kronkorken")
    B, D, H = 0.20, 0.15, 0.30
    m.quader((-B, -D, 0.0), (B, D, 0.012), kiste, fase=0.002)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * D, sy * (D - 0.008)))
        m.quader((-B, y0, 0.012), (B, y1, 0.22), kiste, fase=0.002, ohne="-z")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * B, sx * (B - 0.008)))
        m.quader((x0, -D + 0.008, 0.012), (x1, D - 0.008, 0.22), kiste, fase=0.002, ohne="-z -y +y")
        m.rf("+x" if sx > 0 else "-x", sx * (B + 0.0005), (-0.07, 0.07), (0.17, 0.2), luecke)
    for sy in (-1, 1):
        for k in range(5):
            x = -0.16 + k * 0.08
            m.rf("+y" if sy > 0 else "-y", sy * (D + 0.0005), (x - 0.02, x + 0.02), (0.04, 0.15), luecke)
    for i in range(4):
        for j in range(3):
            x, y = -0.15 + i * 0.1, -0.1 + j * 0.1
            m.dreh([(0.0, 0.012), (0.03, 0.012), (0.032, 0.02), (0.032, 0.18), (0.012, 0.23), (0.011, 0.285),
                    (0.0, 0.285)], 8, flasche, M=T(x, y, 0), glatt=55, roh=True)
            m.zyl((x, y, 0.285), (x, y, 0.293), 0.0125, 8, kronkorken, roh=True, deckel=(False, True))
    m.ausrichten(z="unten")


@modell("einmachglaeser")
def einmachglaeser(m):
    glas = material("glas", "#c9d6dc", "einmachglas2", alpha=0.35)
    gummi = material("gummi", "#b35a3a", "einmachring")
    draht = material("metall", "#7c7e80", "buegelverschluss")
    inhalte = [material("pflanze", "#8c3b26", "eingemacht_rot"), material("pflanze", "#7d873f", "eingemacht_gruen"),
               material("pflanze", "#c49a3a", "eingemacht_gelb")]
    for i, (x, h) in enumerate(((-0.1, 0.16), (0.0, 0.13), (0.1, 0.15))):
        m.dreh([(0.0, 0.0), (0.045, 0.0), (0.05, 0.008), (0.05, h - 0.03), (0.042, h - 0.012), (0.042, h - 0.004)], 8,
               glas, M=T(x, 0, 0), glatt=55, roh=True)
        m.dreh([(0.0, 0.004), (0.046, 0.004), (0.046, h - 0.04), (0.0, h - 0.035)], 8, inhalte[i], M=T(x, 0, 0),
               glatt=55, roh=True)
        m.dreh([(0.047, h - 0.005), (0.047, h)], 8, gummi, M=T(x, 0, 0), roh=True)
        m.dreh([(0.0, h + 0.016), (0.03, h + 0.014), (0.046, h + 0.006), (0.046, h)], 8, glas, M=T(x, 0, 0), roh=True)
        m.rohr([(x - 0.048, 0, h - 0.02), (x - 0.03, 0, h + 0.018), (x + 0.03, 0, h + 0.018), (x + 0.048, 0, h - 0.02)],
               0.0012, 4, draht, roh=True)
    m.ausrichten(z="unten")


@modell("konserven")
def konserven(m):
    blech = material("metall", "#a7aaad", "konserve_blech", rau=0.4)
    e1 = material("papier", "#8c3f33", "konserve_etikett_rot", rau=0.6)
    e2 = material("papier", "#5b6a3b", "konserve_etikett_gruen", rau=0.6)
    for x, y, z, w, e in ((-0.05, 0.0, 0.0, 0.0, e1), (0.05, 0.0, 0.0, 0.0, e2), (0.0, 0.0, 0.105, 0.0, e1)):
        prof = [(0.0, 0.002), (0.035, 0.0), (0.037, 0.006), (0.0375, 0.014), (0.0375, 0.09), (0.037, 0.098),
                (0.035, 0.104), (0.0, 0.102)]
        m.dreh(prof, 12, blech, M=T(x, y, z), glatt=50, roh=True,
               mats=[blech, blech, blech, e, blech, blech, blech])
    m.ausrichten(z="unten")


@modell("kartoffelsack")
def kartoffelsack(m):
    jute = material("stoff", "#8a7558", "jute", rau=1.0)
    schnur = material("stoff", "#6a5a42", "jute_schnur")
    knolle = material("pflanze", "#a0805a", "kartoffel", rau=0.8)
    rnd = random.Random(12)
    ringe = []
    for z, s in ((0.0, 0.9), (0.04, 1.05), (0.15, 1.08), (0.27, 0.98), (0.34, 0.72), (0.37, 0.36), (0.42, 0.42),
                 (0.45, 0.3)):
        r_ = []
        for k in range(14):
            a = 2 * math.pi * k / 14
            f = s * (1 + 0.09 * math.sin(3 * a + z * 9) + 0.05 * math.sin(7 * a - z * 13) + rnd.uniform(-0.05, 0.05))
            r_.append((0.18 * f * math.cos(a), 0.13 * f * math.sin(a), z))
        ringe.append(r_)
    m.loft(ringe, jute, deckel=(True, True), glatt=65)
    m.rohr([(0.06 * math.cos(2 * math.pi * k / 10), 0.045 * math.sin(2 * math.pi * k / 10), 0.375) for k in range(10)],
           0.004, 4, schnur, zu=True, roh=True)
    for x, y in ((0.22, -0.08), (0.17, -0.15), (-0.2, -0.12)):
        m.kugel((x, y, 0.028), 0.035, 8, 4, knolle, rz=0.028, roh=True)
    m.ausrichten(z="unten")


@modell("stromzaehler")
def stromzaehler(m):
    kasten = material("plastik", "#c9c6bf", "zaehlerkasten", rau=0.45)
    fenster = material("glas", "#c9d6dc", "zaehlerfenster", alpha=0.3)
    zaehler = material("plastik", "#2f3235", "zaehler")
    schild = material("schild", "#d6d0bf", "zaehlerschild")
    scheibe = material("metall", "#a7aaad", "zaehlerscheibe")
    plombe = material("plastik", "#8c3f33", "plombe")
    # Zählerkasten mit Sichtfenster, darin ein Ferraris-Zähler (Zählwerk, Drehscheibe)
    m.quader((-0.15, -0.15, 0.0), (0.15, 0.0, 0.45), kasten, fase=0.005, ohne="+y")
    m.quader((-0.06, -0.153, 0.2), (0.06, -0.15, 0.38), kasten, fase=0)
    m.rf("-y", -0.154, (-0.055, 0.055), (0.205, 0.375), fenster)
    m.quader((-0.05, -0.15, 0.21), (0.05, -0.13, 0.37), zaehler, fase=0.003, ohne="+y")
    m.rf("-y", -0.151, (-0.04, 0.04), (0.3, 0.36), schild)
    m.zyl((-0.03, -0.152, 0.27), (0.03, -0.152, 0.27), 0.012, 12, scheibe, roh=True)
    m.zyl((0.11, -0.15, 0.05), (0.11, -0.156, 0.05), 0.006, 8, plombe, roh=True, deckel=(False, True))
    m.ausrichten(y="hinten", z="unten")


# ------------------------------------------------------------------------------
# Dachboden
# ------------------------------------------------------------------------------


@modell("schaukelpferd")
def schaukelpferd(m):
    holz = material("holz", "#b49a74", "schaukelpferd_holz")
    kufe = material("holz", "dunkelholz", "kufen")
    mahne = material("stoff", "#4a3a2e", "pferdemaehne")
    sattel = material("leder", "#6a3f2e", "sattel")
    griff = material("holz", "#3f2f24", "griffstab")
    # zwei Kufen (Bogen), Stützen, Körper, Hals, Kopf, Ohren, Mähne, Schweif, Sattel, Griff
    for sx in (-1, 1):
        bogen = [(sx * 0.15, 0.45 * math.sin(math.radians(a)), 0.25 - 0.25 * math.cos(math.radians(a)) + 0.0)
                 for a in range(-60, 61, 10)]
        m.sweep(bogen, rechteck(-0.012, -0.02, 0.012, 0.02, 0.004), kufe, normale=(1, 0, 0), deckel=(True, True))
        for y in (-0.18, 0.18):
            z0 = 0.25 - 0.25 * math.cos(math.asin(y / 0.45)) + 0.02
            m.stab((sx * 0.15, y, z0), (sx * 0.06, y * 0.7, 0.36), 0.025, 0.025, holz, fase=0.004, normale=(0, 1, 0))
    ringe = []
    for y, b, h in ((0.25, 0.04, 0.05), (0.2, 0.08, 0.1), (0.0, 0.095, 0.12), (-0.18, 0.085, 0.11), (-0.22, 0.06, 0.09)):
        ringe.append([(b * math.cos(2 * math.pi * k / 12), y, 0.42 + h * math.sin(2 * math.pi * k / 12)) for k in
                      range(12)])
    m.loft(ringe, holz, deckel=(True, False), glatt=60)
    hals = [[(0.05 * math.cos(2 * math.pi * k / 10), -0.2 + 0.04 * math.sin(2 * math.pi * k / 10), 0.45) for k in
             range(10)],
            [(0.045 * math.cos(2 * math.pi * k / 10), -0.28 + 0.035 * math.sin(2 * math.pi * k / 10), 0.6) for k in
             range(10)],
            [(0.05 * math.cos(2 * math.pi * k / 10), -0.31 + 0.045 * math.sin(2 * math.pi * k / 10), 0.64) for k in
             range(10)],
            [(0.04 * math.cos(2 * math.pi * k / 10), -0.42 + 0.03 * math.sin(2 * math.pi * k / 10), 0.6) for k in
             range(10)],
            [(-0.0, -0.45, 0.59)]]
    m.loft(hals, holz, deckel=(True, False), glatt=60)
    for sx in (-1, 1):
        m.zyl((sx * 0.02, -0.29, 0.68), (sx * 0.024, -0.285, 0.72), 0.012, 6, holz, r1=0.002, roh=True)
    m.sweep([(0.0, -0.22, 0.5), (0.0, -0.26, 0.6), (0.0, -0.29, 0.68)], rechteck(-0.012, -0.015, 0.012, 0.015), mahne,
            start_oben=(0, 1, 0), deckel=(True, True), glatt=50)
    m.rohr([(0.0, 0.26, 0.45), (0.0, 0.32, 0.42), (0.0, 0.36, 0.3)], 0.014, 6, mahne, roh=True, deckel=(False, True))
    m.kissen(-0.09, -0.08, 0.09, 0.09, 0.52, 0.55, 0.03, sattel, seg=1, wulst=0.004, boden=False)
    m.zyl((-0.1, -0.28, 0.6), (0.1, -0.28, 0.6), 0.008, 8, griff, roh=True)
    m.ausrichten(z="unten")


@modell("kisten_stapel")
def kisten_stapel(m):
    import modelle_keller as mk
    pappe = material("papier", "pappe", rau=0.85)
    band = material("plastik", "#a4794a", "packband")
    etikett = material("schild", "papier", "etikett")
    griff = material("papier", "#3a2c1f", "griffloch")
    mk._karton(m, T(0, 0, 0), 0.60, 0.45, 0.38, pappe, band, etikett, griff)
    mk._karton(m, T(0.03, -0.02, 0.38) @ R(6, "Z"), 0.45, 0.35, 0.25, pappe, band, etikett, griff)
    mk._karton(m, T(-0.04, 0.01, 0.63) @ R(-8, "Z"), 0.32, 0.25, 0.17, pappe, band, etikett, griff)
    m.ausrichten(z="unten")


@modell("stehlampe_alt")
def stehlampe_alt(m):
    bronze = material("metall", "#6b5a3e", "bronze_alt", rau=0.55)
    messing = material("metall", "messing")
    birne = material("leuchtend", "#f4e6c6", "gluehbirne_alt", emit=0)
    fassung = material("plastik", "#2a2522", "fassung_bakelit")
    m.dreh([(0.0, 0.0), (0.16, 0.0), (0.165, 0.012), (0.14, 0.03), (0.06, 0.05), (0.035, 0.08), (0.0, 0.085)], 20,
           bronze, glatt=45, roh=True)
    # gedrechselter Ständer mit Ringen
    prof = [(0.018, 0.08)]
    for k in range(9):
        z = 0.08 + k * 0.16
        prof += [(0.014, z + 0.02), (0.014, z + 0.14), (0.02, z + 0.15), (0.02, z + 0.16)]
    m.dreh(prof, 12, messing, glatt=50, roh=True)
    m.dreh([(0.022, 1.52), (0.022, 1.56), (0.0, 1.56)], 12, fassung, roh=True, glatt=50)
    m.dreh([(0.014, 1.56), (0.03, 1.59), (0.032, 1.62), (0.02, 1.65), (0.0, 1.655)], 12, birne, glatt=70, roh=True)
    # Kettenzug
    m.rohr([(0.022, 0.0, 1.535), (0.035, 0.0, 1.5), (0.035, 0.0, 1.4)], 0.0015, 4, messing, roh=True)
    m.ausrichten(z="unten")


@modell("bilderrahmen_alt")
def bilderrahmen_alt(m):
    gold = material("metall", "#9a7e4a", "goldrahmen_alt", rau=0.55)
    bild = material("schild", "#4a4030", "oelbild_dunkel")
    rueck = material("holz", "#5a4534", "rahmen_rueckwand")
    # schwerer Profilrahmen 60 × 80 cm, an die Wand gelehnt (12°)
    M = R(-12, "X")
    with m.trafo(M):
        b = 0.07
        prof = [(-b / 2, -0.012), (-b / 2, -0.03), (-b / 2 + 0.01, -0.042), (-0.005, -0.045), (0.0, -0.04),
                (0.012, -0.036), (b / 2 - 0.008, -0.028), (b / 2, -0.018), (b / 2, 0.0), (-b / 2, 0.0)]
        m.sweep(rechteck_pfad(-0.3 + b / 2, b / 2, 0.3 - b / 2, 0.8 - b / 2), prof, gold, normale=(0, 1, 0), zu=True)
        m.rf("-y", -0.012, (-0.3 + b, 0.3 - b), (b, 0.8 - b), bild)
        m.rf("+y", 0.001, (-0.3, 0.3), (0.0, 0.8), rueck)
    m.ausrichten(y="hinten", z="unten")
