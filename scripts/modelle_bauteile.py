# -*- coding: utf-8 -*-
"""
Sturmfrei – Bauteile, die das Spiel an den Wänden aufreiht und auf die nötige Länge streckt.
Ursprung unten in der Mitte der Wandseite: Wand bei Y = 0, Vorderseite nach −Y, Länge entlang X (−0,5 … +0,5).
Die Deckenleiste hat ihren Ursprung oben (Z = 0 an der Decke).
Profile werden entlang X gezogen (px = Y, py = Z); die Rückseite an der Wand wird nicht gebaut.
"""
import math

from bau import R, T, material, modell


def _bogen(cx, cy, r, w0, w1, n):
    return [(cx + r * math.cos(math.radians(w0 + (w1 - w0) * k / n)),
             cy + r * math.sin(math.radians(w0 + (w1 - w0) * k / n))) for k in range(n + 1)]


def _leiste(m, prof, mat, x0=-0.5, x1=0.5, deckel=(True, True)):
    """Profil (Y, Z) entlang X ziehen; die letzte Kante (zurück zum Anfang, an der Wand) wird nicht gebaut."""
    m.sweep([(x0, 0, 0), (x1, 0, 0)], prof, mat, normale=(0, 0, 1), offen=True, deckel=deckel)


@modell("sockelleiste")
def sockelleiste(m):
    lack = material("lack", "#d8d4cb", "sockel_weiss", rau=0.4)
    # 6 cm hoch, 1,5 cm stark, oben gerundet, unten eine kleine Fase
    prof = ([(0.0, 0.0), (-0.013, 0.0), (-0.015, 0.002), (-0.015, 0.052)] + _bogen(-0.007, 0.052, 0.008, 180, 90, 3)[1:]
            + [(0.0, 0.06)])
    _leiste(m, prof, lack)


@modell("sockelleiste_holz")
def sockelleiste_holz(m):
    holz = material("holz", "eiche")
    # klassisches Profil: gerade Front, oben Hohlkehle und Fase
    prof = ([(0.0, 0.0), (-0.014, 0.0), (-0.015, 0.001), (-0.015, 0.046), (-0.012, 0.049)]
            + _bogen(-0.006, 0.049, 0.006, 180, 90, 3)[1:] + [(-0.004, 0.057), (-0.002, 0.06), (0.0, 0.06)])
    _leiste(m, prof, holz)


@modell("sockelleiste_fliese")
def sockelleiste_fliese(m):
    fliese = material("fliese", "#a49c8f", "sockelfliese", rau=0.3)
    # Fliesenstreifen 8 cm, 1 cm stark, Oberkante glasiert und gerundet
    prof = [(0.0, 0.0), (-0.009, 0.0), (-0.01, 0.001), (-0.01, 0.074)] + _bogen(-0.005, 0.074, 0.005, 180, 90, 3)[1:] + \
        [(0.0, 0.08)]
    _leiste(m, prof, fliese)


@modell("deckenleiste")
def deckenleiste(m):
    lack = material("lack", "#d8d4cb", "stuck_weiss", rau=0.6)
    # Stuckprofil 8 × 8 cm: Wandstab unten, Hohlkehle, Deckenstab oben; Ursprung oben (Z = 0 = Decke)
    prof = ([(0.0, -0.08), (-0.006, -0.08), (-0.008, -0.078), (-0.008, -0.072), (-0.012, -0.070)]
            + _bogen(-0.072, -0.066, 0.06, 0, 90, 8) + [(-0.076, -0.006), (-0.078, -0.004), (-0.08, -0.002), (-0.08, 0.0)])
    _leiste(m, prof, lack, deckel=(False, False))


@modell("fensterbank_innen")
def fensterbank_innen(m):
    stein = material("stein", "#b9b2a6", "fensterbank_hell", rau=0.3)
    # 3 cm Naturstein, 22 cm tief, Vorderkante oben r 8 mm, unten r 3 mm
    prof = ([(0.0, 0.03)] + _bogen(-0.212, 0.022, 0.008, 90, 180, 3) + _bogen(-0.217, 0.003, 0.003, 180, 270, 2)
            + [(0.0, 0.0)])
    _leiste(m, prof, stein, -0.70, 0.70)


@modell("fensterbank_aussen")
def fensterbank_aussen(m):
    alu = material("metall", "#3d3d3c", "fensterbank_anthrazit", rau=0.4)
    kappe = material("plastik", "#2f2f2e", "endkappe")
    # Alu-Fensterbank: Oberseite fällt nach vorn ab (Wasser), vorn 18 mm Tropfkante, hinten Aufkantung
    prof = [(0.0, 0.020), (-0.004, 0.020), (-0.006, 0.016), (-0.175, 0.012), (-0.18, 0.009), (-0.18, 0.0),
            (-0.177, 0.0), (-0.177, 0.0085), (-0.006, 0.0125), (0.0, 0.0125)]
    _leiste(m, prof, alu, -0.69, 0.69, deckel=(False, False))
    # Endkappen (Bordprofile) links und rechts, 1 cm stark, 2,5 cm hoch
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.69, sx * 0.70))
        m.quader((x0, -0.181, 0.0), (x1, 0.0, 0.02), kappe, fase=0.001, ohne="+y")


