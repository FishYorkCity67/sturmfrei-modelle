# -*- coding: utf-8 -*-
"""
Sturmfrei – Kram (Teil A): Flur, Küche, Wohnzimmer, Dein Zimmer.
Ursprung unten in der Mitte; was an der Wand hängt oder lehnt, liegt mit der Rückseite auf Y = 0.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y).
"""
import math
import random

from mathutils import Matrix, Vector

from bau import R, S, T, V, kreis, material, modell, ring, rund_rechteck


def _bogen(cx, cy, r, w0, w1, n):
    return [(cx + r * math.cos(math.radians(w0 + (w1 - w0) * k / n)),
             cy + r * math.sin(math.radians(w0 + (w1 - w0) * k / n))) for k in range(n + 1)]


# ------------------------------------------------------------------------------
# Schuhe
# ------------------------------------------------------------------------------


def _umriss(L, W, n=16):
    """Schuhumriss (Spitze bei −Y), hinten etwas schmaler, innen etwas gerader."""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        s = math.sin(a)                         # −1 = Spitze, +1 = Ferse
        w = W / 2 * (1.0 - 0.22 * max(0.0, s)) * (1.0 - 0.06 * max(0.0, -s))
        x = w * math.cos(a)
        if x > 0:
            x *= 0.94                           # Innenseite gerader
        pts.append((x, -L / 2 * s))
    return list(reversed(pts))                  # gegen den Uhrzeigersinn (von oben): Flächen zeigen nach außen


def _schuh(m, L, W, h_vorn, h_hinten, sohle_h, ober, sohle, innen, M, schaft=0.0, schnuerung=None, offen=True):
    """Ein Schuh, Spitze bei −Y. M: Lage. schaft: Schafthöhe über der Sohle (Stiefel); schnuerung: Material für
    die Schnürung oder None. offen=False: geschlossene Oberseite (Hausschuh vorn)."""
    um = _umriss(L, W)

    def ring_(s, dy, z_fn, ein=0.0):
        out = []
        for x, y in um:
            xx, yy = x * s, y * s + dy
            out.append((xx, yy, z_fn(yy)))
        return out

    with m.trafo(M):
        # Sohle mit leicht gerundeter Kante
        m.loft([ring_(0.975, 0.0, lambda y: 0.0), ring_(1.0, 0.0, lambda y: sohle_h * 0.35),
                ring_(1.0, 0.0, lambda y: sohle_h)], sohle, deckel=(True, False), glatt=50, auto=False)

        def hoehe(y):
            t = min(1.0, max(0.0, (y / (L / 2) + 1) / 2))
            return h_vorn + (h_hinten - h_vorn) * t ** 1.4

        stufen = [(1.0, 0.0, 0.0), (0.99, 0.0, 0.5), (0.95, 0.004, 0.86), (0.78, 0.02, 1.0)]
        ringe = [ring_(s, dy, (lambda f: (lambda y: sohle_h + f * hoehe(y)))(f)) for s, dy, f in stufen]
        if schaft > 0:
            # Stiefelschaft: Ringe steigen hinten auf, vorn bleibt der Rist
            for s, dy, zz in ((0.62, 0.05, schaft * 0.55), (0.56, 0.06, schaft)):
                ringe.append(ring_(s, dy, (lambda z0: (lambda y: sohle_h + z0))(zz)))
            mats = [ober] * (len(ringe) - 1) + [innen]
            mitte = (0.0, 0.06, sohle_h + schaft - 0.04)
        else:
            mats = [ober] * (len(ringe) - 1) + [innen if offen else ober]
            mitte = (0.0, 0.065 if offen else -0.02, sohle_h + (h_hinten * 0.35 if offen else h_vorn * 1.02))
            if offen:
                ringe.append(ring_(0.5, 0.065, lambda y: sohle_h + hoehe(y) * 0.97))
                mats = [ober] * (len(ringe) - 1) + [innen]
        ringe.append([mitte])
        m.loft(ringe, ober, deckel=(False, False), glatt=60, mats=mats, auto=False)
        if schnuerung is not None:
            for i in range(3 if schaft else 4):
                y = -0.02 - i * 0.018 + (0.04 if schaft else 0.0)
                z = sohle_h + hoehe(y) * 0.97 + 0.004
                m.quader((-0.018, y - 0.003, z - 0.002), (0.018, y + 0.003, z + 0.002), schnuerung, fase=0)


def _paar(m, L, W, h_vorn, h_hinten, sohle_h, ober, sohle, innen, schaft=0.0, schnuerung=None, offen=True):
    for sx, dx, dy, w in ((1, 0.08, 0.0, -4.0), (-1, -0.085, 0.012, 7.0)):
        M = T(dx, dy, 0.0) @ R(w, "Z") @ S(sx, 1, 1)
        _schuh(m, L, W, h_vorn, h_hinten, sohle_h, ober, sohle, innen, M, schaft, schnuerung, offen)


@modell("schuhe_sneaker")
def schuhe_sneaker(m):
    ober = material("leder", "#c7c1b5", "sneaker_leder")
    sohle = material("gummi", "#d2cec6", "sneaker_sohle")
    innen = material("stoff", "#3a3632", "sneaker_innen")
    band = material("stoff", "#d8d3c9", "schnuersenkel")
    _paar(m, 0.27, 0.10, 0.04, 0.09, 0.025, ober, sohle, innen, schnuerung=band)


@modell("turnschuhe")
def turnschuhe(m):
    ober = material("stoff", "#5f656c", "turnschuh_mesh")
    sohle = material("gummi", "#b9b6b0", "turnschuh_sohle")
    innen = material("stoff", "#2c2b2a", "schuh_innen_dunkel")
    band = material("stoff", "#2f3640", "schnuersenkel_dunkel")
    _paar(m, 0.27, 0.10, 0.04, 0.088, 0.028, ober, sohle, innen, schnuerung=band)


@modell("schuhe_stiefel")
def schuhe_stiefel(m):
    ober = material("leder", "#4a3628", "stiefel_leder", rau=0.55)
    sohle = material("gummi", "#2a2826", "stiefel_sohle")
    innen = material("stoff", "#b8a98f", "stiefel_futter")
    band = material("stoff", "#5b4532", "stiefel_schnuer")
    _paar(m, 0.285, 0.105, 0.055, 0.08, 0.032, ober, sohle, innen, schaft=0.30, schnuerung=band)


@modell("hausschuhe")
def hausschuhe(m):
    filz = material("stoff", "#6c6862", "filz_grau")
    sohle = material("gummi", "#3b3936", "hausschuh_sohle")
    innen = material("stoff", "#8d7b6b", "hausschuh_innen")
    # Pantoffeln: Oberteil nur vorn (hinten offen)
    for sx, dx, dy, w in ((1, 0.06, 0.0, -3.0), (-1, -0.065, 0.01, 6.0)):
        M = T(dx, dy, 0.0) @ R(w, "Z") @ S(sx, 1, 1)
        with m.trafo(M):
            um = _umriss(0.26, 0.095)
            m.loft([[(x * 0.97, y * 0.97, 0.0) for x, y in um], [(x, y, 0.012) for x, y in um],
                    [(x * 0.98, y * 0.98, 0.018) for x, y in um]], sohle, deckel=(True, False), glatt=50,
                   mats=[sohle, innen], auto=False)
            m.rf("+z", 0.018, (-0.04, 0.04), (-0.12, 0.11), innen)
            m.kissen(-0.047, -0.128, 0.047, 0.01, 0.016, 0.068, 0.04, filz, seg=2, wulst=0.006, kuppel=0.006)
    m.ausrichten(z="unten")


# ------------------------------------------------------------------------------
# Flur
# ------------------------------------------------------------------------------


