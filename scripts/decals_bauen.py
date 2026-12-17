# -*- coding: utf-8 -*-
"""
Sturmfrei – Schmutz-Aufkleber (Decals): texturen/decals.png (1024 × 1024, 4 × 4 Felder à 256 px, RGBA) und
texturen/decals.json. Alles per Formel (eigene Bilder, keine fremden Quellen). Ohne Blender:

    python -I scripts/decals_bauen.py

Jedes Feld läuft zum Rand hin ganz durchsichtig aus. decals.json: name → [spalte, zeile, breite_m, hoehe_m];
das Spiel legt Feld (spalte, zeile) in dieser Größe auf eine Wand, Decke oder einen Boden (Bild oben = oben).
Farben sind gerade (nicht vormultipliziert) gespeichert.
"""
import io
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)
import texturen_bauen as tb  # noqa: E402

REPO = os.path.dirname(HIER)
N = 256


def _rand(n=N, breite=0.18):
    """Maske, die zu allen Rändern auf 0 ausläuft."""
    t = np.linspace(0, 1, n)
    a = np.clip(np.minimum(t, 1 - t) / breite, 0, 1)
    a = a * a * (3 - 2 * a)
    return np.outer(a, a).astype(np.float32)


def _gitter(n=N):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    return (x + 0.5) / n, 1 - (y + 0.5) / n          # u nach rechts, v nach oben


def _feld(farbe, alpha):
    rgb = np.zeros((N, N, 3), np.float32)
    rgb[...] = np.asarray(tb.hexf(farbe))[None, None, :] if isinstance(farbe, str) else farbe
    return np.dstack([rgb, np.clip(alpha, 0, 1)])


def wasserfleck():
    u, v = _gitter()
    rnd = tb.fbm(N, N / 4, 1, 4)
    r = np.hypot(u - 0.5, v - 0.5) * 2 + 0.18 * rnd
    innen = np.clip((0.78 - r) / 0.25, 0, 1) * 0.28
    rand = np.exp(-((r - 0.8) / 0.035) ** 2) * 0.55 + np.exp(-((r - 0.62) / 0.025) ** 2) * 0.25
    a = (innen + rand) * (0.85 + 0.15 * tb.rauschen(N, 3, 2)) * _rand()
    return _feld("#8a6a3a", a)


def schmutz_wand():
    u, v = _gitter()
    a = np.clip(1 - v / 0.85, 0, 1) ** 1.8 * 0.45 * (0.7 + 0.3 * tb.fbm(N, N / 8, 3, 4))
    a += np.clip(tb.rauschen(N, 2, 4) - 1.6, 0, 1) * 0.3 * np.clip(1 - v, 0, 1)
    return _feld("#4a4238", a * _rand(breite=0.12))


def kratzer():
    k = tb.kratzer(N, 18, 140, 5, 0.6)
    a = np.clip(k * 1.6, 0, 1) * 0.55 * _rand()
    rgb = np.where(k[..., None] > 0.3, tb.hexf("#e2dccf"), tb.hexf("#5a5248"))
    return np.dstack([rgb * np.ones((N, N, 1), np.float32), a])


def fingerspuren():
    u, v = _gitter()
    rng = random.Random(6)
    a = np.zeros((N, N), np.float32)
    for _ in range(26):
        w = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.2, 0.42)
        cx, cy = 0.5 + d * math.cos(w), 0.5 + d * math.sin(w)
        a += np.exp(-(((u - cx) / 0.035) ** 2 + ((v - cy) / 0.05) ** 2)) * rng.uniform(0.25, 0.5)
    mitte = np.clip((np.maximum(abs(u - 0.5), abs(v - 0.5)) - 0.16) / 0.04, 0, 1)   # Platz für den Schalter
    a = np.clip(a, 0, 0.55) * mitte * (0.8 + 0.2 * tb.rauschen(N, 1.5, 7)) * _rand(breite=0.1)
    return _feld("#5f5548", a)


