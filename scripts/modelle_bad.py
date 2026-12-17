# -*- coding: utf-8 -*-
"""
Sturmfrei – Bad.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).
"""
import math

from bau import R, T, material, modell, ring


def schale(m, ringe, mat, deckel_oben=False, wand=False, glatt=45):
    """Ringe (von oben gesehen gegen den Uhrzeigersinn, gleich viele Punkte oder 1 Punkt als Spitze) der Reihe
    nach verbinden. Liegt der nächste Ring höher, zeigen die Flächen nach außen; geht er nach innen oder unten
    (Becken), zeigen sie ins Becken. deckel_oben: letzten Ring als Fläche nach oben schließen.
    wand: Vierecke, die ganz auf der Wandebene Y = 0 liegen, weglassen."""
    punkte, start = [], []
    for r in ringe:
        start.append(len(punkte))
        punkte += [tuple(p) for p in r]
    flaechen = []
    for k in range(len(ringe) - 1):
        a, b = ringe[k], ringe[k + 1]
        sa, sb = start[k], start[k + 1]
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            if len(b) == 1:
                flaechen.append([sa + i, sa + j, sb])
                continue
            q = [sa + i, sa + j, sb + j, sb + i]
            if wand and all(punkte[x][1] > -0.0005 for x in q):
                continue
            flaechen.append(q)
    if deckel_oben:
        flaechen.append([start[-1] + i for i in range(len(ringe[-1]))])
    m.netz(punkte, flaechen, mat, glatt=glatt)


def oval(cx, cy, rx, ry_v, ry_h, z, n=20):
    """Ovaler Ring, von oben gegen den Uhrzeigersinn, beginnt vorne (−Y); vorne Halbachse ry_v, hinten ry_h."""
    pts = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        s = math.sin(a)
        pts.append((cx + rx * math.cos(a), cy + (ry_v if s < 0 else ry_h) * s, z))
    return pts


def rosette(m, x, z, mat, r=0.02):
    """Runde Wandrosette (7 mm tief) mit Mittelpunkt bei (x, 0, z)."""
    m.dreh([(r, 0.0), (r, 0.004), (r * 0.7, 0.007), (0.0, 0.007)], 10, mat, M=T(x, 0, z) @ R(90, "X"))


# ------------------------------------------------------------------------------
# Toilette
# ------------------------------------------------------------------------------


@modell("toilette")
def toilette(m):
    keramik = material("keramik", "reinweiss")
    sitz = material("plastik", "reinweiss")
    chrom = material("chrom", "chrom")
    # Becken vom Fuß bis zum Rand (Z 0,385), oben geschlossen – Sitz und Deckel liegen darauf
    schale(m, [oval(0, -0.31, 0.115, 0.16, 0.13, 0.0), oval(0, -0.31, 0.105, 0.155, 0.12, 0.16),
               oval(0, -0.37, 0.16, 0.235, 0.20, 0.29), oval(0, -0.385, 0.182, 0.26, 0.235, 0.355),
               oval(0, -0.385, 0.178, 0.255, 0.23, 0.385)], keramik, deckel_oben=True, glatt=50)
    schale(m, [oval(0, -0.39, 0.176, 0.25, 0.213, 0.388), oval(0, -0.39, 0.18, 0.255, 0.215, 0.402)], sitz,
           deckel_oben=True)
    schale(m, [oval(0, -0.392, 0.188, 0.262, 0.215, 0.404), oval(0, -0.392, 0.19, 0.262, 0.215, 0.416),
               oval(0, -0.392, 0.178, 0.25, 0.203, 0.425)], sitz, deckel_oben=True, glatt=50)
    for sx in (-1, 1):
        m.quader((sx * 0.07 - 0.014, -0.19, 0.39), (sx * 0.07 + 0.014, -0.176, 0.412), chrom, fase=0.002)
    # Spülkasten an der Wand mit aufgesetztem Deckel und Drücker
    m.quader((-0.18, -0.17, 0.39), (0.18, 0.0, 0.765), keramik, fase=0.008, ohne="+y")
    m.quader((-0.185, -0.175, 0.765), (0.185, 0.0, 0.80), keramik, fase=0.006, ohne="+y")
    m.dreh([(0.028, 0.0), (0.028, 0.004), (0.022, 0.007), (0.0, 0.007)], 12, chrom, M=T(0, -0.0875, 0.80))


