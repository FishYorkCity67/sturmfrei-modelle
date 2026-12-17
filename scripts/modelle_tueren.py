# -*- coding: utf-8 -*-
"""
Sturmfrei – Türen, Fenster, Treppe, Licht.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).
Der Export rundet auf ganze Millimeter: aufgesetzte Flächen liegen deshalb mindestens 1 mm vor ihrem Untergrund.
"""
import math

from bau import R, S, T, V, kreis, material, modell, rechteck, rund_rechteck

Y_ACHSE = (0, 1, 0)


def profil_vorne(b, tiefe, fase, y_hinten=0.0):
    """Stabprofil: px ±b/2, von y_hinten aus tiefe nach vorn (−Y), vordere Ecken gefast.
    Die Rückseite ist die letzte Kante (mit offen=True weglassen)."""
    yv = y_hinten - tiefe
    return [(-b / 2, y_hinten), (-b / 2, yv + fase), (-b / 2 + fase, yv),
            (b / 2 - fase, yv), (b / 2, yv + fase), (b / 2, y_hinten)]


def rechteck_pfad(x0, z0, x1, z1, y=0.0):
    """Geschlossener Pfad in der XZ-Ebene, von vorne (−Y) gesehen gegen den Uhrzeigersinn.
    Mit normale=(0, 1, 0) zeigt px > 0 aus dem Rechteck heraus, py ist Y."""
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


# ------------------------------------------------------------------------------
# Fenster
# ------------------------------------------------------------------------------

def _rund(cx, cy, r, w0, w1, n):
    """Bogenpunkte (2D) von Winkel w0 nach w1 (Grad), n Abschnitte."""
    return [(cx + r * math.cos(math.radians(w0 + (w1 - w0) * k / n)),
             cy + r * math.sin(math.radians(w0 + (w1 - w0) * k / n))) for k in range(n + 1)]


# Flügelrahmen (px ±0,02 um die Pfadlinie, Y −0,004 … −0,055): vorn gerundet (r 6 mm), mit Schattennut
FL_PROF = ([(-0.02, -0.004), (-0.02, -0.049)] + _rund(-0.014, -0.049, 0.006, 180, 270, 2)[1:]
           + [(-0.004, -0.055), (-0.003, -0.053), (0.003, -0.053), (0.004, -0.055)]
           + _rund(0.014, -0.049, 0.006, 270, 360, 2) + [(0.02, -0.004)])
# Glasleiste innen am Flügelrand (45°-Schräge) und davor die Gummidichtung zum Glas
LEISTE = [(0.0, -0.021), (-0.010, -0.021), (-0.014, -0.017), (-0.014, -0.005)]
DICHT = [(-0.014, -0.005), (-0.017, -0.002), (-0.017, -0.001)]


def _fenstergriff(m, x, z, y_vorne, mat):
    """Fenstergriff: abgerundete Rosette auf dem Flügelrahmen, Hals nach vorn, Hebel nach unten (zu),
    flach-ovaler Querschnitt."""
    m.sweep([(x, y_vorne, z), (x, y_vorne - 0.010, z)],
            rund_rechteck(-0.037, -0.0145, 0.037, 0.0145, 0.008, seg=2), mat, normale=(1, 0, 0),
            deckel=(False, True), glatt=50)
    yh = y_vorne - 0.03
    m.dreh([(0.0095, 0.0), (0.0095, 0.004), (0.008, 0.012)], 12, mat, M=T(x, y_vorne - 0.010, z) @ R(90, "X"),
           glatt=50, roh=True)
    m.sweep([(x, y_vorne - 0.020, z), (x, yh, z), (x, yh - 0.004, z - 0.035), (x, yh - 0.006, z - 0.112)],
            kreis(0.0075, 12, rx=0.0055, roh=True), mat, start_oben=(1, 0, 0), deckel=(False, True), glatt=60)


def _fensterbank(m, halb, tiefe, z_oben, mat, dicke=0.05):
    """Steinfensterbank mit gerundeter Vorderkante (oben r 8 mm, unten r 4 mm), Enden mit Fase."""
    zu = z_oben - dicke
    prof = ([(0.0, z_oben)] + [(-tiefe + 0.008 + 0.008 * math.cos(math.radians(a)), z_oben - 0.008 + 0.008 *
                                math.sin(math.radians(a))) for a in (90, 120, 150, 180)]
            + [(-tiefe + 0.004 + 0.004 * math.cos(math.radians(a)), zu + 0.004 + 0.004 * math.sin(math.radians(a)))
               for a in (180, 225, 270)] + [(0.0, zu)])
    m.sweep([(-halb, 0, 0), (halb, 0, 0)], prof, mat, normale=(0, 0, 1), offen=True)


def _blendrahmen_profil(b, tiefe):
    """Blendrahmen: px ±b/2, von Y = 0 bis −tiefe; innen (px < 0, zum Glas) eine Stufe für den Flügel,
    vorn gerundete Kanten. Die Rückseite (letzte Kante, Y = 0) wird mit offen=True weggelassen.
    Für die Rahmen-Pfade (links hoch, oben quer, rechts runter) zeigt px > 0 zum Glas: darum gespiegelt."""
    h = b / 2
    p = ([(-h, 0.0), (-h, -tiefe + 0.016), (-h + 0.008, -tiefe + 0.012)]
         + _rund(-h + 0.012, -tiefe + 0.004, 0.004, 180, 270, 2)
         + _rund(h - 0.005, -tiefe + 0.005, 0.005, 270, 360, 2) + [(h, 0.0)])
    return [(-x, y) for x, y in reversed(p)]


