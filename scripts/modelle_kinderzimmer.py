# -*- coding: utf-8 -*-
"""
Sturmfrei – Kinderzimmer.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Freie Möbel werden beim Bauen mittig gesetzt.
"""
import math

from mathutils import Matrix

from bau import R, T, V, material, modell, rechteck, ring, rund_rechteck
from modelle_tueren import rechteck_pfad


# ------------------------------------------------------------------------------
# Bett und Nachttisch
# ------------------------------------------------------------------------------


@modell("bett_kind")
def bett_kind(m):
    holz = material("holz", "kiefer")
    matratze = material("stoff", "weiss")
    decke = material("stoff", "taubenblau")
    kissen = material("stoff", "reinweiss")
    # Pfosten 6 × 5 cm: am Kopfende (+Y) 0,60 hoch, am Fußende 0,45
    for sx in (-1, 1):
        for sy, h in ((1, 0.60), (-1, 0.45)):
            x0, x1 = sorted((sx * 0.44, sx * 0.50))
            y0, y1 = sorted((sy * 0.975, sy * 1.025))
            m.quader((x0, y0, 0.0), (x1, y1, h), holz, fase=0.005, kanten="+z z", ohne="-z")
        # Seitenholme
        x0, x1 = sorted((sx * 0.465, sx * 0.495))
        m.quader((x0, -0.975, 0.20), (x1, 0.975, 0.34), holz, fase=0.004, kanten="+z -z", ohne="-y +y")
    # Kopfteil: Brett und Abschlussleiste
    m.quader((-0.44, 0.987, 0.30), (0.44, 1.003, 0.54), holz, ohne="-x +x +z")
    m.quader((-0.44, 0.978, 0.54), (0.44, 1.012, 0.58), holz, fase=0.004, kanten="+z", ohne="-x +x")
    # Fußteil
    m.quader((-0.44, -1.003, 0.24), (0.44, -0.987, 0.40), holz, ohne="-x +x +z")
    m.quader((-0.44, -1.012, 0.40), (0.44, -0.978, 0.43), holz, fase=0.004, kanten="+z", ohne="-x +x")
    # Lattenrost (nur als Fläche unter der Matratze) und Matratze
    m.rf("+z", 0.30, (-0.465, 0.465), (-0.975, 0.975), holz)
    m.kissen(-0.445, -0.97, 0.445, 0.97, 0.30, 0.46, 0.05, matratze, seg=1, wulst=0.004)

    # Bettdecke: liegt locker auf, hängt an den Seiten und am Fußende herunter
    def decke_h(x, y):
        bx = max(0.0, 1.0 - (abs(x) / 0.47) ** 4)
        by = max(0.0, min(1.0, (y + 0.975) / 0.08)) * max(0.0, min(1.0, (0.42 - y) / 0.06))
        return 0.462 + 0.038 * bx * by + 0.006 * math.sin(9.0 * y + 2.0 * x) * bx * by

    m.hoehenfeld(-0.47, -0.975, 0.47, 0.42, 8, 12, decke_h, decke, rand=lambda x, y: 0.455 if y > 0.40 else 0.38)
    # Kopfkissen
    m.kissen(-0.33, 0.60, 0.33, 0.94, 0.455, 0.545, 0.07, kissen, seg=2, wulst=0.012, kuppel=0.025)