# ------------------------------------------------------------------------------
# Waschbecken mit Unterschrank
# ------------------------------------------------------------------------------

# Umriss der Waschtischplatte von oben, gegen den Uhrzeigersinn ab vorne Mitte: vorne runde Ecken, hinten an der Wand
_UMRISS = [(0.0, -0.45), (0.08, -0.45), (0.16, -0.45), (0.24, -0.45), (0.27, -0.442), (0.292, -0.42), (0.30, -0.39),
           (0.30, -0.26), (0.30, -0.13), (0.30, 0.0), (0.15, 0.0), (0.0, 0.0), (-0.15, 0.0), (-0.30, 0.0),
           (-0.30, -0.13), (-0.30, -0.26), (-0.30, -0.39), (-0.292, -0.42), (-0.27, -0.442), (-0.24, -0.45),
           (-0.16, -0.45), (-0.08, -0.45)]


@modell("waschbecken")
def waschbecken(m):
    keramik = material("keramik", "reinweiss")
    holz = material("holz", "eiche")
    sockel = material("plastik", "dunkelgrau")
    chrom = material("chrom", "chrom")
    cy = -0.235                                   # Mitte des Beckens

    def becken_ring(rx, ry, z):
        out = []
        for x, y in _UMRISS:
            a = math.atan2(y - cy, x)
            out.append((rx * math.cos(a), cy + ry * math.sin(a), z))
        return out

    def eingerueckt(e, z):
        out = []
        for x, y in _UMRISS:
            dx, dy = -x, cy - y
            d = math.hypot(dx, dy)
            out.append((x + dx / d * e, y + dy / d * e, z))
        return out

    # Keramik: Schürze, gerundete Oberkante, Platte (Beckenrand Z 0,85), Becken bis zum Abfluss
    schale(m, [[(x, y, 0.72) for x, y in _UMRISS], [(x, y, 0.844) for x, y in _UMRISS], eingerueckt(0.006, 0.85),
               becken_ring(0.21, 0.15, 0.85), becken_ring(0.205, 0.146, 0.835), becken_ring(0.18, 0.125, 0.79),
               becken_ring(0.11, 0.075, 0.76), becken_ring(0.05, 0.035, 0.75), [(0.0, cy, 0.75)]],
           keramik, wand=True, glatt=50)
    m.dreh([(0.022, 0.0), (0.0, 0.0)], 10, chrom, M=T(0, cy, 0.752))
    # Einhebelmischer hinter dem Becken
    m.zyl((0, -0.06, 0.85), (0, -0.06, 0.95), 0.022, 10, chrom, deckel=(False, True))
    m.rohr([(0, -0.07, 0.935), (0, -0.11, 0.935), (0, -0.15, 0.925), (0, -0.165, 0.905)], 0.011, 8, chrom,
           deckel=(False, True))
    m.stab((0, -0.055, 0.955), (0, -0.008, 0.982), 0.014, 0.008, chrom)
    # Unterschrank auf dunklem Sockel, zwei Türen mit Stangengriffen
    m.quader((-0.26, -0.39, 0.0), (0.26, 0.0, 0.06), sockel, ohne="+y -z +z")
    m.quader((-0.28, -0.41, 0.06), (0.28, 0.0, 0.72), holz, ohne="+y -z")
    for x0, x1 in ((-0.278, -0.002), (0.002, 0.278)):
        m.quader((x0, -0.428, 0.064), (x1, -0.41, 0.716), holz, fase=0.003, kanten="-y", ohne="+y")
        xg = x1 - 0.03 if x0 < 0 else x0 + 0.03
        m.zyl((xg, -0.446, 0.52), (xg, -0.446, 0.66), 0.006, 8, chrom)
        for z in (0.54, 0.64):
            m.zyl((xg, -0.428, z), (xg, -0.444, z), 0.004, 6, chrom, deckel=(False, False))


# ------------------------------------------------------------------------------
# Spiegelschrank
# ------------------------------------------------------------------------------


