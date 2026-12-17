# -*- coding: utf-8 -*-
"""
Sturmfrei – Sachen zum Aufheben.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Ursprung unten in der Mitte der Grundfläche.
"""
import math

from bau import R, T, material, modell, ring, rund_rechteck
import modelle_lebewesen


def _flach(m, umriss, z0, z1, mat, glatt=None, hub=None):
    """Flaches Teil aus einem (auch nicht konvexen) Umriss in der XY-Ebene: Oberseite und Seiten.
    hub: Anhebung pro Umrisspunkt (schräg liegendes Teil); dann gibt es auch eine Unterseite."""
    n = len(umriss)
    hub = hub or [0.0] * n
    punkte = [(x, y, z1 + h) for (x, y), h in zip(umriss, hub)] + [(x, y, z0 + h) for (x, y), h in zip(umriss, hub)]
    mx = sum(x for x, _ in umriss) / n
    my = sum(y for _, y in umriss) / n
    flaechen = [(list(range(n)), (0.0, 0.0, 1.0))]
    if max(hub) > 0:
        flaechen.append((list(range(n, 2 * n)), (0.0, 0.0, -1.0)))
    for i in range(n):
        j = (i + 1) % n
        ex, ey = umriss[j][0] - umriss[i][0], umriss[j][1] - umriss[i][1]
        aussen = (ey, -ex, 0.0)
        # Richtung weg von der Mitte, falls der Umriss im Uhrzeigersinn läuft
        if (umriss[i][0] - mx) * ey - (umriss[i][1] - my) * ex < 0:
            aussen = (-ey, ex, 0.0)
        flaechen.append(([i, j, n + j, n + i], aussen))
    modelle_lebewesen.netz_zu(m, punkte, flaechen, mat, glatt=glatt)


@modell("handy")
def handy(m):
    huelle = material("plastik", "petrol", "handyhuelle")
    schwarz = material("plastik", "tiefschwarz")
    metall = material("metall", "alu")
    anzeige = material("leuchtend", "#c9d8e8", "handyanzeige", emit=1.6)
    # Hülle: Rücken mit Fase, Seiten, oben ein Rand, der 2 mm über das Glas greift
    B, L, r = 0.035, 0.075, 0.009
    ringe = [ring(-B, -L, B, L, r, 0.0, seg=3, einzug=0.0015), ring(-B, -L, B, L, r, 0.0015, seg=3),
             ring(-B, -L, B, L, r, 0.0085, seg=3), ring(-B, -L, B, L, r, 0.010, seg=3, einzug=0.001),
             ring(-B, -L, B, L, r, 0.010, seg=3, einzug=0.0025), ring(-B, -L, B, L, r, 0.008, seg=3, einzug=0.0025)]
    m.loft(ringe, huelle, deckel=(True, False), glatt=40)
    # schwarze Front, darauf 1 mm höher der Bildschirm, Hörer und Frontkamera
    m.poly(ringe[-1], schwarz, (0, 0, 1))
    m.poly([(x, y, 0.009) for x, y in rund_rechteck(-0.0305, -0.0655, 0.0305, 0.0665, 0.006, seg=2)], anzeige,
           (0, 0, 1))
    m.rf("+z", 0.009, (-0.006, 0.006), (0.0695, 0.0705), metall)
    m.poly([(0.012 + 0.0015 * math.cos(math.radians(60 * k)), 0.07 + 0.0015 * math.sin(math.radians(60 * k)), 0.009)
            for k in range(6)], metall, (0, 0, 1))
    # Tasten in der Hülle: rechts Ein/Aus, links Lautstärke
    m.quader((B, 0.012, 0.0035), (B + 0.001, 0.026, 0.006), huelle, ohne="-x")
    m.quader((-B - 0.001, 0.006, 0.0035), (-B, 0.036, 0.006), huelle, ohne="+x")
    # unten (−Y): Ladebuchse und zwei Lautsprecher
    m.rf("-y", -L - 0.001, (-0.0045, 0.0045), (0.0035, 0.0055), schwarz)
    for x in (-0.012, 0.012):
        m.rf("-y", -L - 0.001, (x - 0.0035, x + 0.0035), (0.004, 0.005), schwarz)