def bildabdruck():
    u, v = _gitter()
    kante = np.minimum(np.minimum(u - 0.08, 0.92 - u), np.minimum(v - 0.06, 0.94 - v))
    innen = np.clip(kante / 0.05, 0, 1)
    a = innen * 0.35 * (0.9 + 0.1 * tb.fbm(N, N / 6, 8, 3))
    rgb = np.ones((N, N, 3), np.float32) * tb.hexf("#ece6d8")[None, None, :]
    loch = np.hypot(u - 0.5, v - 0.9) < 0.012
    rgb[loch] = tb.hexf("#2a2622")
    a = np.where(loch, 0.9, a)
    return np.dstack([rgb, a])


def spinnweben():
    bild = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(bild)
    rng = random.Random(9)
    strahlen = [rng.uniform(-5, 95) for _ in range(9)]
    for w in strahlen:
        a = math.radians(w)
        d.line([(0, 0), (int(240 * math.cos(a)), int(240 * math.sin(a)))], fill=170, width=1)
    for r in range(18, 230, 20):
        pts = []
        for w in sorted(strahlen):
            rr = r * rng.uniform(0.92, 1.05)
            a = math.radians(w)
            pts.append((rr * math.cos(a), rr * math.sin(a)))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            mx, my = (x0 + x1) / 2 * 0.93, (y0 + y1) / 2 * 0.93           # leicht durchhängend
            d.line([(x0, y0), (mx, my), (x1, y1)], fill=140, width=1)
    a = np.asarray(bild, np.float32) / 255
    a = tb.glatt(a, 0.5) * 1.6
    u, v = _gitter()
    a = a * np.clip(1.15 - np.hypot(u, 1 - v) / 1.1, 0, 1)
    return _feld("#d8d4cc", np.clip(a, 0, 0.8))


def rostspur():
    u, v = _gitter()
    streifen = np.exp(-((u - 0.5 - 0.02 * np.sin(v * 9)) / (0.06 + 0.1 * (1 - v))) ** 2)
    a = streifen * np.clip(v * 1.4, 0, 1) ** 0.7 * (0.6 + 0.4 * tb.rauschen(N, 4, 10, (1.0, 0.1)))
    a *= np.clip((1 - v) * 6, 0, 1) * 0.7 + 0.3
    return _feld("#8a4a26", np.clip(a, 0, 0.75) * _rand(breite=0.08))


def kinderzeichnung():
    bild = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(bild)
    rot, blau, gelb, gruen, braun = (176, 64, 52, 230), (64, 92, 150, 230), (214, 178, 64, 230), (88, 132, 70, 230), \
        (120, 84, 52, 230)
    # Haus mit Dach, Fenster und Tür, Sonne, Baum, Strichmännchen – mit Wachsmalstift (unruhige Linien)
    rng = random.Random(4)

    def strich(pts, farbe, w=4):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in range(3):
                j = rng.uniform(-1.5, 1.5)
                d.line([(x0 + j, y0 + j), (x1 + j, y1 - j)], fill=farbe, width=w - k)

    strich([(60, 200), (60, 130), (150, 130), (150, 200), (60, 200)], rot)
    strich([(50, 132), (105, 80), (160, 132)], braun)
    strich([(90, 200), (90, 165), (112, 165), (112, 200)], braun, 3)
    strich([(122, 145), (142, 145), (142, 160), (122, 160), (122, 145)], blau, 3)
    for k in range(10):
        a = 2 * math.pi * k / 10
        strich([(205 + 18 * math.cos(a), 50 + 18 * math.sin(a)), (205 + 32 * math.cos(a), 50 + 32 * math.sin(a))],
               gelb, 3)
    d.ellipse([190, 35, 220, 65], outline=gelb, width=4)
    strich([(200, 205), (200, 150)], braun, 5)
    d.ellipse([176, 115, 224, 165], outline=gruen, width=5)
    strich([(30, 230), (230, 232)], gruen, 4)
    a = np.asarray(bild, np.float32) / 255
    a[..., 3] *= (0.75 + 0.25 * tb.rauschen(N, 1.2, 11))                 # Wachskörnung
    return a