@modell("spiegelschrank")
def spiegelschrank(m):
    korpus = material("lack", "reinweiss")
    spiegel = material("spiegel", "#c9ccce", "spiegelglas")
    kante = material("plastik", "#a9b7b0", "spiegelkante", rau=0.2)
    led = material("leuchtend", "#f3efe6", "spiegel_led", emit=0)
    tiegel = material("keramik", "weiss")
    flakon = material("glas", "#b7c3bf", "flakon", alpha=0.5)
    chrom = material("metall", "chrom")
    z0, z1, TI, w = 1.15, 1.85, 0.13, 0.016
    zn = 1.29                                     # unten eine offene Ablage bis hier, darüber die Spiegeltüren
    # Korpus: Seiten, Deckel, Boden, Zwischenboden über der Ablage, Rückwand der Ablage
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.30, sx * (0.30 - w)))
        m.quader((xa, -TI, z0), (xb, 0.0, z1), korpus, fase=0.002, kanten="-y", ohne="+y")
    m.quader((-0.30 + w, -TI, z1 - w), (0.30 - w, 0.0, z1), korpus, fase=0.002, kanten="-y&+z", ohne="+y -x +x")
    m.quader((-0.30 + w, -TI, z0), (0.30 - w, 0.0, z0 + w), korpus, fase=0.002, kanten="-y&+z -y&-z",
             ohne="+y -x +x")
    m.quader((-0.30 + w, -TI, zn - w), (0.30 - w, 0.0, zn), korpus, ohne="+y -x +x +z")
    m.rf("-y", -0.004, (-0.30 + w, 0.30 - w), (z0 + w, zn - w), korpus)
    # LED-Leiste unter dem Zwischenboden (leuchtet, wenn das Spiel sie einschaltet)
    m.rf("-z", zn - w - 0.0012, (-0.27, 0.27), (-TI + 0.008, -TI + 0.022), led)
    # zwei Spiegeltüren: weißer Träger, davor 4 mm Spiegelglas mit polierter, leicht gefaster Kante
    for xa, xb in ((-0.2985, -0.0015), (0.0015, 0.2985)):
        za, zb = zn + 0.002, z1 - 0.002
        m.quader((xa + 0.001, -0.146, za + 0.001), (xb - 0.001, -TI, zb - 0.001), korpus, fase=0.0, ohne="+y -y")
        f = 0.001
        m.rf("-y", -0.15, (xa + f, xb - f), (za + f, zb - f), spiegel)
        vorn = [(xa + f, -0.15, za + f), (xb - f, -0.15, za + f), (xb - f, -0.15, zb - f), (xa + f, -0.15, zb - f)]
        hinten = [(xa, -0.149, za), (xb, -0.149, za), (xb, -0.149, zb), (xa, -0.149, zb)]
        mitte = ((xa + xb) / 2, -0.15, (za + zb) / 2)
        for i in range(4):
            j = (i + 1) % 4
            aussen = tuple(((vorn[i][k] + vorn[j][k]) / 2 - mitte[k]) for k in range(3))
            m.poly([vorn[i], vorn[j], hinten[j], hinten[i]], kante, (aussen[0], -0.5, aussen[2]))
        m.rf("-z", za, (xa, xb), (-0.149, -0.146), kante)
        m.rf("+z", zb, (xa, xb), (-0.149, -0.146), kante)
        m.rf("-x", xa, (-0.149, -0.146), (za, zb), kante)
        m.rf("+x", xb, (-0.149, -0.146), (za, zb), kante)
    # in der Ablage: Cremetiegel und ein Flakon mit Chromdeckel
    zb_ = z0 + w
    m.dreh([(0.028, 0.0), (0.030, 0.004), (0.030, 0.026), (0.029, 0.028)], 24, tiegel, M=T(-0.17, -0.065, zb_),
           roh=True, glatt=45)
    m.dreh([(0.0305, 0.028), (0.0305, 0.040), (0.029, 0.044), (0.0, 0.045)], 24, chrom, M=T(-0.17, -0.065, zb_),
           roh=True, glatt=45)
    m.quader((0.10, -0.08, zb_), (0.145, -0.055, zb_ + 0.065), flakon, fase=0.003)
    m.zyl((0.1225, -0.0675, zb_ + 0.065), (0.1225, -0.0675, zb_ + 0.085), 0.009, 16, chrom, deckel=(False, True),
          roh=True)


