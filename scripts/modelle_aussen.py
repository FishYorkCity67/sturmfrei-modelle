# -*- coding: utf-8 -*-
"""
Sturmfrei – außen: Autos, Nachbarhäuser, Straße, Garten.
Ursprung unten in der Mitte, Vorderseite −Y (Autos: Front nach −Y; Häuser: Haustür nach −Y).
Nachts sieht man vor allem Umrisse, nasse Flächen und Lichter: Lack und Dächer sind darum glatter (nass).
"""
import math
import random

from mathutils import Vector

from bau import R, T, material, modell, platte3d, rechteck, rund_rechteck
from modelle_tueren import rechteck_pfad

# ------------------------------------------------------------------------------
# Autos
# ------------------------------------------------------------------------------


def _ring_auto(y, w, zb, zs, zbelt, gw, zt):
    """Querschnitt (12 Punkte, von vorn gesehen gegen den Uhrzeigersinn): rechts unten → oben, links oben → unten."""
    rechts = [(w * 0.86, zb), (w * 0.985, zb + 0.07), (w, zs), (w * 0.975, zbelt), (gw, zt - 0.05), (gw * 0.86, zt)]
    links = [(-x, z) for x, z in reversed(rechts)]
    return [(x, y, z) for x, z in rechts + links]