@modell("nachttisch")
def nachttisch(m):
    lack = material("lack", "reinweiss")
    holz = material("holz", "buche")
    # Beine
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 0.19, sx * 0.215))
            y0, y1 = sorted((sy * 0.155, sy * 0.18))
            m.quader((x0, y0, 0.0), (x1, y1, 0.10), holz, ohne="-z +z")
    # Korpus: Platte, Seiten, Boden, Rückwand, Zwischenboden
    m.quader((-0.225, -0.19, 0.48), (0.225, 0.19, 0.50), holz, fase=0.004, kanten="+z", ohne="-z")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.207, sx * 0.225))
        m.quader((x0, -0.19, 0.10), (x1, 0.19, 0.48), lack, fase=0.002, kanten="-y", ohne="+z")
    m.quader((-0.207, -0.19, 0.10), (0.207, 0.18, 0.118), lack, ohne="-x +x +y")
    m.quader((-0.207, 0.18, 0.118), (0.207, 0.19, 0.48), lack, ohne="-x +x -z +z")
    m.quader((-0.207, -0.19, 0.30), (0.207, 0.18, 0.318), lack, ohne="-x +x +y +z")
    # Schublade mit Holzknopf
    m.quader((-0.204, -0.19, 0.322), (0.204, -0.172, 0.477), holz, fase=0.003, kanten="-y", ohne="+y")
    m.dreh([(0.006, 0.0), (0.012, 0.010), (0.012, 0.016), (0.0, 0.018)], 8, holz, M=T(0.0, -0.19, 0.40) @ R(90, "X"),
           glatt=50, w0=0.0)


@modell("nachttischlampe")
def nachttischlampe(m):
    fuss = material("keramik", "salbei")
    messing = material("metall", "messing")
    schirm = material("leuchtend", "#e9dcc6", "lampenschirm", emit=0)
    birne = material("leuchtend", "#f6ead2", "birne", emit=0)
    m.dreh([(0.075, 0.0), (0.075, 0.014), (0.06, 0.028), (0.0, 0.032)], 10, fuss, w0=0.0, glatt=40)
    m.zyl((0, 0, 0.03), (0, 0, 0.20), 0.007, 8, messing, deckel=(False, False))
    m.zyl((0, 0, 0.20), (0, 0, 0.22), 0.014, 8, messing, deckel=(False, True))
    m.kugel((0, 0, 0.245), 0.027, 8, 4, birne)
    # Schirm als dünne Schale (außen, oberer Rand, innen, unterer Rand) – leuchtet beim Einschalten innen und außen
    m.dreh([(0.09, 0.17), (0.068, 0.35), (0.065, 0.35), (0.087, 0.17), (0.09, 0.17)], 12, schirm, w0=0.0, glatt=40)


# 7-Segment-Ziffern für den Wecker
SEGMENTE = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
            "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def _ziffer(m, ch, x0, z0, y, mat, w=0.012, h=0.024, t=0.002):
    x1, z1, zm = x0 + w, z0 + h, z0 + h / 2
    teile = {"a": (x0 + t, x1 - t, z1 - t, z1), "d": (x0 + t, x1 - t, z0, z0 + t),
             "g": (x0 + t, x1 - t, zm - t / 2, zm + t / 2),
             "f": (x0, x0 + t, zm + t / 2, z1 - t), "b": (x1 - t, x1, zm + t / 2, z1 - t),
             "e": (x0, x0 + t, z0 + t, zm - t / 2), "c": (x1 - t, x1, z0 + t, zm - t / 2)}
    for s in SEGMENTE[ch]:
        a0, a1, b0, b1 = teile[s]
        m.rf("-y", y, (a0, a1), (b0, b1), mat)


@modell("wecker")
def wecker(m):
    gehaeuse = material("plastik", "petrol")
    anzeige = material("plastik", "tiefschwarz")
    ziffern = material("leuchtend", "#e8452c", "wecker_ziffern", emit=1.2)
    taste = material("plastik", "hellgrau")
    # Gehäuse: Profil mit runden Kanten, 12 × 6 × 6,5 cm
    m.sweep([(-0.06, 0, 0), (0.06, 0, 0)], rund_rechteck(-0.03, 0.0, 0.03, 0.065, 0.012, seg=2), gehaeuse,
            normale=(0, 0, 1), glatt=50)
    # Anzeige mit „23:41“
    m.rf("-y", -0.031, (-0.046, 0.046), (0.016, 0.052), anzeige)
    for ch, x0 in zip("2341", (-0.033, -0.017, 0.005, 0.021)):
        _ziffer(m, ch, x0, 0.022, -0.032, ziffern)
    for z in (0.028, 0.038):
        m.rf("-y", -0.032, (-0.001, 0.001), (z, z + 0.002), ziffern)
    # Schlummertaste oben
    m.quader((-0.035, -0.008, 0.062), (0.035, 0.008, 0.07), taste, fase=0.002, kanten="+z", ohne="-z")


