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

FL_PROF = [(-0.02, -0.004), (-0.02, -0.051), (-0.016, -0.055), (0.016, -0.055), (0.02, -0.051), (0.02, -0.004)]
LEISTE = [(0.0, -0.02), (-0.012, -0.02), (-0.012, -0.004)]          # Glasleiste innen am Flügelrand


def _fenstergriff(m, x, z, y_vorne, mat):
    """Fenstergriff: Rosette auf dem Flügelrahmen, Hebel nach vorn und dann nach unten (zu)."""
    m.quader((x - 0.014, y_vorne - 0.011, z - 0.036), (x + 0.014, y_vorne, z + 0.036), mat, fase=0.004,
             kanten="-y", ohne="+y")
    yh = y_vorne - 0.03
    m.sweep([(x, y_vorne - 0.011, z), (x, yh, z), (x, yh - 0.004, z - 0.11)],
            rund_rechteck(-0.007, -0.009, 0.007, 0.009, 0.004, seg=1), mat, normale=(1, 0, 0),
            deckel=(False, True), glatt=50)


def _fensterbank(m, halb, tiefe, z_oben, mat, dicke=0.05):
    m.sweep([(-halb, 0, 0), (halb, 0, 0)],
            [(0.0, z_oben), (-tiefe + 0.005, z_oben), (-tiefe, z_oben - 0.005), (-tiefe, z_oben - dicke + 0.005),
             (-tiefe + 0.005, z_oben - dicke), (0.0, z_oben - dicke)], mat, normale=(0, 0, 1), offen=True)


@modell("fenster")
def fenster(m):
    glas = material("glas", "glasblau", "scheibe")
    rahmen = material("lack", "reinweiss")
    dicht = material("plastik", "grau")
    griff = material("metall", "alu")

    # Glasfläche genau X −0,60 … +0,60, Z 0,90 … 2,15 auf Y = 0, UV 0–1 (ein Rechteck)
    m.rf("-y", 0.0, (-0.60, 0.60), (0.90, 2.15), glas)

    # Blendrahmen 6 cm breit außen um das Glas, ragt 6 cm in den Raum; unten steht er auf der Fensterbank
    prof = profil_vorne(0.06, 0.06, 0.005)
    m.sweep([(-0.63, 0, 0.90), (-0.63, 0, 2.18), (0.63, 0, 2.18), (0.63, 0, 0.90)], prof, rahmen,
            normale=Y_ACHSE, offen=True, deckel=(False, False))
    # Mittelpfosten 6 cm bei X = 0
    m.sweep([(0, 0, 0.90), (0, 0, 2.15)], prof, rahmen, normale=Y_ACHSE, offen=True, deckel=(False, False))

    # Zwei Flügel mit 4 cm Flügelrahmen, 5 mm hinter der Vorderkante des Blendrahmens
    for sx in (-1, 1):
        with m.trafo(S(sx, 1, 1)):
            m.sweep(rechteck_pfad(0.05, 0.92, 0.58, 2.13), FL_PROF, rahmen, normale=Y_ACHSE, zu=True, offen=True)
            m.sweep(rechteck_pfad(0.07, 0.94, 0.56, 2.11), LEISTE, dicht, normale=Y_ACHSE, zu=True, offen=True)
            # Griff am Flügelrahmen neben dem Mittelpfosten, Hebel zeigt nach unten (zu)
            _fenstergriff(m, 0.05, 1.50, -0.055, griff)
            # Bandabdeckungen auf der Scharnierseite
            for z in (0.985, 2.065):
                m.quader((0.586, -0.066, z - 0.032), (0.598, -0.055, z + 0.032), dicht, fase=0.003,
                         kanten="-y", ohne="+y")

    # Fensterbank innen, Z 0,85 … 0,90, 20 cm tief, weiß, Vorderkanten gefast
    _fensterbank(m, 0.70, 0.20, 0.90, rahmen)