@modell("fenster")
def fenster(m):
    glas = material("glas", "glasblau", "scheibe")
    rahmen = material("lack", "reinweiss", rau=0.3)
    dicht = material("gummi", "#2b2a28", "dichtung")
    abdeck = material("plastik", "#cfccc5", "bandabdeckung")
    griff = material("metall", "alu", "fenstergriff", rau=0.3)
    bank = material("stein", "#b9b2a6", "fensterbank_hell", rau=0.3)

    # Glasfläche genau X −0,60 … +0,60, Z 0,90 … 2,15 auf Y = 0, UV 0–1 (ein Rechteck)
    m.rf("-y", 0.0, (-0.60, 0.60), (0.90, 2.15), glas)

    # Blendrahmen 6 cm breit außen um das Glas, ragt 6 cm in den Raum; unten steht er auf der Fensterbank
    prof = _blendrahmen_profil(0.06, 0.06)
    m.sweep([(-0.63, 0, 0.90), (-0.63, 0, 2.18), (0.63, 0, 2.18), (0.63, 0, 0.90)], prof, rahmen,
            normale=Y_ACHSE, offen=True, deckel=(False, False))
    # Mittelpfosten (Stulp) 6 cm bei X = 0, vorn mit Schattennut
    stulp = [(-0.03, 0.0), (-0.03, -0.054)] + _rund(-0.024, -0.054, 0.006, 180, 270, 2)[1:] + \
        [(-0.002, -0.06), (-0.002, -0.057), (0.002, -0.057), (0.002, -0.06)] + \
        _rund(0.024, -0.054, 0.006, 270, 360, 2) + [(0.03, 0.0)]
    m.sweep([(0, 0, 0.90), (0, 0, 2.15)], stulp, rahmen, normale=Y_ACHSE, offen=True, deckel=(False, True))

    # Zwei Flügel mit 4 cm Flügelrahmen, 5 mm hinter der Vorderkante des Blendrahmens
    for sx in (-1, 1):
        with m.trafo(S(sx, 1, 1)):
            m.sweep(rechteck_pfad(0.05, 0.92, 0.58, 2.13), FL_PROF, rahmen, normale=Y_ACHSE, zu=True, offen=True)
            m.sweep(rechteck_pfad(0.07, 0.94, 0.56, 2.11), LEISTE, rahmen, normale=Y_ACHSE, zu=True, offen=True)
            m.sweep(rechteck_pfad(0.07, 0.94, 0.56, 2.11), DICHT, dicht, normale=Y_ACHSE, zu=True, offen=True)
            # Griff am Flügelrahmen neben dem Mittelpfosten, Hebel zeigt nach unten (zu)
            _fenstergriff(m, 0.05, 1.50, -0.055, griff)
            # Ecklager und Bandabdeckungen auf der Scharnierseite
            for z in (0.985, 2.065):
                m.quader((0.586, -0.067, z - 0.034), (0.598, -0.055, z + 0.034), abdeck, fase=0.003,
                         kanten="-y z", ohne="+y")

    # Fensterbank innen aus Stein, Z 0,85 … 0,90, 20 cm tief, Vorderkante gerundet
    _fensterbank(m, 0.70, 0.20, 0.90, bank)


@modell("fenster_klein")
def fenster_klein(m):
    glas = material("glas", "glasblau", "scheibe")
    rahmen = material("lack", "reinweiss", rau=0.3)
    dicht = material("gummi", "#2b2a28", "dichtung")
    abdeck = material("plastik", "#cfccc5", "bandabdeckung")
    griff = material("metall", "alu", "fenstergriff", rau=0.3)
    bank = material("stein", "#b9b2a6", "fensterbank_hell", rau=0.3)
    # Glasfläche genau X −0,30 … +0,30, Z 1,40 … 2,00
    m.rf("-y", 0.0, (-0.30, 0.30), (1.40, 2.00), glas)
    # Rahmen 5 cm außen um das Glas (unten die Fensterbank)
    prof = _blendrahmen_profil(0.05, 0.05)
    m.sweep([(-0.325, 0, 1.40), (-0.325, 0, 2.025), (0.325, 0, 2.025), (0.325, 0, 1.40)], prof, rahmen,
            normale=Y_ACHSE, offen=True, deckel=(False, False))
    # Ein Flügel (Scharnier links), Griff rechts in der Mitte
    fl = [(x, y + 0.009 if y < -0.03 else y) for x, y in FL_PROF]
    m.sweep(rechteck_pfad(-0.28, 1.42, 0.28, 1.98), fl, rahmen, normale=Y_ACHSE, zu=True, offen=True)
    m.sweep(rechteck_pfad(-0.26, 1.44, 0.26, 1.96), LEISTE, rahmen, normale=Y_ACHSE, zu=True, offen=True)
    m.sweep(rechteck_pfad(-0.26, 1.44, 0.26, 1.96), DICHT, dicht, normale=Y_ACHSE, zu=True, offen=True)
    _fenstergriff(m, 0.28, 1.70, -0.046, griff)
    for z in (1.47, 1.93):
        m.quader((-0.298, -0.057, z - 0.03), (-0.287, -0.046, z + 0.03), abdeck, fase=0.003, kanten="-y z",
                 ohne="+y")
    # schmale Steinfensterbank, Z 1,36 … 1,40, 12 cm tief
    _fensterbank(m, 0.38, 0.12, 1.40, bank, dicke=0.04)


@modell("vorhang")
def vorhang(m):
    stoff = material("stoff", "#764a45", "vorhang_altrot")
    stange = material("metall", "anthrazit")
    # Stange Ø 2,5 cm bei Z 2,38 und Y −0,055, Endknöpfe (Oberkante 2,40), zwei Wandhalter
    ys, zs = -0.055, 2.38
    m.zyl((-0.33, ys, zs), (0.33, ys, zs), 0.0125, 8, stange, deckel=(False, False))
    for sx in (-1, 1):
        m.kugel((sx * 0.33, ys, zs), 0.02, 8, 4, stange)
        x = sx * 0.27
        m.zyl((x, 0.0, zs), (x, ys + 0.008, zs), 0.006, 6, stange, deckel=(False, True))
        m.zyl((x, 0.0, zs), (x, -0.006, zs), 0.016, 8, stange, deckel=(False, True))
    # Ringe an der Stange
    for i in range(7):
        x = -0.27 + 0.09 * i
        m.zyl((x - 0.004, ys, zs), (x + 0.004, ys, zs), 0.019, 8, stange, deckel=(False, False))
    # Vorhangbahn: Falten in Y, unten weiter ausschwingend, oben gerafft; nur die Vorderseite
    nx, zeilen = 28, [0.10, 0.12, 0.55, 1.15, 1.75, 2.25, 2.365]
    punkte, flaechen = [], []
    for j, z in enumerate(zeilen):
        t = (z - 0.10) / 2.265
        amp = 0.043 - 0.016 * t
        for i in range(nx + 1):
            u = i / nx
            x = -0.32 + 0.64 * u
            welle = math.sin(2 * math.pi * (u * 5.0 + 0.25) + 0.25 * math.sin(3.1 * z + 0.6))
            y = -0.057 + amp * welle * (0.85 + 0.15 * math.sin(7 * u + z))
            z_ = z + 0.006 * math.sin(11 * u) if j == 0 else z       # Saum leicht unregelmäßig
            punkte.append((x, y, z_))
    for j in range(len(zeilen) - 1):
        for i in range(nx):
            a = j * (nx + 1) + i
            flaechen.append([a, a + 1, a + nx + 2, a + nx + 1])
    m.netz(punkte, flaechen, stoff, glatt=80)
    # Stoffdicke 6 mm: Saum unten und die beiden Seitenkanten
    saum = punkte[:nx + 1]
    pts = saum + [(x, y + 0.006, z) for x, y, z in saum]
    m.netz(pts, [[i + nx + 1, i + nx + 2, i + 1, i] for i in range(nx)], stoff, glatt=80)
    for i, richt in ((0, (-1, 0, 0)), (nx, (1, 0, 0))):
        for j in range(len(zeilen) - 1):
            a = V(punkte[j * (nx + 1) + i])
            b = V(punkte[(j + 1) * (nx + 1) + i])
            d = V((0, 0.006, 0))
            m.poly([a, b, b + d, a + d], stoff, richt)


# ------------------------------------------------------------------------------
# Heizkörper
# ------------------------------------------------------------------------------


