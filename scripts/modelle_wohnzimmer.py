# -*- coding: utf-8 -*-
"""
Sturmfrei – Wohnzimmer.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Freie Möbel werden beim Bauen mittig gesetzt.
"""
import math

from mathutils import Vector

import modelle_lebewesen
from bau import R, T, material, modell, ring


# ------------------------------------------------------------------------------
# Sofa und Sessel
# ------------------------------------------------------------------------------


def _kissen_plateau(m, x0, y0, x1, y1, z0, z1, r, mat, wulst, kuppel, boden=False, M=None, seg=2):
    """Polster mit gewölbtem Rand und flacher, um kuppel erhöhter Mitte (statt einer Spitze wie bei kissen)."""
    h = z1 - z0
    rr = min(r, (x1 - x0) / 2 - 0.001, (y1 - y0) / 2 - 0.001)
    e = min(rr * 0.75, h * 0.3)
    p = 0.28 * min(x1 - x0, y1 - y0)
    rp = min(rr, (min(x1 - x0, y1 - y0) - 2 * p) / 2 - 0.005)
    m.loft([ring(x0, y0, x1, y1, rr, z0, seg, e * 0.8),
            ring(x0 - wulst, y0 - wulst, x1 + wulst, y1 + wulst, rr + wulst, z0 + h * 0.5, seg),
            ring(x0, y0, x1, y1, rr, z1, seg, e),
            ring(x0 + p, y0 + p, x1 - p, y1 - p, rp, z1 + kuppel, seg)], mat, deckel=(boden, True), glatt=75, M=M)


def _keder(m, x0, y0, x1, y1, r, z, mat, M=None, einzug=0.0):
    """Keder (eingenähte Kordel) entlang einer Polsterkante: dünnes Rohr um ein abgerundetes Rechteck."""
    pts = ring(x0, y0, x1, y1, r, z, 2, einzug)
    if M is not None:
        pts = [tuple(M @ Vector(p)) for p in pts]
    m.rohr(pts, 0.0035, 6, mat, zu=True, glatt=70, roh=True)


def _polster(m, B, TI, sitze, h_lehne, bezug, holz, deko, keder=None, dellen=(0.010, 0.004, 0.008)):
    """Polstermöbel B × TI, Lehne bei +Y: Füße, Armlehnen, Sockel, Rückenteil, Sitz- und Rückenkissen.
    deko: Zierkissen als [(x, Material, Drehung um Z)]. keder: Material der Kedernähte (None = keine).
    dellen: wie tief jedes Sitzkissen eingesessen ist (m)."""
    xa, arm, zf = B / 2, 0.16, 0.07
    xi = xa - arm
    ya, yh = -TI / 2, TI / 2
    xs = [-xa + 0.07, xa - 0.07] + ([0.0] if sitze >= 3 else [])
    for x in xs:
        for y in (ya + 0.07, yh - 0.07):
            m.zyl((x, y, 0.0), (x, y, zf), 0.016, 8, holz, r1=0.022, deckel=(True, False))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * xa, sx * xi))
        m.kissen(x0, ya, x1, yh, zf, 0.62, 0.05, bezug, seg=2, wulst=0.008, boden=True)
    m.kissen(-xi, yh - 0.19, xi, yh, zf, h_lehne - 0.07, 0.04, bezug, seg=1, wulst=0.006, boden=True)
    m.kissen(-xi, ya + 0.01, xi, yh - 0.19, zf, 0.30, 0.03, bezug, seg=1, wulst=0.004, boden=True)
    breite = (2 * xi - 0.004 * (sitze - 1)) / sitze
    for i in range(sitze):
        x0 = -xi + i * (breite + 0.004)
        x1 = x0 + breite
        xm = (x0 + x1) / 2
        # Sitzkissen, in der Mitte eingesessen (unterschiedlich tief); Rückenkissen um 14° nach hinten gelehnt
        delle = dellen[i % len(dellen)]
        _kissen_plateau(m, x0, ya + 0.012, x1, yh - 0.27, 0.30, 0.45, 0.045, bezug, wulst=0.010, kuppel=-delle)
        Mr = T(xm, yh - 0.285, 0.44) @ R(-14, "X")
        m.kissen(x0 - xm, -0.09, x1 - xm, 0.09, 0.0, h_lehne - 0.455, 0.05, bezug, seg=2, wulst=0.012, M=Mr)
        if keder is not None:
            hk = 0.45 - 0.30
            ek = min(min(0.045, (x1 - x0) / 2 - 0.001) * 0.75, hk * 0.3)
            _keder(m, x0, ya + 0.012, x1, yh - 0.27, 0.045, 0.45, keder, einzug=ek)
            hr = h_lehne - 0.455
            er = min(0.05 * 0.75, hr * 0.3)
            _keder(m, x0 - xm, -0.09, x1 - xm, 0.09, 0.05, hr, keder, M=Mr, einzug=er)
    for x, mat, w in deko:
        # Zierkissen: flache Seite an den Rückenkissen, gewölbte Seite nach vorne
        _kissen_plateau(m, -0.20, -0.20, 0.20, 0.20, 0.0, 0.12, 0.08, mat, wulst=0.015, kuppel=0.03, boden=True,
                        M=T(x, yh - 0.327, 0.644) @ R(w, "Z") @ R(76, "X"))