def schimmel():
    u, v = _gitter()
    dichte = np.clip(1.1 - np.hypot(u - 0.5, v - 0.5) * 2.2 + 0.3 * tb.fbm(N, N / 5, 12, 4), 0, 1)
    punkte = np.clip(tb.rauschen(N, 1.6, 13) * 0.8 + tb.rauschen(N, 5, 14) * 0.6 - 0.4 + dichte, 0, 1)
    a = punkte * dichte * 0.85 * _rand()
    rgb = np.ones((N, N, 3), np.float32) * tb.hexf("#23281f")[None, None, :]
    rgb += (tb.hexf("#4a5a3a") - tb.hexf("#23281f"))[None, None, :] * np.clip(tb.rauschen(N, 3, 15) * 0.5 + 0.3,
                                                                              0, 1)[..., None]
    return np.dstack([rgb, a])


def wasserlauf():
    u, v = _gitter()
    laeufe = np.clip(tb.rauschen(N, 4, 16, (1.0, 0.03)) - 0.2, 0, 1)
    a = laeufe * np.clip(v ** 0.5, 0, 1) * 0.5 * _rand(breite=0.12)
    return _feld("#6a6252", a)


def schuhabrieb():
    rng = random.Random(17)
    bild = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(bild)
    for _ in range(14):
        x = rng.uniform(20, 230)
        y = rng.uniform(80, 200)
        d.line([(x, y), (x + rng.uniform(20, 60), y + rng.uniform(-8, 8))], fill=int(rng.uniform(90, 200)),
               width=int(rng.uniform(2, 6)))
    a = tb.glatt(np.asarray(bild, np.float32) / 255, 1.2) * 1.3
    return _feld("#1f1d1b", np.clip(a, 0, 0.8) * _rand(breite=0.1))


def kaffeefleck():
    u, v = _gitter()
    r = np.hypot(u - 0.5, v - 0.5) * 2 + 0.05 * tb.rauschen(N, 6, 18)
    a = np.clip((0.75 - r) / 0.1, 0, 1) * 0.25 + np.exp(-((r - 0.74) / 0.03) ** 2) * 0.7
    return _feld("#5a3a22", a * _rand(breite=0.06))


def fussspuren_nass():
    u, v = _gitter()
    a = np.zeros((N, N), np.float32)
    for cx, cy, w in ((0.32, 0.28, -8), (0.66, 0.72, 6)):
        ca, sa = math.cos(math.radians(w)), math.sin(math.radians(w))
        x, y = (u - cx) * ca + (v - cy) * sa, -(u - cx) * sa + (v - cy) * ca
        ballen = ((x / 0.11) ** 2 + ((y - 0.05) / 0.13) ** 2) < 1
        ferse = ((x / 0.08) ** 2 + ((y + 0.15) / 0.07) ** 2) < 1
        a += (ballen | ferse).astype(np.float32) * 0.45
    a = tb.glatt(a, 2.0) * (0.8 + 0.2 * tb.rauschen(N, 2, 19))
    return _feld("#3a4048", np.clip(a, 0, 0.5) * _rand(breite=0.08))


def staub():
    u, v = _gitter()
    a = np.clip(0.4 + 0.35 * tb.fbm(N, N / 4, 20, 4), 0, 1) * np.clip(1.2 - np.hypot(u - 0.5, v - 0.5) * 2.2, 0, 1)
    a += np.clip(tb.rauschen(N, 1.2, 21) - 1.8, 0, 1) * 0.5
    return _feld("#8e877a", np.clip(a * 0.5, 0, 0.6) * _rand())