@modell("heizkoerper")
def heizkoerper(m):
    weiss = material("lack", "#d8d4cb", "heizkoerper_weiss", rau=0.35)
    gitter = material("plastik", "#3a3835", "heizgitter_schlitz")
    halter = material("metall", "#5d5a55", "wandkonsole")
    kopf = material("plastik", "#d6d2c9", "thermostatkopf")
    skala = material("plastik", "#9d998f", "thermostatskala")
    ventil = material("chrom", "chrom")
    # Kompaktheizkörper (Typ 22) Z 0,15 … 0,75, X −0,45 … +0,37; Front mit senkrechter Profilierung:
    # alle 33 mm eine gerundete Rinne (8 mm breit, 3 mm tief)
    x0, x1, yv, yh = -0.446, 0.366, -0.10, -0.035
    n = int((x1 - x0 - 0.016) / 0.033)
    teil = (x1 - x0 - 0.016) / n
    prof = [(x0, yh), (x0, yv + 0.006), (x0 + 0.002, yv + 0.002), (x0 + 0.006, yv)]
    for i in range(1, n):
        b = x0 + 0.008 + i * teil
        prof += [(b - 0.0045, yv), (b - 0.0025, yv + 0.0022), (b, yv + 0.003), (b + 0.0025, yv + 0.0022),
                 (b + 0.0045, yv)]
    prof += [(x1 - 0.006, yv), (x1 - 0.002, yv + 0.002), (x1, yv + 0.006), (x1, yh)]
    m.sweep([(0, 0, 0.152), (0, 0, 0.745)], prof, weiss, normale=Y_ACHSE, offen=True, deckel=(False, False))
    m.rf("-z", 0.152, (x0, x1), (yv + 0.003, yh), weiss)                # Unterseite (ohne die flachen Rinnen)
    # Seitenblenden mit gerundeter Vorderkante
    for xs, xa in ((x0, -0.45), (x1, 0.37)):
        a, b = sorted((xs, xa))
        m.quader((a, yv - 0.001, 0.15), (b, -0.012, 0.752), weiss, fase=0.001, ohne="+y")
    # Abdeckung oben mit Lüftungsschlitzen (dunkel, 1 mm vertieft)
    m.quader((x0, yv, 0.745), (x1, -0.012, 0.752), weiss, fase=0.002, kanten="+z", ohne="+y -x +x")
    nsl = 22
    for i in range(nsl):
        xa = x0 + 0.03 + i * (x1 - x0 - 0.06) / nsl
        m.rf("+z", 0.753, (xa, xa + 0.022), (yv + 0.014, -0.026), gitter)
    # zweite Platte hinten (sichtbar von oben und von der Seite)
    m.quader((x0 + 0.01, yh, 0.17), (x1 - 0.01, -0.012, 0.73), weiss, ohne="+y -z")
    # Wandkonsolen (Hakenhalter)
    for x in (x0 + 0.08, x1 - 0.08):
        m.quader((x - 0.016, -0.012, 0.66), (x + 0.016, 0.0, 0.715), halter, ohne="+y")
        m.quader((x - 0.016, -0.04, 0.70), (x + 0.016, -0.012, 0.715), halter, ohne="")
    # Thermostatventil oben rechts: Ventilkörper, Skalenring, Kopf mit Griffrillen (zeigt zur Seite, +X)
    yc, zc = -0.067, 0.69
    m.zyl((x1, yc, zc), (x1 + 0.028, yc, zc), 0.011, 12, ventil, deckel=(False, False))
    m.dreh([(0.013, 0.0), (0.017, 0.002), (0.017, 0.01), (0.015, 0.012)], 16, ventil,
           M=T(x1 + 0.02, yc, zc) @ R(90, "Y"), glatt=45, roh=True)
    m.dreh([(0.021, 0.0), (0.0235, 0.002), (0.0235, 0.008)], 20, skala, M=T(x1 + 0.03, yc, zc) @ R(90, "Y"),
           glatt=45, roh=True)
    rillen = [(0.0255 if k % 2 else 0.0238) for k in range(28)]
    stern = [(r * math.cos(2 * math.pi * k / 28), r * math.sin(2 * math.pi * k / 28)) for k, r in enumerate(rillen)]
    m.sweep([(x1 + 0.038, yc, zc), (x1 + 0.074, yc, zc)], stern, kopf, start_oben=(0, 0, 1), deckel=(False, False),
            glatt=None)
    m.dreh([(0.0255, 0.0), (0.0245, 0.004), (0.017, 0.008), (0.0, 0.009)], 20, kopf,
           M=T(x1 + 0.074, yc, zc) @ R(90, "Y"), glatt=50, roh=True)
    # Entlüftungsventil oben links
    m.zyl((x0 + 0.03, yc, 0.752), (x0 + 0.03, yc, 0.757), 0.004, 8, ventil, deckel=(False, True))
    # Rücklaufverschraubung unten rechts und Rohre in die Wand (Ø 15 mm Kupfer, verchromt)
    zr = 0.19
    m.rohr([(x1, -0.05, zr), (x1 + 0.022, -0.05, zr), (x1 + 0.032, -0.04, zr), (x1 + 0.032, 0.0, zr)], 0.0075, 12,
           ventil)
    m.zyl((x1 + 0.004, -0.05, zr), (x1 + 0.016, -0.05, zr), 0.012, 6, ventil, roh=True)
    m.rohr([(x1 + 0.028, yc, zc), (x1 + 0.028, yc + 0.012, zc), (x1 + 0.028, 0.0, zc)], 0.0075, 12, ventil)


# ------------------------------------------------------------------------------
# Türzargen
# ------------------------------------------------------------------------------


def _zarge(m, halb, hoehe, mat, dicht):
    """Zarge für eine Öffnung von 2·halb × hoehe: 6 cm breiter Block durch die ganze Tiefe (Y ±0,07),
    davon 2 cm als Futter in der Öffnung. Vorn und hinten je eine 1,2 cm starke Bekleidung mit gerundeter
    Außenkante, die 1 cm über das Futter in den Durchgang steht (Schattenfuge); auf der +Y-Seite der Anschlag
    mit Gummidichtung."""
    xm = halb + 0.01                      # Mitte des 6-cm-Profils: 2 cm innen, 4 cm über der Wand
    zm = hoehe + 0.01
    pfad = [(-xm, 0, 0), (-xm, 0, zm), (xm, 0, zm), (xm, 0, 0)]
    # Profil: px > 0 zeigt in den Durchgang, py = Y
    vorn = (_rund(-0.024, -0.064, 0.006, 180, 270, 2)
            + [(0.037, -0.07), (0.04, -0.067), (0.04, -0.058), (0.03, -0.058)])
    hinten = [(x, -y) for x, y in reversed(vorn)]
    prof = vorn + hinten
    m.sweep(pfad, prof, mat, normale=Y_ACHSE, deckel=(False, False))
    # Anschlag mit Dichtung: 1,2 cm in den Durchgang, Y +0,02 … +0,035 (Türen öffnen nach −Y);
    # die Kante am Futter (letzte, offen) wird nicht gebaut
    anschlag = [(0.03, 0.02), (0.039, 0.02), (0.042, 0.023), (0.042, 0.035), (0.03, 0.035)]
    m.sweep(pfad, anschlag, mat, normale=Y_ACHSE, deckel=(False, False), offen=True,
            mats=[dicht, dicht, mat, mat, mat])