def _mit_radlauf(stationen, achsen, rad_r, r_lauf=0.40):
    """Runde Radläufe: Querschnitte im Bereich ±0,45 m um jede Achse durch einen Bogen ersetzen (Unterkante der
    Karosserie folgt einem Kreis mit r_lauf um die Radmitte); die übrigen Werte werden dazwischen gemittelt."""
    st = [list(s) for s in sorted(stationen)]

    def wert(y):
        for a, b in zip(st, st[1:]):
            if a[0] <= y <= b[0]:
                t = (y - a[0]) / (b[0] - a[0])
                return [y] + [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
        raise ValueError(y)

    for ya in achsen:
        neu = [wert(ya + dy) for dy in (-0.42, -0.34, -0.24, -0.12, 0.0, 0.12, 0.24, 0.34, 0.42)]
        st = sorted([s for s in st if min(abs(s[0] - n[0]) for n in neu) > 0.03] + neu)
    for s in st:
        for ya in achsen:
            dy = s[0] - ya
            if abs(dy) <= 0.425:
                s[2] = max(s[2], rad_r + math.sqrt(max(r_lauf ** 2 - dy ** 2, 0.0)) * 0.92)
                s[3] = max(s[3], s[2] + 0.03)
    return [tuple(s) for s in st]


def _auto(m, stationen, glas_frontscheibe, glas_seite, b_saeule, achsen, rad_r, rad_x, lack, glas, dunkel, gummi,
          felge, licht_vorn, licht_hinten, schild, spiegel_y):
    """Karosserie aus Querschnitten entlang Y, Räder, Lichter, Kennzeichen, Spiegel, Türfugen und Griffe."""
    stationen = _mit_radlauf(stationen, achsen, rad_r)
    ringe = [_ring_auto(*s) for s in stationen]
    n = len(ringe[0])
    pkt = [p for r in ringe for p in r]
    fl, mats = [], []
    for j in range(len(ringe) - 1):
        ym = (stationen[j][0] + stationen[j + 1][0]) / 2
        for k in range(n):
            k2 = (k + 1) % n
            a, b = j * n + k, (j + 1) * n + k
            a2, b2 = j * n + k2, (j + 1) * n + k2
            fl.append([a, b, b2, a2])
            mat = lack
            if k == 11:
                mat = dunkel
            elif glas_frontscheibe[0] <= ym <= glas_frontscheibe[1] and k in (3, 4, 5, 6, 7):
                mat = glas
            elif glas_seite[0] <= ym <= glas_seite[1] and k in (3, 7) and not (b_saeule[0] <= ym <= b_saeule[1]):
                mat = glas
            mats.append(mat)
    # Front (lack) und Heck: unten Lack, oben die Heckscheibe
    fl.append(list(range(n)))
    mats.append(lack)
    h0 = (len(ringe) - 1) * n
    oben = [h0 + k for k in (3, 4, 5, 6, 7, 8)]
    unten = [h0 + k for k in (8, 9, 10, 11, 0, 1, 2, 3)]
    fl.append(list(reversed(oben)))
    mats.append(glas)
    fl.append(list(reversed(unten)))
    mats.append(lack)
    m.netz(pkt, fl, mats, glatt=40)
    y0, y1 = stationen[0][0], stationen[-1][0]
    s0, s1 = stationen[0], stationen[-1]
    # Lichter vorn (aus), Kühlergrill, Kennzeichen vorn; Rückleuchten, Kennzeichen hinten
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.48, sx * s0[1] * 0.92))
        m.rf("-y", y0 - 0.002, (x0, x1), (s0[3] - 0.13, s0[3] - 0.03), licht_vorn)
        x0, x1 = sorted((sx * 0.5, sx * s1[1] * 0.93))
        m.rf("+y", y1 + 0.002, (x0, x1), (s1[4] - 0.2, s1[4] - 0.06), licht_hinten)
    m.rf("-y", y0 - 0.002, (-0.4, 0.4), (s0[3] - 0.17, s0[3] - 0.04), dunkel)
    m.rf("-y", y0 - 0.003, (-0.26, 0.26), (s0[2] - 0.08, s0[2] + 0.03), schild)
    m.rf("+y", y1 + 0.003, (-0.26, 0.26), (s1[2] - 0.02, s1[2] + 0.09), schild)
    # Stoßfänger (dunkel) vorn und hinten
    m.quader((-s0[1] * 0.95, y0 - 0.03, s0[2] - 0.12), (s0[1] * 0.95, y0 + 0.08, s0[2] - 0.08), dunkel, fase=0.01)
    m.quader((-s1[1] * 0.95, y1 - 0.08, s1[2] - 0.1), (s1[1] * 0.95, y1 + 0.03, s1[2] - 0.06), dunkel, fase=0.01)
    # Räder: Reifen (gummi) und Felge
    reifen = [(rad_r * 0.62, -0.105), (rad_r * 0.86, -0.108), (rad_r * 0.98, -0.085), (rad_r, 0.0),
              (rad_r * 0.98, 0.085), (rad_r * 0.86, 0.108), (rad_r * 0.62, 0.105)]
    for y in achsen:
        for sx in (-1, 1):
            M = T(sx * rad_x, y, rad_r) @ R(90 * sx, "Y")
            m.dreh(reifen, 16, gummi, M=M, glatt=60, roh=True)
            m.dreh([(rad_r * 0.62, 0.1), (rad_r * 0.58, 0.085), (rad_r * 0.2, 0.07), (0.0, 0.075)], 16, felge, M=M,
                   glatt=45, roh=True)
    # Außenspiegel, Türfugen, Griffe
    zs = stationen[len(stationen) // 2][4]
    for sx in (-1, 1):
        w = stationen[len(stationen) // 2][1]
        x0, x1 = sorted((sx * (w - 0.02), sx * (w + 0.12)))
        m.quader((x0, spiegel_y - 0.05, zs + 0.02), (x1, spiegel_y + 0.06, zs + 0.13), lack, fase=0.015)
        m.rf("+x" if sx > 0 else "-x", sx * (w * 0.975 + 0.003), (spiegel_y - 0.04, spiegel_y + 0.05),
             (zs + 0.03, zs + 0.11), dunkel)
        for y in (b_saeule[0] + 0.04, b_saeule[1] + 0.9):
            m.rf("+x" if sx > 0 else "-x", sx * (w + 0.002), (y - 0.003, y + 0.003), (0.3, zs - 0.02), dunkel)
        for y in (b_saeule[0] - 0.25, b_saeule[1] + 0.6):
            m.rf("+x" if sx > 0 else "-x", sx * (w + 0.003), (y - 0.07, y + 0.07), (zs - 0.12, zs - 0.09), dunkel)


@modell("auto_kombi")
def auto_kombi(m):
    lack = material("lack", "#3d4652", "kombi_lack", rau=0.2)
    glas = material("glas", "#1f262c", "autoscheibe")
    dunkel = material("plastik", "#1f1f1f", "auto_kunststoff")
    gummi = material("gummi", "#232221", "autoreifen")
    felge = material("metall", "#8a8d90", "felge", rau=0.3)
    vorn = material("leuchtend", "#e8e6df", "scheinwerfer", emit=0)
    hinten = material("leuchtend", "#7a1d18", "ruecklicht", emit=0)
    schild = material("schild", "#d9d6cf", "kennzeichen")
    st = [(-2.35, 0.80, 0.28, 0.45, 0.62, 0.70, 0.66), (-2.26, 0.87, 0.20, 0.50, 0.72, 0.78, 0.76),
          (-1.82, 0.89, 0.20, 0.52, 0.80, 0.82, 0.84), (-1.40, 0.90, 0.64, 0.66, 0.85, 0.84, 0.88),
          (-1.00, 0.90, 0.22, 0.54, 0.88, 0.84, 0.93), (-0.30, 0.90, 0.19, 0.55, 0.93, 0.72, 1.47),
          (-0.04, 0.90, 0.19, 0.55, 0.94, 0.72, 1.49), (0.04, 0.90, 0.19, 0.55, 0.94, 0.72, 1.49),
          (0.98, 0.90, 0.22, 0.55, 0.95, 0.72, 1.48), (1.40, 0.90, 0.64, 0.66, 0.95, 0.72, 1.47),
          (1.82, 0.90, 0.22, 0.55, 0.96, 0.72, 1.46), (2.20, 0.88, 0.24, 0.55, 0.96, 0.70, 1.42),
          (2.35, 0.84, 0.30, 0.55, 0.92, 0.66, 1.36)]
    _auto(m, st, (-1.0, -0.3), (-0.3, 2.2), (-0.04, 0.04), (-1.40, 1.40), 0.32, 0.785, lack, glas, dunkel, gummi,
          felge, vorn, hinten, schild, -0.9)
    m.ausrichten(z="unten")


@modell("auto_klein")
def auto_klein(m):
    lack = material("lack", "#6e3a33", "kleinwagen_lack", rau=0.2)
    glas = material("glas", "#1f262c", "autoscheibe")
    dunkel = material("plastik", "#1f1f1f", "auto_kunststoff")
    gummi = material("gummi", "#232221", "autoreifen")
    felge = material("metall", "#8a8d90", "felge", rau=0.3)
    vorn = material("leuchtend", "#e8e6df", "scheinwerfer", emit=0)
    hinten = material("leuchtend", "#7a1d18", "ruecklicht", emit=0)
    schild = material("schild", "#d9d6cf", "kennzeichen")
    st = [(-1.90, 0.76, 0.28, 0.45, 0.62, 0.66, 0.66), (-1.82, 0.82, 0.20, 0.50, 0.72, 0.74, 0.76),
          (-1.52, 0.84, 0.20, 0.52, 0.80, 0.78, 0.84), (-1.15, 0.85, 0.62, 0.64, 0.84, 0.80, 0.88),
          (-0.80, 0.85, 0.22, 0.54, 0.88, 0.78, 0.93), (-0.20, 0.85, 0.19, 0.55, 0.93, 0.68, 1.48),
          (0.10, 0.85, 0.19, 0.55, 0.94, 0.68, 1.49), (0.18, 0.85, 0.19, 0.55, 0.94, 0.68, 1.49),
          (0.88, 0.85, 0.22, 0.55, 0.95, 0.68, 1.48), (1.25, 0.85, 0.62, 0.64, 0.95, 0.68, 1.46),
          (1.62, 0.85, 0.22, 0.55, 0.95, 0.68, 1.45), (1.80, 0.83, 0.26, 0.55, 0.95, 0.66, 1.42),
          (1.90, 0.80, 0.32, 0.55, 0.92, 0.62, 1.30)]
    _auto(m, st, (-0.8, -0.2), (-0.2, 1.62), (0.10, 0.18), (-1.15, 1.25), 0.30, 0.735, lack, glas, dunkel, gummi,
          felge, vorn, hinten, schild, -0.7)
    m.ausrichten(z="unten")


# ------------------------------------------------------------------------------
# Nachbarhäuser
# ------------------------------------------------------------------------------


def _fenster(m, M, b, h, rahmen, glas, bank, licht=None, rollo=None, rollo_anteil=0.0, vorhang=None):
    """Fenster vor einer Wand (Wandfläche bei Y = 0 im Rahmen M, Fenster nach −Y): Rahmen, Glas (oder Licht),
    Fensterbank, ggf. Rollladen (Anteil von oben) und Vorhang hinter dem Glas."""
    with m.trafo(M):
        prof = [(-0.04, 0.0), (-0.04, -0.06), (0.04, -0.06), (0.04, 0.0)]
        m.sweep(rechteck_pfad(-b / 2, 0.04, b / 2, h - 0.04), prof, rahmen, normale=(0, 1, 0), zu=True, offen=True)
        m.rf("-y", -0.04, (-b / 2 + 0.04, b / 2 - 0.04), (0.08, h - 0.08), licht if licht is not None else glas)
        if vorhang is not None:
            m.rf("-y", -0.041, (b / 2 - 0.3, b / 2 - 0.04), (0.08, h - 0.08), vorhang)
        if b > 0.9:
            m.quader((-0.03, -0.058, 0.08), (0.03, -0.04, h - 0.08), rahmen, fase=0.005, ohne="+y")
        m.quader((-b / 2 - 0.05, -0.13, -0.03), (b / 2 + 0.05, 0.0, 0.0), bank, fase=0.01, ohne="+y")
        if rollo is not None and rollo_anteil > 0:
            m.quader((-b / 2 + 0.04, -0.075, h - 0.04 - (h - 0.12) * rollo_anteil), (b / 2 - 0.04, -0.062, h - 0.04),
                     rollo, fase=0.003, ohne="+y")
        m.quader((-b / 2 - 0.06, -0.08, h), (b / 2 + 0.06, 0.0, h + 0.22), rollo or rahmen, fase=0.01, ohne="+y")


def _haus(m, W, D, wand_h, first, putz, sockel, dach, rahmen, glas, licht, tuer, metall, fenster_plan, zf=5.98):
    """Anderthalbgeschossiges Haus: Grundfläche 2W × 2D, Traufe auf wand_h, Satteldach mit 0,4 m Überstand und First
    auf 6,0 m (Grenze des Formats: jede Koordinate höchstens 6000 mm). first = "x": Traufe vorn, Giebel links und
    rechts; "y": Giebel vorn und hinten. Obergeschoss-Fenster sitzen in den Giebeln.
    fenster_plan: [(Seite, x, z, b, h, licht?, rollo-Anteil), …].
    Höchstens 8 Materialien: Rollläden in Rahmenweiß, Fensterbänke wie die Regenrinnen, Türlampe wie das Fensterlicht."""
    bank, rollo, lampe = metall, rahmen, licht
    ue = 0.4
    dicke = 0.2
    m.quader((-W, -D, 0.0), (W, D, wand_h), putz, fase=0.01)
    m.quader((-W - 0.015, -D - 0.015, 0.0), (W + 0.015, D + 0.015, 0.45), sockel, fase=0.01, ohne="-z")
    tr = wand_h - 0.1                                    # Traufe (Unterkante Dach außen)
    zr = zf - 0.09 - dicke / 2                           # Dachfläche am First (Mitte der Platte)
    if first == "x":
        for sy in (-1, 1):
            ecken = [(-W - ue, sy * (D + ue), tr), (W + ue, sy * (D + ue), tr), (W + ue, 0.0, zr), (-W - ue, 0.0, zr)]
            platte3d(m, ecken, dicke, dach, oben=(0, sy * 0.4, 1))
        for sx in (-1, 1):
            m.poly([(sx * W, -D, wand_h), (sx * W, D, wand_h), (sx * W, 0.0, zr - 0.25)], putz, (sx, 0, 0))
        m.rohr([(-W - ue, 0.0, zf - 0.09), (W + ue, 0.0, zf - 0.09)], 0.085, 8, dach, roh=True, deckel=(True, True))
        rinnen = [((-W - ue, sy * (D + ue + 0.02)), (W + ue, sy * (D + ue + 0.02)), sy) for sy in (-1, 1)]
    else:
        for sx in (-1, 1):
            ecken = [(sx * (W + ue), D + ue, tr), (sx * (W + ue), -D - ue, tr), (0.0, -D - ue, zr), (0.0, D + ue, zr)]
            platte3d(m, ecken, dicke, dach, oben=(sx * 0.4, 0, 1))
        for sy in (-1, 1):
            m.poly([(-W, sy * D, wand_h), (W, sy * D, wand_h), (0.0, sy * D, zr - 0.25)], putz, (0, sy, 0))
        m.rohr([(0.0, -D - ue, zf - 0.09), (0.0, D + ue, zf - 0.09)], 0.085, 8, dach, roh=True, deckel=(True, True))
        rinnen = [((sx * (W + ue + 0.02), -D - ue), (sx * (W + ue + 0.02), D + ue), sx) for sx in (-1, 1)]
    # Schornstein (auf der hinteren Dachfläche, unter der Formatgrenze), Regenrinnen, Fallrohre
    m.quader((W * 0.35, 0.9, wand_h), (W * 0.35 + 0.5, 1.4, zf - 0.08), sockel, fase=0.02)
    m.quader((W * 0.35 - 0.04, 0.86, zf - 0.08), (W * 0.35 + 0.54, 1.44, zf), dach, fase=0.01)
    for (a0, b0), (a1, b1), s in rinnen:
        m.rohr([(a0, b0, tr - 0.04), (a1, b1, tr - 0.04)], 0.06, 8, metall, roh=True, deckel=(True, True))
        for e in (-1, 1):
            if first == "x":
                x, y_r, y_w = e * (W - 0.1), b0, s * (D + 0.06)
                m.rohr([(x, y_r, tr - 0.06), (x, y_w, tr - 0.3), (x, y_w, 0.1), (x, s * (D + 0.18), 0.02)], 0.045, 8,
                       metall, roh=True)
            else:
                y, x_r, x_w = e * (D - 0.1), a0, s * (W + 0.06)
                m.rohr([(x_r, y, tr - 0.06), (x_w, y, tr - 0.3), (x_w, y, 0.1), (s * (W + 0.18), y, 0.02)], 0.045, 8,
                       metall, roh=True)
    # Fenster nach Plan
    drehung = {"vorn": (0.0, -D, 0.0), "hinten": (180.0, D, 0.0), "links": (-90.0, 0.0, -W), "rechts": (90.0, 0.0, W)}
    for i, (seite, x, z, b, h, an, ra) in enumerate(fenster_plan):
        w, yy, xx = drehung[seite]
        if seite in ("vorn", "hinten"):
            M = T(x if seite == "vorn" else -x, yy, z) @ R(w, "Z")
        else:
            M = T(xx, x if seite == "rechts" else -x, z) @ R(w, "Z")
        _fenster(m, M, b, h, rahmen, glas, bank, licht if an else None, rollo, ra)
    # Haustür mit Glasstreifen, Vordach, Lampe, Hausnummer, Stufen
    xd = -1.6
    with m.trafo(T(xd, -D, 0.45)):
        m.quader((-0.55, -0.06, 0.0), (0.55, 0.0, 2.25), rahmen, fase=0.01, ohne="+y")
        m.quader((-0.48, -0.07, 0.03), (0.48, -0.06, 2.18), tuer, fase=0.005)
        m.rf("-y", -0.071, (0.15, 0.3), (0.35, 1.95), licht)
        m.zyl((-0.38, -0.07, 1.05), (-0.38, -0.13, 1.05), 0.012, 8, metall, roh=True)
        m.quader((-0.85, -0.8, 2.45), (0.85, 0.0, 2.52), metall, fase=0.01)
        m.quader((0.7, -0.14, 1.85), (0.82, -0.06, 2.05), metall, fase=0.008)
        m.rf("-y", -0.141, (0.715, 0.805), (1.87, 2.03), lampe)
    for k, (tief, h) in enumerate(((0.9, 0.15), (0.6, 0.3), (0.3, 0.45))):
        m.quader((xd - 0.8, -D - tief, 0.0), (xd + 0.8, -D, h), sockel, fase=0.01, ohne="+y")


def _plan(first, licht_idx, rollo):
    """Fensterplan: Erdgeschoss rundum, Obergeschoss in den beiden Giebeln; licht_idx: welche brennen;
    rollo: {Index: Anteil}."""
    plan = [("vorn", x, 0.95, 1.1 if x > 1 else 0.9, 1.3) for x in (-3.0, 1.2, 3.1)]
    plan += [("hinten", x, 0.95, 1.2 if x < 0 else 0.9, 1.3) for x in (-3.0, -1.0, 1.2, 3.2)]
    plan += [(s, x, 0.95, 0.8, 1.2) for s in ("links", "rechts") for x in (-1.8, 1.8)]
    giebel = ("links", "rechts") if first == "x" else ("vorn", "hinten")
    plan += [(s, x, 3.45, 0.8, 1.1) for s in giebel for x in (-1.0, 1.0)]
    return [(s, x, z, b, h, i in licht_idx, rollo.get(i, 0.0)) for i, (s, x, z, b, h) in enumerate(plan)]


def _haus_materialien(putz_farbe, dach_farbe, tuer_farbe):
    return dict(
        putz=material("beton", putz_farbe, "fassade_" + putz_farbe[1:], rau=0.75),
        sockel=material("beton", "#6f6b64", "sockel_dunkel", rau=0.6),
        dach=material("beton", dach_farbe, "dach_" + dach_farbe[1:], rau=0.3),
        rahmen=material("lack", "#d8d4cb", "fensterrahmen", rau=0.3),
        glas=material("glas", "#1b2228", "fensterglas_nacht"),
        licht=material("leuchtend", "#e9c48a", "fensterlicht_warm", emit=1.2),
        tuer=material("lack", tuer_farbe, "haustuer_" + tuer_farbe[1:], rau=0.3),
        metall=material("metall", "#6f7173", "regenrinne", rau=0.3),
    )


@modell("nachbarhaus_1")
def nachbarhaus_1(m):
    mt = _haus_materialien("#cfc8b8", "#3a3836", "#2e4a3d")
    W, D = 4.6, 4.1
    _haus(m, W, D, 3.2, "x", fenster_plan=_plan("x", {1, 4, 12, 15}, {0: 0.6, 5: 1.0, 7: 0.4, 13: 0.8}), **mt)
    m.ausrichten(z="unten")


@modell("nachbarhaus_2")
def nachbarhaus_2(m):
    mt = _haus_materialien("#c2b39a", "#4a3630", "#5a4636")
    W, D = 4.6, 4.1
    _haus(m, W, D, 3.4, "y", fenster_plan=_plan("y", {2, 6, 11, 14}, {1: 1.0, 4: 0.5, 8: 0.7, 13: 1.0}), **mt)
    m.ausrichten(z="unten")


# ------------------------------------------------------------------------------
# Straße
# ------------------------------------------------------------------------------


@modell("strassenlaterne")
def strassenlaterne(m):
    mast = material("metall", "#3d3f41", "laternenmast", rau=0.35)
    licht = material("leuchtend", "#f2d6a2", "laternenlicht", emit=2.0)
    # Aufsatzleuchte auf konischem Mast, 5,5 m
    m.dreh([(0.0, 0.0), (0.14, 0.0), (0.14, 0.03), (0.11, 0.06), (0.09, 0.5), (0.075, 0.55), (0.055, 4.95),
            (0.07, 4.98), (0.07, 5.03)], 16, mast, glatt=40, roh=True)
    m.dreh([(0.06, 5.03), (0.2, 5.06), (0.22, 5.08), (0.17, 5.33), (0.0, 5.33)], 20, licht, glatt=40, roh=True)
    m.dreh([(0.17, 5.32), (0.25, 5.36), (0.24, 5.39), (0.1, 5.47), (0.03, 5.49), (0.0, 5.5)], 20, mast, glatt=45,
           roh=True)
    # Wartungsklappe am Mastfuß
    m.quader((-0.05, -0.105, 0.2), (0.05, -0.085, 0.38), mast, fase=0.005)


@modell("bordstein")
def bordstein(m):
    beton = material("beton", "#8e8a84", "bordstein", rau=0.55)
    # Hochbord: Straßenseite (−Y) mit Fase, 1 m lang
    prof = [(0.075, 0.0), (0.075, 0.30), (-0.045, 0.30), (-0.075, 0.27), (-0.075, 0.0)]
    m.sweep([(-0.5, 0, 0), (0.5, 0, 0)], prof, beton, normale=(0, 0, 1), deckel=(True, True))


@modell("gully")
def gully(m):
    guss = material("metall", "#2e2d2b", "gusseisen_gully", rau=0.5)
    loch = material("plastik", "#0f0f0f", "gully_schacht")
    m.rf("+z", 0.015, (-0.22, 0.22), (-0.22, 0.22), loch)
    for x0, y0, x1, y1 in ((-0.25, -0.25, 0.25, -0.22), (-0.25, 0.22, 0.25, 0.25), (-0.25, -0.22, -0.22, 0.22),
                           (0.22, -0.22, 0.25, 0.22)):
        m.quader((x0, y0, 0.0), (x1, y1, 0.06), guss, fase=0.004, ohne="-z")
    for k in range(9):
        x = -0.2 + k * 0.05
        m.quader((x - 0.01, -0.22, 0.025), (x + 0.01, 0.22, 0.058), guss, fase=0.003, ohne="-z -y +y")
    m.quader((-0.22, -0.01, 0.025), (0.22, 0.01, 0.055), guss, fase=0.003, ohne="-z -x +x")


@modell("verkehrsschild")
def verkehrsschild(m):
    alu = material("metall", "#a7aaad", "schildmast", rau=0.4)
    schild = material("schild", "#d6d3cc", "zone30")
    rueck = material("metall", "#6f7173", "schild_rueckseite", rau=0.4)
    m.zyl((0, 0, 0.0), (0, 0, 2.58), 0.03, 12, alu, roh=True, deckel=(False, False))
    m.dreh([(0.0315, 2.58), (0.032, 2.59), (0.0, 2.6)], 12, alu, roh=True)
    # Tempo-30-Zone: Schild 42 × 60 cm (Bild legt das Spiel auf, UV 0–1), Rand aus Alu, Rückseite grau
    m.quader((-0.21, -0.042, 2.0), (0.21, -0.034, 2.6), rueck, fase=0.003)
    m.rf("-y", -0.043, (-0.2, 0.2), (2.01, 2.59), schild)
    for z in (2.12, 2.48):
        m.quader((-0.04, -0.034, z - 0.02), (0.04, -0.028, z + 0.02), alu, fase=0.002)
        m.dreh([(0.034, -0.02), (0.034, 0.02), (0.0, 0.02)], 12, alu, M=T(0, 0, z), roh=True)


# ------------------------------------------------------------------------------
# Garten
# ------------------------------------------------------------------------------


@modell("gartenhaus")
def gartenhaus(m):
    holz = material("holz", "#7d6247", "gartenhaus_holz", rau=0.7)
    fuge = material("holz", "#3f3024", "gartenhaus_fuge")
    pappe = material("gummi", "#2a2826", "dachpappe", rau=0.5)
    glas = material("glas", "#1b2228", "gartenhaus_fenster")
    metall = material("metall", "#4a4c4e", "gartenhaus_beschlag")
    W, D, he, hf = 1.1, 0.9, 1.75, 2.15
    m.quader((-W - 0.05, -D - 0.05, 0.0), (W + 0.05, D + 0.05, 0.08), holz, fase=0.01)
    m.quader((-W, -D, 0.08), (W, D, he), holz, fase=0.01, ohne="+z")
    for sy in (-1, 1):
        m.poly([(-W, sy * D, he), (W, sy * D, he), (0.0, sy * D, hf - 0.05)], holz, (0, sy, 0))
    # senkrechte Bretterfugen an den Giebelseiten und Seiten
    for k in range(1, 18):
        x = -W + k * (2 * W / 18)
        for sy in (-1, 1):
            ztop = he + (hf - 0.05 - he) * (1 - abs(x) / W)
            m.rf("-y" if sy < 0 else "+y", sy * (D + 0.001), (x - 0.004, x + 0.004), (0.1, ztop - 0.02), fuge)
    for k in range(1, 14):
        y = -D + k * (2 * D / 14)
        for sx in (-1, 1):
            m.rf("+x" if sx > 0 else "-x", sx * (W + 0.001), (y - 0.004, y + 0.004), (0.1, he - 0.02), fuge)
    # Satteldach (First entlang Y) aus Dachpappe, Ortgangbretter
    for sx in (-1, 1):
        ecken = [(sx * (W + 0.15), -D - 0.1, he - 0.08), (sx * (W + 0.15), D + 0.1, he - 0.08), (0.0, D + 0.1, hf),
                 (0.0, -D - 0.1, hf)]
        platte3d(m, ecken, 0.05, pappe, oben=(sx * 0.3, 0, 1))
    for sy in (-1, 1):
        for sx in (-1, 1):
            m.stab((sx * (W + 0.15), sy * (D + 0.12), he - 0.1), (0.0, sy * (D + 0.12), hf + 0.01), 0.04, 0.12, holz,
                   fase=0.005, normale=(0, 1, 0))
    # Tür mit Z-Strebe, Griff; Fenster auf der rechten Seite
    with m.trafo(T(0.0, -D, 0.08)):
        m.quader((-0.42, -0.03, 0.02), (0.42, 0.0, 1.62), holz, fase=0.005, ohne="+y")
        for z in (0.2, 1.4):
            m.quader((-0.38, -0.05, z), (0.38, -0.03, z + 0.12), fuge, fase=0.004, ohne="+y")
        m.stab((-0.32, -0.04, 0.3), (0.32, -0.04, 1.4), 0.1, 0.02, fuge, fase=0.004, normale=(0, 1, 0))
        m.zyl((0.32, -0.05, 0.85), (0.32, -0.09, 0.85), 0.01, 8, metall, roh=True)
        for z in (0.25, 1.4):
            m.quader((-0.45, -0.055, z), (-0.1, -0.045, z + 0.04), metall, fase=0.002)
    with m.trafo(T(W, 0.0, 0.95) @ R(90, "Z")):
        m.sweep(rechteck_pfad(-0.3, 0.0, 0.3, 0.42), [(-0.035, 0.0), (-0.035, -0.04), (0.035, -0.04), (0.035, 0.0)],
                holz, normale=(0, 1, 0), zu=True, offen=True)
        m.rf("-y", -0.02, (-0.265, 0.265), (0.035, 0.385), glas)
        m.quader((-0.33, -0.08, -0.03), (0.33, 0.0, 0.0), holz, fase=0.004, ohne="+y")
    m.ausrichten(z="unten")


@modell("blumenkuebel")
def blumenkuebel(m):
    import modelle_wohnzimmer as wz
    beton = material("beton", "#8a857c", "pflanzkuebel", rau=0.6)
    erde = material("pflanze", "erde")
    stiel = material("pflanze", "#5a4632", "trockener_stiel")
    laub = material("pflanze", "#6b5536", "trockenes_laub", rau=0.8)
    laub2 = material("pflanze", "#58462e", "trockenes_laub_dunkel", rau=0.8)
    m.dreh([(0.0, 0.0), (0.21, 0.0), (0.22, 0.01), (0.27, 0.43), (0.275, 0.45), (0.25, 0.45), (0.245, 0.43)], 20,
           beton, glatt=45, roh=True)
    m.dreh([(0.245, 0.41), (0.0, 0.415)], 20, erde, roh=True)
    rnd = random.Random(21)
    for k in range(6):
        a = 2 * math.pi * k / 6 + rnd.uniform(-0.3, 0.3)
        top = (0.12 * math.cos(a), 0.12 * math.sin(a), 0.7 + rnd.uniform(-0.05, 0.08))
        mitte = (0.05 * math.cos(a), 0.05 * math.sin(a), 0.6)
        m.rohr([(0.0, 0.0, 0.41), mitte, top, (top[0] * 1.2, top[1] * 1.2, top[2] - 0.03)], 0.005, 5, stiel, roh=True,
               deckel=(False, True))
        for j in range(3):
            wz._blatt(m, (mitte[0] + (top[0] - mitte[0]) * j * 0.4, mitte[1] + (top[1] - mitte[1]) * j * 0.4,
                          mitte[2] + (top[2] - mitte[2]) * j * 0.4), math.degrees(a) + rnd.uniform(-60, 60),
                      -10 + 15 * j, 0.06, 0.03, 70, laub, laub2, n=2)
    for k in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        wz._blatt(m, (0.18 * math.cos(a), 0.18 * math.sin(a), 0.415), math.degrees(a) + 90, 3, 0.05, 0.03, 0, laub,
                  laub2, n=2)
    m.ausrichten(z="unten")


@modell("gartenschlauch")
def gartenschlauch(m):
    rahmen = material("plastik", "#4d6b4f", "schlauchwagen", rau=0.45)
    schlauch = material("gummi", "#5f7f4a", "gartenschlauch", rau=0.5)
    rad = material("gummi", "#2a2826", "schlauchwagen_rad")
    spritze = material("plastik", "#b8973f", "spritzduese")
    # Seitenteile (A-Form), Trommel mit aufgewickeltem Schlauch, Griff, Räder
    for sx in (-1, 1):
        m.stab((sx * 0.22, -0.18, 0.12), (sx * 0.22, 0.0, 0.85), 0.03, 0.025, rahmen, fase=0.004, normale=(1, 0, 0))
        m.stab((sx * 0.22, 0.18, 0.05), (sx * 0.22, 0.0, 0.55), 0.03, 0.025, rahmen, fase=0.004, normale=(1, 0, 0))
        m.dreh([(0.0, 0.0), (0.12, 0.0), (0.13, 0.015), (0.13, 0.045), (0.12, 0.06), (0.0, 0.06)], 16, rad,
               M=T(sx * 0.26, -0.18, 0.13) @ R(90 * sx, "Y") @ T(0, 0, -0.03), glatt=55, roh=True)
    m.zyl((-0.24, -0.18, 0.13), (0.24, -0.18, 0.13), 0.012, 8, rahmen, roh=True)
    m.zyl((-0.21, 0.0, 0.42), (0.21, 0.0, 0.42), 0.09, 16, rahmen, roh=True)
    for i in range(6):
        x = -0.17 + i * 0.068
        rr = 0.105 + 0.012 * (i % 2)
        m.rohr([(x, rr * math.cos(2 * math.pi * k / 16), 0.42 + rr * math.sin(2 * math.pi * k / 16)) for k in
                range(16)], 0.011, 6, schlauch, zu=True, roh=True)
    m.zyl((-0.25, -0.0, 0.85), (0.25, 0.0, 0.85), 0.016, 8, rahmen, roh=True)
    m.rohr([(0.17, -0.1, 0.36), (0.2, -0.22, 0.2), (0.12, -0.28, 0.03), (-0.05, -0.27, 0.012)], 0.011, 6, schlauch,
           roh=True)
    m.zyl((-0.05, -0.27, 0.012), (-0.15, -0.26, 0.015), 0.014, 8, spritze, roh=True)
    m.ausrichten(z="unten")


@modell("tanne")
def tanne(m):
    rinde = material("holz", "#4a3a2c", "tannenrinde")
    nadeln = material("pflanze", "tannengruen", "tannennadeln", rau=0.5)
    nadeln2 = material("pflanze", "#243d31", "tannennadeln_dunkel", rau=0.5)
    m.dreh([(0.0, 0.0), (0.14, 0.0), (0.11, 0.3), (0.07, 3.0), (0.02, 5.6), (0.0, 5.7)], 10, rinde, glatt=50, roh=True)
    rnd = random.Random(31)
    stufen = 8
    for i in range(stufen):
        t = i / stufen
        z0 = 0.55 + i * 0.62
        r = 1.5 * (1 - t) ** 1.1 + 0.12
        n = 14
        unten, oben = [], []
        for k in range(n):
            a = 2 * math.pi * k / n + i * 0.3
            rk = r * (1.0 if k % 2 == 0 else 0.78) * rnd.uniform(0.92, 1.05)
            unten.append((rk * math.cos(a), rk * math.sin(a), z0 - (0.12 if k % 2 == 0 else 0.0)))
            oben.append((r * 0.3 * math.cos(a), r * 0.3 * math.sin(a), z0 + 0.75))
        spitze = [(0.0, 0.0, z0 + 0.98)]
        m.loft([[(x * 0.15, y * 0.15, z0 + 0.04) for x, y, _ in unten], unten, oben, spitze], nadeln,
               glatt=45, mats=[nadeln2, nadeln, nadeln])
    m.dreh([(0.0, 5.4), (0.1, 5.4), (0.0, 6.0)], 8, nadeln, roh=True, glatt=45)
    m.ausrichten(z="unten")


@modell("laubbaum_kahl")
def laubbaum_kahl(m):
    """Großer kahler Laubbaum (Winter): Stamm, sechs Hauptäste, Seitenäste und Zweige; auf 5 × 5 × 6 m gestreckt
    (die Vorgabe nennt 7 m, das Format erlaubt aber höchstens 6000 mm pro Koordinate)."""
    import modelle_draussen as md
    rinde = material("holz", "#4f463d", "rinde_nass", rau=0.45)
    zufall = random.Random(77)
    aeste = []
    stamm = [Vector((0, 0, 0)), Vector((0.04, 0.02, 1.0)), Vector((0.06, 0.03, 2.0)), Vector((0.05, 0.05, 2.8)),
             Vector((0.05, 0.06, 3.3))]
    r_stamm = [0.26, 0.21, 0.18, 0.15, 0.0]
    aeste.append((stamm, r_stamm, 10))

    def kind(pfad, radien, f, az, el, laenge, teile, anteil, hebung, seg):
        start, r_eltern = md._entlang(pfad, radien, f)
        neu = md._pfad(start, md._richtung(az, el), laenge, zufall, teile, hebung)
        r = md._verjuengt(r_eltern * anteil, teile)
        aeste.append((neu, r, seg))
        return neu, r

    for az, el, f, laenge, anteil in ((10, 42, 0.62, 2.6, 0.65), (75, 50, 0.7, 2.4, 0.6), (140, 38, 0.66, 2.7, 0.62),
                                      (205, 46, 0.74, 2.3, 0.58), (270, 40, 0.68, 2.6, 0.6), (330, 58, 0.82, 2.0, 0.55)):
        pfad, r = kind(stamm, r_stamm, f, az, el, laenge, 3, anteil, 0.07, 7)
        for g, dw, lf in ((0.28, -50, 0.55), (0.48, 45, 0.5), (0.68, -30, 0.42), (0.85, 25, 0.35)):
            az2 = az + dw + zufall.uniform(-12, 12)
            el2 = max(el - 15 + zufall.uniform(-8, 10), 18)
            p2, r2 = kind(pfad, r, g, az2, el2, laenge * lf + zufall.uniform(-0.1, 0.1), 2, 0.7, 0.09, 5)
            for g3, dz in ((0.35, 35), (0.6, -30), (0.85, 12)):
                kind(p2, r2, g3, az2 + dz + zufall.uniform(-15, 15), el2 + zufall.uniform(5, 25),
                     zufall.uniform(0.3, 0.55), 1, 0.6, 0.0, 3)
    for k in range(5):
        a = math.radians(15 + 72 * k + zufall.uniform(-15, 15))
        aeste.append(([Vector((0.0, 0.0, 0.3)), Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 0.0))], [0.1, 0.0], 6))
    alle = [p for pfad, _, _ in aeste for p in pfad]
    gr = {}
    for ax in (0, 1):
        gr[ax] = (2.5 / max(p[ax] for p in alle), 2.5 / -min(p[ax] for p in alle))
    sz = 5.98 / max(p.z for p in alle)                  # Formatgrenze: höchstens 6000 mm

    def strecken(p):
        return Vector((p.x * (gr[0][0] if p.x > 0 else gr[0][1]), p.y * (gr[1][0] if p.y > 0 else gr[1][1]), p.z * sz))

    for i, (pfad, radien, seg) in enumerate(aeste):
        md._ast(m, [strecken(p) for p in pfad], radien, seg, rinde, boden=(i == 0))
    m.ausrichten(z="unten")