@modell("regenschirm")
def regenschirm(m):
    stoff = material("stoff", "#2e3646", "schirm_dunkelblau", rau=0.7)
    metall = material("metall", "#5a5c5e", "schirm_stange")
    griff = material("holz", "dunkelholz", "schirm_griff")
    kn = material("plastik", "#2a2a2a", "schirm_knopf")
    # zusammengefalteter Stockschirm, um 15° an die Wand gelehnt (Spitze vorn auf dem Boden)
    M = R(-15, "X")
    with m.trafo(M):
        m.zyl((0, 0, 0.0), (0, 0, 0.06), 0.0035, 8, metall, r1=0.006, deckel=(True, False), roh=True)
        # Bespannung: acht Falten, unten spitz, Mitte dick, oben an der Krone
        ringe = []
        for z, r in ((0.06, 0.007), (0.12, 0.016), (0.30, 0.027), (0.50, 0.026), (0.64, 0.02), (0.70, 0.012)):
            ringe.append([((r if k % 2 == 0 else r * 0.72) * math.cos(2 * math.pi * k / 16),
                           (r if k % 2 == 0 else r * 0.72) * math.sin(2 * math.pi * k / 16), z) for k in range(16)])
        m.loft(ringe, stoff, deckel=(True, True), glatt=35)
        # Halteband mit Druckknopf
        m.dreh([(0.0285, 0.30), (0.0285, 0.325), (0.0275, 0.33), (0.0275, 0.295)], 16, stoff, roh=True, glatt=40)
        m.zyl((0.0, -0.028, 0.312), (0.0, -0.034, 0.312), 0.006, 8, kn, deckel=(False, True), roh=True)
        # Stock und Rundgriff (J)
        m.zyl((0, 0, 0.70), (0, 0, 0.79), 0.0055, 10, metall, deckel=(False, False), roh=True)
        bogen = [(0.0, 0.0, 0.78)] + [(0.0, 0.045 + 0.045 * math.cos(math.radians(a)), 0.86 + 0.045 *
                                       math.sin(math.radians(a))) for a in range(180, -1, -30)]
        bogen.append((0.0, 0.10, 0.83))
        m.rohr([(0.0, 0.0, 0.78), (0.0, 0.0, 0.86)] + [b for b in bogen[2:]], 0.012, 12, griff, deckel=(True, True),
               roh=True)
    m.ausrichten(y="hinten", z="unten")


@modell("post_stapel")
def post_stapel(m):
    weiss = material("papier", "papier", "umschlag_weiss", rau=0.8)
    creme = material("papier", "#cbbfa6", "umschlag_creme", rau=0.8)
    blau = material("papier", "#8fa0ad", "umschlag_blau", rau=0.8)
    braun = material("papier", "pappe", "umschlag_braun")
    fenster = material("schild", "#d8d4ca", "adressfenster")
    z = 0.0
    for (w, d, h, mat, dx, dy, wz) in ((0.235, 0.165, 0.004, braun, 0.0, 0.0, 3.0),
                                       (0.22, 0.11, 0.002, weiss, 0.004, -0.01, -6.0),
                                       (0.162, 0.114, 0.003, creme, -0.02, 0.012, 11.0),
                                       (0.22, 0.11, 0.002, blau, 0.01, 0.004, -2.0),
                                       (0.22, 0.11, 0.002, weiss, -0.006, -0.006, 5.0)):
        with m.trafo(T(dx, dy, z) @ R(wz, "Z")):
            m.quader((-w / 2, -d / 2, 0.0), (w / 2, d / 2, h), mat, fase=0)
            # Lasche hinten als flaches Dreieck
            m.poly([(-w / 2 + 0.002, d / 2 - 0.002, h + 0.001), (0.0, d * 0.05, h + 0.001),
                    (w / 2 - 0.002, d / 2 - 0.002, h + 0.001)], mat, (0, 0, 1))
        z += h + 0.001
    with m.trafo(T(-0.006, -0.006, z - 0.001) @ R(5.0, "Z")):
        m.rf("+z", 0.001, (-0.09, -0.01), (-0.04, -0.005), fenster)
    m.ausrichten(z="unten")


# ------------------------------------------------------------------------------
# Küche
# ------------------------------------------------------------------------------


def _apfel(m, x, y, z, r, mat, stiel, w=0.0):
    prof = [(0.0, 0.006), (0.45 * r, 0.0), (0.85 * r, 0.25 * r), (r, 0.75 * r), (0.85 * r, 1.4 * r),
            (0.4 * r, 1.62 * r), (0.0, 1.5 * r)]
    m.dreh(prof, 8, mat, M=T(x, y, z) @ R(w, "Y"), glatt=70, roh=True)
    m.zyl((x, y, z + 1.45 * r), (x + 0.003, y, z + 1.45 * r + 0.012), 0.0018, 4, stiel, deckel=(False, True),
          roh=True)


def _banane(m, mitte, laenge, dreh_z, schale, spitze):
    """Gebogene Banane: fünfeckiger Querschnitt, dünn an den Enden, liegt auf der Seite."""
    ringe = []
    n = 6
    for i in range(n + 1):
        t = i / n
        a = math.radians(-40 + 80 * t)
        rad = 0.11
        cx, cz = rad * math.sin(a), rad * (1 - math.cos(a))
        dicke = 0.018 * math.sin(math.pi * min(1.0, max(0.0, 0.08 + 0.84 * t))) + 0.003
        tang = Vector((math.cos(a), 0.0, math.sin(a)))
        nrm = Vector((-math.sin(a), 0.0, math.cos(a)))
        quer = Vector((0.0, 1.0, 0.0))
        pts = []
        for k in range(5):
            b = 2 * math.pi * k / 5
            p = Vector((cx, 0.0, cz)) + quer * (dicke * math.cos(b)) + nrm * (dicke * 0.9 * math.sin(b))
            pts.append(tuple(p))
        ringe.append(pts)
    M = T(*mitte) @ R(dreh_z, "Z")
    mats = [spitze] + [schale] * (n - 2) + [spitze]
    m.loft(ringe, schale, deckel=(True, True), glatt=50, M=M, mats=mats)


@modell("obstschale")
def obstschale(m):
    schale = material("keramik", "#c2b8a6", "obstschale_creme")
    rot = material("pflanze", "#8a3b30", "apfel_rot", rau=0.45)
    gruen = material("pflanze", "#7d873f", "apfel_gruen", rau=0.45)
    stiel = material("pflanze", "#4a3a26", "obst_stiel")
    gelb = material("pflanze", "#c6a54e", "banane", rau=0.5)
    # Schale Ø 28 cm mit Fuß
    m.dreh([(0.0, 0.002), (0.05, 0.0), (0.06, 0.008), (0.115, 0.05), (0.14, 0.074), (0.135, 0.078), (0.11, 0.058),
            (0.05, 0.022), (0.0, 0.02)], 12, schale, glatt=50, roh=True)
    _apfel(m, -0.035, 0.03, 0.02, 0.04, rot, stiel, 8)
    _apfel(m, 0.045, 0.02, 0.022, 0.038, gruen, stiel, -10)
    _apfel(m, 0.0, -0.05, 0.024, 0.039, rot, stiel, 15)
    _banane(m, (-0.02, 0.0, 0.07), 0.2, 25, gelb, stiel)
    _banane(m, (0.0, 0.012, 0.085), 0.2, 35, gelb, stiel)
    m.ausrichten(z="unten")


