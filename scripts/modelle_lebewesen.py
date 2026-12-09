# -*- coding: utf-8 -*-
"""
Sturmfrei – Lebewesen: Katze und Person mit Kapuze.
Maße in Metern, Blender-Achsen (Z oben, Blick nach −Y). Ursprung unten in der Mitte der Grundfläche.
"""
import math

from mathutils import Matrix, Vector

from bau import T, material, modell, rund_rechteck


def _ellipse_xz(y, a, zc, c, n):
    """Ellipse in der XZ-Ebene bei y (Halbachsen a in X, c in Z)."""
    return [(a * math.cos(2 * math.pi * k / n), y, zc + c * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _ellipse_xy(z, cx, cy, a, b, n):
    """Ellipse in der XY-Ebene auf Höhe z."""
    return [(cx + a * math.cos(2 * math.pi * k / n), cy + b * math.sin(2 * math.pi * k / n), z) for k in range(n)]


def _schlauch(m, pfad, radien, seg, mat, deckel=(False, True), glatt=40):
    """Rohr mit veränderlichem Radius (Ringe senkrecht zum Pfad); für überwiegend senkrechte Pfade."""
    P = [Vector(p) for p in pfad]
    ringe = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = Vector((1.0, 0.0, 0.0)).cross(t).normalized()
        b = t.cross(n)
        ringe.append([tuple(p + radien[i] * (n * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)))
                      for k in range(seg)])
    m.loft(ringe, mat, deckel=deckel, glatt=glatt)


def _netz_zu(m, punkte, flaechen, mat, glatt=40):
    """Netz mit gemeinsamen Ecken; flaechen = [(Eckindizes, Richtung)], jede Fläche wird zur Richtung gedreht."""
    P = [Vector(p) for p in punkte]
    fertig = []
    for idx, richtung in flaechen:
        n = Vector((0.0, 0.0, 0.0))
        for i in range(len(idx)):
            n += P[idx[i]].cross(P[idx[(i + 1) % len(idx)]])
        fertig.append(list(idx) if n.dot(Vector(richtung)) >= 0 else list(reversed(idx)))
    m.netz(punkte, fertig, mat, glatt=glatt)


def _auf_ellipsoid(c, r, d):
    """Punkt und Normale auf dem Ellipsoid (Mitte c, Halbachsen r) in Richtung d."""
    d = Vector(d).normalized()
    t = 1.0 / math.sqrt(sum((d[i] / r[i]) ** 2 for i in range(3)))
    p = Vector(c) + d * t
    n = Vector(((p[i] - c[i]) / r[i] ** 2 for i in range(3))).normalized()
    return p, n


# ------------------------------------------------------------------------------
# Katze
# ------------------------------------------------------------------------------


@modell("katze")
def katze(m):
    fell = material("stoff", "#c27a3e", "katzenfell")
    hell = material("stoff", "creme", "katzenfell_hell")
    streifen = material("stoff", "#8a4b25", "katzenstreifen")
    auge = material("plastik", "#b9b14a", "katzenauge")
    dunkel = material("plastik", "tiefschwarz", "pupille")
    rosa = material("plastik", "altrosa", "katzennase")
    # Rumpf: Hals (im Kopf) → Brust → Bauch → Hüfte → Hinterteil; heller Latz vorne
    stationen = [(-0.15, 0.03, 0.205, 0.03), (-0.115, 0.052, 0.165, 0.062), (-0.07, 0.06, 0.158, 0.066),
                 (-0.01, 0.057, 0.158, 0.062), (0.05, 0.062, 0.16, 0.064), (0.095, 0.059, 0.163, 0.06),
                 (0.125, 0.04, 0.168, 0.045), (0.14, 0.018, 0.17, 0.02)]
    m.loft([_ellipse_xz(y, a, zc, c, 12) for y, a, zc, c in stationen], fell, deckel=(True, True), glatt=60,
           mats=[hell, fell, fell, fell, fell, fell, fell])

    def am_ruecken(y, k, abstand=0.003):
        """Punkt auf der Rumpfkante k (Winkel 30°·k) bei y, abstand nach außen."""
        for i in range(len(stationen) - 1):
            y0, y1 = stationen[i][0], stationen[i + 1][0]
            if y0 <= y <= y1:
                t = (y - y0) / (y1 - y0)
                a, zc, c = (stationen[i][j] * (1 - t) + stationen[i + 1][j] * t for j in (1, 2, 3))
                w = math.radians(30 * k)
                n = Vector((math.cos(w) / a, 0.0, math.sin(w) / c)).normalized()
                return tuple(Vector((a * math.cos(w), y, zc + c * math.sin(w))) + n * abstand)
        raise ValueError(y)

    # getigert: dunkle Streifen über den Rücken, an den Flanken schmaler und nach hinten gezogen
    for yc in (-0.098, -0.052, -0.022, 0.018, 0.07, 0.108):
        punkte = []
        for k in (1, 2, 3, 4, 5):
            seite = abs(k - 3) / 2
            mitte, halb = yc + 0.006 * seite, 0.007 - 0.0025 * seite
            punkte += [am_ruecken(mitte - halb, k), am_ruecken(mitte + halb, k)]
        flaechen = []
        for i in range(4):
            idx = [2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1]
            mp = sum((Vector(punkte[j]) for j in idx), Vector()) / 4
            flaechen.append((idx, (mp.x, 0.0, mp.z - 0.16)))
        _netz_zu(m, punkte, flaechen, streifen, glatt=60)
    # Kopf, Schnauze, Nase
    kopf_c, kopf_r = (0.0, -0.17, 0.215), (0.052, 0.052, 0.048)
    m.kugel(kopf_c, 0.052, 10, 6, fell, rz=0.048)
    m.kugel((0.0, -0.212, 0.197), 0.024, 8, 4, hell, rz=0.018)
    m.kugel((0.0, -0.232, 0.207), 0.006, 6, 3, rosa, rz=0.0045)
    # Augen: flache Kuppeln mit großer Pupille (Nacht)
    for sx in (-1, 1):
        p, n = _auf_ellipsoid(kopf_c, kopf_r, (sx * 0.42, -0.85, 0.28))
        dreh = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
        m.dreh([(0.0095, 0.0), (0.0075, 0.0025), (0.004, 0.0034), (0.0, 0.0036)], 8, auge,
               M=Matrix.Translation(p - n * 0.0015) @ dreh, w0=0.0, mats=[auge, auge, dunkel], glatt=60)
    # Ohren: dreiseitige Spitzen, innen rosa
    c = Vector(kopf_c)
    for sx in (-1, 1):
        b1, b2, b3 = (c + (Vector(v) - c) * 0.92 for v in ((sx * 0.018, -0.175, 0.255), (sx * 0.044, -0.172, 0.237),
                                                            (sx * 0.03, -0.155, 0.25)))
        spitze = Vector((sx * 0.036, -0.168, 0.28))
        m.poly([b1, b2, spitze], rosa, (0, -1, 0.2))
        m.poly([b2, b3, spitze], fell, (sx, 1, 0.2))
        m.poly([b3, b1, spitze], fell, (-sx, 1, 0.2))
    # Beine: vorne weiße Pfoten, hinten kräftige Oberschenkel
    for sx in (-1, 1):
        m.dreh([(0.0, 0.0), (0.016, 0.0), (0.016, 0.012), (0.013, 0.035), (0.017, 0.135)], 8, fell,
               M=T(sx * 0.03, -0.095, 0.0), w0=0.0, mats=[hell, hell, hell, fell], glatt=60)
        m.dreh([(0.0, 0.0), (0.016, 0.0), (0.016, 0.012), (0.014, 0.04), (0.024, 0.13)], 8, fell,
               M=T(sx * 0.033, 0.085, 0.0), w0=0.0, mats=[fell, fell, fell, fell], glatt=60)
    # Schwanz: nach hinten oben, zur Seite gebogen, helle Spitze
    pfad = [(0.0, 0.125, 0.185), (0.006, 0.16, 0.2), (0.02, 0.19, 0.225), (0.045, 0.208, 0.25), (0.075, 0.21, 0.264),
            (0.1, 0.199, 0.268)]
    ende = Vector((0.128, 0.176, 0.265))
    mitte = Vector(pfad[-1]).lerp(ende, 0.5)
    m.rohr(pfad + [tuple(mitte)], 0.011, 8, fell, deckel=(False, False), glatt=60)
    m.rohr([tuple(mitte), tuple(ende)], 0.011, 8, hell, deckel=(False, True), glatt=60)


# ------------------------------------------------------------------------------
# Person mit Kapuze
# ------------------------------------------------------------------------------


def _am_rumpf(rumpf, z, w_grad, abstand, n=14):
    """Punkt auf dem Rumpf-Loft (Ellipsen-n-Ecke) bei Höhe z und Winkel w_grad, abstand nach außen."""
    for i in range(len(rumpf) - 1):
        z0, z1 = rumpf[i][0], rumpf[i + 1][0]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            a = rumpf[i][1] * (1 - t) + rumpf[i + 1][1] * t
            b = rumpf[i][2] * (1 - t) + rumpf[i + 1][2] * t
            break
    else:
        raise ValueError(z)
    schritt = 360.0 / n
    k = int(w_grad // schritt)
    s = (w_grad - k * schritt) / schritt
    w0, w1 = math.radians(k * schritt), math.radians((k + 1) * schritt)
    p = Vector((a * math.cos(w0), b * math.sin(w0), z)).lerp(Vector((a * math.cos(w1), b * math.sin(w1), z)), s)
    w = math.radians(w_grad)
    normale = Vector((math.cos(w) / a, math.sin(w) / b, 0.0)).normalized()
    return tuple(p + normale * abstand)


@modell("gestalt")
def gestalt(m):
    pulli = material("stoff", "dunkelgrau", "kapuzenpulli")
    hose = material("stoff", "dunkelblau", "jeans")
    schuh = material("plastik", "#2a2826", "schuhe")
    haut = material("stoff", "#b89a85", "haut")
    innen = material("stoff", "tiefschwarz", "kapuze_innen")
    hell = material("plastik", "#cfc9bf", "sohle")
    # Turnschuhe mit heller Sohle (Spitzen vorne, −Y)
    for sx in (-1, 1):
        x = sx * 0.1
        oben = []
        for y, w, h in ((-0.205, 0.07, 0.045), (-0.15, 0.1, 0.062), (-0.05, 0.1, 0.078), (0.04, 0.092, 0.09),
                        (0.085, 0.074, 0.085)):
            r = min(0.02, (h - 0.012) / 2 - 0.001)
            oben.append([(x + px, y, pz) for px, pz in rund_rechteck(-w / 2, 0.012, w / 2, h, r, seg=1)])
        m.loft(oben, schuh, deckel=(True, True), glatt=50)
        sohle = [[(x - w / 2, y, 0.0), (x + w / 2, y, 0.0), (x + w / 2, y, 0.016), (x - w / 2, y, 0.016)]
                 for y, w in ((-0.209, 0.074), (-0.15, 0.106), (-0.05, 0.106), (0.04, 0.098), (0.089, 0.08))]
        m.loft(sohle, hell, deckel=(True, True), glatt=30)
    # Beine (Jeans), oben im Pulli
    for sx in (-1, 1):
        ringe = [_ellipse_xy(z, sx * 0.1, 0.01, r, r * 0.95, 10) for z, r in
                 ((0.06, 0.042), (0.3, 0.054), (0.5, 0.058), (0.75, 0.072), (0.95, 0.075))]
        m.loft(ringe, hose, deckel=(False, False), glatt=60)
    # Rumpf im Kapuzenpulli: enges Bündchen unten, darüber fällt der Stoff etwas weiter
    rumpf = [(0.80, 0.188, 0.125), (0.855, 0.188, 0.125), (0.862, 0.199, 0.13), (0.92, 0.197, 0.127),
             (1.05, 0.19, 0.12), (1.25, 0.205, 0.13), (1.42, 0.215, 0.12), (1.49, 0.17, 0.1), (1.55, 0.09, 0.08)]
    m.loft([_ellipse_xy(z, 0.0, 0.0, a, b, 14) for z, a, b in rumpf], pulli, deckel=(False, True), glatt=40)
    # Bauchtasche: eigene Stofflage 4 mm vor dem Rumpf, an den Seiten schräg offen
    z0, z1 = 0.92, 1.05
    v10, v11 = 360.0 * 10 / 14, 360.0 * 11 / 14
    umriss = [(z0, 232.0), (z0, v10), (z0, v11), (z0, 308.0), (z1, 292.0), (z1, v11), (z1, v10), (z1, 248.0)]
    punkte = [_am_rumpf(rumpf, z, w, 0.004) for z, w in umriss] + [_am_rumpf(rumpf, z, w, -0.002) for z, w in umriss]
    mitte = sum((Vector(p) for p in punkte[:8]), Vector()) / 8
    flaechen = []
    for idx in ([0, 1, 6, 7], [1, 2, 5, 6], [2, 3, 4, 5]):
        mp = sum((Vector(punkte[j]) for j in idx), Vector()) / 4
        flaechen.append((idx, (mp.x, mp.y, 0.0)))
    for i in range(8):
        j = (i + 1) % 8
        flaechen.append(([i, j, 8 + j, 8 + i], tuple((Vector(punkte[i]) + Vector(punkte[j])) / 2 - mitte)))
    _netz_zu(m, punkte, flaechen, pulli, glatt=40)
    # Arme hängen seitlich, Ärmel mit Bündchen, Hände schauen heraus
    for sx in (-1, 1):
        _schlauch(m, [(sx * 0.185, 0.0, 1.42), (sx * 0.225, 0.0, 1.28), (sx * 0.228, 0.01, 1.12),
                      (sx * 0.2234, -0.0129, 0.975), (sx * 0.2233, -0.0137, 0.97), (sx * 0.222, -0.02, 0.93)],
                  [0.05, 0.05, 0.047, 0.046, 0.039, 0.039], 10, pulli)
        m.kugel((sx * 0.222, -0.025, 0.875), 0.038, 8, 5, haut, rz=0.055)
    # Kapuze: außen Stoff, vorne ein gerollter Rand, innen schwarz (kein Gesicht zu sehen)
    kap = [(0.145, 0.0, 1.69, 0.0), (0.12, 0.06, 1.69, 0.08), (0.06, 0.11, 1.70, 0.145), (0.0, 0.125, 1.695, 0.155),
           (-0.06, 0.12, 1.685, 0.15), (-0.10, 0.105, 1.675, 0.135), (-0.112, 0.095, 1.672, 0.125),
           (-0.105, 0.085, 1.672, 0.112), (-0.07, 0.088, 1.68, 0.115), (0.0, 0.085, 1.685, 0.11),
           (0.06, 0.06, 1.69, 0.08), (0.085, 0.0, 1.69, 0.0)]
    ringe = [[(0.0, y, zc)] if a == 0.0 else _ellipse_xz(y, a, zc, c, 14) for y, a, zc, c in kap]
    m.loft(ringe, pulli, glatt=60, mats=[pulli] * 7 + [innen] * 4)
    # Kordeln der Kapuze
    for sx in (-1, 1):
        m.rohr([(sx * 0.035, -0.108, 1.565), (sx * 0.038, -0.13, 1.48), (sx * 0.04, -0.136, 1.38)], 0.004, 6, hell,
               deckel=(False, True), glatt=60)