@modell("sofa")
def sofa(m):
    bezug = material("stoff", "#56655f", "polster_gruen")
    holz = material("holz", "nuss")
    _polster(m, 2.20, 0.95, 3, 0.85, bezug, holz,
             [(-0.66, material("stoff", "#8a7a58", "zierkissen_ocker"), 8),
              (0.66, material("stoff", "#7a5a4f", "zierkissen_ziegel"), -6)], keder=bezug)


@modell("sessel")
def sessel(m):
    bezug = material("leder", "#6a4733", "sessel_leder")
    holz = material("holz", "nuss")
    _polster(m, 0.90, 0.90, 1, 0.90, bezug, holz, [(0.0, material("stoff", "#8a7a58", "zierkissen_ocker"), -5)],
             keder=bezug, dellen=(0.012,))


# ------------------------------------------------------------------------------
# Couchtisch, TV-Board, Fernseher, Fernbedienung
# ------------------------------------------------------------------------------


@modell("couchtisch")
def couchtisch(m):
    holz = material("holz", "nuss")
    heft1 = material("papier", "#8b5a4a", "zeitschrift_rot", rau=0.5)
    heft2 = material("papier", "papier", "zeitschrift_hell", rau=0.5)
    # Platte mit runden Ecken und Fase oben
    m.loft([ring(-0.55, -0.30, 0.55, 0.30, 0.04, 0.39, seg=2), ring(-0.55, -0.30, 0.55, 0.30, 0.04, 0.416, seg=2),
            ring(-0.55, -0.30, 0.55, 0.30, 0.04, 0.42, seg=2, einzug=0.004)], holz, deckel=(True, True), glatt=50,
           auto=False)
    # konische Beine, Zarge, Ablage unten
    for x in (-0.48, 0.48):
        for y in (-0.23, 0.23):
            m.zyl((x, y, 0.0), (x, y, 0.39), 0.016, 8, holz, r1=0.022, deckel=(True, False))
    for y in (-0.23, 0.23):
        m.stab((-0.48, y, 0.364), (0.48, y, 0.364), 0.02, 0.05, holz, fase=0.002)
    for x in (-0.48, 0.48):
        m.stab((x, -0.23, 0.364), (x, 0.23, 0.364), 0.02, 0.05, holz, fase=0.002)
    m.quader((-0.47, -0.22, 0.10), (0.47, 0.22, 0.118), holz, fase=0.003, kanten="+z")
    # zwei Zeitschriften auf der Ablage
    with m.trafo(T(-0.22, 0.0, 0.118) @ R(8, "Z")):
        m.quader((-0.105, -0.14, 0.0), (0.105, 0.14, 0.006), heft1, ohne="-z")
    with m.trafo(T(-0.19, -0.02, 0.124) @ R(-5, "Z")):
        m.quader((-0.105, -0.14, 0.0), (0.105, 0.14, 0.005), heft2, ohne="-z")