@modell("kaffeemaschine")
def kaffeemaschine(m):
    gehaeuse = material("plastik", "#2b2a29", "kaffeemaschine", rau=0.4)
    glas = material("glas", "glasblau", "kanne")
    kaffee = material("glas", "#2a1a10", "kaffee")
    platte = material("metall", "#3c3a38", "warmhalteplatte")
    fenster = material("glas", "#9fb6c4", "wasserfenster")
    schalter = material("plastik", "#9a5a2e", "schalter_orange")
    # Sockel mit Warmhalteplatte
    m.loft([ring(-0.1, -0.12, 0.1, 0.12, 0.03, 0.0, 2), ring(-0.1, -0.12, 0.1, 0.12, 0.03, 0.022, 2),
            ring(-0.1, -0.12, 0.1, 0.12, 0.03, 0.028, 2, einzug=0.004)], gehaeuse, deckel=(True, True), glatt=45)
    m.dreh([(0.062, 0.028), (0.062, 0.032), (0.0, 0.032)], 16, platte, M=T(0, -0.04, 0), roh=True)
    # Wassertank hinten mit Fenster, Kopf mit Filter darüber
    m.loft([ring(-0.09, 0.02, 0.09, 0.12, 0.025, 0.028, 2), ring(-0.09, 0.02, 0.09, 0.12, 0.025, 0.25, 2)],
           gehaeuse, glatt=45)
    m.rf("-x", -0.091, (0.04, 0.10), (0.06, 0.22), fenster)
    m.loft([ring(-0.095, -0.12, 0.095, 0.12, 0.03, 0.25, 2), ring(-0.095, -0.12, 0.095, 0.12, 0.03, 0.315, 2),
            ring(-0.095, -0.12, 0.095, 0.12, 0.03, 0.33, 2, einzug=0.008)], gehaeuse, deckel=(True, True), glatt=45)
    m.quader((0.03, -0.121, 0.05), (0.07, -0.118, 0.07), schalter, fase=0)
    # Glaskanne mit Kaffee, Deckel und Griff
    kanne = [(0.0, 0.034), (0.05, 0.033), (0.066, 0.05), (0.07, 0.09), (0.06, 0.135), (0.052, 0.16), (0.055, 0.175)]
    m.dreh(kanne, 12, glas, M=T(0, -0.04, 0), glatt=50, roh=True)
    m.dreh([(0.0, 0.036), (0.05, 0.036), (0.066, 0.052), (0.068, 0.085), (0.0, 0.085)], 12, kaffee,
           M=T(0, -0.04, 0), glatt=50, roh=True)
    m.dreh([(0.056, 0.172), (0.05, 0.185), (0.0, 0.19)], 12, gehaeuse, M=T(0, -0.04, 0), roh=True)
    m.rohr([(0.0, 0.012, 0.16), (0.0, 0.045, 0.155), (0.0, 0.05, 0.08), (0.0, 0.02, 0.06)], 0.008, 6, gehaeuse,
           roh=True, deckel=(True, True))
    m.ausrichten(z="unten")


@modell("kuechenrolle")
def kuechenrolle(m):
    holz = material("holz", "buche")
    stab = material("metall", "edelstahl", "rollenhalter", rau=0.3)
    papier = material("papier", "papier", "kuechenpapier", rau=0.95)
    m.dreh([(0.0, 0.0), (0.068, 0.0), (0.07, 0.003), (0.07, 0.013), (0.066, 0.016), (0.0, 0.016)], 20, holz,
           glatt=45, roh=True)
    m.zyl((0, 0, 0.016), (0, 0, 0.31), 0.006, 10, stab, deckel=(False, False), roh=True)
    m.kugel((0, 0, 0.312), 0.011, 10, 5, stab, roh=True)
    # Rolle (außen, oben, innen) und ein loses Blatt, das vorn herunterhängt
    m.dreh([(0.022, 0.018), (0.058, 0.018), (0.06, 0.022), (0.06, 0.296), (0.058, 0.3), (0.022, 0.3),
            (0.022, 0.018)], 20, papier, glatt=60, roh=True)
    pkt = []
    for i in range(6):
        t = i / 5
        y = -0.06 - 0.006 * math.sin(t * math.pi)
        z = 0.24 - 0.17 * t
        for x in (-0.11 / 2 * 0.98, 0.0, 0.11 / 2 * 0.98):
            pkt.append((x + 0.0, y - 0.004 * math.sin(x * 40 + t * 3), z))
    fl = []
    for i in range(5):
        for j in range(2):
            a = i * 3 + j
            fl.append([a, a + 1, a + 4, a + 3])
    m.netz(pkt, fl, papier, glatt=60)
    m.netz(pkt, [list(reversed(f)) for f in fl], papier, glatt=60)
    m.ausrichten(z="unten")


@modell("geschirrtuch")
def geschirrtuch(m):
    tuch = material("stoff", "#cfc9bc", "geschirrtuch")
    streifen = material("stoff", "#6c7c88", "geschirrtuch_streifen")
    # über einem Griff (Ø 1,2 cm, gedacht bei Y −0,02 / Z 0,385) gefaltet: hinten kurz, vorn lang
    B = 0.22
    xs = [-B / 2 + B * i / 8 for i in range(9)]
    yc, zc, r = -0.012, 0.385, 0.011

    def welle(x, z):
        return 0.003 * math.sin(x * 37 + z * 9) + 0.002 * math.sin(x * 81)

    zeilen = []
    # hinten (an der Front anliegend), dann um den Griff, dann vorn herunter
    for z in (0.12, 0.25, 0.37):
        zeilen.append([(x, -0.002 + 0.0015 * math.sin(x * 50), z) for x in xs])
    for a in (0, 45, 90, 135, 180):
        aa = math.radians(a)
        zeilen.append([(x, yc + r * math.cos(aa), zc + r * math.sin(aa)) for x in xs])
    for z in (0.37, 0.28, 0.18, 0.09, 0.0):
        t = (0.37 - z) / 0.37
        zeilen.append([(x, yc - r - 0.004 - 0.012 * t + welle(x, z) * (0.5 + t), z) for x in xs])
    pkt = [p for z in zeilen for p in z]
    n = len(xs)
    fl, mats = [], []
    for j in range(len(zeilen) - 1):
        zm = (zeilen[j][0][2] + zeilen[j + 1][0][2]) / 2
        mat = streifen if (j >= 8 and 0.05 < zm < 0.08) or (j >= 8 and 0.30 < zm < 0.33) else tuch
        for i in range(n - 1):
            a = j * n + i
            fl.append([a, a + n, a + n + 1, a + 1])
            mats.append(mat)
    m.netz(pkt, fl, mats, glatt=70)
    # Rückseite nur dort, wo man sie sieht (das hintere Stück liegt an der Front an)
    vorn = [(f, mt) for k, (f, mt) in enumerate(zip(fl, mats)) if k >= 3 * (n - 1)]
    m.netz(pkt, [list(reversed(f)) for f, _ in vorn], [mt for _, mt in vorn], glatt=70)
    m.ausrichten(y="hinten", z="unten")


@modell("spuelmittel")
def spuelmittel(m):
    flasche = material("plastik", "#6f8a63", "spuelmittel", rau=0.3)
    kappe = material("plastik", "#d4d0c6", "kappe_weiss")
    etikett = material("schild", "#d6d0bf", "spuelmittel_etikett")
    E = S(1.0, 0.66, 1.0)
    m.dreh([(0.0, 0.0), (0.03, 0.0), (0.034, 0.006), (0.035, 0.12), (0.03, 0.16), (0.014, 0.18), (0.012, 0.185)],
           16, flasche, M=E, glatt=55, roh=True)
    m.dreh([(0.0135, 0.18), (0.0135, 0.205), (0.006, 0.212), (0.004, 0.22), (0.0, 0.22)], 12, kappe, glatt=50,
           roh=True)
    m.rf("-y", -0.0235, (-0.022, 0.022), (0.04, 0.11), etikett)
    m.ausrichten(z="unten")


