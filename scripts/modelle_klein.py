# -*- coding: utf-8 -*-
"""
Sturmfrei – Kleinteile in der Küche (Töpfe, Geschirr, Vorräte).
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Ursprung unten in der Mitte der Grundfläche.
"""
import math

from mathutils import Matrix, Vector

from bau import S, T, material, modell, platte3d, rund_rechteck


# ------------------------------------------------------------------------------
# Kochgeschirr
# ------------------------------------------------------------------------------


@modell("topf")
def topf(m):
    stahl = material("metall", "edelstahl")
    griff = material("plastik", "schwarz")
    # Topf Ø 0,24 mit Innenwand und Boden (Wand 3 mm)
    m.dreh([(0.0, 0.0), (0.112, 0.0), (0.12, 0.008), (0.12, 0.128), (0.117, 0.128), (0.117, 0.006), (0.0, 0.006)],
           12, stahl, w0=0.0, glatt=40)
    # Zwei Bügelgriffe; die Enden treffen die Wandflächen bei ±15° senkrecht und stecken 1 mm in der Wand
    prof = rund_rechteck(-0.005, -0.008, 0.005, 0.008, 0.003, seg=1)
    r_end = 0.12 * math.cos(math.radians(15)) - 0.001
    for sx in (-1, 1):
        pfad = []
        for w, r in ((-15, r_end), (-15, r_end + 0.012), (None, (0.15, -0.03)), (None, (0.15, 0.03)),
                     (15, r_end + 0.012), (15, r_end)):
            if w is None:
                x, y = r
            else:
                x, y = r * math.cos(math.radians(w)), r * math.sin(math.radians(w))
            pfad.append((sx * x, y, 0.106))
        m.sweep(pfad, prof, griff, normale=(0, 0, 1), deckel=(False, False), glatt=40)


@modell("topf_deckel")
def topf_deckel(m):
    glas = material("glas", "#c9d6dc", "deckelglas", alpha=0.35)
    stahl = material("metall", "edelstahl")
    griff = material("plastik", "schwarz")
    # Glasdeckel mit Edelstahlrand (Rand liegt auf dem Topf), Knauf oben
    m.dreh([(0.0, 0.008), (0.113, 0.001), (0.119, 0.0), (0.121, 0.003), (0.12, 0.007), (0.113, 0.009), (0.06, 0.019),
            (0.0, 0.022)], 12, glas, w0=0.0, glatt=40, mats=[glas, stahl, stahl, stahl, stahl, glas, glas])
    m.dreh([(0.01, 0.0205), (0.01, 0.03), (0.022, 0.031), (0.022, 0.037), (0.019, 0.04), (0.0, 0.04)], 10, griff,
           w0=0.0, glatt=50)


@modell("pfanne")
def pfanne(m):
    aussen = material("metall", "kupfer")
    innen = material("plastik", "anthrazit")
    griff = material("plastik", "schwarz")
    # Pfanne Ø 0,28; eine Wandfläche zeigt genau nach −Y (dort sitzt der Stiel)
    m.dreh([(0.0, 0.0), (0.11, 0.0), (0.116, 0.004), (0.145, 0.048), (0.143, 0.051), (0.139, 0.049), (0.111, 0.009),
            (0.0, 0.009)], 12, aussen, w0=math.pi / 12, glatt=40,
           mats=[aussen, aussen, aussen, aussen, innen, innen, innen])
    # Stiel nach vorne (−Y), am Anfang parallel zur schrägen Wand abgeschnitten
    z0 = 0.03
    r_wand = (0.116 + (z0 - 0.004) * 0.029 / 0.044) * math.cos(math.radians(15))
    schraeg = Vector((0.0, 0.029, 0.044)).normalized()
    wand_n = (0.0, -schraeg.z, -schraeg.y)
    m.sweep([(0.0, -(r_wand - 0.0016), z0), (0.0, -0.18, 0.04), (0.0, -0.312, 0.052)],
            rund_rechteck(-0.008, -0.013, 0.008, 0.013, 0.005, seg=1), griff, normale=(1, 0, 0),
            deckel=(False, True), glatt=40, schnitt=(wand_n, None))


@modell("kochloeffel")
def kochloeffel(m):
    holz = material("holz", "buche")
    # Laffe vorne (−Y): flache ovale Schale
    m.dreh([(0.0, 0.0), (0.02, 0.0015), (0.028, 0.007), (0.03, 0.013), (0.027, 0.016), (0.022, 0.012), (0.0, 0.008)],
           10, holz, M=T(0.0, -0.1095, 0.0) @ S(1.0, 1.35, 1.0), w0=0.0, glatt=50)
    # Stiel, zum Ende hin breiter
    ringe = []
    for y, b, z0, h in ((-0.072, 0.014, 0.008, 0.008), (-0.04, 0.012, 0.009, 0.008), (0.10, 0.019, 0.008, 0.0095),
                        (0.15, 0.022, 0.008, 0.0095)):
        ringe.append([(x, y, z) for x, z in rund_rechteck(-b / 2, z0, b / 2, z0 + h, 0.0035, seg=1)])
    m.loft(ringe, holz, deckel=(True, True), glatt=50)


