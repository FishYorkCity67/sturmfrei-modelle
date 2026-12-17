# -*- coding: utf-8 -*-
"""
Sturmfrei – Material-Texturen für die Modelle (texturen/<mat>_farbe|normal|rau.jpg, texturen/texturen.json).

    python -I scripts/texturen_bauen.py material [mat ...]

  <mat>_farbe.jpg   512², nur Struktur in Grau, Mittelwert 128 (das Spiel multipliziert mit der Teil-Farbe)
  <mat>_normal.jpg  512², OpenGL-Stil (Grün = oben)
  <mat>_rau.jpg     512², Graustufen, weiß = rau; der Mittelwert ist die Standard-Rauheit des Materials
                    (so passt das Bild als fester Wert und als Faktor: rau_teil × bild / mittel)
Alle nahtlos, JPG, höchstens 100 KB. Die UVs der Modelle sind in Metern: eine Kachel = meter Meter.
"""
import json
import os

import numpy as np

import texturen_bauen as tb

N = 512
GRENZE = 100_000

# Standard-Rauheit der Materialien (aus dem Auftrag)
RAU = {"holz": 0.6, "lack": 0.35, "metall": 0.45, "plastik": 0.5, "stoff": 0.95, "leder": 0.5, "teppich": 1.0,
       "papier": 0.9, "stein": 0.4, "keramik": 0.15, "gummi": 0.85, "beton": 0.9}

REIHE = ["holz", "lack", "metall", "plastik", "stoff", "leder", "teppich", "papier", "stein", "keramik", "gummi",
         "beton"]


def grau_struktur(lin, streuung, flach_px=None, flach_k=0.9):
    """Helligkeit (sRGB) → Graubild mit Mittelwert 0,5 (= 128) und Streuung streuung (0–1-Skala)."""
    if flach_px:
        lin = tb.flach(lin, flach_px, flach_k)
    g = tb.zu_srgb(tb.lum(lin)[..., None].repeat(3, -1))[..., 0]
    g = (g - g.mean()) / (g.std() + 1e-6) * streuung
    out = np.clip(0.5 + g, 0, 1)
    for _ in range(6):                                          # Mittelwert nach dem Abschneiden nachziehen
        out = np.clip(out + (0.5 - out.mean()), 0, 1)
    return out.astype(np.float32)


def rau_auf(r, mat, spanne=0.6):
    m = RAU[mat]
    return tb.rau_umrechnen(r, m, spanne, lo=0.02, hi=1.0)


def _quelle(qid):
    return tb._quelle(qid, n_farbe=N, n_klein=N)