# ------------------------------------------------------------------------------
# Schreibtisch, Stuhl, Computer
# ------------------------------------------------------------------------------


@modell("schreibtisch")
def schreibtisch(m):
    platte = material("holz", "eiche_hell")
    gestell = material("metall", "reinweiss")
    lack = material("lack", "reinweiss")
    schwarz = material("plastik", "schwarz")
    m.quader((-0.70, -0.325, 0.725), (0.70, 0.325, 0.75), platte, fase=0.004, kanten="+z z")
    # Seitengestelle: geschlossene Rahmen aus Rechteckrohr 5 × 3 cm
    for sx in (-1, 1):
        x = sx * 0.655
        m.sweep([(x, -0.27, 0.025), (x, 0.27, 0.025), (x, 0.27, 0.70), (x, -0.27, 0.70)],
                rechteck(-0.025, -0.015, 0.025, 0.015, 0.003), gestell, normale=(1, 0, 0), zu=True)
    # Querstrebe hinten
    m.stab((-0.64, 0.24, 0.62), (0.64, 0.24, 0.62), 0.03, 0.03, gestell, fase=0.003, deckel=(False, False))
    # Schubkasten unter der Platte (rechts) mit Bügelgriff
    m.quader((0.20, -0.30, 0.60), (0.62, 0.26, 0.725), lack, ohne="+z")
    m.quader((0.205, -0.318, 0.605), (0.615, -0.30, 0.719), lack, fase=0.003, kanten="-y", ohne="+y")
    m.stab((0.35, -0.33, 0.662), (0.47, -0.33, 0.662), 0.01, 0.01, gestell, fase=0.002)
    for x in (0.355, 0.465):
        m.stab((x, -0.318, 0.662), (x, -0.325, 0.662), 0.008, 0.008, gestell, deckel=(False, False))
    # Kabeldurchlass hinten rechts
    m.dreh([(0.03, 0.0), (0.03, 0.002), (0.0, 0.002)], 8, schwarz, M=T(0.55, 0.22, 0.75), w0=0.0)


@modell("schreibtischstuhl")
def schreibtischstuhl(m):
    schwarz = material("plastik", "schwarz")
    chrom = material("chrom", "chrom")
    bezug = material("stoff", "dunkelgrau")
    rollen = material("plastik", "anthrazit")
    # Fünfstern-Fuß mit Rollen
    m.zyl((0, 0, 0.075), (0, 0, 0.125), 0.045, 8, schwarz, deckel=(False, True))
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        d = V((math.cos(a), math.sin(a), 0.0))
        e = V((-math.sin(a), math.cos(a), 0.0))
        m.stab(tuple(d * 0.03 + V((0, 0, 0.10))), tuple(d * 0.235 + V((0, 0, 0.08))), 0.045, 0.03, schwarz,
               fase=0.006, deckel=(False, True))
        p = d * 0.235
        m.zyl((p.x, p.y, 0.068), (p.x, p.y, 0.04), 0.006, 6, chrom, deckel=(False, False))
        c = d * 0.245 + V((0, 0, 0.022))
        m.zyl(tuple(c - e * 0.013), tuple(c + e * 0.013), 0.022, 8, rollen, w0=0.0)
    # Gasdruckfeder mit Abdeckung, Mechanik, Hebel
    m.zyl((0, 0, 0.12), (0, 0, 0.24), 0.03, 8, schwarz, deckel=(False, True))
    m.zyl((0, 0, 0.24), (0, 0, 0.395), 0.02, 8, chrom, deckel=(False, False))
    m.quader((-0.09, -0.10, 0.39), (0.09, 0.12, 0.425), schwarz, fase=0.004, ohne="+z")
    m.stab((0.09, 0.0, 0.405), (0.17, -0.025, 0.40), 0.014, 0.008, schwarz, deckel=(False, True))
    # Sitz
    m.kissen(-0.24, -0.25, 0.24, 0.21, 0.42, 0.51, 0.07, bezug, seg=2, wulst=0.01, kuppel=0.008, boden=True)
    # Rückenlehnen-Träger und Lehne (leicht nach hinten geneigt)
    m.sweep([(0, 0.10, 0.405), (0, 0.26, 0.405), (0, 0.255, 0.60)], rechteck(-0.006, -0.03, 0.006, 0.03), schwarz,
            normale=(1, 0, 0), deckel=(False, True))
    m.kissen(-0.21, 0.0, 0.21, 0.40, 0.0, 0.065, 0.08, bezug, seg=2, wulst=0.008, kuppel=0.012, boden=True,
             M=T(0, 0.245, 0.53) @ R(82, "X"))
    # Armlehnen
    for sx in (-1, 1):
        m.sweep([(sx * 0.08, 0.02, 0.40), (sx * 0.245, 0.02, 0.40), (sx * 0.245, 0.02, 0.625)],
                rechteck(-0.012, -0.02, 0.012, 0.02), schwarz, normale=(0, 1, 0), deckel=(False, False))
        x0, x1 = sorted((sx * 0.215, sx * 0.275))
        m.kissen(x0, -0.13, x1, 0.11, 0.62, 0.65, 0.02, schwarz, seg=1, boden=True, glatt=60)