@modell("tv_board")
def tv_board(m):
    holz = material("holz", "eiche")
    front = material("lack", "reinweiss")
    innen = material("holz", "dunkelholz")
    schwarz = material("plastik", "tiefschwarz")
    weiss = material("plastik", "hellgrau")
    metall = material("metall", "anthrazit")
    W, zb, zt = 0.90, 0.08, 0.50
    yf, yk, yh = -0.20, -0.182, 0.21                   # Türfront, Korpusfront, Rückseite
    for x in (-0.84, 0.84):
        for y in (-0.15, 0.15):
            m.zyl((x, y, 0.0), (x, y, zb), 0.014, 8, metall, deckel=(True, False))
    # Korpus: Deckplatte, Boden, Seiten, Rückwand, zwei Trennwände, ein Fachboden in der Mitte
    m.quader((-W, yf, zt - 0.022), (W, yh, zt), holz, fase=0.004, kanten="+z")
    m.quader((-W + 0.02, yk, zb), (W - 0.02, yh, zb + 0.02), holz, fase=0.002, kanten="-y&+z", ohne="-x +x")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * W, sx * (W - 0.02)))
        m.quader((x0, yf, zb), (x1, yh, zt - 0.022), holz, fase=0.003, kanten="-y&-z", ohne="+z")
    m.rf("-y", yh - 0.01, (-W + 0.02, W - 0.02), (zb + 0.02, zt - 0.022), innen)
    m.rf("+y", yh, (-W + 0.02, W - 0.02), (zb, zt - 0.022), holz)
    for x in (-0.30, 0.30):
        m.quader((x - 0.01, yk, zb + 0.02), (x + 0.01, yh - 0.01, zt - 0.022), holz, ohne="-z +z +y")
    m.quader((-0.29, yk, 0.28), (0.29, yh - 0.01, 0.295), holz, fase=0.002, kanten="-y&+z", ohne="-x +x +y")
    # zwei Türen mit kleinen Knöpfen zur Mitte hin
    for x0, x1 in ((-W + 0.022, -0.302), (0.302, W - 0.022)):
        m.quader((x0, yf, zb + 0.022), (x1, yk, zt - 0.025), front, fase=0.003, kanten="-y", ohne="+y")
        xk = x1 - 0.04 if x0 < 0 else x0 + 0.04
        m.dreh([(0.005, 0.0), (0.005, 0.006), (0.011, 0.009), (0.011, 0.013), (0.0, 0.015)], 8, metall,
               M=T(xk, yf, 0.40) @ R(90, "X"))
    # offenes Fach: unten Receiver, oben Spielkonsole und Lautsprecher
    m.quader((-0.21, -0.16, zb + 0.02), (0.21, 0.10, zb + 0.075), schwarz, fase=0.004, kanten="+z", ohne="-z")
    m.rf("-y", -0.161, (-0.17, 0.05), (zb + 0.045, zb + 0.055), weiss)
    m.quader((-0.20, -0.13, 0.295), (0.07, 0.12, 0.345), weiss, fase=0.006, kanten="+z z", ohne="-z")
    m.quader((0.12, -0.14, 0.295), (0.24, 0.0, 0.425), schwarz, fase=0.005, ohne="-z")
    m.dreh([(0.04, 0.0), (0.04, 0.002), (0.0, 0.004)], 10, weiss, M=T(0.18, -0.14, 0.375) @ R(90, "X"))


