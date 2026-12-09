# -*- coding: utf-8 -*-
"""
Sturmfrei – Lebewesen: sitzende Katze und Person mit Kapuze.
Maße in Metern, Blender-Achsen (Z oben, Blick nach −Y). Ursprung unten in der Mitte der Grundfläche.
"""
import math

from mathutils import Matrix, Vector

from bau import material, modell, rund_rechteck


def _ellipse_xz(y, a, zc, c, n):
    """Ellipse in der XZ-Ebene bei y (Halbachsen a in X, c in Z)."""
    return [(a * math.cos(2 * math.pi * k / n), y, zc + c * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _ellipse_xy(z, cx, cy, a, b, n):
    """Ellipse in der XY-Ebene auf Höhe z."""
    return [(cx + a * math.cos(2 * math.pi * k / n), cy + b * math.sin(2 * math.pi * k / n), z) for k in range(n)]


def netz_zu(m, punkte, flaechen, mat, glatt=40):
    """Netz mit gemeinsamen Ecken; flaechen = [(Eckindizes, Richtung)], jede Fläche wird zur Richtung gedreht."""
    P = [Vector(p) for p in punkte]
    fertig = []
    for idx, richtung in flaechen:
        n = Vector((0.0, 0.0, 0.0))
        for i in range(len(idx)):
            n += P[idx[i]].cross(P[idx[(i + 1) % len(idx)]])
        fertig.append(list(idx) if n.dot(Vector(richtung)) >= 0 else list(reversed(idx)))
    m.netz(punkte, fertig, mat, glatt=glatt)


def schlauch(m, pfad, radien, seg, mat, deckel=(False, True), glatt=40, ref=(1.0, 0.0, 0.0), mats=None):
    """Rohr mit veränderlichem Radius, Ringe senkrecht zum Pfad. ref: Richtung, die nie parallel zum Pfad liegt.
    mats: Material pro Abschnitt (Punkt i → i+1)."""
    P = [Vector(p) for p in pfad]
    ringe = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = Vector(ref).cross(t).normalized()
        b = t.cross(n)
        ringe.append([tuple(p + radien[i] * (n * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)))
                      for k in range(seg)])
    m.loft(ringe, mat, deckel=deckel, glatt=glatt, mats=mats)


def ellipsoid_ringe(c, r, seg, ringe, w0=0.0, sx=1.0):
    """Ecken eines Ellipsoids für loft: [Südpol], Ringe …, [Nordpol]. Ecke i liegt beim Winkel w0 + 360°·i/seg
    (Grad, ab +X gegen den Uhrzeigersinn); sx = −1 spiegelt in X."""
    out = [[(c[0], c[1], c[2] - r[2])]]
    for j in range(1, ringe):
        b = -0.5 * math.pi + math.pi * j / ringe
        out.append([(c[0] + sx * r[0] * math.cos(b) * math.cos(math.radians(w0 + 360.0 * i / seg)),
                     c[1] + r[1] * math.cos(b) * math.sin(math.radians(w0 + 360.0 * i / seg)),
                     c[2] + r[2] * math.sin(b)) for i in range(seg)])
    out.append([(c[0], c[1], c[2] + r[2])])
    return out


def _streifen(m, ringe, c, r, quer, hoch, mat, abstand=0.0015):
    """Fellstreifen auf einem Ellipsoid aus ellipsoid_ringe, 1,5 mm über der Oberfläche.
    quer: Punkte über die Breite als (Spalte, u) – u = 0 … 1 zwischen Ecke Spalte und Spalte + 1;
    hoch: Punkte nach oben als (Ring, t) – t = 0 … 1 zwischen Ring und Ring + 1 (Ring 1 = unterster Ring)."""
    seg = len(ringe[1])
    punkte = []
    for j, t in hoch:
        for s, u in quer:
            p = Vector(ringe[j][s % seg]).lerp(Vector(ringe[j][(s + 1) % seg]), u)
            if t > 0:
                q = Vector(ringe[j + 1][s % seg]).lerp(Vector(ringe[j + 1][(s + 1) % seg]), u)
                p = p.lerp(q, t)
            n = Vector(((p[k] - c[k]) / r[k] ** 2 for k in range(3))).normalized()
            punkte.append(tuple(p + n * abstand))
    nq = len(quer)
    flaechen = []
    for a in range(len(hoch) - 1):
        for b in range(nq - 1):
            idx = [a * nq + b, a * nq + b + 1, (a + 1) * nq + b + 1, (a + 1) * nq + b]
            mp = sum((Vector(punkte[i]) for i in idx), Vector()) / 4
            flaechen.append((idx, tuple(mp - Vector(c))))
    netz_zu(m, punkte, flaechen, mat, glatt=60)


def _austritt(c, d, ringe):
    """Wo der Strahl von der Mitte c in Richtung d die (konvexe) Vieleck-Hülle aus ellipsoid_ringe verlässt:
    Punkt und Flächennormale."""
    d = Vector(d).normalized()
    c = Vector(c)
    seg = len(ringe[1])
    dreiecke = []
    for i in range(seg):
        dreiecke.append((ringe[0][0], ringe[1][(i + 1) % seg], ringe[1][i]))
        dreiecke.append((ringe[-1][0], ringe[-2][i], ringe[-2][(i + 1) % seg]))
    for j in range(1, len(ringe) - 2):
        for i in range(seg):
            dreiecke.append((ringe[j][i], ringe[j][(i + 1) % seg], ringe[j + 1][(i + 1) % seg]))
            dreiecke.append((ringe[j][i], ringe[j + 1][(i + 1) % seg], ringe[j + 1][i]))
    best, normale = None, None
    for a, b, e in dreiecke:
        a, b, e = Vector(a), Vector(b), Vector(e)
        n = (b - a).cross(e - a)
        if n.length < 1e-12:
            continue
        n.normalize()
        if n.dot(a - c) < 0:
            n = -n
        nd = n.dot(d)
        if nd <= 1e-9:
            continue
        t = n.dot(a - c) / nd
        if best is None or t < best:
            best, normale = t, n
    return c + d * best, normale


# ------------------------------------------------------------------------------
# Katze
# ------------------------------------------------------------------------------


@modell("katze")
def katze(m):
    fell = material("stoff", "#76716b", "katzenfell_grau")
    dunkel = material("stoff", "#3e3a37", "katzenstreifen_grau")
    auge = material("plastik", "#b9b14a", "katzenauge")
    pupille = material("plastik", "tiefschwarz", "pupille")
    rosa = material("plastik", "altrosa", "katzennase")
    # Rumpf, sitzend: waagrechte Schnitte (z, Mitte y, Halbachse x, Halbachse y) – runder Rücken, Brust vorne
    schnitte = [(0.0, 0.045, 0.052, 0.062), (0.03, 0.04, 0.058, 0.068), (0.065, 0.026, 0.056, 0.064),
                (0.10, 0.006, 0.05, 0.055), (0.135, -0.014, 0.043, 0.046), (0.165, -0.028, 0.036, 0.038),
                (0.20, -0.04, 0.024, 0.024)]
    rumpf = [_ellipse_xy(z, 0.0, cy, a, b, 12) for z, cy, a, b in schnitte]
    m.loft(rumpf, fell, glatt=60)

    def am_rumpf(z, k, abstand=0.003):
        """Punkt auf der Rumpfkante k (30°·k) in Höhe z, abstand nach außen; dazu die Mitte des Schnitts."""
        for i in range(len(schnitte) - 1):
            z0, z1 = schnitte[i][0], schnitte[i + 1][0]
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0)
                p = Vector(rumpf[i][k % 12]).lerp(Vector(rumpf[i + 1][k % 12]), t)
                cy = schnitte[i][1] * (1 - t) + schnitte[i + 1][1] * t
                n = Vector((0.0, 0.0, 0.0))
                for k2 in (k - 1, k):
                    a = Vector(rumpf[i][k2 % 12])
                    b = Vector(rumpf[i][(k2 + 1) % 12])
                    e = Vector(rumpf[i + 1][k2 % 12])
                    fn = (b - a).cross(e - a).normalized()
                    if fn.dot((a + b) / 2 - Vector((0.0, cy, a.z))) < 0:
                        fn = -fn
                    n += fn
                return tuple(p + n.normalized() * abstand), cy
        raise ValueError(z)

    # getigert: dunkle Bänder über Rücken und Flanken, an den Seiten tiefer und schmaler
    for zm, ks in ((0.083, range(1, 6)), (0.118, range(0, 7)), (0.153, range(0, 7))):
        punkte, mitten = [], []
        for k in ks:
            seite = abs(k - 3)
            mitte, halb = zm - 0.004 * seite, 0.006 - 0.0005 * seite
            (p0, cy), (p1, _) = am_rumpf(mitte - halb, k), am_rumpf(mitte + halb, k)
            punkte += [p0, p1]
            mitten.append(cy)
        flaechen = []
        for q in range(len(ks) - 1):
            idx = [2 * q, 2 * q + 2, 2 * q + 3, 2 * q + 1]
            mp = sum((Vector(punkte[i]) for i in idx), Vector()) / 4
            flaechen.append((idx, (mp.x, mp.y - (mitten[q] + mitten[q + 1]) / 2, 0.0)))
        netz_zu(m, punkte, flaechen, dunkel, glatt=60)
    # Hinterbeine: runde Keulen mit je zwei Streifen, davor die Pfoten
    for sx in (-1, 1):
        c, r = (sx * 0.042, 0.05, 0.045), (0.028, 0.055, 0.045)
        keule = ellipsoid_ringe(c, r, 10, 5, sx=sx)
        m.loft(keule, fell, glatt=60)
        hoch = [(1, 0.0), (2, 0.0), (3, 0.0), (4, 0.0)]
        _streifen(m, keule, c, r, [(0, 0.25), (0, 0.6)], hoch, dunkel)
        _streifen(m, keule, c, r, [(9, 0.35), (9, 0.7)], hoch, dunkel)
        m.loft(ellipsoid_ringe((sx * 0.046, -0.014, 0.0095), (0.015, 0.026, 0.0095), 6, 3, sx=sx), fell, glatt=60)
    # Vorderbeine: gerade, unten etwas dickere Pfoten
    for sx in (-1, 1):
        x = sx * 0.022
        schlauch(m, [(x, -0.056, 0.0), (x, -0.056, 0.012), (x, -0.049, 0.07), (x, -0.035, 0.125)],
                 [0.015, 0.016, 0.0115, 0.013], 8, fell, deckel=(True, False), glatt=60)
    # Kopf mit drei Streifen auf der Stirn
    kopf_c, kopf_r = (0.0, -0.045, 0.215), (0.048, 0.044, 0.042)
    kopf = ellipsoid_ringe(kopf_c, kopf_r, 10, 5, w0=18.0)
    m.loft(kopf, fell, glatt=70)
    stirn = [(3, 0.45), (4, 0.0)]
    _streifen(m, kopf, kopf_c, kopf_r, [(6, 0.5), (6, 0.72)], stirn, dunkel)
    _streifen(m, kopf, kopf_c, kopf_r, [(6, 0.9), (7, 0.0), (7, 0.1)], stirn, dunkel)
    _streifen(m, kopf, kopf_c, kopf_r, [(7, 0.28), (7, 0.5)], stirn, dunkel)
    # Schnauze aus zwei kleinen Polstern, darüber die rosa Nase
    for sx in (-1, 1):
        m.loft(ellipsoid_ringe((sx * 0.0095, -0.083, 0.196), (0.012, 0.011, 0.011), 6, 3, sx=sx), fell, glatt=70)
    m.loft(ellipsoid_ringe((0.0, -0.0935, 0.206), (0.0055, 0.004, 0.0042), 6, 3), rosa, glatt=70)
    # große Augen mit runden Pupillen (nachts weit offen)
    for sx in (-1, 1):
        p, n = _austritt(kopf_c, (sx * 0.42, -0.86, 0.22), kopf)
        dreh = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
        m.dreh([(0.0115, 0.0), (0.0068, 0.0042), (0.0, 0.0048)], 8, auge, M=Matrix.Translation(p - n * 0.001) @ dreh,
               w0=0.0, mats=[auge, pupille], glatt=60)
    # Ohren: Spitzen, innen rosa
    cv = Vector(kopf_c)
    for sx in (-1, 1):
        b1, b2, b3 = (cv + (Vector(v) - cv) * 0.8 for v in ((sx * 0.012, -0.062, 0.25), (sx * 0.046, -0.052, 0.236),
                                                             (sx * 0.03, -0.03, 0.252)))
        spitze = Vector((sx * 0.034, -0.046, 0.282))
        m.poly([b1, b2, spitze], rosa, (0, -1, 0.3))
        m.poly([b2, b3, spitze], fell, (sx, 0.6, 0.3))
        m.poly([b3, b1, spitze], fell, (-sx, 0.6, 0.3))
    # Schwanz liegt nach hinten auf dem Boden und biegt zur Seite, geringelt, die Spitze dunkel und etwas hoch
    pfad = [(0.0, 0.085, 0.028), (0.0, 0.112, 0.0135), (0.008, 0.155, 0.0125), (0.028, 0.2, 0.012),
            (0.058, 0.243, 0.0115), (0.09, 0.282, 0.011), (0.11, 0.315, 0.016), (0.12, 0.342, 0.026),
            (0.121, 0.356, 0.038)]
    radien = [0.013, 0.013, 0.012, 0.0115, 0.011, 0.0102, 0.0095, 0.0085, 0.005]
    schlauch(m, pfad, radien, 8, fell, deckel=(False, True), glatt=60, ref=(0.0, 0.0, 1.0),
             mats=[fell, fell, dunkel, fell, dunkel, fell, dunkel, dunkel])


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