@modell("fenster_klein")
def fenster_klein(m):
    glas = material("glas", "glasblau", "scheibe")
    rahmen = material("lack", "reinweiss")
    dicht = material("plastik", "grau")
    griff = material("metall", "alu")
    # Glasfläche genau X −0,30 … +0,30, Z 1,40 … 2,00
    m.rf("-y", 0.0, (-0.30, 0.30), (1.40, 2.00), glas)
    # Rahmen 5 cm außen um das Glas (unten die Fensterbank)
    prof = profil_vorne(0.05, 0.05, 0.004)
    m.sweep([(-0.325, 0, 1.40), (-0.325, 0, 2.025), (0.325, 0, 2.025), (0.325, 0, 1.40)], prof, rahmen,
            normale=Y_ACHSE, offen=True, deckel=(False, False))
    # Ein Flügel (Scharnier links), Griff rechts in der Mitte
    fl = [(-0.02, -0.004), (-0.02, -0.042), (-0.016, -0.046), (0.016, -0.046), (0.02, -0.042), (0.02, -0.004)]
    m.sweep(rechteck_pfad(-0.28, 1.42, 0.28, 1.98), fl, rahmen, normale=Y_ACHSE, zu=True, offen=True)
    m.sweep(rechteck_pfad(-0.26, 1.44, 0.26, 1.96), LEISTE, dicht, normale=Y_ACHSE, zu=True, offen=True)
    _fenstergriff(m, 0.28, 1.70, -0.046, griff)
    for z in (1.47, 1.93):
        m.quader((-0.298, -0.056, z - 0.028), (-0.287, -0.046, z + 0.028), dicht, fase=0.003, kanten="-y",
                 ohne="+y")
    # schmale Fensterbank, Z 1,36 … 1,40, 12 cm tief
    _fensterbank(m, 0.38, 0.12, 1.40, rahmen, dicke=0.04)


@modell("vorhang")
def vorhang(m):
    stoff = material("stoff", "#8a4c45", "vorhang_altrot")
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
    weiss = material("metall", "reinweiss")
    gitter = material("plastik", "#9b978f", "heizgitter")
    kopf = material("plastik", "weiss")
    ventil = material("chrom", "chrom")
    # Kompaktheizkörper Z 0,15 … 0,75, X −0,45 … +0,37; Vorderseite mit flachen Feldern und schmalen Sicken
    x0, x1, yv, yh = -0.45, 0.37, -0.10, -0.035
    n = 16
    teil = (x1 - x0 - 0.008) / n
    prof = [(x0, yh), (x0, yv + 0.004), (x0 + 0.004, yv)]
    for i in range(1, n):
        b = x0 + 0.004 + i * teil
        prof += [(b - 0.006, yv), (b, yv + 0.005), (b + 0.006, yv)]
    prof += [(x1 - 0.004, yv), (x1, yv + 0.004), (x1, yh)]
    m.sweep([(0, 0, 0.15), (0, 0, 0.745)], prof, weiss, normale=Y_ACHSE, offen=True, deckel=(True, False))
    # Abdeckung oben mit Lüftungsgitter
    m.quader((x0, yv, 0.745), (x1, yh, 0.75), weiss, fase=0.002, kanten="+z", ohne="+y")
    m.rf("+z", 0.751, (x0 + 0.02, x1 - 0.02), (yv + 0.012, yh - 0.008), gitter)
    # zweite Platte hinten (sichtbar von oben und von der Seite)
    m.quader((x0 + 0.01, yh, 0.17), (x1 - 0.01, -0.012, 0.73), weiss, ohne="+y -z")
    # Wandhalter
    for x in (x0 + 0.08, x1 - 0.08):
        m.quader((x - 0.015, -0.012, 0.68), (x + 0.015, 0.0, 0.71), gitter, ohne="+y")
    # Thermostatventil oben rechts, Kopf zeigt zur Seite (+X)
    yc, zc = -0.067, 0.69
    m.zyl((x1, yc, zc), (x1 + 0.03, yc, zc), 0.011, 8, ventil, deckel=(False, False))
    m.dreh([(0.024, 0.0), (0.026, 0.008), (0.026, 0.05), (0.022, 0.058), (0.0, 0.06)], 10, kopf,
           M=T(x1 + 0.02, yc, zc) @ R(90, "Y"), glatt=40, w0=0.0)
    # Entlüftungsventil oben links
    m.zyl((x0 + 0.03, yc, 0.75), (x0 + 0.03, yc, 0.757), 0.004, 6, ventil, deckel=(False, True))
    # Anschluss unten rechts in die Wand
    m.zyl((x1 - 0.05, yh, 0.18), (x1 - 0.05, 0.0, 0.18), 0.009, 8, ventil, deckel=(False, False))


