# -*- coding: utf-8 -*-
"""
Sturmfrei – Schlafzimmer der Eltern.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Freie Möbel werden beim Bauen mittig gesetzt.
"""
from bau import R, T, material, modell, rechteck
from modelle_tueren import rechteck_pfad


def stangengriff(m, xm, z, y_front, mat, breite=0.16, abstand=0.018, d=0.010):
    """Waagrechter Stangengriff vor einer Front (Y = y_front) mit zwei Stützen."""
    y = y_front - abstand
    m.zyl((xm - breite / 2 - 0.012, y, z), (xm + breite / 2 + 0.012, y, z), d / 2, 8, mat)
    for x in (xm - breite / 2, xm + breite / 2):
        m.zyl((x, y_front, z), (x, y + 0.002, z), 0.0035, 6, mat, deckel=(False, False))


# ------------------------------------------------------------------------------
# Doppelbett
# ------------------------------------------------------------------------------


@modell("doppelbett")
def doppelbett(m):
    holz = material("holz", "eiche")
    polster = material("stoff", "#6e6258", "kopfteil_taupe")
    laken = material("stoff", "weiss")
    decke = material("stoff", "sand")
    kissen = material("stoff", "reinweiss")
    plaid = material("stoff", "terrakotta")
    B, L = 0.90, 1.05                      # halbe Breite, halbe Länge
    # Vorne zwei Füße; hinten steht das Kopfteil mit seiner Holzplatte auf dem Boden
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.81, sx * 0.86))
        m.quader((x0, -1.01, 0.0), (x1, -0.96, 0.10), holz, fase=0.003, kanten="z", ohne="-z +z")
    # Bettrahmen 0,10 … 0,32 aus 3 cm Holz, Lattenrost als Fläche
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (B - 0.03), sx * B))
        m.quader((x0, -L, 0.10), (x1, 1.03, 0.32), holz, fase=0.004, ohne="+y")
    m.quader((-B + 0.03, -L, 0.10), (B - 0.03, -L + 0.03, 0.32), holz, fase=0.004, ohne="-x +x")
    m.rf("+z", 0.24, (-B + 0.03, B - 0.03), (-L + 0.03, 1.03), holz)
    # Matratze mit Laken
    m.kissen(-0.865, -1.015, 0.865, 0.955, 0.24, 0.46, 0.05, laken, seg=1, wulst=0.004)

    # Glatte Bettdecke: liegt flach auf, hängt an den Seiten und am Fußende herunter
    def decke_h(x, y):
        bx = max(0.0, 1.0 - (abs(x) / 0.89) ** 6)
        by = max(0.0, min(1.0, (y + 1.04) / 0.07)) * max(0.0, min(1.0, (0.45 - y) / 0.05))
        return 0.462 + 0.03 * bx * by

    m.hoehenfeld(-0.89, -1.04, 0.89, 0.45, 12, 10, decke_h, decke,
                 rand=lambda x, y: 0.455 if y > 0.44 else 0.36)
    # oben umgeschlagener Rand der Decke, zwei Kopfkissen, Plaid quer am Fußende
    m.kissen(-0.885, 0.22, 0.885, 0.45, 0.478, 0.503, 0.012, decke, seg=1, wulst=0.002)
    for x0, x1 in ((-0.82, -0.10), (0.10, 0.82)):
        m.kissen(x0, 0.52, x1, 0.94, 0.46, 0.55, 0.06, kissen, seg=2, wulst=0.012, kuppel=0.02)
    m.kissen(-0.80, -0.98, 0.80, -0.70, 0.485, 0.508, 0.015, plaid, seg=1, wulst=0.003)
    # Kopfteil: Holzplatte bis zum Boden, davor drei gepolsterte Felder (Oberkante 0,60)
    m.quader((-B, 1.03, 0.0), (B, 1.05, 0.585), holz, fase=0.004)
    for x0, x1 in ((-B, -0.302), (-0.298, 0.298), (0.302, B)):
        m.kissen(x0, 0.968, x1, 1.03, 0.24, 0.60, 0.03, polster, seg=1, wulst=0.006)


# ------------------------------------------------------------------------------
# Kommode
# ------------------------------------------------------------------------------