@modell("tuer_zarge")
def tuer_zarge(m):
    holz = material("lack", "#dcd8cf", "tuerweiss", rau=0.4)
    dicht = material("gummi", "#2f2e2c", "tuerdichtung")
    _zarge(m, 0.45, 2.05, holz, dicht)
    # Türblätter: Drehachse an der linken Futterkante, 5 mm Bodenluft, Rückseite am Anschlag (Y = +0,02)
    m.punkt("zimmertuer_blatt", (-0.43, 0.0, 0.005))
    m.punkt("kellertuer_blatt", (-0.43, 0.0, 0.005))
    m.punkt("hintertuer_blatt", (-0.43, -0.005, 0.005))


@modell("haustuer_zarge")
def haustuer_zarge(m):
    holz = material("lack", "#dcd8cf", "tuerweiss", rau=0.4)
    dicht = material("gummi", "#2f2e2c", "tuerdichtung")
    _zarge(m, 0.50, 2.10, holz, dicht)
    m.punkt("haustuer_blatt", (-0.48, -0.01, 0.005))


# ------------------------------------------------------------------------------
# Türblätter
# ------------------------------------------------------------------------------


def _baender(m, mat, zs=(0.25, 1.75), seg=8):
    """Türbänder: Rollen auf der Drehachse (X = 0, Y = 0) mit gerundeten Kappen."""
    for z in zs:
        m.dreh([(0.0, z), (0.006, z), (0.008, z + 0.004), (0.008, z + 0.096), (0.006, z + 0.10), (0.0, z + 0.10)],
               seg, mat, glatt=50, roh=True)


def _rosette(m, x, z, d, r, h, mat):
    """Runde Rosette auf der Fläche Y = −d, h dick, Kante gefast (zeigt nach −Y)."""
    m.dreh([(r, 0.0), (r, h * 0.6), (r - 0.0025, h), (0.0, h)], 12, mat, M=T(x, -d, z) @ R(90, "X"), glatt=50,
           roh=True)


def _druecker(m, x, z, d, r, mat):
    """Drücker vor der Fläche Y = −d: Hals 5 cm nach vorn, dann 12 cm Griff zur Scharnierseite (−X),
    flach-ovaler Querschnitt, Ende leicht abgesenkt."""
    m.sweep([(x, -d - 0.009, z), (x, -d - 0.046, z), (x - 0.012, -d - 0.056, z), (x - 0.122, -d - 0.058, z - 0.005)],
            kreis(r, 12, rx=r * 0.72, roh=True), mat, deckel=(False, True), glatt=60, start_oben=(0, 0, 1))


def _schluesselloch(m, x, zs, y, mat):
    """Bartschlüsselloch (Kreis oben, Schlitz nach unten) als dunkle Fläche bei Y = y, sichtbar von −Y."""
    pts = [(x + 0.0032 * math.cos(math.radians(a)), y, zs + 0.003 + 0.0032 * math.sin(math.radians(a)))
           for a in range(-60, 241, 30)]
    pts += [(x - 0.0016, y, zs - 0.009), (x + 0.0016, y, zs - 0.009)]
    m.poly(pts, mat, (0, -1, 0))


def _fuellungen(m, B, H, D, mat, felder, f=0.003, tiefe=0.008, breite=0.016):
    """Türblatt mit vertieften Füllungen auf beiden Seiten: Fries als ebene Fläche um die Felder, darin je eine
    abgeschrägte Profilleiste (breite × tiefe) und die vertiefte Füllung; Kante rundum gefast."""
    xs = sorted({f, B - f} | {a for x0, z0, x1, z1 in felder for a in (x0, x1)})
    zs = sorted({f, H - f} | {a for x0, z0, x1, z1 in felder for a in (z0, z1)})
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            for i in range(len(xs) - 1):
                for j in range(len(zs) - 1):
                    cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
                    if any(x0 < cx < x1 and z0 < cz < z1 for x0, z0, x1, z1 in felder):
                        continue
                    m.rf("-y", -D, (xs[i], xs[i + 1]), (zs[j], zs[j + 1]), mat)
            for x0, z0, x1, z1 in felder:
                # die eingeschlossene Fläche (Holz unter der Schräge) liegt hinter der Leiste: letzter Punkt
                # (0, −D + tiefe), die Kante von dort zurück zum Anfang wird nicht gebaut
                prof = [(0.0, -D), (-0.002, -D + 0.0008), (-breite * 0.55, -D + tiefe * 0.8), (-breite, -D + tiefe),
                        (0.0, -D + tiefe)]
                m.sweep(rechteck_pfad(x0, z0, x1, z1), prof, mat, normale=Y_ACHSE, zu=True, offen=True)
                m.rf("-y", -D + tiefe, (x0 + breite, x1 - breite), (z0 + breite, z1 - breite), mat)
    m.sweep(rechteck_pfad(f, f, B - f, H - f), [(0.0, -D), (f, -D + f), (f, D - f), (0.0, D)], mat,
            normale=Y_ACHSE, zu=True, offen=True)


@modell("zimmertuer_blatt")
def zimmertuer_blatt(m):
    lack = material("lack", "#dcd8cf", "tuerweiss", rau=0.4)
    griff = material("metall", "edelstahl", "drueckergarnitur", rau=0.25)
    loch = material("plastik", "tiefschwarz")
    B, D, H = 0.86, 0.02, 2.02
    # Stiltür mit zwei Füllungen; der Drücker sitzt auf dem Mittelfries
    _fuellungen(m, B, H, D, lack, [(0.14, 0.17, 0.72, 0.90), (0.14, 1.20, 0.72, 1.87)])
    x, z = B - 0.06, 1.05
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            # Rosette, Drücker, Schlüsselrosette mit Bartschlüsselloch
            _rosette(m, x, z, D, 0.026, 0.009, griff)
            _druecker(m, x, z, D, 0.0095, griff)
            zs = z - 0.095
            _rosette(m, x, zs, D, 0.021, 0.008, griff)
            _schluesselloch(m, x, zs, -D - 0.009, loch)
    _baender(m, griff)