@modell("monitor")
def monitor(m):
    gehaeuse = material("plastik", "schwarz")
    fuss = material("plastik", "anthrazit")
    bild = material("leuchtend", "#33404b", "bildschirm", emit=0)
    led = material("leuchtend", "#d7e4f0", "monitor_led", emit=0)
    m.quader((-0.275, -0.035, 0.09), (0.275, -0.01, 0.42), gehaeuse, fase=0.004)
    m.rf("-y", -0.036, (-0.265, 0.265), (0.11, 0.41), bild)
    m.rf("-y", -0.036, (0.24, 0.248), (0.098, 0.102), led)
    # Gehäusebuckel hinten, Hals, Fuß
    m.quader((-0.16, -0.01, 0.16), (0.16, 0.015, 0.36), gehaeuse, fase=0.008, kanten="+y", ohne="-y")
    m.quader((-0.03, 0.015, 0.012), (0.03, 0.035, 0.30), fuss, fase=0.003, kanten="z", ohne="-z")
    m.sweep([(0, 0, 0.0), (0, 0, 0.012)], rund_rechteck(-0.12, -0.09, 0.12, 0.09, 0.04, seg=2), fuss,
            normale=(0, 1, 0), deckel=(False, True), glatt=50)


# Tastatur: Breiten in Tasteneinheiten, negative Werte sind Lücken
TASTEN_REIHEN = [
    [1, -1, 1, 1, 1, 1, -0.5, 1, 1, 1, 1, -0.5, 1, 1, 1, 1],
    [1] * 13 + [2],
    [1.5] + [1] * 12 + [1.5],
    [1.75] + [1] * 12 + [1.25],
    [1.25] + [1] * 11 + [2.75],
    [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25],
]
# (Reihe, Spalte ab Blockanfang, Breite, Höhe in Reihen) für Navigationsblock und Ziffernblock
TASTEN_EXTRA = ([(r, c, 1, 1) for r in (0, 1, 2) for c in (15.25, 16.25, 17.25)]
                + [(4, 16.25, 1, 1)] + [(5, c, 1, 1) for c in (15.25, 16.25, 17.25)]
                + [(1, 18.5 + c, 1, 1) for c in range(4)]
                + [(r, 18.5 + c, 1, 1) for r in (2, 3, 4) for c in range(3)]
                + [(2, 21.5, 1, 2), (4, 21.5, 1, 2), (5, 18.5, 2, 1), (5, 20.5, 1, 1)])