# ------------------------------------------------------------------------------
# Geschirr
# ------------------------------------------------------------------------------


@modell("teller")
def teller(m):
    weiss = material("keramik", "reinweiss")
    rand = material("keramik", "salbei")
    pts = [(0.0, 0.006), (0.06, 0.006), (0.063, 0.0), (0.068, 0.0), (0.127, 0.025), (0.13, 0.028), (0.128, 0.03),
           (0.12, 0.0289), (0.10, 0.026), (0.08, 0.013), (0.0, 0.012)]
    mats = [weiss] * 6 + [rand] + [weiss] * 3
    m.dreh(pts, 12, weiss, w0=0.0, glatt=40, mats=mats)


@modell("trinkglas")
def trinkglas(m):
    glas = material("glas", "#c9d6dc", "trinkglas", alpha=0.3)
    wasser = material("glas", "#8fb3c7", "wasser", alpha=0.6)
    m.dreh([(0.0, 0.0), (0.03, 0.0), (0.035, 0.12), (0.032, 0.12), (0.027, 0.008), (0.0, 0.008)], 12, glas, w0=0.0,
           glatt=40)
    # Wasser bis 8 cm, 1 mm Abstand zur Innenwand
    m.dreh([(0.0, 0.009), (0.0258, 0.009), (0.029, 0.08), (0.0, 0.08)], 12, wasser, w0=0.0, glatt=40)


@modell("besteck")
def besteck(m):
    stahl = material("chrom", "chrom")
    # Messer rechts: Griff und Klinge (Spitze vorne, −Y)
    xk = 0.011
    m.quader((xk - 0.008, 0.02, 0.0), (xk + 0.008, 0.105, 0.01), stahl, fase=0.003, ohne="-z")
    platte3d(m, [(xk - 0.007, 0.022, 0.003), (xk + 0.008, 0.022, 0.003), (xk + 0.008, -0.065, 0.003),
                 (xk + 0.004, -0.098, 0.003), (xk - 0.001, -0.105, 0.003), (xk - 0.007, -0.085, 0.003)],
             0.002, stahl, oben=(0, 0, 1))
    # Gabel links: Griff, Hals, Kopf, vier Zinken
    xf = -0.009
    platte3d(m, [(xf - 0.004, 0.02, 0.002), (xf + 0.004, 0.02, 0.002), (xf + 0.007, 0.09, 0.002),
                 (xf + 0.005, 0.105, 0.002), (xf - 0.005, 0.105, 0.002), (xf - 0.007, 0.09, 0.002)],
             0.004, stahl, oben=(0, 0, 1))
    platte3d(m, [(xf - 0.004, 0.022, 0.0015), (xf + 0.004, 0.022, 0.0015), (xf + 0.003, -0.03, 0.0015),
                 (xf - 0.003, -0.03, 0.0015)], 0.003, stahl, oben=(0, 0, 1))
    platte3d(m, [(xf - 0.003, -0.028, 0.0015), (xf + 0.003, -0.028, 0.0015), (xf + 0.012, -0.045, 0.0015),
                 (xf + 0.012, -0.055, 0.0015), (xf - 0.012, -0.055, 0.0015), (xf - 0.012, -0.045, 0.0015)],
             0.003, stahl, oben=(0, 0, 1))
    for i in range(4):
        x0 = xf - 0.012 + 0.007 * i
        m.quader((x0, -0.095, 0.0), (x0 + 0.003, -0.054, 0.003), stahl, ohne="+y -z")


# ------------------------------------------------------------------------------
# Vorräte und Messerblock
# ------------------------------------------------------------------------------


@modell("nudelpackung")
def nudelpackung(m):
    pack = material("schild", "senf", "nudelpackung")
    nudeln = material("pflanze", "#e2c27d", "spaghetti")
    band = material("schild", "rostrot", "nudelband")
    m.quader((-0.045, -0.025, 0.0), (0.045, 0.025, 0.26), pack, fase=0.003)
    # Sichtfenster mit Spaghetti, Farbband oben (vorne und hinten)
    m.rf("-y", -0.026, (-0.018, 0.018), (0.05, 0.20), nudeln)
    for seite, y in (("-y", -0.026), ("+y", 0.026)):
        m.rf(seite, y, (-0.042, 0.042), (0.212, 0.236), band)