@modell("kellertuer_blatt")
def kellertuer_blatt(m):
    holz = material("holz", "#4e3a2a", "kellerholz")
    leiste_ = material("holz", "#43311f", "kellerholz_dunkel")
    eisen = material("metall", "#2f2c29", "schmiedeeisen")
    B, D, H = 0.86, 0.02, 2.02
    n = 6
    b = B / n
    # Vorderseite (−Y) und Rückseite (+Y) aus sechs Brettern mit V-Fugen (4 mm tief)
    prof = [(0.0, 0.0)]
    for i in range(1, n):
        x = i * b
        prof += [(x - 0.005, 0.0), (x, 0.004), (x + 0.005, 0.0)]
    prof.append((B, 0.0))
    for sy in (1, -1):
        for k in range(len(prof) - 1):
            (xa, ta), (xb, tb) = prof[k], prof[k + 1]
            ya, yb = sy * (-D + ta), sy * (-D + tb)
            m.poly([(xa, ya, 0.0), (xb, yb, 0.0), (xb, yb, H), (xa, ya, H)], holz, (0, -sy, 0))
    # Kanten rundum
    m.rf("-x", 0.0, (-D, D), (0.0, H), holz)
    m.rf("+x", B, (-D, D), (0.0, H), holz)
    m.rf("+z", H, (0.0, B), (-D, D), holz)
    m.rf("-z", 0.0, (0.0, B), (-D, D), holz)
    # Rückseite: zwei Querleisten und eine Strebe vom Scharnier unten zum Schloss oben (Z-Tür)
    for z in (0.22, 1.68):
        m.quader((0.05, D, z), (B - 0.05, D + 0.022, z + 0.12), leiste_, ohne="-y")
    a, e = V((0.10, 0, 0.34)), V((B - 0.10, 0, 1.68))
    rich = (e - a).normalized()
    quer = V((-rich.z, 0, rich.x)) * 0.05
    strebe = [a - quer, e - quer, e + quer, a + quer]
    m.sweep([(0, D + 0.02, 0), (0, D, 0)], [(p.x, p.z) for p in strebe], leiste_, normale=(0, 0, 1),
            deckel=(True, False))
    # Langbänder auf der Vorderseite und Rollen
    for z in (0.25, 1.73):
        m.quader((0.0, -D - 0.004, z), (0.38, -D, z + 0.04), eisen, ohne="+y -x")
    _baender(m, eisen, zs=(0.22, 1.70))
    # Drücker mit Langschild auf beiden Seiten (Schmiedeeisen)
    x, z = B - 0.06, 1.05
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            m.quader((x - 0.022, -D - 0.006, z - 0.14), (x + 0.022, -D, z + 0.05), eisen, ohne="+y")
            m.sweep([(x, -D - 0.006, z), (x, -D - 0.05, z), (x - 0.11, -D - 0.05, z - 0.01)], kreis(0.008, 6),
                    eisen, deckel=(False, True), glatt=50, start_oben=(0, 0, 1))
    m.rf("-y", -D - 0.007, (x - 0.004, x + 0.004), (z - 0.115, z - 0.095), leiste_)
    # Riegel auf der Vorderseite (zu): Grundplatte, Riegelstange, Knauf
    zr = 1.30
    m.quader((B - 0.19, -D - 0.004, zr - 0.022), (B - 0.04, -D, zr + 0.022), eisen, ohne="+y")
    m.zyl((B - 0.18, -D - 0.011, zr), (B - 0.03, -D - 0.011, zr), 0.0065, 6, eisen)
    m.zyl((B - 0.12, -D - 0.011, zr), (B - 0.12, -D - 0.04, zr), 0.005, 6, eisen, deckel=(False, True))


@modell("hintertuer_blatt")
def hintertuer_blatt(m):
    holz = material("holz", "eiche_hell")
    glas = material("glas", "glasblau", "scheibe")
    griff = material("metall", "edelstahl", "drueckergarnitur", rau=0.25)
    loch = material("plastik", "tiefschwarz")
    B, D, H, f = 0.86, 0.025, 2.02, 0.004
    gx0, gx1, gz0, gz1 = 0.12, 0.74, 0.95, 1.85
    # Vorder- und Rückseite um den Ausschnitt für die Scheibe
    vorne = [[(f, -D, f), (B - f, -D, f), (gx1, -D, gz0), (gx0, -D, gz0)],
             [(B - f, -D, f), (B - f, -D, H - f), (gx1, -D, gz1), (gx1, -D, gz0)],
             [(B - f, -D, H - f), (f, -D, H - f), (gx0, -D, gz1), (gx1, -D, gz1)],
             [(f, -D, H - f), (f, -D, f), (gx0, -D, gz0), (gx0, -D, gz1)]]
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            for q in vorne:
                m.poly(q, holz, (0, -1, 0))
    # Kante rundum mit Fase
    m.sweep(rechteck_pfad(f, f, B - f, H - f), [(0.0, -D), (f, -D + f), (f, D - f), (0.0, D)], holz,
            normale=Y_ACHSE, zu=True, offen=True)
    # Laibung des Ausschnitts, Scheibe von beiden Seiten (je UV 0–1)
    m.rf("+z", gz0, (gx0, gx1), (-D, D), holz)
    m.rf("-z", gz1, (gx0, gx1), (-D, D), holz)
    m.rf("+x", gx0, (-D, D), (gz0, gz1), holz)
    m.rf("-x", gx1, (-D, D), (gz0, gz1), holz)
    m.rf("-y", 0.0, (gx0, gx1), (gz0, gz1), glas)
    m.rf("+y", 0.0, (gx0, gx1), (gz0, gz1), glas)
    x, z = B - 0.06, 1.05
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            # schräge Glasleiste in der Laibung
            m.sweep(rechteck_pfad(gx0, gz0, gx1, gz1), [(-0.012, -0.003), (0.0, -D + 0.003)], holz,
                    normale=Y_ACHSE, zu=True, offen=True)
            # Füllung unten: aufgesetzte Profilleiste
            m.sweep(rechteck_pfad(0.12, 0.15, 0.74, 0.80), [(-0.006, -D), (0.0, -D - 0.005), (0.006, -D)], holz,
                    normale=Y_ACHSE, zu=True, offen=True)
            # Langschild mit Drücker und Schließzylinder
            m.sweep([(0, -D, 0), (0, -D - 0.008, 0)], rund_rechteck(x - 0.021, z - 0.135, x + 0.021, z + 0.05, 0.01,
                                                                     seg=1),
                    griff, normale=(0, 0, 1), deckel=(False, True))
            _druecker(m, x, z, D, 0.0085, griff)
            m.rf("-y", -D - 0.009, (x - 0.006, x + 0.006), (z - 0.105, z - 0.085), loch)
    _baender(m, griff, zs=(0.25, 1.80))