# ------------------------------------------------------------------------------
# Badewanne
# ------------------------------------------------------------------------------


@modell("badewanne")
def badewanne(m):
    keramik = material("keramik", "reinweiss")
    chrom = material("chrom", "chrom")
    S = 4

    def aussen(e, z):
        return ring(-0.375 + e, -0.85 + e, 0.375 - e, 0.85 - e, 0.08 - e, z, seg=S)

    # Wanne mit Schürze: außen, Rand (Z 0,58), innen mit schräger Rückenlehne am Kopfende (−Y), flacher Boden
    schale(m, [aussen(0.0, 0.0), aussen(0.0, 0.568), aussen(0.008, 0.58),
               ring(-0.315, -0.79, 0.315, 0.72, 0.22, 0.58, seg=S), ring(-0.307, -0.782, 0.307, 0.712, 0.214, 0.566, seg=S),
               ring(-0.29, -0.70, 0.29, 0.70, 0.20, 0.40, seg=S), ring(-0.255, -0.60, 0.255, 0.655, 0.17, 0.25, seg=S),
               ring(-0.24, -0.55, 0.24, 0.62, 0.15, 0.20, seg=S)], keramik, deckel_oben=True, glatt=50)
    # Abfluss und Überlauf am Fußende
    m.dreh([(0.03, 0.0), (0.0, 0.0)], 10, chrom, M=T(0, 0.50, 0.202))
    m.dreh([(0.028, 0.0), (0.028, 0.004), (0.0, 0.006)], 10, chrom, M=T(0, 0.703, 0.47) @ R(90, "X"))
    # Wannenrand-Armatur am Fußende: Auslauf, zwei Griffe, Handbrause in der Halterung
    y = 0.785
    m.zyl((0, y, 0.58), (0, y, 0.60), 0.024, 10, chrom, deckel=(False, True))
    m.rohr([(0, y, 0.59), (0, y, 0.635), (0, y - 0.02, 0.66), (0, y - 0.05, 0.665), (0, y - 0.085, 0.652)], 0.013, 8,
           chrom, deckel=(False, True))
    for sx in (-1, 1):
        x = sx * 0.11
        m.zyl((x, y, 0.58), (x, y, 0.60), 0.02, 10, chrom, deckel=(False, True))
        m.stab((x, y, 0.605), (x, y - 0.05, 0.61), 0.012, 0.008, chrom)
    m.zyl((0.22, y, 0.58), (0.22, y, 0.595), 0.02, 10, chrom, deckel=(False, True))
    m.zyl((0.22, y, 0.595), (0.22, y, 0.67), 0.013, 8, chrom, r1=0.016, deckel=(False, False))
    m.dreh([(0.016, 0.0), (0.034, 0.012), (0.036, 0.02), (0.0, 0.022)], 10, chrom, M=T(0.22, y, 0.67))


# ------------------------------------------------------------------------------
# Duschvorhang und Handtuchhalter
# ------------------------------------------------------------------------------


@modell("duschvorhang")
def duschvorhang(m):
    stoff = material("stoff", "#a3b7bb", "duschvorhang")
    saum = material("stoff", "reinweiss")
    chrom = material("chrom", "chrom")
    zs, rs, ys = 1.98, 0.012, -0.022            # Stange: Oberkante der Ringe genau bei Z 2,00
    m.zyl((-0.85, ys, zs), (0.85, ys, zs), rs, 8, chrom)
    for sx in (-1, 1):
        x = sx * 0.83
        rosette(m, x, zs, chrom)
        m.zyl((x, -0.007, zs), (x, ys, zs), 0.008, 8, chrom, deckel=(False, False))
    # Vorhang: zugezogen, 10 Wellen über die Breite, oben ein heller Saum
    x0, x1, nw, pro = -0.84, 0.84, 10, 6
    nx = nw * pro
    lam = (x1 - x0) / nw
    zeilen = [1.968, 1.92, 1.00, 0.10]

    def amp(z):                                  # unten etwas stärker gewellt; vorne bis Y −0,040
        return 0.016 + 0.005 * (zeilen[0] - z) / (zeilen[0] - zeilen[-1])

    punkte = [(x0 + (x1 - x0) * i / nx, -0.022 + amp(z) * math.sin(2 * math.pi * i / pro), z)
              for z in zeilen for i in range(nx + 1)]
    k = lambda i, j: j * (nx + 1) + i  # noqa: E731
    flaechen, mats = [], []
    for j in range(len(zeilen) - 1):
        for i in range(nx):
            flaechen.append([k(i, j), k(i, j + 1), k(i + 1, j + 1), k(i + 1, j)])
            mats.append(saum if j == 0 else stoff)
    m.netz(punkte, flaechen, mats, glatt=70)
    # Ringe um die Stange, je einer pro Welle
    for w in range(nw + 1):
        x = x0 + w * lam
        pfad = [(x, ys + 0.0155 * math.sin(2 * math.pi * s / 6), zs + 0.0155 * math.cos(2 * math.pi * s / 6))
                for s in range(6)]
        m.rohr(pfad, 0.0025, 3, chrom, zu=True, normale=(1, 0, 0))