def _aufnaht(m, rumpf, umriss, mat, aussen=0.003, innen=-0.002):
    """Aufgesetztes Stoffstück auf dem Rumpf: umriss = [(z, Winkel)] im Umlauf, alle Punkte auf einer Fläche."""
    n = len(umriss)
    punkte = [_am_rumpf(rumpf, z, w, aussen) for z, w in umriss] + [_am_rumpf(rumpf, z, w, innen) for z, w in umriss]
    mitte = sum((Vector(p) for p in punkte[:n]), Vector()) / n
    flaechen = [(list(range(n)), (mitte.x, mitte.y, 0.0))]
    for i in range(n):
        j = (i + 1) % n
        flaechen.append(([i, j, n + j, n + i], tuple((Vector(punkte[i]) + Vector(punkte[j])) / 2 - mitte)))
    netz_zu(m, punkte, flaechen, mat, glatt=40)


@modell("gestalt")
def gestalt(m):
    jacke = material("stoff", "#232220", "kapuzenjacke")
    hose = material("stoff", "#1a1b1d", "hose_dunkel")
    schuh = material("stoff", "#151514", "schuhe_dunkel")
    innen = material("stoff", "tiefschwarz", "kapuze_innen")
    haende = material("stoff", "#2b2623", "handschuhe")
    naht = material("stoff", "#3a3836", "reissverschluss")
    # Schuhe mit etwas hellerer Sohle (Spitzen vorne, −Y)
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
        m.loft(sohle, naht, deckel=(True, True), glatt=30)
    # Beine, oben im Rumpf
    for sx in (-1, 1):
        ringe = [_ellipse_xy(z, sx * 0.1, 0.01, r, r * 0.95, 10) for z, r in
                 ((0.06, 0.042), (0.3, 0.054), (0.5, 0.058), (0.75, 0.072), (0.95, 0.075))]
        m.loft(ringe, hose, deckel=(False, False), glatt=60)
    # Rumpf in der Kapuzenjacke: enges Bündchen unten, darüber fällt der Stoff etwas weiter
    rumpf = [(0.80, 0.188, 0.125), (0.855, 0.188, 0.125), (0.862, 0.199, 0.13), (0.92, 0.197, 0.127),
             (1.05, 0.19, 0.12), (1.25, 0.205, 0.13), (1.42, 0.215, 0.12), (1.49, 0.17, 0.1), (1.55, 0.09, 0.08)]
    m.loft([_ellipse_xy(z, 0.0, 0.0, a, b, 14) for z, a, b in rumpf], jacke, deckel=(False, True), glatt=40)
    # Reißverschluss vorne in der Mitte vom Bündchen bis zum Hals: Streifen über alle Rumpf-Abschnitte
    zs = [z for z, _, _ in rumpf[:-1]]
    n = len(zs)
    punkte = ([_am_rumpf(rumpf, z, w, 0.003) for z in zs for w in (268.5, 271.5)]
              + [_am_rumpf(rumpf, z, w, -0.002) for z in zs for w in (268.5, 271.5)])
    off = 2 * n
    flaechen = []
    for i in range(n - 1):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
        flaechen += [([a, b, c, d], (0.0, -1.0, 0.0)), ([a, d, off + d, off + a], (-1.0, 0.0, 0.0)),
                     ([b, c, off + c, off + b], (1.0, 0.0, 0.0))]
    flaechen += [([0, 1, off + 1, off], (0.0, 0.0, -1.0)),
                 ([2 * n - 2, 2 * n - 1, off + 2 * n - 1, off + 2 * n - 2], (0.0, 0.0, 1.0))]
    netz_zu(m, punkte, flaechen, naht, glatt=40)
    # zwei schräge Seitentaschen (Paspel)
    for w_aussen, w_innen in ((236.0, 250.0), (304.0, 290.0)):
        _aufnaht(m, rumpf, [(0.93, w_aussen), (1.032, w_innen), (1.048, w_innen), (0.946, w_aussen)], jacke)
    # Arme hängen locker, Ärmel mit Bündchen, dunkle Handschuhe
    for sx in (-1, 1):
        schlauch(m, [(sx * 0.185, 0.0, 1.42), (sx * 0.225, 0.0, 1.28), (sx * 0.228, 0.01, 1.12),
                     (sx * 0.2234, -0.0129, 0.975), (sx * 0.2233, -0.0137, 0.97), (sx * 0.222, -0.02, 0.93)],
                 [0.05, 0.05, 0.047, 0.046, 0.039, 0.039], 10, jacke)
        m.kugel((sx * 0.222, -0.025, 0.875), 0.038, 8, 5, haende, rz=0.055)
    # Kapuze: außen Stoff, vorne ein gerollter Rand, innen schwarz – das Gesicht ist nur eine dunkle Fläche
    kap = [(0.145, 0.0, 1.69, 0.0), (0.12, 0.06, 1.69, 0.08), (0.06, 0.11, 1.70, 0.145), (0.0, 0.125, 1.695, 0.155),
           (-0.06, 0.12, 1.685, 0.15), (-0.10, 0.105, 1.675, 0.135), (-0.112, 0.095, 1.672, 0.125),
           (-0.105, 0.085, 1.672, 0.112), (-0.07, 0.088, 1.68, 0.115), (0.0, 0.085, 1.685, 0.11),
           (0.06, 0.06, 1.69, 0.08), (0.085, 0.0, 1.69, 0.0)]
    ringe = [[(0.0, y, zc)] if a == 0.0 else _ellipse_xz(y, a, zc, c, 14) for y, a, zc, c in kap]
    m.loft(ringe, jacke, glatt=60, mats=[jacke] * 7 + [innen] * 4)
    # Kordeln der Kapuze
    for sx in (-1, 1):
        m.rohr([(sx * 0.035, -0.108, 1.565), (sx * 0.038, -0.13, 1.48), (sx * 0.04, -0.136, 1.38)], 0.004, 6, naht,
               deckel=(False, True), glatt=60)