@modell("haustuer_blatt")
def haustuer_blatt(m):
    lack = material("lack", "tannengruen", "haustuer_gruen", rau=0.3)
    glas = material("glas", "glasblau", "scheibe")
    griff = material("metall", "edelstahl", "drueckergarnitur", rau=0.25)
    loch = material("plastik", "tiefschwarz")
    B, D, H, f = 0.96, 0.03, 2.07, 0.005
    gx0, gx1, gz0, gz1 = 0.16, 0.30, 0.45, 1.85          # senkrechter Glasstreifen auf der Scharnierseite
    # Innen (−Y) und außen (+Y), um den Glasausschnitt herum
    stuecke = [(f, gx0, f, H - f), (gx0, gx1, f, gz0), (gx0, gx1, gz1, H - f), (gx1, B - f, f, H - f)]
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            for x0, x1, z0, z1 in stuecke:
                m.rf("-y", -D, (x0, x1), (z0, z1), lack)
    m.sweep(rechteck_pfad(f, f, B - f, H - f), [(0.0, -D), (f, -D + f), (f, D - f), (0.0, D)], lack,
            normale=Y_ACHSE, zu=True, offen=True)
    m.rf("+z", gz0, (gx0, gx1), (-D, D), lack)
    m.rf("-z", gz1, (gx0, gx1), (-D, D), lack)
    m.rf("+x", gx0, (-D, D), (gz0, gz1), lack)
    m.rf("-x", gx1, (-D, D), (gz0, gz1), lack)
    m.rf("-y", 0.0, (gx0, gx1), (gz0, gz1), glas)
    m.rf("+y", 0.0, (gx0, gx1), (gz0, gz1), glas)
    x, z = B - 0.065, 1.05
    bx0, bx1, bz0, bz1 = 0.45, 0.77, 0.80, 0.84          # Briefschlitz
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            # aufgesetzte Glasleiste (Edelstahl) um den Glasstreifen
            m.sweep(rechteck_pfad(gx0, gz0, gx1, gz1), [(0.0, -D - 0.006), (0.012, -D)], griff, normale=Y_ACHSE,
                    zu=True, offen=True)
            # Langschild mit Schließzylinder
            m.sweep([(0, -D, 0), (0, -D - 0.008, 0)], rund_rechteck(x - 0.022, z - 0.14, x + 0.022, z + 0.05, 0.011,
                                                                     seg=1),
                    griff, normale=(0, 0, 1), deckel=(False, True))
            m.rf("-y", -D - 0.009, (x - 0.007, x + 0.007), (z - 0.105, z - 0.083), loch)
            # Briefschlitz: Edelstahlrahmen, innen dunkel
            m.quader((bx0 - 0.02, -D - 0.006, bz0 - 0.02), (bx1 + 0.02, -D, bz1 + 0.02), griff, ohne="+y")
            m.rf("-y", -D - 0.007, (bx0, bx1), (bz0, bz1), loch)
    # außen (+Y) drei waagrechte Edelstahl-Zierleisten auf dem breiten Feld
    for zl in (0.62, 1.32, 1.52):
        m.quader((0.42, D, zl - 0.004), (0.84, D + 0.004, zl + 0.004), griff, fase=0.001, ohne="-y")
    # innen ein Drücker, außen ein fester Knauf
    _druecker(m, x, z, D, 0.009, griff)
    m.dreh([(0.011, 0.0), (0.011, 0.024), (0.027, 0.038), (0.027, 0.05), (0.0, 0.056)], 8, griff,
           M=T(x, D + 0.004, z) @ R(-90, "X"), glatt=55, w0=0.0)
    _baender(m, griff, zs=(0.25, 1.80))


# ------------------------------------------------------------------------------
# Geländer
# ------------------------------------------------------------------------------


def _handlauf_profil():
    """Handlauf 60 × 40 mm im Querschnitt (Y, Z ab Unterkante): unten 36 mm flach (sitzt auf dem Obergurt),
    an den Seiten eine Griffkehle, oben rund. Gegen den Uhrzeigersinn."""
    rechts = [(0.018, 0.0), (0.021, 0.003), (0.021, 0.008), (0.025, 0.012), (0.029, 0.018), (0.030, 0.024),
              (0.028, 0.031), (0.022, 0.037), (0.012, 0.0397), (0.0, 0.040)]
    return rechts + [(-y, z) for y, z in reversed(rechts[:-1])]


GURT_OBEN = rechteck(-0.02, 0.0, 0.02, 0.02, 0.002)                     # Obergurt 40 × 20 mm unter dem Handlauf
GURT_UNTEN = rechteck(-0.025, 0.0, 0.025, 0.05, 0.004, ecken=(0, 0, 1, 1))  # Untergurt 50 × 50 mm, oben gefast


@modell("gelaender_gerade")
def gelaender_gerade(m):
    holz = material("holz", "eiche")
    # Handlauf (Oberkante 0,95) auf einem Obergurt, Untergurt auf dem Boden, Stäbe 22 × 22 mm alle 12,5 cm:
    # lückenlos anreihbar
    m.sweep([(-0.50, 0, 0.91), (0.50, 0, 0.91)], _handlauf_profil(), holz, normale=(0, 0, 1), glatt=40)
    m.sweep([(-0.50, 0, 0.89), (0.50, 0, 0.89)], GURT_OBEN, holz, normale=(0, 0, 1))
    m.sweep([(-0.50, 0, 0.0), (0.50, 0, 0.0)], GURT_UNTEN, holz, normale=(0, 0, 1))
    for k in range(8):
        x = -0.4375 + 0.125 * k
        m.stab((x, 0, 0.05), (x, 0, 0.89), 0.022, 0.022, holz, fase=0.003, normale=(0, 1, 0), deckel=(False, False))


@modell("gelaender_treppe")
def gelaender_treppe(m):
    holz = material("holz", "eiche")
    st = 0.72                                   # Steigung auf 1,00 m (4 Stufen à 18 × 25 cm)
    al = math.atan(st)
    ca = math.cos(al)
    hl, ho, hu = 0.04, 0.02, 0.05                # Höhe Handlauf / Obergurt / Untergurt (senkrecht zur Steigung)

    def linie(x):                                 # Treppenlinie: Z 0 bei X −0,50, steigt um genau 0,72
        return st * (x + 0.5)

    senk = (1, 0, 0)
    # Handlauf: Oberkante 0,90 senkrecht über der Treppenlinie, Enden senkrecht abgeschnitten (anreihbar);
    # das Profil steht senkrecht zur Steigung (normale (0, 0, 1) kippt es mit)
    zh = lambda x: linie(x) + 0.90 - hl / ca  # noqa: E731
    m.sweep([(-0.50, 0, zh(-0.50)), (0.50, 0, zh(0.50))], _handlauf_profil(), holz, normale=(0, 0, 1), glatt=40,
            schnitt=(senk, senk))
    zo = lambda x: zh(x) - ho / ca  # noqa: E731
    m.sweep([(-0.50, 0, zo(-0.50)), (0.50, 0, zo(0.50))], GURT_OBEN, holz, normale=(0, 0, 1), schnitt=(senk, senk))
    # Untergurt: Unterkante auf der Treppenlinie
    m.sweep([(-0.50, 0, linie(-0.50)), (0.50, 0, linie(0.50))], GURT_UNTEN, holz, normale=(0, 0, 1),
            schnitt=(senk, senk))
    # senkrechte Stäbe, zwei pro Stufe, Enden parallel zu Obergurt und Untergurt
    schraeg = (-math.sin(al), 0, ca)
    for k in range(8):
        x = -0.4375 + 0.125 * k
        m.stab((x, 0, linie(x) + hu / ca), (x, 0, zo(x)), 0.022, 0.022, holz, fase=0.003, normale=(0, 1, 0),
               deckel=(False, False), schnitt=(schraeg, schraeg))