@modell("fernseher")
def fernseher(m):
    gehaeuse = material("plastik", "tiefschwarz")
    bild = material("leuchtend", "#33404b", "bildschirm", emit=0)
    fuss = material("metall", "anthrazit")
    logo = material("metall", "alu")
    # flaches Panel mit 1 cm Rand, Bild davor (UV 0–1)
    m.quader((-0.625, -0.02, 0.055), (0.625, 0.004, 0.75), gehaeuse, fase=0.003)
    m.rf("-y", -0.021, (-0.615, 0.615), (0.065, 0.74), bild)
    m.rf("-y", -0.021, (-0.02, 0.02), (0.059, 0.063), logo)
    # Rückseite mit Elektronik, Standfuß aus Platte und Hals
    m.quader((-0.42, 0.004, 0.12), (0.42, 0.034, 0.58), gehaeuse, fase=0.008, ohne="-y")
    m.loft([ring(-0.22, -0.04, 0.22, 0.04, 0.02, 0.0, seg=2), ring(-0.22, -0.04, 0.22, 0.04, 0.02, 0.009, seg=2),
            ring(-0.22, -0.04, 0.22, 0.04, 0.02, 0.012, seg=2, einzug=0.003)], fuss, deckel=(False, True), glatt=50,
           auto=False)
    m.stab((0, 0.022, 0.012), (0, 0.022, 0.20), 0.10, 0.02, fuss, fase=0.003, normale=(0, 1, 0))


@modell("fernbedienung")
def fernbedienung(m):
    koerper = material("plastik", "tiefschwarz")
    taste = material("plastik", "mittelgrau")
    rot = material("plastik", "rot")
    fenster = material("plastik", "#3a1c1c", "ir_fenster")
    x0, x1, y0, y1 = -0.025, 0.025, -0.085, 0.085
    m.loft([ring(x0, y0, x1, y1, 0.012, 0.0, seg=2, einzug=0.003), ring(x0, y0, x1, y1, 0.012, 0.004, seg=2),
            ring(x0, y0, x1, y1, 0.012, 0.0145, seg=2), ring(x0, y0, x1, y1, 0.012, 0.018, seg=2, einzug=0.004)],
           koerper, deckel=(True, True), glatt=50, auto=False)
    zo = 0.018
    # Ein-Taste, Steuerkreuz, Ziffernblock, Lautstärke und Programm
    m.zyl((0.012, -0.068, zo), (0.012, -0.068, zo + 0.002), 0.004, 8, rot, deckel=(False, True))
    m.dreh([(0.0135, 0.0), (0.0135, 0.0015), (0.007, 0.0015), (0.007, 0.0)], 10, taste, M=T(0, -0.04, zo))
    m.zyl((0, -0.04, zo), (0, -0.04, zo + 0.002), 0.0052, 8, taste, deckel=(False, True))
    for x in (-0.013, 0.0, 0.013):
        for y in (-0.012, 0.0, 0.012, 0.024):
            m.quader((x - 0.0045, y - 0.003, zo), (x + 0.0045, y + 0.003, zo + 0.0015), taste, ohne="-z")
    for x in (-0.012, 0.012):
        m.quader((x - 0.004, 0.040, zo), (x + 0.004, 0.064, zo + 0.0015), taste, ohne="-z")
    m.quader((-0.0035, 0.046, zo), (0.0035, 0.058, zo + 0.0015), taste, ohne="-z")
    m.rf("-y", -0.0862, (-0.008, 0.008), (0.006, 0.0125), fenster)


# ------------------------------------------------------------------------------
# Bücherregal
# ------------------------------------------------------------------------------


def _reihe(m, x0, z0, bloecke, mat, seiten, y0=-0.29, y1=-0.07):
    """Bücherreihe aus Blöcken [(Breite, Höhe), …], Rücken nach −Y. Nur die Rücken sind buecher (das Spiel legt sie
    auf, u in Metern) – eine UV-Gruppe pro Reihe, damit u ohne Sprung durchläuft. Oberseite und Stirnseiten: seiten."""
    g = m.neue_gruppe()
    x = x0
    for b, h in bloecke:
        m.quader((x, y0, z0), (x + b, y1, z0 + h), seiten, ohne="+y -z -y")
        m.rf("-y", y0, (x, x + b), (z0, z0 + h), mat, gruppe=g)
        x += b
    return x