@modell("schneidebrett")
def schneidebrett(m):
    holz = material("holz", "buche")
    rille = material("holz", "#8b6a4a", "saftrille")
    x0, y0, x1, y1 = -0.20, -0.125, 0.20, 0.125
    m.loft([ring(x0, y0, x1, y1, 0.03, 0.0, 2, einzug=0.002), ring(x0, y0, x1, y1, 0.03, 0.003, 2),
            ring(x0, y0, x1, y1, 0.03, 0.017, 2), ring(x0, y0, x1, y1, 0.03, 0.02, 2, einzug=0.003)], holz,
           deckel=(True, True), glatt=50)
    # Saftrille rundum, als dunkle Linie 1 mm über der Platte
    m.rohr(ring(x0 + 0.018, y0 + 0.018, x1 - 0.018, y1 - 0.018, 0.02, 0.0205, 2), 0.0018, 4, rille, zu=True,
           roh=True)


@modell("tasse")
def tasse(m):
    becher = material("keramik", "#5d6f80", "becher_blau")
    kaffee = material("pflanze", "#2c1c12", "kaffee_rest", rau=0.1)
    m.dreh([(0.0, 0.002), (0.033, 0.0), (0.04, 0.006), (0.04, 0.093), (0.0385, 0.095), (0.0365, 0.093),
            (0.0365, 0.012), (0.0, 0.012)], 16, becher, glatt=55, roh=True)
    m.dreh([(0.0366, 0.06), (0.0, 0.06)], 16, kaffee, roh=True)
    m.rohr([(0.038, 0.0, 0.078), (0.058, 0.0, 0.08), (0.07, 0.0, 0.058), (0.066, 0.0, 0.032),
            (0.048, 0.0, 0.022), (0.038, 0.0, 0.024)], 0.0055, 8, becher, roh=True, glatt=70)
    m.ausrichten(z="unten")


@modell("gewuerzregal")
def gewuerzregal(m):
    holz = material("holz", "eiche")
    glas = material("glas", "#c9d6dc", "gewuerzglas", alpha=0.35)
    deckel = material("metall", "edelstahl", "gewuerzdeckel", rau=0.3)
    rot = material("pflanze", "#8c3b26", "paprika")
    gruen = material("pflanze", "#5b6a3b", "kraeuter")
    braun = material("pflanze", "#5a3e2a", "pfeffer")
    # Rückwand, zwei Böden mit Relingstange vorn
    m.quader((-0.20, -0.012, 0.0), (0.20, 0.0, 0.25), holz, fase=0.002, ohne="+y")
    for z in (0.0, 0.125):
        m.quader((-0.19, -0.09, z), (0.19, -0.012, z + 0.014), holz, fase=0.002, ohne="+y")
        for x in (-0.19, 0.19):
            m.quader((x - 0.006 if x > 0 else x, -0.09, z), (x if x > 0 else x + 0.006, -0.012, z + 0.06), holz,
                     fase=0.001, ohne="+y")
        m.zyl((-0.186, -0.082, z + 0.045), (0.186, -0.082, z + 0.045), 0.003, 8, deckel, roh=True)
    inhalt = [rot, gruen, braun, gruen, braun, rot, gruen, braun]
    for i in range(8):
        r_, k = divmod(i, 4)
        x = -0.135 + k * 0.09
        z = 0.014 + r_ * 0.125
        m.dreh([(0.0, 0.0), (0.021, 0.0), (0.022, 0.003), (0.022, 0.078), (0.019, 0.082)], 10, glas,
               M=T(x, -0.048, z), glatt=50, roh=True)
        m.dreh([(0.0, 0.002), (0.019, 0.002), (0.019, 0.05 - 0.008 * (i % 3)), (0.0, 0.054 - 0.008 * (i % 3))], 10,
               inhalt[i], M=T(x, -0.048, z), glatt=50, roh=True)
        m.dreh([(0.022, 0.078), (0.023, 0.08), (0.023, 0.097), (0.02, 0.1), (0.0, 0.1)], 10, deckel,
               M=T(x, -0.048, z), glatt=50, roh=True)


@modell("wandkalender")
def wandkalender(m):
    bild = material("schild", "#7f8a7a", "kalenderbild")
    papier = material("papier", "papier", "kalenderblatt", rau=0.8)
    pappe = material("papier", "#9e9a90", "kalender_rueckpappe")
    draht = material("metall", "#5d5f61", "spiralbindung")
    # Rückpappe an der Wand, Blätter davor (unten leicht gewellt), oben Spiralbindung und Aufhänger
    m.quader((-0.15, -0.002, 0.0), (0.15, 0.0, 0.43), pappe, fase=0, ohne="+y")
    nz = 5
    for i in range(nz):
        z0, z1 = 0.43 * i / nz, 0.43 * (i + 1) / nz
        y0 = -0.004 - 0.004 * (1 - z0 / 0.43) ** 2
        y1 = -0.004 - 0.004 * (1 - z1 / 0.43) ** 2
        mat = bild if z0 >= 0.215 else papier
        m.poly([(-0.148, y0, z0), (0.148, y0, z0), (0.148, y1, z1), (-0.148, y1, z1)], mat, (0, -1, 0))
    # Kalendergitter: dunkle Linien (Wochen) auf dem unteren Blatt
    for k in range(1, 6):
        z = 0.02 + k * 0.032
        m.quader((-0.13, -0.0085, z), (0.13, -0.0075, z + 0.0012), draht, fase=0)
    for k in range(14):
        x = -0.13 + k * 0.02
        m.dreh([(0.0035, -0.004), (0.0035, 0.004), (0.0, 0.004)], 6, draht, M=T(x, -0.0065, 0.43) @ R(90, "Y"),
               roh=True)
    m.rohr([(-0.012, -0.005, 0.432), (0.0, -0.005, 0.448), (0.012, -0.005, 0.432)], 0.0015, 4, draht, roh=True)
    m.ausrichten(y="hinten", z="unten")


@modell("kraeutertopf")
def kraeutertopf(m):
    import modelle_wohnzimmer as wz
    topf = material("keramik", "terrakotta", "kraeutertopf", rau=0.8)
    erde = material("pflanze", "erde")
    oben = material("pflanze", "#557a3d", "basilikum")
    unten = material("pflanze", "#46663a", "basilikum_unten")
    stiel = material("pflanze", "#5f7a45", "basilikum_stiel")
    m.dreh([(0.0, 0.0), (0.045, 0.0), (0.05, 0.004), (0.06, 0.09), (0.066, 0.092), (0.066, 0.11), (0.06, 0.11),
            (0.058, 0.1)], 12, topf, glatt=45, roh=True)
    m.dreh([(0.058, 0.098), (0.0, 0.1)], 12, erde, roh=True)
    rnd = random.Random(5)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.4
        bx, by = 0.022 * math.cos(a), 0.022 * math.sin(a)
        top = (bx * 1.6, by * 1.6, 0.16 + 0.03 * (k % 2))
        m.rohr([(bx, by, 0.1), (bx * 1.3, by * 1.3, 0.13), top], 0.0022, 5, stiel, roh=True, deckel=(False, True))
        for j in range(3):
            phi = math.degrees(a) + rnd.uniform(-70, 70) + j * 120
            wz._blatt(m, (top[0], top[1], top[2] - 0.02 * j), phi, 25 + 10 * j, 0.045 - 0.006 * j, 0.03, 35, oben,
                      unten, n=2)
    m.ausrichten(z="unten")