# ------------------------------------------------------------------------------
# Licht und Elektrik
# ------------------------------------------------------------------------------


@modell("deckenlampe")
def deckenlampe(m):
    ring_ = material("lack", "reinweiss")
    schirm = material("leuchtend", "#f1ebdd", "opal", emit=0)
    # Drehkörper mit 32 Segmenten: lackierter Ring an der Decke, darunter die flache Opalglas-Kuppel
    prof = [(0.20, 2.50), (0.20, 2.483), (0.188, 2.478), (0.185, 2.468), (0.16, 2.42), (0.10, 2.39), (0.0, 2.38)]
    m.dreh(prof, 32, ring_, w0=0.0, glatt=50, mats=[ring_, ring_, schirm, schirm, schirm, schirm], roh=True)


@modell("kellerlampe")
def kellerlampe(m):
    weiss = material("plastik", "weiss")
    bakelit = material("plastik", "#2a2522", "bakelit")
    birne = material("leuchtend", "#f4e6c6", "gluehbirne", emit=0)
    gewinde = material("metall", "alu")
    # Deckendose (rund, mit Kabeltülle), 30 cm Kabel
    m.dreh([(0.035, 2.50), (0.035, 2.494), (0.033, 2.487), (0.027, 2.479), (0.012, 2.475), (0.006, 2.474),
            (0.005, 2.466), (0.0, 2.465)], 20, weiss, w0=0.0, glatt=45, roh=True)
    m.zyl((0, 0, 2.466), (0, 0, 2.17), 0.0028, 8, bakelit, deckel=(False, False), roh=True)
    # Fassung mit Zugentlastung oben und zwei Rillen
    m.dreh([(0.0028, 2.172), (0.006, 2.171), (0.0075, 2.166), (0.011, 2.164), (0.0165, 2.160), (0.0165, 2.151),
            (0.0155, 2.149), (0.0155, 2.145), (0.0165, 2.143), (0.0165, 2.122), (0.0155, 2.120), (0.0155, 2.117),
            (0.0165, 2.115), (0.0165, 2.112), (0.0135, 2.110)], 16, bakelit, w0=0.0, glatt=35, roh=True)
    # Glühbirne: Gewindesockel (E27) und Glaskolben, rund (Ø 60 mm)
    sockel = [(0.0135, 2.110)]
    for k in range(3):
        z = 2.108 - k * 0.0045
        sockel += [(0.0128, z), (0.0136, z - 0.00225)]
    sockel += [(0.0125, 2.094)]
    kolben = [(0.0128, 2.092), (0.0145, 2.087), (0.018, 2.081), (0.0225, 2.072), (0.0265, 2.062), (0.0292, 2.052),
              (0.030, 2.044), (0.0293, 2.036), (0.027, 2.029), (0.023, 2.0235), (0.017, 2.0198), (0.009, 2.0183),
              (0.0, 2.018)]
    prof = sockel + kolben
    nsock = len(sockel)
    m.dreh(prof, 20, birne, w0=0.0, glatt=50, roh=True,
           mats=[gewinde] * nsock + [birne] * (len(prof) - 1 - nsock))


@modell("rauchmelder")
def rauchmelder(m):
    weiss = material("plastik", "reinweiss")
    led = material("leuchtend", "#e8262a", "led_rot", emit=0.6)
    m.dreh([(0.06, 2.50), (0.06, 2.478), (0.05, 2.466), (0.0, 2.463)], 12, weiss, w0=0.0, glatt=40)
    m.rf("-z", 2.462, (0.022, 0.03), (-0.004, 0.004), led)
    # Prüfknopf in der Mitte
    m.quader((-0.012, -0.012, 2.46), (0.012, 0.012, 2.4635), weiss, ohne="+z")


@modell("lichtschalter")
def lichtschalter(m):
    weiss = material("plastik", "reinweiss", rau=0.35)
    wippe = material("plastik", "#f6f4ef", "wippe", rau=0.3)
    z0 = 1.05
    zc = z0 + 0.04

    def platte(halb, r, y_hinten, y_vorn_oben, y_vorn_unten, fase, mat):
        """Abgerundete Platte in der Wandebene; Vorderseite darf leicht gekippt sein (oben weiter vorn)."""
        rr = rund_rechteck(-halb, -halb, halb, halb, r, seg=2, fest=True)
        ringe = [[(x, y_hinten, zc + z) for x, z in rr]]
        for ein, gew in ((0.0, 1.0), (fase, 0.0)):
            ring_ = []
            for x, z in rund_rechteck(-halb + ein, -halb + ein, halb - ein, halb - ein, max(r - ein, 0.001), seg=2,
                                      fest=True):
                t = (z + halb) / (2 * halb)
                yv = y_vorn_unten + (y_vorn_oben - y_vorn_unten) * t
                ring_.append((x, yv + (fase if gew else 0.0), zc + z))
            ringe.append(ring_)
        m.loft(ringe, mat, deckel=(False, True), glatt=None)

    # Rahmen 80 × 80 mm, 6 mm stark, Vorderkante gefast; Wippe 56 × 56 mm, oben gedrückt (leicht gekippt)
    platte(0.04, 0.006, 0.0, -0.006, -0.006, 0.0015, weiss)
    platte(0.028, 0.004, -0.0055, -0.0095, -0.0105, 0.001, wippe)


@modell("steckdose")
def steckdose(m):
    weiss = material("plastik", "reinweiss")
    dunkel = material("plastik", "#3c3a37", "steckdose_loch")
    z0 = 0.30
    zc = z0 + 0.04
    m.quader((-0.04, -0.005, z0), (0.04, 0.0, z0 + 0.08), weiss, fase=0.003, kanten="-y", ohne="+y")
    # Zentralscheibe (Ø 5 cm, 5 mm vor der Abdeckung) mit Schutzkontakt-Mulde (Ø 3,8 cm, 4 mm tief)
    seg = 8
    ra, ri = 0.025, 0.019
    ya, yv, yb = -0.005, -0.01, -0.006
    w0 = math.pi / seg
    pa = [(ra * math.cos(w0 + 2 * math.pi * k / seg), ra * math.sin(w0 + 2 * math.pi * k / seg)) for k in range(seg)]
    pi = [(ri * math.cos(w0 + 2 * math.pi * k / seg), ri * math.sin(w0 + 2 * math.pi * k / seg)) for k in range(seg)]
    for k in range(seg):
        k2 = (k + 1) % seg
        (ax, az), (bx, bz) = pa[k], pa[k2]
        (cx, cz), (dx, dz) = pi[k], pi[k2]
        m.poly([(ax, ya, zc + az), (bx, ya, zc + bz), (bx, yv, zc + bz), (ax, yv, zc + az)], weiss,
               (ax + bx, 0, az + bz))
        m.poly([(ax, yv, zc + az), (bx, yv, zc + bz), (dx, yv, zc + dz), (cx, yv, zc + cz)], weiss, (0, -1, 0))
        m.poly([(cx, yv, zc + cz), (dx, yv, zc + dz), (dx, yb, zc + dz), (cx, yb, zc + cz)], weiss,
               (-(cx + dx), 0, -(cz + dz)))
    m.poly([(px, yb, zc + pz) for px, pz in pi], weiss, (0, -1, 0))
    # Kontaktlöcher (1 mm vor dem Muldenboden) und Schutzkontakte oben/unten
    for x in (-0.0095, 0.0095):
        m.rf("-y", yb - 0.001, (x - 0.0025, x + 0.0025), (zc - 0.0025, zc + 0.0025), dunkel)
    for sz in (-1, 1):
        m.rf("-y", yb - 0.001, (-0.004, 0.004), (zc + sz * 0.0185 - 0.0015, zc + sz * 0.0185 + 0.0015), dunkel)