def _stapel(m, x0, x1, z0, dicken, mats):
    """Liegende Bücher mit Leineneinband, leicht gegeneinander versetzt."""
    z = z0
    for i, d in enumerate(dicken):
        v = 0.006 * (1 if i % 2 else -1)
        m.quader((x0 + v, -0.28, z), (x1 + v, -0.075, z + d), mats[i % len(mats)], ohne="+y")
        z += d
    return z


@modell("buecherregal")
def buecherregal(m):
    holz = material("holz", "eiche")
    buch = material("buecher", "#8c6d4f", "buchruecken")
    einband = material("stoff", "weinrot")
    box = material("stoff", "sand")
    vase = material("keramik", "salbei")
    blatt = material("pflanze", "blatt")
    B, TI, w = 0.50, 0.32, 0.02
    # Korpus mit zurückgesetztem Sockel, vier Böden und Rückwand
    for sx in (-1, 1):
        x0, x1 = sorted((sx * B, sx * (B - w)))
        m.quader((x0, -TI, 0.0), (x1, 0.0, 2.0 - w), holz, fase=0.003, kanten="-y", ohne="+y +z")
    m.quader((-B, -TI, 2.0 - w), (B, 0.0, 2.0), holz, fase=0.003, kanten="+z -y", ohne="+y")
    m.rf("-y", -TI + 0.02, (-B + w, B - w), (0.0, 0.06), holz)
    for z in (0.06, 0.44, 0.82, 1.20, 1.58):
        m.quader((-B + w, -TI, z), (B - w, -0.006, z + w), holz, fase=0.002, kanten="-y", ohne="-x +x +y")
    m.rf("-y", -0.006, (-B + w, B - w), (0.08, 2.0 - w), holz)
    # Fach 1 (unten): große Bücher, Stoffbox, liegende Bildbände
    _reihe(m, -0.47, 0.08, [(0.14, 0.31), (0.11, 0.29), (0.07, 0.30)], buch, box, y0=-0.30)
    m.kissen(-0.12, -0.29, 0.20, -0.04, 0.08, 0.30, 0.02, box, seg=1, wulst=0.004)
    _stapel(m, 0.24, 0.46, 0.08, [0.035, 0.03, 0.04], [einband, box])
    # Fach 2: Bücherreihe, ein angelehntes Buch, Vase
    x = _reihe(m, -0.47, 0.46, [(0.10, 0.26), (0.08, 0.24), (0.12, 0.27), (0.06, 0.25)], buch, box)
    with m.trafo(T(x + 0.077, 0.0, 0.46) @ R(-18, "Y")):
        m.quader((0.0, -0.28, 0.0), (0.03, -0.08, 0.25), einband, fase=0.002, kanten="-y", ohne="+y")
    m.dreh([(0.0, 0.0), (0.045, 0.0), (0.062, 0.05), (0.06, 0.11), (0.04, 0.17), (0.026, 0.21), (0.03, 0.24),
            (0.024, 0.24), (0.021, 0.20), (0.0, 0.20)], 8, vase, M=T(0.30, -0.17, 0.46), glatt=50)
    # Fach 3: kleine Pflanze links, Bücherreihe, Stapel rechts
    m.dreh([(0.0, 0.0), (0.045, 0.0), (0.055, 0.10), (0.06, 0.105), (0.06, 0.11), (0.052, 0.11), (0.05, 0.095),
            (0.0, 0.095)], 8, vase, M=T(-0.36, -0.17, 0.84), glatt=40)
    for k in range(9):
        _blatt(m, (-0.36, -0.17, 0.93), 40.0 * k + 20, 52 - 8 * (k % 3), 0.095 + 0.012 * (k % 2), 0.03, 70,
               blatt, blatt)
    _reihe(m, -0.24, 0.84, [(0.12, 0.28), (0.09, 0.25), (0.14, 0.27), (0.08, 0.24)], buch, box)
    _stapel(m, 0.26, 0.45, 0.84, [0.04, 0.03, 0.035], [box, einband])
    # Fach 4: Bücher bis zur Mitte, Holzkiste mit Deckel
    _reihe(m, -0.47, 1.22, [(0.15, 0.27), (0.10, 0.25), (0.12, 0.29), (0.09, 0.24), (0.06, 0.26)], buch, box)
    m.quader((0.17, -0.27, 1.22), (0.43, -0.08, 1.35), holz, fase=0.003, kanten="z", ohne="-z +z +y")
    m.quader((0.165, -0.275, 1.35), (0.435, -0.075, 1.38), holz, fase=0.003, kanten="+z", ohne="+y")
    # Fach 5 (oben): Stapel mit Schale links, Bücherreihe rechts
    z = _stapel(m, -0.46, -0.27, 1.60, [0.03, 0.04, 0.025], [einband, box])
    m.dreh([(0.0, 0.0), (0.03, 0.0), (0.045, 0.04), (0.04, 0.09), (0.035, 0.09), (0.038, 0.045), (0.0, 0.02)], 8,
           vase, M=T(-0.365, -0.18, z), glatt=50)
    _reihe(m, -0.20, 1.60, [(0.14, 0.28), (0.10, 0.25), (0.15, 0.30), (0.09, 0.26), (0.12, 0.27)], buch, box)