@modell("geschirr_spuele")
def geschirr_spuele(m):
    weiss = material("keramik", "reinweiss", "geschirr")
    blau = material("keramik", "#5d6f80", "becher_blau")
    rest = material("pflanze", "#6e5236", "essensrest", rau=0.4)
    teller = [(0.0, 0.0), (0.07, 0.0), (0.105, 0.012), (0.125, 0.02), (0.12, 0.022), (0.095, 0.008), (0.0, 0.006)]
    m.dreh(teller, 12, weiss, M=T(-0.04, 0.0, 0.0) @ R(4, "Y"), glatt=40, roh=True)
    m.dreh(teller, 12, weiss, M=T(-0.03, 0.01, 0.012) @ R(-3, "X"), glatt=40, roh=True)
    m.dreh([(0.0, 0.019), (0.05, 0.019), (0.0, 0.0195)], 10, rest, M=T(-0.04, 0.02, 0.012), roh=True)
    # Schüssel schräg auf den Tellern, Becher liegt daneben
    m.dreh([(0.0, 0.0), (0.035, 0.0), (0.075, 0.045), (0.072, 0.048), (0.033, 0.006), (0.0, 0.005)], 12, weiss,
           M=T(0.02, -0.02, 0.03) @ R(14, "X"), glatt=45, roh=True)
    m.dreh([(0.0, 0.002), (0.034, 0.0), (0.04, 0.006), (0.04, 0.093), (0.0365, 0.093), (0.0365, 0.012),
            (0.0, 0.012)], 10, blau, M=T(0.13, 0.05, 0.04) @ R(90, "X") @ R(20, "Y"), glatt=55, roh=True)
    m.ausrichten(z="unten")


@modell("brotkasten")
def brotkasten(m):
    lack = material("lack", "#cfc6b2", "brotkasten_creme", rau=0.35)
    holz = material("holz", "buche")
    dunkel = material("plastik", "#3a3835", "brotkasten_fuge")
    # Rolldeckel-Form: Profil (Y, Z) entlang X, Seitenwangen aus Holz
    prof = ([(0.125, 0.0), (0.125, 0.195)] + _bogen(0.105, 0.195, 0.02, 0, 90, 3)[1:]
            + [(-0.02, 0.215)] + _bogen(-0.02, 0.09, 0.125, 90, 180, 6)[1:] + [(-0.145, 0.0)])
    m.sweep([(-0.185, 0, 0), (0.185, 0, 0)], [(y, z) for y, z in prof], lack, normale=(0, 0, 1), deckel=(False, False))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.185, sx * 0.2))
        pts = [(y, z) for y, z in prof]
        for xx, rnorm in ((x0, -1), (x1, 1)):
            m.poly([(xx, y + 0.0, z) for y, z in pts], holz, (rnorm, 0, 0))
        m.sweep([(x0, 0, 0), (x1, 0, 0)], pts, holz, normale=(0, 0, 1), deckel=(False, False))
    # Deckelfuge und Holzknauf vorn
    m.sweep([(-0.18, 0, 0), (0.18, 0, 0)], [(-0.1455, 0.07), (-0.147, 0.072), (-0.1455, 0.074)], dunkel,
            normale=(0, 0, 1), deckel=(False, False), offen=True)
    m.dreh([(0.0, 0.0), (0.012, 0.0), (0.014, 0.008), (0.01, 0.016), (0.0, 0.017)], 12, holz,
           M=T(0, -0.14, 0.12) @ R(65, "X"), glatt=55, roh=True)
    m.ausrichten(z="unten")


# ------------------------------------------------------------------------------
# Wohnzimmer
# ------------------------------------------------------------------------------


@modell("kissen_sofa")
def kissen_sofa(m):
    import modelle_wohnzimmer as wz
    bezug = material("stoff", "#7d8794", "kissen_taubenblau")
    # stehendes Kissen 45 × 45, in der Mitte 15 cm dick, Ecken spitz auslaufend, mit Keder rundum
    wz._kissen_plateau(m, -0.215, -0.215, 0.215, 0.215, -0.04, 0.04, 0.09, bezug, wulst=0.022, kuppel=0.03,
                       boden=False, M=T(0, 0, 0.225) @ R(90, "X"))
    wz._kissen_plateau(m, -0.215, -0.215, 0.215, 0.215, -0.04, 0.04, 0.09, bezug, wulst=0.022, kuppel=0.03,
                       boden=False, M=T(0, 0, 0.225) @ R(-90, "X"))
    m.ausrichten(z="unten")


@modell("decke_gefaltet")
def decke_gefaltet(m):
    wolle = material("stoff", "#7a6a5a", "wolldecke")
    rand = material("stoff", "#5d4f43", "wolldecke_rand")
    # drei Lagen mit gerundeten Faltkanten (abwechselnd vorn und hinten)
    for i, (dy, dx) in enumerate(((0.0, 0.0), (0.006, -0.004), (-0.004, 0.003))):
        z0 = i * 0.03
        m.kissen(-0.20 + dx, -0.15 + dy, 0.20 + dx, 0.15 + dy, z0, z0 + 0.031, 0.012, wolle, seg=2, wulst=0.004,
                 kuppel=0.002, boden=(i == 0))
    # Faltkante vorn rund, Fransenkante hinten
    m.zyl((-0.20, -0.15, 0.045), (0.20, -0.15, 0.045), 0.03, 12, wolle, deckel=(False, False), roh=True, glatt=70)
    for k in range(20):
        x = -0.19 + k * 0.02
        m.quader((x - 0.003, 0.15, 0.06), (x + 0.003, 0.172, 0.064), rand, fase=0)
    m.ausrichten(z="unten")


@modell("zeitschriften")
def zeitschriften(m):
    papier = material("papier", "papier", "heftseiten", rau=0.6)
    titel = material("schild", "#8b7a6a", "zeitschrift_titel")
    z = 0.0
    for dx, dy, w, h in ((0.0, 0.0, 4.0, 0.006), (0.01, -0.008, -7.0, 0.005), (-0.012, 0.006, 12.0, 0.007)):
        with m.trafo(T(dx, dy, z) @ R(w, "Z")):
            m.quader((-0.105, -0.14, 0.0), (0.105, 0.14, h), papier, fase=0)
            m.rf("+z", h + 0.001, (-0.105, 0.105), (-0.14, 0.14), titel)
        z += h + 0.001
    m.ausrichten(z="unten")


@modell("vase_blumen")
def vase_blumen(m):
    import modelle_wohnzimmer as wz
    vase = material("keramik", "#4a5560", "vase_grau")
    stiel = material("pflanze", "#55703f", "blumenstiel")
    blatt_o = material("pflanze", "#5a7a43", "tulpenblatt")
    blatt_u = material("pflanze", "#4a6838", "tulpenblatt_unten")
    bluete = material("pflanze", "#a0544a", "tulpe_rot", rau=0.5)
    bluete2 = material("pflanze", "#c4a04e", "tulpe_gelb", rau=0.5)
    m.dreh([(0.0, 0.0), (0.045, 0.0), (0.06, 0.04), (0.065, 0.10), (0.045, 0.17), (0.032, 0.2), (0.038, 0.225),
            (0.034, 0.226), (0.028, 0.205), (0.0, 0.2)], 16, vase, glatt=55, roh=True)
    rnd = random.Random(3)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        neig = 0.05 + 0.02 * (k % 2)
        top = (math.cos(a) * neig * 1.6, math.sin(a) * neig * 1.6, 0.38 + 0.04 * ((k * 3) % 3) * 0.5)
        m.rohr([(0.0, 0.0, 0.15), (math.cos(a) * 0.012, math.sin(a) * 0.012, 0.22),
                (top[0] * 0.8, top[1] * 0.8, top[2] - 0.05), top], 0.0028, 6, stiel, roh=True)
        mat = bluete if k % 2 == 0 else bluete2
        m.dreh([(0.0, 0.0), (0.012, 0.004), (0.02, 0.02), (0.019, 0.042), (0.012, 0.05), (0.0, 0.046)], 8, mat,
               M=T(*top) @ R(math.degrees(math.atan2(top[1], top[0])) * 0.0, "Z"), glatt=60, roh=True)
        wz._blatt(m, (math.cos(a) * 0.02, math.sin(a) * 0.02, 0.21), math.degrees(a) + rnd.uniform(-20, 20), 60,
                  0.12, 0.028, 60, blatt_o, blatt_u)
    m.ausrichten(z="unten")