def klebereste():
    a = np.zeros((N, N), np.float32)
    u, v = _gitter()
    for cx, cy, w, h in ((0.35, 0.62, 0.22, 0.08), (0.62, 0.38, 0.08, 0.24), (0.5, 0.5, 0.16, 0.06)):
        a = np.maximum(a, (np.abs(u - cx) < w / 2) & (np.abs(v - cy) < h / 2))
    a = tb.glatt(a.astype(np.float32), 0.8) * 0.4 * (0.7 + 0.3 * tb.rauschen(N, 2, 22))
    return _feld("#b8a06a", a * _rand(breite=0.08))


def riss_putz():
    rng = random.Random(23)
    bild = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(bild)

    def ast(x, y, w, laenge, breite):
        for _ in range(int(laenge / 6)):
            w += rng.uniform(-0.5, 0.5)
            x2, y2 = x + 6 * math.cos(w), y + 6 * math.sin(w)
            d.line([(x, y), (x2, y2)], fill=230, width=max(1, int(breite)))
            x, y = x2, y2
            breite *= 0.97
            if rng.random() < 0.07 and laenge > 40:
                ast(x, y, w + rng.choice((-1, 1)) * rng.uniform(0.5, 1.0), laenge * 0.4, breite * 0.7)

    ast(40, 30, 0.9, 260, 3)
    a = tb.glatt(np.asarray(bild, np.float32) / 255, 0.6) * 1.4
    return _feld("#2e2a25", np.clip(a, 0, 0.85) * _rand(breite=0.06))


# Name, Funktion, Breite und Höhe in Metern; Reihenfolge = Felder zeilenweise (Spalte 0–3, Zeile 0–3, oben links 0, 0)
DECALS = [("wasserfleck", wasserfleck, 0.8, 0.8), ("schmutz_wand", schmutz_wand, 1.0, 0.25),
          ("kratzer", kratzer, 0.4, 0.3), ("fingerspuren", fingerspuren, 0.25, 0.25),
          ("bildabdruck", bildabdruck, 0.45, 0.55), ("spinnweben", spinnweben, 0.4, 0.4),
          ("rostspur", rostspur, 0.2, 0.6), ("kinderzeichnung", kinderzeichnung, 0.4, 0.4),
          ("schimmel", schimmel, 0.5, 0.5), ("wasserlauf", wasserlauf, 0.3, 0.6),
          ("schuhabrieb", schuhabrieb, 0.5, 0.15), ("kaffeefleck", kaffeefleck, 0.15, 0.15),
          ("fussspuren_nass", fussspuren_nass, 0.3, 0.6), ("staub", staub, 0.6, 0.6),
          ("klebereste", klebereste, 0.2, 0.2), ("riss_putz", riss_putz, 0.5, 0.5)]


def main():
    atlas = np.zeros((4 * N, 4 * N, 4), np.float32)
    eintraege = {}
    for i, (name, fn, b, h) in enumerate(DECALS):
        s, z = i % 4, i // 4
        feld = np.clip(fn(), 0, 1)
        atlas[z * N:(z + 1) * N, s * N:(s + 1) * N] = feld
        eintraege[name] = [s, z, b, h]
    u8 = (atlas * 255 + 0.5).astype(np.uint8)
    u8[..., :3][u8[..., 3] == 0] = 0
    im = Image.fromarray(u8)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    if buf.tell() > 1_000_000:
        buf = io.BytesIO()
        im.quantize(256, method=Image.Quantize.FASTOCTREE).save(buf, "PNG", optimize=True)
    with open(os.path.join(REPO, "texturen", "decals.png"), "wb") as f:
        f.write(buf.getvalue())
    with open(os.path.join(REPO, "texturen", "decals.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"version": 1, "decals": eintraege}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("decals.png %d Byte, %d Decals" % (buf.tell(), len(eintraege)))


if __name__ == "__main__":
    main()