# ------------------------------------------------------------------------------
# Stehlampe und Zimmerpflanze
# ------------------------------------------------------------------------------


@modell("stehlampe")
def stehlampe(m):
    messing = material("metall", "messing")
    fuss = material("metall", "anthrazit")
    schirm = material("leuchtend", "#e9dcc6", "lampenschirm", emit=0)
    # schwerer Fuß, flach gewölbt, mit Hals für den Stab
    m.dreh([(0.139, 0.0), (0.14, 0.003), (0.14, 0.011), (0.137, 0.017), (0.125, 0.022), (0.08, 0.026),
            (0.035, 0.029), (0.022, 0.031), (0.019, 0.040), (0.012, 0.044)], 32, fuss, glatt=40, w0=0.0, roh=True)
    m.zyl((0, 0, 0.042), (0, 0, 1.40), 0.012, 12, messing, deckel=(False, False), roh=True)
    # Steckmuffe in der Mitte des Stabs
    m.dreh([(0.012, 0.70), (0.0145, 0.704), (0.0145, 0.716), (0.012, 0.72)], 12, messing, glatt=50, roh=True)
    # Fassung mit Drehschalter und Birne (gehört zum leuchtenden Teil), Bügel zur Schirmhalterung oben
    m.dreh([(0.012, 1.40), (0.016, 1.402), (0.019, 1.406), (0.019, 1.437), (0.017, 1.44), (0.0, 1.441)], 16, messing,
           glatt=50, roh=True)
    m.zyl((0, -0.018, 1.418), (0, -0.026, 1.418), 0.0025, 8, messing, deckel=(False, False), roh=True)
    m.zyl((0, -0.026, 1.418), (0, -0.033, 1.418), 0.0055, 12, messing, roh=True)
    m.dreh([(0.012, 1.441), (0.015, 1.449), (0.026, 1.462), (0.032, 1.476), (0.031, 1.490), (0.022, 1.504),
            (0.011, 1.511), (0.0, 1.512)], 16, schirm, glatt=70, roh=True)
    for sx in (-1, 1):
        m.rohr([(sx * 0.017, 0, 1.425), (sx * 0.052, 0, 1.47), (sx * 0.047, 0, 1.535), (sx * 0.016, 0, 1.588),
                (0, 0, 1.60)], 0.002, 6, messing, roh=True)
    m.zyl((0, 0, 1.60), (0, 0, 1.643), 0.003, 8, messing, deckel=(False, False), roh=True)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        m.rohr([(0.0, 0.0, 1.643), (0.156 * math.cos(a), 0.156 * math.sin(a), 1.643)], 0.002, 6, messing, roh=True)
    m.kugel((0, 0, 1.643), 0.006, 10, 5, messing, roh=True)
    # Schirm: Kegelstumpf mit Wandstärke, Ecken auf den Achsen (genau 0,40 breit); oben und unten ein schmaler
    # Messingrand
    m.dreh([(0.20, 1.30), (0.1994, 1.305), (0.1606, 1.645), (0.16, 1.65), (0.155, 1.65), (0.195, 1.30),
            (0.20, 1.30)], 32, schirm, glatt=30, w0=0.0, roh=True,
           mats=[messing, schirm, messing, schirm, schirm, schirm])