@modell("fotorahmen_tisch")
def fotorahmen_tisch(m):
    rahmen = material("holz", "nuss")
    foto = material("schild", "#9a8f7e", "foto")
    pappe = material("papier", "#5d5248", "rahmen_rueckseite")
    # Rahmen 15 × 20 cm, 1,2 cm breite Leiste, um 15° nach hinten gelehnt, Stütze hinten
    M = R(-15, "X")
    with m.trafo(M):
        b, d = 0.012, 0.014
        prof = [(-b / 2, -d / 2), (b / 2 - 0.002, -d / 2), (b / 2, -d / 2 + 0.002), (b / 2, d / 2), (-b / 2, d / 2)]
        m.sweep([(-0.069, 0, 0.006), (0.069, 0, 0.006), (0.069, 0, 0.194), (-0.069, 0, 0.194)], prof, rahmen,
                normale=(0, 1, 0), zu=True)
        m.rf("-y", -0.003, (-0.063, 0.063), (0.012, 0.188), foto)
        m.rf("+y", 0.005, (-0.063, 0.063), (0.012, 0.188), pappe)
    m.sweep([(0.0, 0.03, 0.12), (0.0, 0.07, 0.0)], [(-0.012, -0.002), (0.012, -0.002), (0.012, 0.002), (-0.012, 0.002)],
            pappe, start_oben=(0, 1, 0), deckel=(True, True))
    m.ausrichten(z="unten")


@modell("spielkonsole")
def spielkonsole(m):
    weiss = material("plastik", "#d2cec6", "konsole_weiss", rau=0.35)
    schwarz = material("plastik", "#262524", "konsole_schwarz", rau=0.3)
    dunkel = material("plastik", "#151515", "konsole_schlitz")
    # liegend: zwei weiße Schalen, dazwischen ein schwarzer Kern; vorn Laufwerksschlitz, Taste, USB
    for z0, z1, mat, ein in ((0.0, 0.022, weiss, 0.0), (0.022, 0.038, schwarz, 0.008), (0.038, 0.06, weiss, 0.0)):
        m.loft([ring(-0.15, -0.125, 0.15, 0.125, 0.025, z0, 2, einzug=ein),
                ring(-0.15, -0.125, 0.15, 0.125, 0.025, z1, 2, einzug=ein)], mat, deckel=(z0 == 0.0, z1 == 0.06),
               glatt=45)
    m.rf("-y", -0.1255, (-0.09, 0.05), (0.027, 0.031), dunkel)
    m.rf("-y", -0.1255, (0.08, 0.095), (0.026, 0.033), weiss)
    for x in (0.105, 0.125):
        m.rf("-y", -0.1255, (x, x + 0.012), (0.028, 0.032), dunkel)
    for k in range(14):
        x = -0.12 + k * 0.0185
        m.rf("+z", 0.061, (x, x + 0.006), (-0.04, 0.09), dunkel)


@modell("controller")
def controller(m):
    koerper = material("plastik", "#2a2a2b", "controller", rau=0.35)
    knopf = material("plastik", "#4a4a4c", "controller_knopf")
    stick = material("gummi", "#1f1f1f", "controller_stick")
    # Umriss mit zwei Griffen, gewölbt
    um = []
    for k in range(20):
        a = 2 * math.pi * k / 20
        rx, ry = 0.075, 0.045
        x, y = rx * math.cos(a), ry * math.sin(a)
        if y > 0:
            y *= 1.0 + 0.9 * (abs(x) / rx) ** 3          # Griffe nach hinten
        if y < 0:
            y *= 0.75
        um.append((x, y))
    ringe = [[(x * 0.96, y * 0.96, 0.0) for x, y in um], [(x, y, 0.012) for x, y in um],
             [(x * 0.97, y * 0.97, 0.028) for x, y in um], [(x * 0.8, y * 0.8, 0.036) for x, y in um]]
    m.loft(ringe, koerper, deckel=(True, True), glatt=55)
    for x, y in ((-0.032, -0.008), (0.018, 0.018)):
        m.dreh([(0.0, 0.034), (0.011, 0.034), (0.011, 0.044), (0.009, 0.048), (0.0, 0.046)], 10, stick,
               M=T(x, y, 0), glatt=60, roh=True)
    m.quader((-0.024, 0.006, 0.034), (-0.008, 0.012, 0.039), knopf, fase=0)
    m.quader((-0.019, 0.001, 0.034), (-0.013, 0.017, 0.039), knopf, fase=0)
    for dx, dy in ((0.0, 0.009), (0.009, 0.0), (-0.009, 0.0), (0.0, -0.009)):
        m.zyl((0.042 + dx, -0.004 + dy, 0.033), (0.042 + dx, -0.004 + dy, 0.04), 0.0045, 8, knopf, roh=True,
              deckel=(False, True))
    m.ausrichten(z="unten")


@modell("lautsprecher")
def lautsprecher(m):
    holz = material("holz", "nuss")
    front = material("plastik", "#232322", "lautsprecher_front")
    membran = material("plastik", "#3a3938", "membran")
    kalotte = material("metall", "#7a7b7c", "kalotte")
    m.quader((-0.075, -0.10, 0.0), (0.075, 0.10, 0.30), holz, fase=0.004)
    m.quader((-0.072, -0.103, 0.003), (0.072, -0.10, 0.297), front, fase=0.002, ohne="+y")
    # Tieftöner mit Sicke und Staubschutzkappe, Hochtöner, Bassreflexrohr unten
    m.dreh([(0.06, 0.0), (0.058, 0.004), (0.052, 0.005), (0.025, 0.012), (0.02, 0.012), (0.016, 0.009), (0.0, 0.007)],
           20, membran, M=T(0, -0.103, 0.12) @ R(90, "X") @ S(1, 1, -1), glatt=50, roh=True)
    m.dreh([(0.018, 0.0), (0.016, 0.003), (0.0, 0.008)], 16, kalotte, M=T(0, -0.104, 0.235) @ R(90, "X") @ S(1, 1, -1),
           glatt=60, roh=True)
    m.dreh([(0.016, 0.0), (0.016, 0.004), (0.012, 0.004), (0.012, -0.03)], 12, front,
           M=T(0, -0.104, 0.04) @ R(90, "X") @ S(1, 1, -1), glatt=50, roh=True)


@modell("kabel_boden")
def kabel_boden(m):
    kabel = material("plastik", "#1f1f1e", "kabel_schwarz", rau=0.45)
    stecker = material("plastik", "#2a2a29", "stecker")
    kontakt = material("metall", "#8a8c8e", "steckerstifte")
    pfad = []
    n = 48
    for i in range(n + 1):
        t = i / n
        x = -0.48 + 0.93 * t + 0.06 * math.sin(t * 9.0)
        y = 0.19 * math.sin(t * 2 * math.pi * 1.2 + 0.4) + 0.04 * math.sin(t * 17)
        # eine Schlaufe in der Mitte
        if 0.45 < t < 0.62:
            u = (t - 0.45) / 0.17
            x += -0.07 * math.sin(u * 2 * math.pi)
            y += 0.06 * (1 - math.cos(u * 2 * math.pi))
        z = 0.0032 + (0.0035 if 0.52 < t < 0.56 else 0.0)
        pfad.append((x, y, z))
    m.rohr(pfad, 0.0032, 6, kabel, roh=True, deckel=(False, True), glatt=70)
    # Netzstecker am Anfang
    x0, y0, _ = pfad[0]
    m.quader((x0 - 0.045, y0 - 0.017, 0.0), (x0 - 0.004, y0 + 0.017, 0.022), stecker, fase=0.004)
    for dy in (-0.0095, 0.0095):
        m.zyl((x0 - 0.045, y0 + dy, 0.011), (x0 - 0.064, y0 + dy, 0.011), 0.002, 6, kontakt, roh=True)
    m.ausrichten(z="unten")