# ------------------------------------------------------------------------------
# Türzargen
# ------------------------------------------------------------------------------


def _zarge(m, halb, hoehe, mat, dicht):
    """Zarge für eine Öffnung von 2·halb × hoehe: 6 cm breiter Block durch die ganze Tiefe (Y ±0,07),
    davon 2 cm als Futter in der Öffnung, dazu ein Anschlag auf der +Y-Seite."""
    f = 0.004
    xm = halb + 0.01                      # Mitte des 6-cm-Profils: 2 cm innen, 4 cm über der Wand
    zm = hoehe + 0.01
    pfad = [(-xm, 0, 0), (-xm, 0, zm), (xm, 0, zm), (xm, 0, 0)]
    # Profil: px > 0 zeigt in den Durchgang, py = Y
    prof = [(-0.03, -0.07 + f), (-0.03 + f, -0.07), (0.03 - f, -0.07), (0.03, -0.07 + f),
            (0.03, 0.07 - f), (0.03 - f, 0.07), (-0.03 + f, 0.07), (-0.03, 0.07 - f)]
    m.sweep(pfad, prof, mat, normale=Y_ACHSE, deckel=(False, False))
    # Anschlag mit Dichtung: 1,2 cm in den Durchgang, Y +0,02 … +0,035 (Türen öffnen nach −Y);
    # die Kante am Futter (letzte, offen) wird nicht gebaut
    anschlag = [(0.03, 0.02), (0.042, 0.02), (0.042, 0.035), (0.03, 0.035)]
    m.sweep(pfad, anschlag, mat, normale=Y_ACHSE, deckel=(False, False), offen=True, mats=[dicht, mat, mat, mat])


@modell("tuer_zarge")
def tuer_zarge(m):
    holz = material("holz", "#ebe5d8", "tuerweiss")
    dicht = material("plastik", "grau")
    _zarge(m, 0.45, 2.05, holz, dicht)
    # Türblätter: Drehachse an der linken Futterkante, 5 mm Bodenluft, Rückseite am Anschlag (Y = +0,02)
    m.punkt("zimmertuer_blatt", (-0.43, 0.0, 0.005))
    m.punkt("kellertuer_blatt", (-0.43, 0.0, 0.005))
    m.punkt("hintertuer_blatt", (-0.43, -0.005, 0.005))


@modell("haustuer_zarge")
def haustuer_zarge(m):
    holz = material("holz", "#ebe5d8", "tuerweiss")
    dicht = material("plastik", "grau")
    _zarge(m, 0.50, 2.10, holz, dicht)
    m.punkt("haustuer_blatt", (-0.48, -0.01, 0.005))


# ------------------------------------------------------------------------------
# Türblätter
# ------------------------------------------------------------------------------


def _baender(m, mat, zs=(0.25, 1.75), seg=6):
    """Türbänder: Rollen auf der Drehachse (X = 0, Y = 0)."""
    for z in zs:
        m.zyl((0, 0, z), (0, 0, z + 0.10), 0.008, seg, mat)


def _druecker(m, x, z, d, r, mat):
    """Drücker vor der Fläche Y = −d: 5 cm nach vorn, dann 12,5 cm zur Scharnierseite (−X)."""
    m.sweep([(x, -d - 0.006, z), (x, -d - 0.055, z), (x - 0.125, -d - 0.057, z - 0.004)], kreis(r, 8), mat,
            deckel=(False, True), glatt=50, start_oben=(0, 0, 1))