@modell("sicherungskasten")
def sicherungskasten(m):
    gehaeuse = material("plastik", "weiss")
    abdeck = material("plastik", "#dedad2", "abdeckung")
    hebel = material("plastik", "#34383c", "hebel")
    modul = material("plastik", "reinweiss")
    schild = material("schild", "papier")
    gelb = material("plastik", "gelb")
    x0, x1, z0, z1, yv = -0.175, 0.175, 1.30, 1.80, -0.12
    w = 0.012
    # Gehäuse: Seiten, Deckel, Boden (vorne offen, die Tür ist ein eigenes Modell)
    m.quader((x0, yv, z0), (x0 + w, 0.0, z1), gehaeuse, fase=0.003, kanten="-y -x&+z -x&-z", ohne="+y")
    m.quader((x1 - w, yv, z0), (x1, 0.0, z1), gehaeuse, fase=0.003, kanten="-y +x&+z +x&-z", ohne="+y")
    m.quader((x0 + w, yv, z1 - w), (x1 - w, 0.0, z1), gehaeuse, fase=0.003, kanten="-y&+z", ohne="+y -x +x")
    m.quader((x0 + w, yv, z0), (x1 - w, 0.0, z0 + w), gehaeuse, fase=0.003, kanten="-y&-z", ohne="+y -x +x")
    # Abdeckung 3 cm hinter der Vorderkante mit vier Schnellverschlüssen; durch zwei Ausschnitte ragen die
    # Reiheneinbaugeräte (je 17,5 mm breit, Front 45 mm hoch, 10 mm vor der Abdeckung)
    ya = yv + 0.03
    m.rf("-y", ya, (x0 + w, x1 - w), (z0 + w, z1 - w), abdeck)
    for sx in (-1, 1):
        for zs in (z0 + 0.035, z1 - 0.035):
            xs = sx * (x1 - 0.035)
            m.dreh([(0.0065, 0.0), (0.0065, 0.0015), (0.005, 0.0025), (0.0, 0.003)], 12, abdeck, roh=True, glatt=50,
                   M=T(xs, ya, zs) @ R(90, "X"))
            m.rf("-y", ya - 0.004, (xs - 0.004, xs + 0.004), (zs - 0.0006, zs + 0.0006), hebel)
    bm, hm, vor = 0.0175, 0.045, 0.010
    # (Breite in Modulen, Art): H = Hauptschalter (3 Pole), F = FI-Schutzschalter, L = Leitungsschutzschalter,
    # B = Blindabdeckung
    reihen = ((1.64, [(3, "H")] + [(1, "L")] * 9 + [(1, "B")] * 2),
              (1.43, [(4, "F")] + [(1, "L")] * 6 + [(1, "B")] * 4))
    for r, (zr, geraete) in enumerate(reihen):
        breite = sum(n for n, _ in geraete) * bm
        xa = -breite / 2
        # dunkle Fuge rund um die Geräte (der Ausschnitt in der Abdeckung); Abstände ≥ 1 mm, weil der Export auf
        # ganze Millimeter rundet
        m.rf("-y", ya - 0.001, (xa - 0.002, xa + breite + 0.002), (zr - hm / 2 - 0.002, zr + hm / 2 + 0.002), hebel)
        x = xa
        for i, (n, art) in enumerate(geraete):
            xl, xr = x + 0.0003, x + n * bm - 0.0003
            x += n * bm
            if art == "B":
                m.quader((xl, ya - 0.002, zr - hm / 2), (xr, ya, zr + hm / 2), abdeck, fase=0.0, ohne="+y")
                continue
            m.quader((xl, ya - vor, zr - hm / 2), (xr, ya, zr + hm / 2), modul, fase=0.001, kanten="-y", ohne="+y")
            an = art != "L" or (i * 7 + r * 3) % 5 != 0          # ein paar Leitungsschutzschalter sind ausgelöst
            hb = {"L": 0.0045, "H": 0.018, "F": 0.009}[art]
            xm = xl + 0.016 if art == "F" else (xl + xr) / 2
            yf = ya - vor - 0.001
            m.rf("-y", yf, (xm - hb - 0.0015, xm + hb + 0.0015), (zr - 0.012, zr + 0.012), hebel)
            zh = zr + (0.0045 if an else -0.0045)
            m.quader((xm - hb, ya - vor - 0.008, zh - 0.0045), (xm + hb, ya - vor, zh + 0.0045), hebel, fase=0.001,
                     kanten="-y", ohne="+y")
            # Aufdruck (Nennstrom, Typ) über dem Hebel
            m.rf("-y", yf, (xm - min(0.0055, hb + 0.001), xm + min(0.0055, hb + 0.001)), (zr + 0.015, zr + 0.020),
                 schild)
            if art == "F":
                # Prüftaste rechts neben dem Hebel
                m.quader((xr - 0.022, ya - vor - 0.003, zr - 0.004), (xr - 0.012, ya - vor, zr + 0.006), gelb,
                         fase=0.0, ohne="+y")
        # Beschriftungsstreifen über der Reihe
        m.rf("-y", ya - 0.001, (xa, xa + breite), (zr + hm / 2 + 0.008, zr + hm / 2 + 0.024), schild)
    # Tür: Scharnier unten links, Rückseite auf der Vorderkante des Gehäuses
    m.punkt("sicherungskasten_tuer", (x0, yv, z0))


@modell("sicherungskasten_tuer")
def sicherungskasten_tuer(m):
    weiss = material("plastik", "weiss")
    knopf = material("plastik", "hellgrau")
    schild = material("schild", "gelb", "warnschild")
    B, D, H = 0.35, 0.015, 0.50
    m.quader((0.0, -D, 0.0), (B, 0.0, H), weiss, fase=0.003)
    # Drehriegel rechts
    m.zyl((B - 0.03, -D, H / 2), (B - 0.03, -D - 0.008, H / 2), 0.011, 8, knopf, deckel=(False, True))
    m.quader((B - 0.033, -D - 0.011, H / 2 - 0.009), (B - 0.027, -D - 0.008, H / 2 + 0.009), knopf, ohne="+y")
    # Warnaufkleber oben in der Mitte
    m.rf("-y", -D - 0.001, (B / 2 - 0.025, B / 2 + 0.025), (H - 0.09, H - 0.045), schild)