@modell("gardine")
def gardine(m):
    store = material("stoff", "#d6d2c9", "store_hell", rau=0.9)
    band = material("stoff", "#cdc8bd", "store_band")
    # heller Store 1,40 × 2,30 m in weichen Falten; vorn und hinten sichtbar, unten Bleiband, oben Faltenband
    nx = 56
    zeilen = (0.0, 0.03, 0.45, 1.0, 1.6, 2.2, 2.27, 2.30)
    pkt = []
    for z in zeilen:
        for i in range(nx + 1):
            u = i / nx
            x = -0.70 + 1.40 * u
            amp = 0.022 + 0.004 * math.sin(z * 1.7)
            y = -0.03 + amp * math.sin(2 * math.pi * (u * 14 + 0.25) + 0.3 * math.sin(2.3 * z))
            if z > 2.25:
                y = -0.03 + 0.012 * math.sin(2 * math.pi * (u * 14 + 0.25))
            pkt.append((x, y, z))
    fl, mats = [], []
    for j in range(len(zeilen) - 1):
        mat = band if j == 0 or j >= len(zeilen) - 3 else store
        for i in range(nx):
            a = j * (nx + 1) + i
            fl.append([a, a + 1, a + nx + 2, a + nx + 1])
            mats.append(mat)
    m.netz(pkt, fl, mats, glatt=75)
    hinten = [(x, y + 0.002, z) for x, y, z in pkt]
    m.netz(hinten, [list(reversed(f)) for f in fl], mats, glatt=75)
    m.ausrichten(y="hinten", z="unten")


# ------------------------------------------------------------------------------
# Dein Zimmer
# ------------------------------------------------------------------------------


def _klumpen(m, cx, cy, z0, sx, sy, h, mat, seed, n=12, M=None):
    """Weicher, unregelmäßiger Stoffklumpen (Kleidung): Ringe mit Zufallsradien, unten flach."""
    rnd = random.Random(seed)
    stoer = [rnd.uniform(0.82, 1.12) for _ in range(n)]
    ringe = []
    for zf, sf in ((0.0, 0.92), (0.25, 1.0), (0.6, 0.95), (0.88, 0.7), (1.0, 0.35)):
        ring_ = []
        for k in range(n):
            a = 2 * math.pi * k / n
            r = sf * stoer[k] * (1 + 0.08 * math.sin(3 * a + seed))
            ring_.append((cx + sx * r * math.cos(a), cy + sy * r * math.sin(a), z0 + h * zf * (1 + 0.1 * (stoer[k] - 1))))
        ringe.append(ring_)
    m.loft(ringe, mat, deckel=(True, True), glatt=70, M=M)


@modell("kleidung_haufen")
def kleidung_haufen(m):
    jeans = material("stoff", "#3d4a5c", "jeans")
    pulli = material("stoff", "#7a7c7a", "pulli_grau")
    shirt = material("stoff", "#8a4f45", "tshirt_rot")
    socke = material("stoff", "#c9c3b5", "socke_hell")
    _klumpen(m, -0.06, 0.02, 0.0, 0.2, 0.16, 0.11, jeans, 1)
    _klumpen(m, 0.08, -0.04, 0.0, 0.16, 0.13, 0.09, pulli, 2)
    _klumpen(m, 0.0, 0.03, 0.07, 0.15, 0.11, 0.09, shirt, 3)
    m.rohr([(0.12, -0.02, 0.06), (0.2, -0.08, 0.04), (0.22, -0.16, 0.012)], 0.03, 8, pulli, roh=True,
           deckel=(False, True), glatt=70)
    m.rohr([(-0.2, -0.1, 0.012), (-0.24, -0.06, 0.012), (-0.25, 0.0, 0.015)], 0.014, 6, socke, roh=True,
           deckel=(True, True), glatt=70)
    m.ausrichten(z="unten")


@modell("ball")
def ball(m):
    weiss = material("leder", "#d4cfc4", "ball_weiss", rau=0.45)
    schwarz = material("leder", "#262524", "ball_schwarz", rau=0.45)
    # Kugel mit 12 schwarzen Fünfeckfeldern (Ikosaeder-Ecken), Radius 11 cm
    r = 0.11
    seg, ringe = 24, 12
    phi = (1 + 5 ** 0.5) / 2
    ecken = [Vector(v).normalized() for v in
             [(0, 1, phi), (0, -1, phi), (0, 1, -phi), (0, -1, -phi), (1, phi, 0), (-1, phi, 0), (1, -phi, 0),
              (-1, -phi, 0), (phi, 0, 1), (-phi, 0, 1), (phi, 0, -1), (-phi, 0, -1)]]
    pkt = [(0.0, 0.0, -r)]
    for i in range(1, ringe):
        th = -math.pi / 2 + math.pi * i / ringe
        for k in range(seg):
            a = 2 * math.pi * k / seg
            pkt.append((r * math.cos(th) * math.cos(a), r * math.cos(th) * math.sin(a), r * math.sin(th)))
    pkt.append((0.0, 0.0, r))
    oben = len(pkt) - 1

    def idx(i, k):
        return 1 + (i - 1) * seg + (k % seg)

    fl, mats = [], []
    for k in range(seg):
        fl.append([0, idx(1, k + 1), idx(1, k)])
    for i in range(1, ringe - 1):
        for k in range(seg):
            fl.append([idx(i, k), idx(i, k + 1), idx(i + 1, k + 1), idx(i + 1, k)])
    for k in range(seg):
        fl.append([idx(ringe - 1, k), idx(ringe - 1, k + 1), oben])
    for f in fl:
        c = Vector((0.0, 0.0, 0.0))
        for j in f:
            c += Vector(pkt[j])
        c = c.normalized()
        mats.append(schwarz if max(c.dot(e) for e in ecken) > math.cos(math.radians(19)) else weiss)
    m.netz([(x, y, z + r) for x, y, z in pkt], fl, mats, glatt=80)


@modell("kopfhoerer")
def kopfhoerer(m):
    schwarz = material("plastik", "#262626", "kopfhoerer", rau=0.4)
    polster = material("leder", "#2e2d2c", "ohrpolster")
    metall = material("metall", "#7c7e80", "buegel_metall")
    # liegt auf dem Rücken: Bügel als Bogen in der Ebene, Muscheln seitlich hochgekippt
    for sx in (-1, 1):
        with m.trafo(T(sx * 0.07, 0.0, 0.035) @ R(sx * 70, "Y")):
            m.dreh([(0.0, -0.02), (0.04, -0.02), (0.045, -0.012), (0.045, 0.006), (0.04, 0.012), (0.0, 0.012)], 12,
                   schwarz, glatt=50, roh=True)
            m.dreh([(0.04, 0.012), (0.044, 0.018), (0.04, 0.026), (0.025, 0.026), (0.022, 0.016)], 12, polster,
                   glatt=60, roh=True)
    bogen = [(0.085 * math.cos(math.radians(a)), 0.02 + 0.085 * math.sin(math.radians(a)), 0.012) for a in
             range(0, 181, 15)]
    m.sweep(bogen, [(-0.006, -0.0025), (0.006, -0.0025), (0.006, 0.0025), (-0.006, 0.0025)], schwarz,
            start_oben=(0, 0, 1), deckel=(True, True), glatt=50)
    for sx in (-1, 1):
        m.rohr([(sx * 0.085, 0.02, 0.012), (sx * 0.08, -0.005, 0.02), (sx * 0.075, -0.012, 0.03)], 0.0025, 6,
               metall, roh=True)
    m.ausrichten(z="unten")