@modell("taschenlampe")
def taschenlampe(m):
    gehaeuse = material("plastik", "gelb")
    gummi = material("gummi", "schwarz", "griffgummi")
    linse = material("leuchtend", "#f3e2b8", "lampenglas", emit=0)
    # liegt längs, Lichtaustritt vorne (−Y); Profil vom Endstück (t = 0) bis zur Linse (t = 0,157)
    pts = [(0.0, 0.0), (0.012, 0.0), (0.015, 0.003), (0.015, 0.012), (0.0165, 0.013), (0.0165, 0.105), (0.02, 0.125),
           (0.02, 0.156), (0.0175, 0.16), (0.0165, 0.157), (0.0, 0.157)]
    mats = [gummi, gummi, gummi, gehaeuse, gehaeuse, gehaeuse, gehaeuse, gummi, gummi, linse]
    m.dreh(pts, 12, gehaeuse, M=T(0.0, 0.08, 0.02) @ R(90, "X"), w0=0.0, mats=mats, glatt=40)
    # Schiebeschalter oben
    m.quader((-0.005, -0.01, 0.0355), (0.005, 0.01, 0.039), gummi, ohne="-z")


@modell("batterien")
def batterien(m):
    mantel = material("plastik", "dunkelgruen", "batteriemantel")
    band = material("plastik", "gelb")
    pol = material("metall", "alu")
    # zwei Mignon-Zellen (AA) nebeneinander, gegeneinander gedreht; gelber Ring am Pluspol
    pts = [(0.0, 0.0), (0.0065, 0.0), (0.00725, 0.0007), (0.00725, 0.036), (0.00725, 0.049), (0.0065, 0.0497),
           (0.0026, 0.0497), (0.0026, 0.0505), (0.0, 0.0505)]
    mats = [pol, pol, mantel, band, pol, pol, pol, pol]
    m.dreh(pts, 12, mantel, M=T(-0.00735, -0.02525, 0.00725) @ R(-90, "X"), w0=0.0, mats=mats, glatt=40)
    m.dreh(pts, 12, mantel, M=T(0.00735, 0.02525, 0.00725) @ R(90, "X"), w0=0.0, mats=mats, glatt=40)


def _schluessel(m, ox, oy, winkel, laenge, mat, heben=0.0):
    """Flacher Schlüssel (laenge ≥ 0,044) mit Kopf, gezacktem Bart und Spitze, 2 mm dick. heben: der Kopf liegt höher
    (auf einem anderen Schlüssel), zur Spitze hin bis 0."""
    c, s = math.cos(math.radians(winkel)), math.sin(math.radians(winkel))
    L = laenge
    uv = [(0.0, -0.006), (0.005, -0.010), (0.017, -0.010), (0.022, -0.006), (0.022, -0.0035), (0.026, -0.0035),
          (0.028, -0.0065), (0.031, -0.0065), (0.033, -0.0035), (0.035, -0.006), (0.037, -0.0035),
          (L - 0.006, -0.0035), (L, -0.0005), (L - 0.006, 0.003), (0.022, 0.003), (0.022, 0.006), (0.017, 0.010),
          (0.005, 0.010), (0.0, 0.006)]
    _flach(m, [(ox + u * c - v * s, oy + u * s + v * c) for u, v in uv], 0.0, 0.002, mat,
           hub=[heben * max(0.0, 1.0 - u / L) for u, _ in uv])