@modell("tastatur")
def tastatur(m):
    koerper = material("plastik", "anthrazit")
    kappe = material("plastik", "#4d4a46", "tastenkappen")
    m.quader((-0.22, -0.07, 0.0), (0.22, 0.07, 0.02), koerper, fase=0.003, kanten="+z", ohne="-z")
    u, luft = 0.019, 0.0015
    x_start = -22.5 * u / 2
    y_hinten = 0.07 - 0.011

    def taste(r, c, b, h):
        x0 = x_start + c * u + luft
        x1 = x_start + (c + b) * u - luft
        y1 = y_hinten - r * u - (0.25 * u if r >= 1 else 0.0) - luft
        y0 = y_hinten - (r + h) * u - (0.25 * u if r >= 1 else 0.0) + luft
        m.quader((x0, y0, 0.02), (x1, y1, 0.03), kappe, ohne="-z +y -x +x")

    for r, reihe in enumerate(TASTEN_REIHEN):
        c = 0.0
        for b in reihe:
            if b > 0:
                taste(r, c, b, 1)
            c += abs(b)
    for r, c, b, h in TASTEN_EXTRA:
        taste(r, c, b, h)


@modell("maus")
def maus(m):
    plastik = material("plastik", "anthrazit")
    rad = material("plastik", "schwarz")
    # Drehkörper aus einem Einheitsprofil, elliptisch gestreckt und oben nach hinten geschert (Handballen)
    M = Matrix(((0.03, 0.0, 0.0, 0.0), (0.0, 0.049, 0.35, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)))
    m.dreh([(1.0, 0.0), (1.0, 0.010), (0.93, 0.024), (0.72, 0.034), (0.38, 0.039), (0.0, 0.040)], 12, plastik,
           M=M, glatt=60, w0=0.0)
    m.zyl((-0.003, -0.02, 0.034), (0.003, -0.02, 0.034), 0.0065, 8, rad)


@modell("pc_tower")
def pc_tower(m):
    gehaeuse = material("metall", "anthrazit")
    front = material("plastik", "schwarz")
    dunkel = material("plastik", "tiefschwarz")
    led = material("leuchtend", "#6fa8dc", "pc_led", emit=0)
    m.quader((-0.10, -0.215, 0.02), (0.10, 0.225, 0.42), gehaeuse, fase=0.005, ohne="-y")
    m.quader((-0.10, -0.225, 0.02), (0.10, -0.215, 0.42), front, fase=0.004, kanten="-y", ohne="+y")
    # Front: Lüftungsgitter und LED-Streifen
    m.rf("-y", -0.226, (-0.08, 0.04), (0.06, 0.36), dunkel)
    m.rf("-y", -0.226, (0.06, 0.066), (0.05, 0.39), led)
    # Oben: Einschalter und zwei USB-Buchsen
    m.dreh([(0.011, 0.0), (0.011, 0.003), (0.0, 0.003)], 8, front, M=T(0.0, -0.19, 0.42), w0=0.0)
    for x in (0.03, 0.05):
        m.rf("+z", 0.421, (x, x + 0.013), (-0.205, -0.2), dunkel)
    # Seitengitter und Rückseite (Netzteil, Anschlüsse, Lüfter, Slotblenden)
    m.rf("+x", 0.101, (-0.15, 0.15), (0.25, 0.38), dunkel)
    m.rf("+y", 0.226, (-0.08, 0.08), (0.04, 0.12), dunkel)
    m.rf("+y", 0.226, (-0.08, -0.03), (0.28, 0.40), dunkel)
    m.rf("+y", 0.226, (0.0, 0.08), (0.30, 0.38), dunkel)
    m.rf("+y", 0.226, (0.0, 0.08), (0.14, 0.26), front)
    # Füße
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.045, sx * 0.075))
        m.quader((x0, -0.20, 0.0), (x1, 0.21, 0.02), front, ohne="+z -z")


# ------------------------------------------------------------------------------
# Kleiderschrank, Regal, Poster, Teppich, Rucksack
# ------------------------------------------------------------------------------


def _kleidungsstueck(m, x, y_halb, z_unten, dicke, mat, z_schulter=1.50):
    """Hängendes Kleidungsstück (Jacke, Hemd, Mantel), schmal in X, breit in Y."""
    h = z_schulter - z_unten
    ringe = [ring(x - dicke * 0.6, -y_halb * 0.92, x + dicke * 0.6, y_halb * 0.92, dicke * 0.5, z_unten, seg=1),
             ring(x - dicke, -y_halb, x + dicke, y_halb, dicke * 0.9, z_unten + h * 0.55, seg=1),
             ring(x - dicke * 0.8, -y_halb, x + dicke * 0.8, y_halb, dicke * 0.7, z_schulter, seg=1),
             ring(x - dicke * 0.5, -0.07, x + dicke * 0.5, 0.07, dicke * 0.45, z_schulter + 0.045, seg=1)]
    m.loft(ringe, mat, deckel=(True, True), glatt=60)