@modell("sossenglas")
def sossenglas(m):
    glas = material("glas", "#c9d6dc", "sossenglas", alpha=0.35)
    sosse = material("pflanze", "rostrot", "tomatensosse")
    etikett = material("schild", "#e8dcc0", "sossenetikett")
    deckel = material("metall", "messing")
    m.dreh([(0.0, 0.0), (0.036, 0.0), (0.04, 0.005), (0.04, 0.092), (0.035, 0.104), (0.032, 0.108), (0.032, 0.113)],
           12, glas, w0=0.0, glatt=40)
    m.zyl((0.0, 0.0, 0.003), (0.0, 0.0, 0.088), 0.037, 12, sosse, deckel=(False, True), w0=0.0)
    m.zyl((0.0, 0.0, 0.025), (0.0, 0.0, 0.075), 0.0415, 12, etikett, deckel=(False, False), w0=0.0)
    m.dreh([(0.034, 0.108), (0.035, 0.111), (0.035, 0.125), (0.033, 0.13), (0.0, 0.13)], 12, deckel, w0=0.0, glatt=40)


@modell("brot")
def brot(m):
    kruste = material("pflanze", "#a86b33", "brotkruste")
    krume = material("pflanze", "#d8b27c", "brotkrume")
    # Laib als Loft über Querschnitte: vorne (−Y) angeschnitten, hinten gerundet
    quer = [(-0.052, 0.0), (0.052, 0.0), (0.06, 0.03), (0.056, 0.068), (0.04, 0.095), (0.015, 0.108),
            (-0.015, 0.108), (-0.04, 0.095), (-0.056, 0.068), (-0.06, 0.03)]
    stationen = [(-0.14, 1.0, 1.0), (0.10, 1.0, 1.0), (0.118, 0.94, 0.97), (0.133, 0.75, 0.84), (0.14, 0.42, 0.55)]
    m.loft([[(x * sx, y, z * sz) for x, z in quer] for y, sx, sz in stationen], kruste, deckel=(True, True),
           glatt=60)
    # Anschnitt: helle Krume 1 mm vor der Schnittfläche, rundum bleibt ein schmaler Krustenrand stehen
    mx, mz = 0.0, 0.054
    m.poly([(mx + (x - mx) * 0.9, -0.141, mz + (z - mz) * 0.9) for x, z in quer], krume, (0, -1, 0))
    # drei schräge Einschnitte oben (helle Krume), 1 mm über der Kruste
    xs = [(-0.032, 0.1002), (-0.015, 0.109), (0.015, 0.109), (0.032, 0.1002)]
    for yc in (-0.06, 0.0, 0.06):
        punkte = []
        for x, z in xs:
            y = yc + x * 0.375
            punkte += [(x, y - 0.0035, z), (x, y + 0.0035, z)]
        flaechen = [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(3)]
        m.netz(punkte, flaechen, krume)


@modell("messerblock")
def messerblock(m):
    holz = material("holz", "nuss")
    griff = material("plastik", "schwarz")
    stahl = material("metall", "edelstahl")
    # Block, um 25° nach hinten geneigt (Scherung)
    w = math.radians(25)
    m.quader((-0.06, -0.10, 0.0), (0.06, 0.0, 0.18), holz, fase=0.004, ohne="-z",
             M=Matrix(((1, 0, 0, 0), (0, 1, math.tan(w), 0), (0, 0, 1, 0), (0, 0, 0, 1))))
    d = Vector((0.0, math.sin(w), math.cos(w)))
    # Messer: vorne drei kleine, hinten zwei große; Stahlzwinge, dann Griff
    for x, yt, lang, b, h in ((-0.035, 0.008, 0.06, 0.022, 0.013), (0.0, 0.008, 0.06, 0.022, 0.013),
                              (0.035, 0.008, 0.06, 0.022, 0.013), (-0.022, 0.05, 0.08, 0.026, 0.016),
                              (0.022, 0.05, 0.08, 0.026, 0.016)):
        fuss = Vector((x, yt, 0.18))
        m.stab(fuss - d * 0.006, fuss + d * 0.008, b * 0.85, h * 0.85, stahl, normale=(1, 0, 0),
               deckel=(False, True))
        m.stab(fuss + d * 0.008, fuss + d * lang, b, h, griff, fase=0.003, normale=(1, 0, 0), deckel=(True, True))
    # leere Schlitze
    for x0, x1, y0, y1 in ((-0.0015, 0.0015, 0.04, 0.06), (-0.051, -0.048, -0.002, 0.018),
                           (0.048, 0.051, -0.002, 0.018)):
        m.rf("+z", 0.181, (x0, x1), (y0, y1), griff)