@modell("zimmertuer_blatt")
def zimmertuer_blatt(m):
    holz = material("holz", "#ebe5d8", "tuerweiss")
    griff = material("chrom", "edelstahl")
    loch = material("plastik", "schwarz")
    B, D, H = 0.86, 0.02, 2.02
    m.quader((0.0, -D, 0.0), (B, D, H), holz, fase=0.004)
    x, z = B - 0.06, 1.05
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            # Rosette, Drücker, Schlüsselrosette mit Bartschlüsselloch
            m.zyl((x, -D, z), (x, -D - 0.009, z), 0.025, 8, griff, deckel=(False, True), w0=0.0)
            _druecker(m, x, z, D, 0.0085, griff)
            zs = z - 0.095
            m.zyl((x, -D, zs), (x, -D - 0.008, zs), 0.021, 8, griff, deckel=(False, True), w0=0.0)
            m.rf("-y", -D - 0.009, (x - 0.004, x + 0.004), (zs - 0.009, zs + 0.006), loch)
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
    griff = material("chrom", "edelstahl")
    loch = material("plastik", "schwarz")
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
    lack = material("lack", "tannengruen", "haustuer_gruen")
    glas = material("glas", "glasblau", "scheibe")
    griff = material("chrom", "edelstahl")
    loch = material("plastik", "schwarz")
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
    # innen ein Drücker, außen ein fester Knauf
    _druecker(m, x, z, D, 0.009, griff)
    m.dreh([(0.011, 0.0), (0.011, 0.024), (0.027, 0.038), (0.027, 0.05), (0.0, 0.056)], 8, griff,
           M=T(x, D + 0.004, z) @ R(-90, "X"), glatt=55, w0=0.0)
    _baender(m, griff, zs=(0.25, 1.80))


# ------------------------------------------------------------------------------
# Geländer
# ------------------------------------------------------------------------------


@modell("gelaender_gerade")
def gelaender_gerade(m):
    holz = material("holz", "eiche")
    # Handlauf 6 × 4 cm (Oberkante 0,95), Untergurt auf dem Boden, Stäbe alle 12,5 cm: lückenlos anreihbar
    m.sweep([(-0.50, 0, 0.93), (0.50, 0, 0.93)], rund_rechteck(-0.03, -0.02, 0.03, 0.02, 0.012, seg=2), holz,
            normale=(0, 0, 1), glatt=40)
    m.sweep([(-0.50, 0, 0.0), (0.50, 0, 0.0)], rechteck(-0.025, 0.0, 0.025, 0.05, 0.004), holz,
            normale=(0, 0, 1))
    for k in range(8):
        x = -0.4375 + 0.125 * k
        m.stab((x, 0, 0.05), (x, 0, 0.91), 0.024, 0.024, holz, fase=0.004, normale=(0, 1, 0), deckel=(False, False))


@modell("gelaender_treppe")
def gelaender_treppe(m):
    holz = material("holz", "eiche")
    st = 0.72                                   # Steigung auf 1,00 m (4 Stufen à 18 × 25 cm)
    al = math.atan(st)
    ca = math.cos(al)
    hl, hu = 0.04, 0.05                          # Höhe Handlauf / Untergurt (senkrecht zur Steigung)

    def linie(x):                                 # Treppenlinie: Z 0 bei X −0,50, steigt um genau 0,72
        return st * (x + 0.5)

    senk = (1, 0, 0)
    # Handlauf: Oberkante 0,90 senkrecht über der Treppenlinie, Enden senkrecht abgeschnitten (anreihbar)
    za = lambda x: linie(x) + 0.90 - (hl / 2) / ca  # noqa: E731
    m.sweep([(-0.50, 0, za(-0.50)), (0.50, 0, za(0.50))], rund_rechteck(-0.02, -0.03, 0.02, 0.03, 0.012, seg=2), holz,
            normale=(0, 1, 0), glatt=40, schnitt=(senk, senk))
    # Untergurt: Unterkante auf der Treppenlinie
    zu = lambda x: linie(x) + (hu / 2) / ca  # noqa: E731
    m.sweep([(-0.50, 0, zu(-0.50)), (0.50, 0, zu(0.50))], rechteck(-0.025, -hu / 2, 0.025, hu / 2, 0.004), holz,
            normale=(0, 1, 0), schnitt=(senk, senk))
    # senkrechte Stäbe, zwei pro Stufe, Enden parallel zu Handlauf und Untergurt
    schraeg = (-math.sin(al), 0, ca)
    for k in range(8):
        x = -0.4375 + 0.125 * k
        unten = linie(x) + hu / ca
        oben = linie(x) + 0.90 - hl / ca
        m.stab((x, 0, unten), (x, 0, oben), 0.024, 0.024, holz, fase=0.004, normale=(0, 1, 0),
               deckel=(False, False), schnitt=(schraeg, schraeg))


