# -*- coding: utf-8 -*-
"""
Sturmfrei – Sachen zum Aufheben.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Ursprung unten in der Mitte der Grundfläche.
"""
import math

from bau import R, T, material, modell, platte3d, ring, rund_rechteck


@modell("handy")
def handy(m):
    rahmen = material("metall", "anthrazit")
    rueck = material("plastik", "dunkelblau")
    front = material("glas", "#121110", "handyglas")
    anzeige = material("leuchtend", "#c9d8e8", "handyanzeige", emit=1.6)
    B, L, r = 0.035, 0.075, 0.009
    ringe = [ring(-B, -L, B, L, r, 0.0, seg=3, einzug=0.0015), ring(-B, -L, B, L, r, 0.0015, seg=3),
             ring(-B, -L, B, L, r, 0.0075, seg=3), ring(-B, -L, B, L, r, 0.009, seg=3, einzug=0.001)]
    m.loft(ringe, rueck, deckel=(True, False), mats=[rueck, rahmen, rahmen])
    m.poly(ringe[-1], front, (0, 0, 1))
    # leuchtender Bildschirm 1 mm über dem schwarzen Glas (Unterkante des Handys zeigt nach −Y)
    m.poly([(x, y, 0.01) for x, y in rund_rechteck(-0.0315, -0.066, 0.0315, 0.068, 0.006, seg=2)], anzeige, (0, 0, 1))
    # Tasten rechts, Ladebuchse unten
    m.quader((B, 0.015, 0.0035), (B + 0.001, 0.04, 0.0055), rahmen, ohne="-x")
    m.quader((B, -0.005, 0.0035), (B + 0.001, 0.008, 0.0055), rahmen, ohne="-x")
    m.rf("-y", -L - 0.001, (-0.0045, 0.0045), (0.0035, 0.0055), front)


@modell("taschenlampe")
def taschenlampe(m):
    gehaeuse = material("plastik", "gelb")
    gummi = material("plastik", "schwarz")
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
    mantel = material("plastik", "schwarz")
    band = material("plastik", "kupfer")
    pol = material("metall", "alu")
    # zwei Mignon-Zellen (AA) nebeneinander, gegeneinander gedreht
    pts = [(0.0, 0.0), (0.0065, 0.0), (0.00725, 0.0007), (0.00725, 0.036), (0.00725, 0.049), (0.0065, 0.0497),
           (0.0026, 0.0497), (0.0026, 0.0505), (0.0, 0.0505)]
    mats = [pol, pol, mantel, band, pol, pol, pol, pol]
    m.dreh(pts, 12, mantel, M=T(-0.00735, -0.02525, 0.00725) @ R(-90, "X"), w0=0.0, mats=mats, glatt=40)
    m.dreh(pts, 12, mantel, M=T(0.00735, 0.02525, 0.00725) @ R(90, "X"), w0=0.0, mats=mats, glatt=40)


def _schluessel(m, ox, oy, winkel, laenge, mat):
    """Flacher Schlüssel: Kopf (Achteck), Bart und Spitze; liegt bei Z 0 … 0,002."""
    c, s = math.cos(math.radians(winkel)), math.sin(math.radians(winkel))

    def p(u, v):
        return (ox + u * c - v * s, oy + u * s + v * c, 0.001)
    kopf = [(0.0, -0.006), (0.005, -0.010), (0.017, -0.010), (0.022, -0.006), (0.022, 0.006), (0.017, 0.010),
            (0.005, 0.010), (0.0, 0.006)]
    platte3d(m, [p(u, v) for u, v in kopf], 0.002, mat, oben=(0, 0, 1))
    platte3d(m, [p(0.021, -0.0035), p(laenge - 0.006, -0.0035), p(laenge - 0.006, 0.003), p(0.021, 0.003)], 0.002,
             mat, oben=(0, 0, 1))
    platte3d(m, [p(laenge - 0.006, -0.0035), p(laenge, -0.0005), p(laenge - 0.006, 0.003)], 0.002, mat,
             oben=(0, 0, 1))