@modell("kleiderschrank")
def kleiderschrank(m):
    korpus = material("lack", "reinweiss")
    stange = material("metall", "chrom")
    s1 = material("stoff", "petrol")
    s2 = material("stoff", "senf")
    s3 = material("stoff", "weinrot")
    s4 = material("stoff", "hellgrau")
    B, TI, H, w = 0.75, 0.30, 2.00, 0.02
    # Korpus: Seiten, Deckel, Sockelblende, Boden, Rückwand, Mittelwand
    for sx in (-1, 1):
        x0, x1 = sorted((sx * B, sx * (B - w)))
        m.quader((x0, -TI, 0.0), (x1, TI, H - w), korpus, fase=0.003, kanten="-y", ohne="+z")
    m.quader((-B, -TI, H - w), (B, TI, H), korpus, fase=0.003, kanten="+z -y")
    m.rf("-y", -TI + 0.03, (-B + w, B - w), (0.0, 0.06), korpus)
    m.quader((-B + w, -TI, 0.06), (B - w, TI - 0.01, 0.08), korpus, ohne="-x +x -z +y")
    m.rf("-y", TI - 0.01, (-B + w, B - w), (0.08, H - w), korpus)
    m.rf("+y", TI, (-B + w, B - w), (0.0, H - w), korpus)
    m.quader((-0.26, -TI, 0.08), (-0.24, TI - 0.01, H - w), korpus, fase=0.002, kanten="-y", ohne="+y +z -z")
    # Links: Fachböden mit Wäschestapeln
    for z in (0.46, 0.86, 1.26, 1.66):
        m.quader((-B + w, -TI + 0.02, z), (-0.26, TI - 0.01, z + 0.02), korpus, ohne="-x +x +y")
    for x0, x1, z, h, mat in ((-0.71, -0.30, 0.08, 0.22, s4), (-0.71, -0.51, 0.48, 0.16, s1),
                              (-0.48, -0.29, 0.48, 0.12, s2), (-0.71, -0.50, 0.88, 0.20, s3),
                              (-0.47, -0.29, 0.88, 0.14, s4), (-0.71, -0.49, 1.28, 0.15, s2),
                              (-0.70, -0.31, 1.68, 0.18, s4)):
        m.quader((x0, -0.24, z), (x1, 0.20, z + h), mat, fase=0.008, kanten="+z z", ohne="-z +y")
    # Rechts: Hutboden, Kleiderstange mit sechs Teilen, Kiste unten
    m.quader((-0.24, -TI + 0.02, 1.66), (B - w, TI - 0.01, 1.68), korpus, ohne="-x +x +y")
    m.zyl((-0.24, 0.0, 1.60), (B - w, 0.0, 1.60), 0.012, 8, stange, deckel=(False, False))
    for x, yh, zu, d, mat in ((-0.15, 0.21, 0.80, 0.045, s1), (-0.02, 0.19, 1.00, 0.03, s3),
                              (0.12, 0.20, 0.92, 0.05, s2), (0.27, 0.21, 0.55, 0.045, s4),
                              (0.42, 0.18, 0.78, 0.03, s1), (0.58, 0.20, 0.95, 0.04, s3)):
        _kleidungsstueck(m, x, yh, zu, d, mat)
        m.stab((x, 0.0, 1.54), (x, 0.0, 1.612), 0.005, 0.005, stange, normale=(0, 1, 0), deckel=(False, False))
    m.quader((0.30, -0.25, 0.08), (0.68, 0.20, 0.30), s4, fase=0.006, kanten="+z z", ohne="-z +y")
    # Türen: Scharnier links unten, Rückseite an der Korpusvorderkante
    m.punkt("kleiderschrank_tuer", (-0.75, -TI, 0.08))
    m.punkt("kleiderschrank_tuer_2", (-0.25, -TI, 0.08))
    m.punkt("kleiderschrank_tuer_3", (0.25, -TI, 0.08))