def _blatt(m, basis, phi, elev, laenge, breite, haengen, oben, unten, n=3):
    """Längliches Blatt ab basis in Richtung phi (Grad um Z), Anfangssteigung elev (Grad), biegt sich zur Spitze
    um haengen (Grad) nach unten. Leicht v-förmig gefaltet, Unterseite 1,5 mm darunter."""
    dh = Vector((math.cos(math.radians(phi)), math.sin(math.radians(phi)), 0.0))
    quer = Vector((-dh.y, dh.x, 0.0))
    P = [Vector(basis)]
    nrm = []
    for i in range(n):
        th = math.radians(elev - haengen * (i + 0.5) / n)
        t = dh * math.cos(th) + Vector((0.0, 0.0, math.sin(th)))
        nn = quer.cross(t)
        nrm.append(nn if nn.z >= 0 else -nn)
        P.append(P[-1] + t * (laenge / n))
    breiten = [0.35, 1.0, 0.8][:n] + [0.6] * max(0, n - 3)
    pkt, fl, mats = [], [], []
    for seite, ab, mat in ((1, 0.0, oben), (-1, -0.0015, unten)):
        b0 = len(pkt)
        for i in range(n):
            w = breite * breiten[i] / 2
            no = nrm[i]
            c = P[i] + no * ab
            pkt += [tuple(c - quer * w + no * 0.12 * w), tuple(c - no * 0.06 * w), tuple(c + quer * w + no * 0.12 * w)]
        pkt.append(tuple(P[n] + nrm[-1] * ab))
        spitze = len(pkt) - 1
        for i in range(n - 1):
            r = tuple(nrm[i] * seite)
            a, b = b0 + 3 * i, b0 + 3 * (i + 1)
            fl += [([a, a + 1, b + 1, b], r), ([a + 1, a + 2, b + 2, b + 1], r)]
            mats += [mat, mat]
        a = b0 + 3 * (n - 1)
        r = tuple(nrm[-1] * seite)
        fl += [([a, a + 1, spitze], r), ([a + 1, a + 2, spitze], r)]
        mats += [mat, mat]
    modelle_lebewesen.netz_zu(m, pkt, fl, mats, glatt=60)


@modell("zimmerpflanze")
def zimmerpflanze(m):
    topf = material("keramik", "terrakotta")
    erde = material("pflanze", "erde")
    oben = material("pflanze", "blatt")
    unten = material("pflanze", "blatt_dunkel")
    rinde = material("holz", "#7d6b52", "rinde")
    # Untersetzer, Topf mit Rand, Erde
    m.dreh([(0.0, 0.0), (0.15, 0.0), (0.155, 0.02), (0.145, 0.02), (0.14, 0.008), (0.0, 0.008)], 12, topf, glatt=40)
    m.dreh([(0.0, 0.008), (0.115, 0.008), (0.12, 0.018), (0.15, 0.255), (0.168, 0.262), (0.168, 0.288), (0.152, 0.288),
            (0.147, 0.268)], 12, topf, glatt=40)
    m.dreh([(0.147, 0.268), (0.0, 0.274)], 12, erde, glatt=None)
    # drei Stämme mit Blattschöpfen (Drachenbaum)
    staemme = [((-0.03, 0.02), (-0.05, 0.03, 0.46), (-0.062, 0.036, 0.62)),
               ((0.035, -0.015), (0.055, -0.04, 0.52), (0.064, -0.058, 0.78)),
               ((0.0, 0.04), (0.012, 0.065, 0.58), (0.0, 0.088, 0.90))]
    for i, ((x0, y0), mitte, kopf) in enumerate(staemme):
        m.rohr([(x0, y0, 0.25), mitte, kopf], 0.017 - 0.002 * i, 8, rinde, deckel=(False, True))
        for k in range(10):
            phi = 137.5 * k + 40 * i
            innen = k % 2 == 0
            elev = (62 if innen else 24) + 6 * ((k * 7) % 3 - 1)
            laenge = (0.25 if innen else 0.21) + 0.01 * (k % 3)
            _blatt(m, (kopf[0], kopf[1], kopf[2] - 0.01), phi, elev, laenge, 0.042, 42 if innen else 62, oben, unten)