@modell("schluesselbund")
def schluesselbund(m):
    messing = material("metall", "messing")
    silber = material("metall", "alu")
    blau = material("plastik", "blau", "anhaenger")
    etikett = material("schild", "papier", "anhaenger_etikett")
    loch = material("plastik", "tiefschwarz")
    # Schlüsselring
    cx, rr = -0.016, 0.011
    m.rohr([(cx + rr * math.cos(2 * math.pi * k / 8), rr * math.sin(2 * math.pi * k / 8), 0.0012) for k in range(8)],
           0.0012, 6, silber, normale=(0, 0, 1), zu=True)
    # drei Schlüssel, aufgefächert, mit dem Kopf am Ring
    for w, lang, mat, heben in ((-40, 0.046, messing, 0.0), (0, 0.05, silber, 0.0026), (40, 0.044, messing, 0.0052)):
        d = rr - 0.005
        _schluessel(m, cx + d * math.cos(math.radians(w)), d * math.sin(math.radians(w)), w, lang, mat, heben)
    # blauer Anhänger mit Etikett und Metallöse, der Ring läuft durch die Öse
    x0, x1, hy = -0.054, -0.022, 0.010
    m.loft([ring(x0, -hy, x1, hy, 0.006, z, seg=2, einzug=e) for z, e in ((0.0, 0.0), (0.0065, 0.0), (0.008, 0.0015))],
           blau, deckel=(False, True), glatt=40)
    m.poly([(x, y, 0.009) for x, y in rund_rechteck(-0.0505, -0.0065, -0.0345, 0.0065, 0.002, seg=1)], etikett,
           (0, 0, 1))
    ox = cx - rr
    aussen = [(ox + 0.0038 * math.cos(math.radians(45 * k)), 0.0038 * math.sin(math.radians(45 * k)), 0.0085)
              for k in range(8)]
    innen = [(ox + 0.0024 * math.cos(math.radians(45 * k)), 0.0024 * math.sin(math.radians(45 * k)), 0.0085)
             for k in range(8)]
    modelle_lebewesen.netz_zu(m, aussen + innen, [([k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k], (0, 0, 1)) for k in range(8)], silber)
    m.poly([(x, y, 0.0095) for x, y, _ in innen], loch, (0, 0, 1))


@modell("ladekabel")
def ladekabel(m):
    weiss = material("plastik", "reinweiss")
    stift = material("metall", "alu")
    band = material("plastik", "senf", "klettband")
    # Steckernetzteil liegt auf dem Rücken, Stifte nach rechts (+X)
    m.quader((0.012, -0.034, 0.0), (0.040, 0.0, 0.020), weiss, fase=0.003)
    for y in (-0.0265, -0.0075):
        m.zyl((0.040, y, 0.010), (0.060, y, 0.010), 0.002, 8, stift, deckel=(False, True))
    # Kabel: vom Netzteil zum Boden, dann zwei Windungen nach innen, am Ende der USB-C-Stecker
    cx = -0.025
    pfad = [(0.0125, -0.017, 0.008), (0.006, -0.012, 0.002)]
    for i in range(17):
        w = math.radians(45 * i)
        anteil = i / 16
        rx, ry = 0.030 - 0.012 * anteil, 0.025 - 0.012 * anteil
        pfad.append((cx + rx * math.cos(w), ry * math.sin(w), 0.0018))
    pfad += [(-0.009, 0.0055, 0.0018), (-0.017, 0.0065, 0.0022)]
    m.rohr(pfad, 0.0018, 6, weiss, deckel=(False, True), glatt=60, roh=True)
    m.quader((-0.0275, 0.0025, 0.0), (-0.0135, 0.0105, 0.0045), weiss, fase=0.0012, kanten="x")
    m.quader((-0.0345, 0.003, 0.001), (-0.0275, 0.010, 0.0035), stift, ohne="+x")
    # Klettband hält die beiden Windungen links zusammen
    xa, xb = cx - 0.027 - 0.0025, cx - 0.021 + 0.0025
    m.sweep([(xa, 0.0, 0.0), (xa, 0.0, 0.0041), (xb, 0.0, 0.0041), (xb, 0.0, 0.0)],
            [(-0.0005, -0.0045), (0.0005, -0.0045), (0.0005, 0.0045), (-0.0005, 0.0045)], band, normale=(0, 1, 0),
            deckel=(False, False))