def rezepte():
    R = {}

    def rezept(name):
        def deko(fn):
            R[name] = fn
            return fn
        return deko

    @rezept("holz")
    def _():
        q = "ph:black_walnut_veneer_02"
        lin, nrm, rau = _quelle(q)
        # Maserung entlang v (senkrecht auf Türen, Schrank- und Regalseiten): Bild um 90° drehen
        lin, rau = np.rot90(lin).copy(), np.rot90(rau).copy()
        nrm = np.rot90(nrm).copy()
        nrm = np.stack([-nrm[..., 1], nrm[..., 0], nrm[..., 2]], -1)   # Normalen mitdrehen (gegen den Uhrzeigersinn)
        g = grau_struktur(lin, 0.065, N / 4, 0.8)
        return g, tb.normal_staerke(nrm, 1.2), rau_auf(rau, "holz", 0.8), 1.0, 0.6, [q]

    @rezept("lack")
    def _():
        meter = 0.5
        px = meter / N
        # Orangenhaut der Lackierung, sehr feine Kratzer (Putzspuren), kaum Farbe
        h = tb.rauschen(N, 2.5, 201) * 0.000004 + tb.rauschen(N, 9, 202) * 0.000003
        k = tb.kratzer(N, 70, 90, 203, 0.4)
        h = h - tb.glatt(k, 0.5) * 0.0000015
        nrm = tb.normal_aus_hoehe(h, px)
        g = np.clip(0.5 + tb.fbm(N, N / 6, 204, 3) * 0.012 + tb.rauschen(N, 1.2, 205) * 0.006, 0, 1)
        r = RAU["lack"] + tb.rauschen(N, 30, 206) * 0.02 + k * 0.12
        r = r - (r.mean() - RAU["lack"])
        return g, nrm, np.clip(r, 0, 1), meter, 0.3, []

    @rezept("metall")
    def _():
        meter = 0.4
        px = meter / N
        # gebürstet (waagrecht), feine Kratzer, leichte Fingerspuren/Wischer (gleichmäßig verteilt)
        buerste = tb.rauschen(N, 0.8, 211, (0.015, 1.0)) * 0.7 + tb.rauschen(N, 2.5, 212, (0.03, 1.0)) * 0.3
        k = tb.kratzer(N, 120, 70, 213, 0.4)
        wisch = tb.fbm(N, N / 3, 214, 2)
        h = buerste * 0.0000025 - tb.glatt(k, 0.5) * 0.000003
        nrm = tb.normal_aus_hoehe(h, px)
        g = 0.5 + buerste * 0.03 + wisch * 0.02 - k * 0.05
        g = np.clip(g - (g.mean() - 0.5), 0, 1)
        r = RAU["metall"] + buerste * 0.04 + wisch * 0.06 + k * 0.15
        r = r - (r.mean() - RAU["metall"])
        return g.astype(np.float32), nrm, np.clip(r, 0, 1).astype(np.float32), meter, 0.5, []

    @rezept("plastik")
    def _():
        q = "acg:Plastic018A"
        lin, nrm, rau = _quelle(q)
        # feine Spritzguss-Narbung dazu
        narb = tb.normal_aus_hoehe(tb.rauschen(N, 1.0, 221) * 0.0000025, 0.5 / N)
        nrm = tb.normal_mischen(nrm, narb)
        g = grau_struktur(lin, 0.016, N / 4, 0.9)
        return g, nrm, rau_auf(rau, "plastik", 0.6), 0.5, 0.4, [q]

    @rezept("stoff")
    def _():
        q = "ph:rough_linen"
        lin, nrm, rau = _quelle(q)
        g = grau_struktur(lin, 0.07, N / 4, 0.9)
        return g, nrm, rau_auf(rau, "stoff", 0.3), 0.27, 0.8, [q]

    @rezept("leder")
    def _():
        q = "ph:brown_leather"
        lin, nrm, rau = _quelle(q)
        g = grau_struktur(lin, 0.055, N / 6, 0.9)
        return g, nrm, rau_auf(rau, "leder", 0.7), 0.4, 0.7, [q]

    @rezept("teppich")
    def _():
        q = "acg:Carpet016"
        lin, nrm, rau = _quelle(q)
        g = grau_struktur(lin, 0.07, N / 3, 0.9)
        return g, nrm, rau_auf(rau, "teppich", 0.0), 0.35, 0.8, [q]

    @rezept("papier")
    def _():
        meter = 0.3
        px = meter / N
        faser = tb.kratzer(N, 900, 14, 241, 0.3)                   # kurze Fasern in alle Richtungen
        h = tb.rauschen(N, 1.5, 242) * 0.000006 + tb.rauschen(N, 12, 243) * 0.000008 + faser * 0.000003
        nrm = tb.normal_aus_hoehe(h, px)
        g = 0.5 + tb.rauschen(N, 2, 244) * 0.012 + tb.fbm(N, N / 6, 245, 3) * 0.015 + faser * 0.02
        g = np.clip(g - (g.mean() - 0.5), 0, 1)
        r = RAU["papier"] + tb.rauschen(N, 3, 246) * 0.03
        return g.astype(np.float32), nrm, np.clip(r, 0, 1).astype(np.float32), meter, 0.4, []

    @rezept("stein")
    def _():
        q = "acg:Granite007A"
        lin, nrm, rau = _quelle(q)
        g = grau_struktur(lin, 0.085, N / 3, 0.8)
        return g, nrm, rau_auf(rau, "stein", 0.6), 0.6, 0.4, [q]

    @rezept("keramik")
    def _():
        meter = 0.5
        px = meter / N
        # Glasur: weiche Welligkeit, einzelne winzige Poren
        poren = tb.flecken_maske(N, 60, 0.9, 251, 0.6)
        h = tb.rauschen(N, 24, 252) * 0.00002 + tb.rauschen(N, 6, 253) * 0.000002 - tb.glatt(poren, 0.5) * 0.000006
        nrm = tb.normal_aus_hoehe(h, px)
        g = np.clip(0.5 + tb.fbm(N, N / 4, 254, 3) * 0.01 - poren * 0.03, 0, 1)
        g = g - (g.mean() - 0.5)
        r = RAU["keramik"] + tb.rauschen(N, 20, 255) * 0.015 + poren * 0.2
        r = r - (r.mean() - RAU["keramik"])
        return g.astype(np.float32), nrm, np.clip(r, 0, 1).astype(np.float32), meter, 0.25, []

    @rezept("gummi")
    def _():
        q = "acg:Rubber004"
        lin, nrm, rau = _quelle(q)
        g = grau_struktur(lin, 0.04, N / 4, 0.9)
        return g, nrm, rau_auf(rau, "gummi", 0.5), 0.4, 0.6, [q]

    @rezept("beton")
    def _():
        q = "ph:concrete_floor_worn_001"
        lin, nrm, rau = _quelle(q)
        g = grau_struktur(lin, 0.07, N / 4, 0.8)
        return g, nrm, rau_auf(rau, "beton", 0.6), 1.5, 0.7, [q]

    return R


def bauen(namen=None):
    rez = rezepte()
    namen = namen or REIHE
    pfad_json = os.path.join(tb.AUS_MAT, "texturen.json")
    daten = {"version": 1, "texturen": {}}
    if os.path.exists(pfad_json):
        with open(pfad_json, encoding="utf-8") as f:
            daten = json.load(f)
    bericht = []
    for mat in namen:
        g, nrm, rau, meter, staerke, _ = rez[mat]()
        assert g.shape == (N, N) and nrm.shape == (N, N, 3) and rau.shape == (N, N)
        farbe = np.repeat(g[..., None], 3, -1)
        qf, bf = tb.jpg_speichern(farbe, os.path.join(tb.AUS_MAT, mat + "_farbe.jpg"), GRENZE)
        qn, bn = tb.jpg_speichern(tb.normal_bild(nrm), os.path.join(tb.AUS_MAT, mat + "_normal.jpg"), GRENZE,
                                  voll_farbe=True)
        qr, br = tb.jpg_speichern(rau, os.path.join(tb.AUS_MAT, mat + "_rau.jpg"), GRENZE, grau=True)
        daten["texturen"][mat] = {"meter": round(float(meter), 3), "staerke": round(float(staerke), 2)}
        bericht.append("%-8s farbe q%d %6d B (mittel %.1f, streuung %.1f)  normal q%d %6d B  rau q%d %6d B (mittel %.2f)"
                       % (mat, qf, bf, g.mean() * 255, g.std() * 255, qn, bn, qr, br, rau.mean()))
    daten["texturen"] = {k: daten["texturen"][k] for k in REIHE if k in daten["texturen"]}
    with open(pfad_json, "w", encoding="utf-8", newline="\n") as f:
        json.dump(daten, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return bericht