# ------------------------------------------------------------------------------
# Großer Teppich
# ------------------------------------------------------------------------------


def _raute(m, cx, cy, rx, ry, z, mat):
    m.poly([(cx + rx, cy, z), (cx, cy + ry, z), (cx - rx, cy, z), (cx, cy - ry, z)], mat, (0, 0, 1))


@modell("teppich_gross")
def teppich_gross(m):
    rand = material("teppich", "rostrot")
    hell = material("teppich", "creme")
    feld = material("teppich", "dunkelblau")
    gold = material("teppich", "senf")
    X, Y = 1.15, 0.85
    z, z2, z3 = 0.018, 0.019, 0.020                   # Grund, Muster, Muster auf dem Muster (je 1 mm höher)
    m.quader((-X, -Y, 0.0), (X, Y, z), rand, ohne="-z +z")

    def rahmen(ax, ay, ix, iy, mat):
        m.rf("+z", z, (-ax, ax), (-ay, -iy), mat)
        m.rf("+z", z, (-ax, ax), (iy, ay), mat)
        m.rf("+z", z, (-ax, -ix), (-iy, iy), mat)
        m.rf("+z", z, (ix, ax), (-iy, iy), mat)

    rahmen(X, Y, 1.01, 0.71, rand)
    rahmen(1.01, 0.71, 0.98, 0.68, hell)
    m.rf("+z", z, (-0.98, 0.98), (-0.68, 0.68), feld)
    # Medaillon: goldener Rautenring, helle Mitte mit kleiner roter Raute, Spitzen; Eckzwickel im Feld
    ax, ay, ix, iy = 0.50, 0.36, 0.30, 0.216
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        m.poly([(sx * ax, 0.0, z2), (0.0, sy * ay, z2), (0.0, sy * iy, z2), (sx * ix, 0.0, z2)], gold, (0, 0, 1))
        m.poly([(sx * 0.98, sy * 0.68, z2), (sx * 0.74, sy * 0.68, z2), (sx * 0.98, sy * 0.51, z2)], gold, (0, 0, 1))
    _raute(m, 0.0, 0.0, ix, iy, z2, hell)
    _raute(m, 0.0, 0.0, 0.12, 0.086, z3, rand)
    for cx, cy, rx, ry in ((0.58, 0.0, 0.06, 0.045), (-0.58, 0.0, 0.06, 0.045), (0.0, 0.43, 0.05, 0.05),
                           (0.0, -0.43, 0.05, 0.05)):
        _raute(m, cx, cy, rx, ry, z2, gold)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _raute(m, sx * 0.80, sy * 0.53, 0.05, 0.036, z2, hell)
    for i in range(9):
        _raute(m, -0.96 + 0.24 * i, -0.78, 0.035, 0.035, z2, hell)
        _raute(m, -0.96 + 0.24 * i, 0.78, 0.035, 0.035, z2, hell)
    for j in range(5):
        _raute(m, -1.08, -0.48 + 0.24 * j, 0.035, 0.035, z2, hell)
        _raute(m, 1.08, -0.48 + 0.24 * j, 0.035, 0.035, z2, hell)
    # Fransen an den Schmalseiten
    for sx in (-1, 1):
        for j in range(14):
            y = -0.80 + 1.60 * j / 13
            x0, x1 = sorted((sx * X, sx * 1.20))
            m.rf("+z", 0.004, (x0, x1), (y - 0.006, y + 0.006), hell)