@modell("handtuchhalter")
def handtuchhalter(m):
    chrom = material("chrom", "chrom")
    tuch = material("stoff", "#8f6e5f", "handtuch")
    streifen = material("stoff", "creme")
    yc, zc, rb = -0.075, 1.33, 0.009
    # Stange mit zwei Wandhaltern
    m.zyl((-0.30, yc, zc), (0.30, yc, zc), rb, 8, chrom)
    for sx in (-1, 1):
        x = sx * 0.27
        rosette(m, x, zc, chrom)
        m.zyl((x, -0.007, zc), (x, yc, zc), 0.0065, 8, chrom, deckel=(False, False))
    # Handtuch über der Stange: Mittellinie des Stoffs im Querschnitt (Y, Z), vorne lang (bis Z 0,90), hinten kurz
    mitte = [(-0.093, 0.90), (-0.0955, 0.93), (-0.0955, 0.96), (-0.096, 1.06), (-0.0945, 1.18), (-0.091, 1.27),
             (-0.0885, 1.31)]
    for w in (180, 135, 90, 45, 0):
        a = math.radians(w)
        mitte.append((yc + 0.0135 * math.cos(a), zc + 0.0135 * math.sin(a)))
    mitte += [(-0.0605, 1.29), (-0.059, 1.18), (-0.058, 1.06), (-0.0575, 1.00)]
    aussen, innen = [], []
    for i, (y, z) in enumerate(mitte):
        ya, za = mitte[max(i - 1, 0)]
        yb, zb = mitte[min(i + 1, len(mitte) - 1)]
        ty, tz = yb - ya, zb - za
        lg = math.hypot(ty, tz)
        ny, nz = -tz / lg, ty / lg                      # links der Laufrichtung = vom Stab weg
        aussen.append((y + 0.003 * ny, z + 0.003 * nz))
        innen.append((y - 0.003 * ny, z - 0.003 * nz))
    profil = aussen + innen[::-1]
    mats = [tuch] * len(profil)
    mats[1] = mats[len(profil) - 3] = streifen          # Webkante vorne unten (Z 0,93 … 0,96), außen und innen
    xe = 0.235
    m.sweep([(-xe, 0, 0), (xe, 0, 0)], profil, tuch, normale=(0, 0, 1), mats=mats, glatt=50, deckel=(False, False))
    # Stirnseiten als Streifen aus Vierecken (die ganze, stark hohle Profilfläche ließe sich nicht sauber teilen)
    punkte, flaechen, fmats = [], [], []
    n = len(aussen)
    for x, sgn in ((-xe, -1), (xe, 1)):
        b0 = len(punkte)
        punkte += [(x, y, z) for y, z in aussen] + [(x, y, z) for y, z in innen]
        for i in range(n - 1):
            q = [b0 + i, b0 + i + 1, b0 + n + i + 1, b0 + n + i]
            p = [punkte[k] for k in q]
            a = sum(p[j][1] * p[(j + 1) % 4][2] - p[(j + 1) % 4][1] * p[j][2] for j in range(4))
            flaechen.append(q if (a > 0) == (sgn > 0) else q[::-1])
            fmats.append(streifen if i == 1 else tuch)
    m.netz(punkte, flaechen, fmats)