@modell("treppenstufe_holz")
def treppenstufe_holz(m):
    holz = material("holz", "eiche")
    # 4 cm Trittstufe, 30 cm tief, Vorderkante gerundet (Radius 1,5 cm oben, 5 mm unten)
    prof = ([(0.0, 0.04)] + _bogen(-0.285, 0.025, 0.015, 90, 180, 4) + [(-0.30, 0.005)]
            + _bogen(-0.295, 0.005, 0.005, 180, 270, 2)[1:] + [(0.0, 0.0)])
    _leiste(m, prof, holz)


@modell("treppenstufe_beton")
def treppenstufe_beton(m):
    beton = material("beton", "#8e8a84", "kellerstufe")
    # Blockstufe 18 × 28 cm, Vorderkante gefast und etwas abgestoßen
    prof = [(0.0, 0.18), (-0.272, 0.18), (-0.28, 0.172), (-0.28, 0.006), (-0.276, 0.0), (0.0, 0.0)]
    _leiste(m, prof, beton)


@modell("handlauf")
def handlauf(m):
    holz = material("holz", "eiche")
    metall = material("metall", "edelstahl", "handlauf_halter", rau=0.3)
    # runder Handlauf Ø 4,5 cm, Mitte 6 cm vor der Wand; zwei Wandhalter (Rosette, Bogenstütze, Sattel)
    yc, zc, r = -0.06, 0.0775, 0.0225
    m.zyl((-0.5, yc, zc), (0.5, yc, zc), r, 24, holz, deckel=(True, True), glatt=60, roh=True)
    for x in (-0.35, 0.35):
        m.dreh([(0.027, 0.0), (0.027, 0.004), (0.022, 0.008), (0.006, 0.01), (0.0, 0.01)], 16, metall,
               M=T(x, 0.0, 0.027) @ R(90, "X"), glatt=50, roh=True, w0=0.0)
        m.rohr([(x, -0.008, 0.027), (x, -0.04, 0.03), (x, -0.058, 0.042), (x, yc, zc - r - 0.004)], 0.0055, 10, metall,
               glatt=60, roh=True)
        m.quader((x - 0.02, yc - 0.008, zc - r - 0.006), (x + 0.02, yc + 0.008, zc - r + 0.002), metall, fase=0.002)


@modell("heizungsrohr")
def heizungsrohr(m):
    lack = material("lack", "#d8d4cb", "heizungsrohr_weiss", rau=0.35)
    schelle = material("plastik", "#cfcbc2", "rohrschelle")
    # senkrechtes Kupferrohr Ø 2 cm, weiß lackiert, 3 cm vor der Wand; eine Rohrschelle in der Mitte
    yc = -0.03
    m.zyl((0, yc, 0.0), (0, yc, 1.0), 0.01, 16, lack, deckel=(False, False), roh=True)
    m.dreh([(0.0135, 0.0), (0.0135, 0.016), (0.011, 0.018), (0.011, -0.002)], 16, schelle, M=T(0, yc, 0.492),
           glatt=50, roh=True)
    m.quader((-0.009, yc + 0.012, 0.494), (0.009, 0.0, 0.508), schelle, fase=0.002, ohne="+y")


@modell("rohr_keller")
def rohr_keller(m):
    rohr = material("metall", "#9a9c9e", "rohr_verzinkt", rau=0.5)
    schelle = material("metall", "#6f7173", "rohrschelle_stahl")
    # waagrechtes Rohr Ø 3 cm, 4 cm vor der Wand; zwei Rohrschellen mit Gewindestange zur Wand
    yc, zc, r = -0.04, 0.02, 0.015
    m.zyl((-0.5, yc, zc), (0.5, yc, zc), r, 16, rohr, deckel=(False, False), roh=True)
    for x in (-0.35, 0.35):
        m.dreh([(0.02, -0.007), (0.02, 0.007), (0.0165, 0.009), (0.0165, -0.009)], 16, schelle,
               M=T(x, yc, zc) @ R(90, "Y"), glatt=50, roh=True)
        m.zyl((x, yc + 0.019, zc), (x, 0.0, zc), 0.004, 8, schelle, deckel=(False, False), roh=True)
        m.dreh([(0.012, 0.0), (0.012, 0.003), (0.0, 0.003)], 6, schelle, M=T(x, 0.0, zc) @ R(90, "X"), roh=True)