@modell("kerze")
def kerze(m):
    wachs = material("plastik", "wachs")
    docht = material("plastik", "schwarz")
    flamme = material("leuchtend", "flamme", "kerzenflamme", emit=2)
    teller = material("metall", "messing")
    # Untersetzer, Stumpenkerze mit eingesunkener Mitte, Docht, Flamme
    m.dreh([(0.0, 0.0), (0.03, 0.0), (0.035, 0.006), (0.033, 0.008), (0.029, 0.004), (0.0, 0.004)], 12, teller,
           w0=0.0, glatt=40)
    m.dreh([(0.028, 0.004), (0.028, 0.086), (0.026, 0.09), (0.02, 0.087), (0.0, 0.086)], 12, wachs, w0=0.0, glatt=40)
    m.zyl((0.0, 0.0, 0.085), (0.0, 0.0, 0.096), 0.0012, 8, docht, deckel=(False, True))
    m.dreh([(0.0, 0.094), (0.005, 0.1), (0.0048, 0.107), (0.0, 0.12)], 8, flamme, w0=0.0, glatt=80)


@modell("feuerzeug")
def feuerzeug(m):
    koerper = material("plastik", "rot")
    kappe = material("metall", "edelstahl")
    rad = material("metall", "stahl")
    knopf = material("plastik", "schwarz")
    # Einwegfeuerzeug, liegt flach; Kopf mit Reibrad vorne (−Y)
    prof = rund_rechteck(-0.015, 0.0, 0.015, 0.012, 0.004, seg=2)
    m.sweep([(0.0, 0.027, 0.0), (0.0, -0.019, 0.0)], prof, koerper, normale=(0, 0, 1), glatt=40)
    m.quader((-0.0135, -0.027, 0.001), (0.0135, -0.018, 0.011), kappe)
    m.zyl((-0.0045, -0.0285, 0.0075), (0.0045, -0.0285, 0.0075), 0.0045, 8, rad, w0=0.0)
    m.quader((-0.006, -0.031, 0.001), (0.006, -0.027, 0.0035), knopf, ohne="+y")


@modell("zettel")
def zettel(m):
    oben = material("schild", "papier", "zettel")
    unten = material("papier", "papier", "zettel_rueckseite")
    # Blatt, leicht gewellt (zwei Wellen quer), die hintere rechte Ecke biegt sich etwas hoch; 1 mm dick
    nx, ny = 12, 4
    x0, y0, x1, y1 = -0.075, -0.05, 0.075, 0.05

    def f(x, y):
        return (0.0012 * (1 - math.cos(2 * math.pi * (x - x0) / 0.075))
                + 0.0035 * ((x - x0) / (x1 - x0)) ** 2 * ((y - y0) / (y1 - y0)) ** 2)
    m.hoehenfeld(x0, y0, x1, y1, nx, ny, lambda x, y: f(x, y) + 0.001, oben)
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    punkte = [(x, y, f(x, y)) for y in ys for x in xs]

    def k(i, j):
        return j * (nx + 1) + i
    flaechen = [[k(i, j), k(i, j + 1), k(i + 1, j + 1), k(i + 1, j)] for j in range(ny) for i in range(nx)]
    # Kanten: obere Randpunkte dazu, Seitenflächen nach außen
    umlauf = ([k(i, 0) for i in range(nx + 1)] + [k(nx, j) for j in range(1, ny + 1)]
              + [k(i, ny) for i in range(nx - 1, -1, -1)] + [k(0, j) for j in range(ny - 1, 0, -1)])
    basis = len(punkte)
    for idx in umlauf:
        x, y, z = punkte[idx]
        punkte.append((x, y, z + 0.001))
    for a in range(len(umlauf)):
        b = (a + 1) % len(umlauf)
        flaechen.append([basis + b, basis + a, umlauf[a], umlauf[b]])
    m.netz(punkte, flaechen, unten, glatt=70)