# ------------------------------------------------------------------------------
# Licht und Elektrik
# ------------------------------------------------------------------------------


@modell("deckenlampe")
def deckenlampe(m):
    ring_ = material("metall", "reinweiss")
    schirm = material("leuchtend", "#f1ebdd", "opal", emit=0)
    # Drehkörper mit 12 Segmenten: Metallring an der Decke, darunter die flache Opalglas-Kuppel
    prof = [(0.20, 2.50), (0.20, 2.483), (0.188, 2.478), (0.185, 2.468), (0.16, 2.42), (0.10, 2.39), (0.0, 2.38)]
    m.dreh(prof, 12, ring_, w0=0.0, glatt=50, mats=[ring_, ring_, schirm, schirm, schirm, schirm])


@modell("kellerlampe")
def kellerlampe(m):
    weiss = material("plastik", "weiss")
    bakelit = material("plastik", "#2a2522", "bakelit")
    birne = material("leuchtend", "#f4e6c6", "gluehbirne", emit=0)
    # Deckendose, 30 cm Kabel, Fassung, Glühbirne
    m.dreh([(0.035, 2.50), (0.031, 2.472), (0.0, 2.466)], 8, weiss, w0=0.0, glatt=45)
    m.zyl((0, 0, 2.466), (0, 0, 2.166), 0.003, 6, bakelit, deckel=(False, False))
    m.dreh([(0.004, 2.166), (0.017, 2.157), (0.017, 2.114)], 8, bakelit, w0=0.0, glatt=45)
    m.dreh([(0.017, 2.114), (0.0125, 2.098), (0.03, 2.066), (0.027, 2.036), (0.013, 2.021), (0.0, 2.018)], 8, birne,
           w0=0.0, glatt=60, mats=[bakelit, birne, birne, birne, birne])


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
    weiss = material("plastik", "reinweiss")
    wippe = material("plastik", "#f6f4ef", "wippe")
    z0 = 1.05
    m.quader((-0.04, -0.006, z0), (0.04, 0.0, z0 + 0.08), weiss, fase=0.003, kanten="-y", ohne="+y")
    m.quader((-0.028, -0.01, z0 + 0.012), (0.028, -0.006, z0 + 0.068), wippe, fase=0.002, kanten="-y", ohne="+y")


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
    # Abdeckung 3 cm hinter der Vorderkante, darauf zwei Reihen Leitungsschutzschalter
    ya = yv + 0.03
    m.rf("-y", ya, (x0 + w, x1 - w), (z0 + w, z1 - w), abdeck)
    hoehe, bm = 0.09, 0.018
    mx0, mx1 = -0.135, 0.135
    for r, zr in enumerate((1.43, 1.64)):
        m.quader((mx0, ya - 0.018, zr - hoehe / 2), (mx1, ya, zr + hoehe / 2), modul, ohne="+y")
        n = 10 if r == 0 else 9
        start = mx0 + 0.01
        for i in range(n):
            xm = start + i * bm + bm / 2
            an = (i * 7 + r * 3) % 5 != 0                       # ein paar Schalter stehen unten
            zh = zr + (0.008 if an else -0.008)
            m.quader((xm - 0.005, ya - 0.026, zh - 0.006), (xm + 0.005, ya - 0.018, zh + 0.006), hebel, ohne="+y")
        if r == 1:
            # FI-Schutzschalter: breiter Hebel und gelbe Prüftaste
            xf = start + n * bm + 0.018
            m.quader((xf - 0.012, ya - 0.026, zr - 0.004), (xf + 0.012, ya - 0.018, zr + 0.012), hebel, ohne="+y")
            m.quader((xf - 0.004, ya - 0.022, zr - 0.032), (xf + 0.004, ya - 0.018, zr - 0.024), gelb, ohne="+y")
        # Beschriftungsstreifen über der Reihe
        m.rf("-y", ya - 0.001, (mx0, mx1), (zr + hoehe / 2 + 0.006, zr + hoehe / 2 + 0.024), schild)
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