@modell("lichterkette")
def lichterkette(m):
    kabel = material("plastik", "#2b3a2c", "lichterkette_kabel")
    birne = material("leuchtend", "#ffd9a0", "lichterkette_birne", emit=1.5)
    sockel = material("plastik", "#3a3a36", "lichterkette_sockel")
    # 2 m Kabel hängt zwischen den Enden 15 cm durch; 20 kleine Birnen hängen darunter
    pfad = [(0.0, 0.0, -0.002)]
    for i in range(1, 41):
        u = i / 40
        x = 2.0 * u
        z = -0.002 - 0.15 * 4 * u * (1 - u)
        y = 0.006 * math.sin(u * 23)
        pfad.append((x, y, z))
    m.rohr(pfad, 0.0016, 6, kabel, roh=True, deckel=(True, True), glatt=70)
    for k in range(20):
        u = (k + 0.5) / 20
        x = 2.0 * u
        z = -0.002 - 0.15 * 4 * u * (1 - u)
        y = 0.006 * math.sin(u * 23)
        m.zyl((x, y, z - 0.001), (x, y, z - 0.009), 0.0035, 6, sockel, roh=True, deckel=(False, True))
        m.dreh([(0.0, 0.0), (0.0045, -0.004), (0.005, -0.009), (0.0025, -0.015), (0.0, -0.017)], 6, birne,
               M=T(x, y, z - 0.009), glatt=70, roh=True)
    m.ausrichten(x="links", y="mitte", z="oben")


@modell("getraenkedose")
def getraenkedose(m):
    dose = material("lack", "#3f6a6e", "dose_petrol", rau=0.3)
    alu = material("metall", "alu", "dose_alu", rau=0.3)
    prof = [(0.0, 0.006), (0.022, 0.0), (0.028, 0.004), (0.033, 0.014), (0.033, 0.1), (0.027, 0.111),
            (0.0265, 0.115), (0.0255, 0.115), (0.0255, 0.111), (0.0, 0.111)]
    m.dreh(prof, 20, alu, glatt=50, roh=True, mats=[alu, alu, alu, dose, alu, alu, alu, alu, alu])
    m.quader((-0.006, -0.016, 0.1115), (0.006, 0.006, 0.1125), alu, fase=0)
    m.ausrichten(z="unten")


@modell("chipstuete")
def chipstuete(m):
    tuete = material("plastik", "#9a6a3a", "chipstuete", rau=0.25)
    etikett = material("schild", "#b48e52", "chips_etikett")
    # liegende Tüte: Mitte prall, die Enden zu flachen Siegelnähten gepresst
    ringe = []
    for y, b, h in ((-0.125, 0.09, 0.005), (-0.11, 0.09, 0.009), (-0.08, 0.088, 0.04), (0.0, 0.086, 0.058),
                    (0.08, 0.088, 0.04), (0.11, 0.09, 0.009), (0.125, 0.09, 0.005)):
        r_ = []
        for k in range(12):
            a = 2 * math.pi * k / 12
            r_.append((b * math.cos(a) * (1 + 0.04 * math.sin(5 * a + y * 40)), y + 0.004 * math.sin(3 * a),
                       h / 2 * (1 + math.sin(a)) * (0.95 + 0.05 * math.cos(7 * a))))
        ringe.append(list(reversed(r_)))
    m.loft(ringe, tuete, deckel=(False, False), glatt=60, auto=False)
    # Siegelnähte an beiden Enden (decken die offenen Enden ab)
    for y in (-0.127, 0.117):
        m.quader((-0.093, y, 0.0), (0.093, y + 0.012, 0.006), tuete, fase=0.001)
    m.rf("+z", 0.0595, (-0.035, 0.035), (-0.035, 0.03), etikett)
    m.ausrichten(z="unten")


@modell("spielzeugkiste")
def spielzeugkiste(m):
    holz = material("holz", "kiefer")
    griff = material("holz", "#3d2e22", "griffloch")
    rot = material("lack", "#8c3f33", "baustein_rot")
    blau = material("lack", "#3e5878", "baustein_blau")
    gelb = material("lack", "#b8973f", "baustein_gelb")
    ball_ = material("plastik", "#6d8a5a", "spielball")
    # Kiste 50 × 35 × 30 cm, oben offen, Grifflöcher an den Seiten
    B, D, H, w = 0.25, 0.175, 0.30, 0.015
    m.quader((-B, -D, 0.0), (B, D, 0.015), holz, fase=0.003)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * D, sy * (D - w)))
        m.quader((-B, y0, 0.015), (B, y1, H), holz, fase=0.003, ohne="-z")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * B, sx * (B - w)))
        m.quader((x0, -D + w, 0.015), (x1, D - w, H), holz, fase=0.003, ohne="-z -y +y")
        m.rf("+x" if sx > 0 else "-x", sx * (B + 0.0005), (-0.05, 0.05), (0.22, 0.25), griff)
    m.rf("+z", 0.02, (-B + w, B - w), (-D + w, D - w), griff)
    # Spielzeug: Ball, Bauklötze, die oben herausschauen
    m.kugel((0.09, 0.03, 0.27), 0.075, 16, 8, ball_, roh=True)
    for (x, y, z, s, mat, w_) in ((-0.12, -0.05, 0.25, 0.06, rot, 15), (-0.05, 0.06, 0.26, 0.05, blau, -20),
                                  (-0.15, 0.07, 0.28, 0.05, gelb, 40), (0.0, -0.08, 0.27, 0.05, gelb, 5)):
        with m.trafo(T(x, y, z) @ R(w_, "Z") @ R(12, "X")):
            m.quader((-s / 2, -s / 2, -s / 2), (s / 2, s / 2, s / 2), mat, fase=0.004)
    m.ausrichten(z="unten")


@modell("schulbuecher")
def schulbuecher(m):
    seiten = material("papier", "papier", "buchseiten", rau=0.85)
    farben = [material("papier", "#3e5878", "buch_blau", rau=0.5), material("papier", "#8c3f33", "buch_rot", rau=0.5),
              material("papier", "#5b6a3b", "buch_gruen", rau=0.5), material("papier", "#b8973f", "buch_gelb", rau=0.5)]
    z = 0.0
    for i, (dx, dy, w, h) in enumerate(((0.0, 0.0, 3, 0.03), (0.006, -0.004, -5, 0.022), (-0.004, 0.006, 8, 0.025),
                                        (0.003, 0.0, -2, 0.018))):
        with m.trafo(T(dx, dy, z) @ R(w, "Z")):
            c = farben[i]
            m.quader((-0.12, -0.095, 0.0), (0.12, 0.095, 0.002), c, fase=0)
            m.quader((-0.12, -0.095, h - 0.002), (0.12, 0.095, h), c, fase=0)
            m.quader((-0.12, 0.092, 0.002), (0.12, 0.095, h - 0.002), c, fase=0)
            m.quader((-0.117, -0.092, 0.002), (0.117, 0.092, h - 0.002), seiten, fase=0, ohne="+y")
        z += h
    m.ausrichten(z="unten")


@modell("kissen_bett")
def kissen_bett(m):
    import modelle_wohnzimmer as wz
    bezug = material("stoff", "#d6d1c6", "kopfkissen_weiss")
    wz._kissen_plateau(m, -0.29, -0.19, 0.29, 0.19, 0.0, 0.10, 0.08, bezug, wulst=0.02, kuppel=-0.012, boden=True)
    m.ausrichten(z="unten")