@modell("kleiderschrank_tuer")
def kleiderschrank_tuer(m):
    lack = material("lack", "reinweiss")
    griff = material("metall", "edelstahl")
    B, D, H = 0.497, 0.019, 1.90
    m.quader((0.0, -D, 0.0), (B, 0.0, H), lack, fase=0.003)
    # aufgesetzte Profilleiste als Rahmen
    m.sweep(rechteck_pfad(0.07, 0.10, B - 0.07, H - 0.10), [(-0.006, -D), (0.0, -D - 0.004), (0.006, -D)], lack,
            normale=(0, 1, 0), zu=True, offen=True)
    # Stangengriff an der freien Seite
    x = B - 0.045
    m.zyl((x, -D - 0.022, 0.80), (x, -D - 0.022, 1.10), 0.006, 8, griff)
    for z in (0.83, 1.07):
        m.zyl((x, -D, z), (x, -D - 0.022, z), 0.005, 6, griff, deckel=(False, False))


def _buecher(m, x0, z0, liste, mat, y0=-0.23, y1=-0.02):
    """Bücher stehend nebeneinander: liste = [(Breite, Höhe), …]; Rücken zeigen nach −Y."""
    x = x0
    for b, h in liste:
        m.quader((x, y0, z0), (x + b, y1, z0 + h), mat, ohne="+y -z")
        x += b
    return x


@modell("regal_kind")
def regal_kind(m):
    korpus = material("lack", "reinweiss")
    buch = material("buecher", "#8c6d4f", "buchruecken")
    senf = material("stoff", "senf")
    salbei = material("stoff", "salbei")
    rot = material("plastik", "rot")
    blau = material("plastik", "blau")
    B, TI, H, w = 0.40, 0.30, 1.80, 0.02
    for sx in (-1, 1):
        x0, x1 = sorted((sx * B, sx * (B - w)))
        m.quader((x0, -TI, 0.0), (x1, 0.0, H - w), korpus, fase=0.003, kanten="-y", ohne="+y +z")
    m.quader((-B, -TI, H - w), (B, 0.0, H), korpus, fase=0.003, kanten="+z -y", ohne="+y")
    m.rf("-y", -TI + 0.02, (-B + w, B - w), (0.0, 0.06), korpus)
    for z in (0.06, 0.42, 0.78, 1.14, 1.48):
        m.quader((-B + w, -TI, z), (B - w, -0.006, z + w), korpus, fase=0.002, kanten="-y", ohne="-x +x +y")
    m.rf("-y", -0.006, (-B + w, B - w), (0.08, H - w), korpus)
    # unten zwei Stoffkisten
    m.kissen(-0.37, -0.27, -0.01, -0.03, 0.08, 0.36, 0.02, senf, seg=1, wulst=0.006)
    m.kissen(0.01, -0.27, 0.37, -0.03, 0.08, 0.36, 0.02, salbei, seg=1, wulst=0.006)
    # Bücher, Ball, Spiele, Globus, Teddy
    _buecher(m, -0.37, 0.44, [(0.09, 0.26), (0.05, 0.22), (0.11, 0.25), (0.04, 0.19)], buch)
    m.kugel((0.20, -0.14, 0.525), 0.085, 8, 4, rot)
    _buecher(m, -0.37, 0.80, [(0.06, 0.24), (0.13, 0.27), (0.07, 0.21)], buch)
    for x0, x1, z0, z1, mat in ((0.02, 0.34, 0.80, 0.85, blau), (0.04, 0.33, 0.85, 0.89, rot),
                                (0.03, 0.31, 0.89, 0.945, blau)):
        m.quader((x0, -0.27, z0), (x1, -0.05, z1), mat, fase=0.002, kanten="+z", ohne="-z +y")
    _buecher(m, -0.37, 1.16, [(0.10, 0.25), (0.08, 0.22)], buch)
    m.dreh([(0.05, 1.16), (0.05, 1.168), (0.012, 1.175), (0.012, 1.192)], 8, korpus, M=T(0.17, -0.14, 0.0), w0=0.0)
    m.kugel((0.17, -0.14, 1.265), 0.075, 10, 5, blau)
    _buecher(m, -0.37, 1.50, [(0.12, 0.24)], buch)
    # Teddy (sitzend)
    tx, ty, tz = 0.18, -0.14, 1.50
    m.kugel((tx, ty, tz + 0.065), 0.06, 8, 4, senf, rz=0.065)
    m.kugel((tx, ty - 0.01, tz + 0.17), 0.048, 8, 4, senf)
    m.kugel((tx, ty - 0.052, tz + 0.16), 0.018, 6, 3, senf)
    for sx in (-1, 1):
        m.kugel((tx + sx * 0.035, ty - 0.01, tz + 0.21), 0.016, 6, 3, senf)