@modell("kommode")
def kommode(m):
    holz = material("holz", "nuss")
    fuge = material("holz", "dunkelholz")
    chrom = material("chrom", "chrom")
    W, D = 0.50, 0.205
    # vier Füße
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 0.44, sx * 0.48))
            y0, y1 = sorted((sy * 0.145, sy * 0.185))
            m.quader((x0, y0, 0.0), (x1, y1, 0.08), holz, fase=0.003, kanten="z", ohne="-z +z")
    # Korpus: Seiten, Boden, Rückwand, Deckplatte; dunkle Fläche hinter den Fugen
    for sx in (-1, 1):
        x0, x1 = sorted((sx * W, sx * (W - 0.018)))
        m.quader((x0, -D, 0.08), (x1, D, 0.83), holz, fase=0.003, kanten="-y z", ohne="+z")
    m.quader((-W + 0.018, -D, 0.08), (W - 0.018, D, 0.098), holz, ohne="-x +x")
    m.quader((-W + 0.018, D - 0.012, 0.098), (W - 0.018, D, 0.83), holz, ohne="-x +x -z +z")
    m.rf("-y", -D + 0.003, (-W + 0.018, W - 0.018), (0.098, 0.83), fuge)
    m.quader((-W - 0.005, -D - 0.020, 0.83), (W + 0.005, D + 0.003, 0.85), holz, fase=0.004, kanten="+z")
    # vier Schubladen mit Stangengriffen
    for k in range(4):
        z0 = 0.084 + k * 0.1865
        z1 = z0 + 0.1825
        m.quader((-0.478, -D - 0.018, z0), (0.478, -D, z1), holz, fase=0.003, kanten="-y", ohne="+y")
        stangengriff(m, 0.0, z0 + 0.1825 * 0.55, -D - 0.018, chrom)


# ------------------------------------------------------------------------------
# Standspiegel
# ------------------------------------------------------------------------------


@modell("standspiegel")
def standspiegel(m):
    holz = material("holz", "kirsche")
    spiegel = material("chrom", "chrom")
    rueck = material("holz", "dunkelholz")
    messing = material("metall", "messing")
    xs = 0.22                                  # Mitte der Ständer
    for sx in (-1, 1):
        # Fuß längs Y, Ständer, gedrechselter Knauf (Oberkante 1,70)
        x0, x1 = sorted((sx * (xs - 0.02), sx * (xs + 0.02)))
        m.quader((x0, -0.20, 0.0), (x1, 0.20, 0.045), holz, fase=0.005)
        x0, x1 = sorted((sx * (xs - 0.0175), sx * (xs + 0.0175)))
        m.quader((x0, -0.0175, 0.045), (x1, 0.0175, 1.62), holz, fase=0.004, kanten="z +z", ohne="-z")
        m.dreh([(0.016, 0.0), (0.02, 0.012), (0.024, 0.04), (0.018, 0.064), (0.0, 0.08)], 8, holz,
               M=T(sx * xs, 0, 1.62), glatt=50)
    m.quader((-xs + 0.0175, -0.015, 0.16), (xs - 0.0175, 0.015, 0.19), holz, fase=0.003, ohne="-x +x")
    # Spiegel im Rahmen, um 5° nach hinten gekippt, Drehpunkt auf Z 1,05
    with m.trafo(T(0, 0, 1.05) @ R(-5, "X")):
        x0, x1, z0, z1 = -0.18, 0.18, -0.78, 0.53
        m.sweep(rechteck_pfad(x0, z0, x1, z1), rechteck(-0.0175, -0.0125, 0.0175, 0.0125, 0.003), holz,
                normale=(0, 1, 0), zu=True)
        m.rf("-y", -0.004, (x0 + 0.0175, x1 - 0.0175), (z0 + 0.0175, z1 - 0.0175), spiegel)
        m.rf("+y", 0.008, (x0 + 0.0175, x1 - 0.0175), (z0 + 0.0175, z1 - 0.0175), rueck)
        for sx in (-1, 1):
            m.zyl((sx * 0.1975, 0, 0), (sx * 0.2025, 0, 0), 0.008, 8, messing, deckel=(False, False))
            m.dreh([(0.014, 0.0), (0.014, 0.006), (0.009, 0.0115), (0.0, 0.0125)], 8, messing,
                   M=T(sx * (xs + 0.0175), 0, 0) @ R(sx * 90, "Y"))