@modell("schluesselbund")
def schluesselbund(m):
    messing = material("metall", "messing")
    silber = material("metall", "alu")
    fern = material("plastik", "schwarz")
    tasten = material("plastik", "mittelgrau")
    # Schlüsselring
    cx, rr = -0.018, 0.011
    m.rohr([(cx + rr * math.cos(2 * math.pi * k / 8), rr * math.sin(2 * math.pi * k / 8), 0.0012) for k in range(8)],
           0.0012, 6, silber, normale=(0, 0, 1), zu=True)
    # drei Schlüssel, aufgefächert
    for w, lang, mat in ((-30, 0.045, messing), (0, 0.05, silber), (30, 0.042, messing)):
        d = rr - 0.005
        _schluessel(m, cx + d * math.cos(math.radians(w)), d * math.sin(math.radians(w)), w, lang, mat)
    # Autoschlüssel-Fernbedienung mit zwei Tasten, Lasche zum Ring
    m.kissen(-0.058, -0.012, -0.032, 0.012, 0.0, 0.012, 0.005, fern, seg=1, boden=True)
    for x0 in (-0.054, -0.046):
        m.rf("+z", 0.013, (x0, x0 + 0.006), (-0.005, 0.005), tasten)
    m.quader((-0.034, -0.003, 0.004), (-0.027, 0.003, 0.007), silber)


@modell("ladekabel")
def ladekabel(m):
    weiss = material("plastik", "reinweiss")
    stift = material("metall", "alu")
    # Steckernetzteil liegt auf dem Rücken, Stifte nach links (−X)
    m.quader((-0.042, -0.017, 0.0), (-0.012, 0.017, 0.02), weiss, fase=0.003)
    for y in (-0.0095, 0.0095):
        m.zyl((-0.042, y, 0.01), (-0.06, y, 0.01), 0.002, 8, stift, deckel=(False, True))
    # Knickschutz, Kabel in einer Schlaufe, USB-C-Stecker
    m.zyl((-0.0125, 0.0, 0.0095), (-0.003, 0.0, 0.0082), 0.004, 8, weiss, r1=0.0025, deckel=(False, True))
    m.rohr([(-0.004, 0.0, 0.0083), (0.004, -0.002, 0.0045), (0.012, -0.008, 0.0018), (0.024, -0.024, 0.0018),
            (0.04, -0.029, 0.0018), (0.053, -0.018, 0.0018), (0.056, 0.0, 0.0018), (0.047, 0.016, 0.0018),
            (0.032, 0.0255, 0.0018), (0.026, 0.026, 0.0018), (0.022, 0.026, 0.0018)], 0.0018, 8, weiss, glatt=60)
    m.quader((0.006, 0.0215, 0.0), (0.024, 0.0305, 0.006), weiss)
    m.quader((-0.001, 0.0222, 0.0017), (0.006, 0.0298, 0.0043), stift, ohne="+x")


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
    papier = material("schild", "papier", "zettel")
    # einmal gefaltetes Blatt, Enden leicht aufgebogen; Oberseite, Kanten und Unterseite (1 mm)
    nx, ny = 8, 6

    def f(x, y):
        return 0.003 * (1 - abs(y) / 0.05) + 0.003 * (abs(x) / 0.075) ** 3
    m.hoehenfeld(-0.075, -0.05, 0.075, 0.05, nx, ny, lambda x, y: f(x, y) + 0.001, papier, rand=f)
    xs = [-0.075 + 0.15 * i / nx for i in range(nx + 1)]
    ys = [-0.05 + 0.10 * j / ny for j in range(ny + 1)]
    punkte = [(x, y, f(x, y)) for y in ys for x in xs]

    def k(i, j):
        return j * (nx + 1) + i
    m.netz(punkte, [[k(i, j), k(i, j + 1), k(i + 1, j + 1), k(i + 1, j)] for j in range(ny) for i in range(nx)],
           papier, glatt=70)