@modell("poster")
def poster(m):
    bild = material("schild", "#3d5a73", "poster")
    rahmen = material("metall", "alu")
    x0, x1, z0, z1, d = -0.30, 0.30, 1.10, 1.95, 0.008
    m.quader((x0, -d, z0), (x1, 0.0, z1), rahmen, ohne="+y -y")
    m.rf("-y", -d, (x0, x1), (z0, z1), bild)
    # Eckklammern des Klemmrahmens
    for xa, xb in ((x0, x0 + 0.03), (x1 - 0.03, x1)):
        for za, zb in ((z0, z0 + 0.03), (z1 - 0.03, z1)):
            m.quader((xa, -0.01, za), (xb, -d, zb), rahmen, ohne="+y")


@modell("teppich_rund")
def teppich_rund(m):
    rand = material("stoff", "taubenblau")
    streifen = material("stoff", "senf")
    flaeche = material("stoff", "creme")
    prof = [(0.80, 0.0), (0.80, 0.012), (0.788, 0.02), (0.70, 0.02), (0.64, 0.02), (0.42, 0.02), (0.36, 0.02),
            (0.0, 0.02)]
    m.dreh(prof, 12, rand, w0=0.0, glatt=40, mats=[rand, rand, rand, streifen, flaeche, streifen, rand])


@modell("rucksack")
def rucksack(m):
    stoff = material("stoff", "petrol")
    tasche = material("stoff", "senf")
    gurt = material("stoff", "anthrazit")
    zipper = material("plastik", "schwarz")

    def rr(hx, hy, r, z):
        return [(x, y, z) for x, y in rund_rechteck(-hx, -hy, hx, hy, r, seg=2)]

    m.loft([rr(0.135, 0.062, 0.045, 0.0), rr(0.150, 0.072, 0.055, 0.03), rr(0.155, 0.075, 0.06, 0.20),
            rr(0.147, 0.072, 0.06, 0.33), rr(0.118, 0.062, 0.055, 0.395), rr(0.065, 0.042, 0.038, 0.425)],
           stoff, deckel=(True, True), glatt=60)
    # Vortasche mit Reißverschluss-Anhänger
    m.kissen(-0.105, -0.10, 0.105, -0.05, 0.05, 0.25, 0.03, tasche, seg=1, wulst=0.006, boden=True)
    m.quader((0.058, -0.112, 0.208), (0.068, -0.104, 0.24), zipper, ohne="+y")
    # Tragegriff oben, Schultergurte hinten (+Y)
    m.rohr([(-0.035, 0.0, 0.42), (-0.03, 0.0, 0.448), (0.03, 0.0, 0.448), (0.035, 0.0, 0.42)], 0.007, 6, gurt)
    for sx in (-1, 1):
        m.sweep([(sx * 0.055, 0.055, 0.40), (sx * 0.07, 0.083, 0.33), (sx * 0.085, 0.087, 0.16),
                 (sx * 0.10, 0.072, 0.03)], rechteck(-0.025, -0.006, 0.025, 0.006), gurt, start_oben=(0, 1, 0),
                deckel=(False, False), glatt=40)
