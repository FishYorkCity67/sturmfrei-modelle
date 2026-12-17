# -*- coding: utf-8 -*-
"""
Sturmfrei – baut alle Texturen (ohne Blender, Python 3 mit Pillow und numpy).

    python -I scripts/texturen_bauen.py raum            # texturen/raum/* und texturen/raum.json
    python -I scripts/texturen_bauen.py material        # texturen/<mat>_* und texturen/texturen.json
    python -I scripts/texturen_bauen.py raum wand_raufaser boden_parkett   # nur diese

Fotoscans kommen von Poly Haven und ambientCG (nur CC0, siehe QUELLEN.md); scripts/quellen.py lädt sie
nach _roh/. Fliesen und die Mustertapete entstehen hier ganz aus Formeln. Alles bleibt nahtlos:
Rauschen entsteht per FFT (von Natur aus periodisch), Verkleinern rechnet mit umlaufendem Rand.

Raum-Texturen (texturen/raum/):  <name>_farbe.jpg 1024² echte Farben · _normal.jpg 512² OpenGL (Grün = oben)
                                  · _rau.jpg 512² Graustufen (weiß = rau)
Material-Texturen (texturen/):   <mat>_farbe.jpg 512² nur Struktur, Mittelwert 128 · _normal.jpg · _rau.jpg
Bild oben = oben an der Wand (v wächst nach oben), wie bei OpenGL-Normal-Maps üblich.
"""
import io
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import quellen  # noqa: E402

AUS_RAUM = os.path.join(REPO, "texturen", "raum")
AUS_MAT = os.path.join(REPO, "texturen")

GRENZEN_RAUM = {"farbe": (1024, 250_000), "normal": (512, 120_000), "rau": (512, 80_000)}
GRENZEN_MAT = {"farbe": (512, 100_000), "normal": (512, 100_000), "rau": (512, 100_000)}
RAUM_GESAMT = 9_000_000

# ------------------------------------------------------------------------------
# Grundlagen
# ------------------------------------------------------------------------------


def hexf(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


def zu_lin(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def zu_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055).astype(np.float32)


def lum(lin):
    return (0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]).astype(np.float32)


def bild(p, modus="RGB"):
    im = Image.open(p)
    im = im.convert(modus)
    a = np.asarray(im, dtype=np.float32) / 255.0
    if a.shape[0] != a.shape[1]:
        h, w = a.shape[:2]
        if abs(h - w) > 0.01 * max(h, w):
            raise ValueError("%s ist nicht quadratisch %s" % (p, a.shape))
        a = _quadrat(a, max(h, w))                      # fast quadratisch (z. B. 2048 × 2052): ganz strecken
    return a


def _quadrat(a, n):
    """Periodisches Bild auf n × n strecken (umlaufender Rand, bleibt nahtlos)."""
    zwei = a.ndim == 2
    if zwei:
        a = a[..., None]
    h, w = a.shape[:2]
    r = 8
    p = np.pad(a, ((r, r), (r, r), (0, 0)), mode="wrap")
    fy, fx = h / n, w / n
    out = []
    for c in range(a.shape[2]):
        im = Image.fromarray(np.ascontiguousarray(p[..., c]).astype(np.float32))
        box = (r - 4 * fx, r - 4 * fy, r + w + 4 * fx, r + h + 4 * fy)
        out.append(np.asarray(im.resize((n + 8, n + 8), Image.LANCZOS, box=box), np.float32)[4:4 + n, 4:4 + n])
    o = np.stack(out, -1)
    return o[..., 0] if zwei else o


def skalieren(a, n):
    """Periodisches Bild (H×W[×C]) auf n×n verkleinern/vergrößern, ohne Naht (umlaufender Rand)."""
    zwei = a.ndim == 2
    if zwei:
        a = a[..., None]
    H = a.shape[0]
    f = H / n
    rand_ziel = 8
    rand_q = int(math.ceil(rand_ziel * f)) + 2
    p = np.pad(a, ((rand_q, rand_q), (rand_q, rand_q), (0, 0)), mode="wrap")
    box = (rand_q - rand_ziel * f, rand_q - rand_ziel * f, rand_q + H + rand_ziel * f, rand_q + H + rand_ziel * f)
    out = []
    for c in range(a.shape[2]):
        im = Image.fromarray(np.ascontiguousarray(p[..., c]).astype(np.float32))
        r = im.resize((n + 2 * rand_ziel, n + 2 * rand_ziel), Image.LANCZOS, box=box)
        out.append(np.asarray(r, dtype=np.float32)[rand_ziel:rand_ziel + n, rand_ziel:rand_ziel + n])
    o = np.stack(out, axis=-1)
    return o[..., 0] if zwei else o


def rauschen(n, wellen_px, seed, streck=(1.0, 1.0)):
    """Periodisches Gauß-Rauschen, Mittel 0, Streuung 1. wellen_px = Größe der Flecken in Pixeln.
    streck = (x, y): >1 macht die Flecken in dieser Richtung kürzer (z. B. (1, 0.05) = senkrechte Streifen)."""
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((n, n)).astype(np.float32)
    F = np.fft.rfft2(w)
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.rfftfreq(n)[None, :]
    f0 = 1.0 / max(wellen_px, 1e-3)
    r2 = (fx / streck[0]) ** 2 + (fy / streck[1]) ** 2
    out = np.fft.irfft2(F * np.exp(-r2 / (2 * f0 * f0)), s=(n, n)).astype(np.float32)
    return (out - out.mean()) / (out.std() + 1e-9)


def fbm(n, wellen_px, seed, oktaven=4, abfall=0.55, streck=(1.0, 1.0)):
    s = np.zeros((n, n), np.float32)
    amp, w, summe = 1.0, wellen_px, 0.0
    for o in range(oktaven):
        s += amp * rauschen(n, w, seed + 17 * o, streck)
        summe += amp * amp
        amp *= abfall
        w /= 2.0
    return s / math.sqrt(summe)


def glatt(a, wellen_px):
    """Periodisches Weichzeichnen (Gauß) per FFT."""
    zwei = a.ndim == 2
    if zwei:
        a = a[..., None]
    n, m = a.shape[:2]
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.rfftfreq(m)[None, :]
    f0 = 1.0 / max(wellen_px, 1e-3)
    filt = np.exp(-(fx ** 2 + fy ** 2) / (2 * f0 * f0))
    out = np.stack([np.fft.irfft2(np.fft.rfft2(a[..., c]) * filt, s=(n, m)) for c in range(a.shape[2])], -1)
    out = out.astype(np.float32)
    return out[..., 0] if zwei else out


def normal_lesen(a):
    n = a * 2.0 - 1.0
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)


def normal_bild(n):
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    return np.clip(n * 0.5 + 0.5, 0, 1)


def normal_aus_hoehe(h, px_m):
    """Höhe in Metern (periodisch) → Normale im OpenGL-Stil (Grün = oben im Bild)."""
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2 * px_m)
    dzeile = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) / (2 * px_m)
    n = np.stack([-dx, dzeile, np.ones_like(h)], axis=-1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def normal_mischen(a, b):
    """Detail-Normale b über Grund-Normale a legen (UDN-Mischung)."""
    n = np.stack([a[..., 0] + b[..., 0], a[..., 1] + b[..., 1], a[..., 2]], axis=-1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def normal_staerke(n, k):
    m = np.stack([n[..., 0] * k, n[..., 1] * k, n[..., 2]], axis=-1)
    return m / np.linalg.norm(m, axis=-1, keepdims=True)


def jpg_speichern(a, pfad, max_bytes, grau=False, voll_farbe=False, q_max=94, q_min=55):
    """a: float 0–1 (H×W oder H×W×3). Höchste Qualität, die unter max_bytes bleibt."""
    u8 = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(u8)
    best = None
    lo, hi = q_min, q_max
    while lo <= hi:
        q = (lo + hi) // 2
        buf = io.BytesIO()
        kw = {"quality": q, "optimize": True}
        if not grau:
            kw["subsampling"] = 0 if voll_farbe else 2
        im.save(buf, "JPEG", **kw)
        if buf.tell() <= max_bytes:
            best = (q, buf.getvalue())
            lo = q + 1
        else:
            hi = q - 1
    if best is None:
        raise RuntimeError("%s passt nicht in %d Byte" % (pfad, max_bytes))
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(best[1])
    return best[0], len(best[1])


# ------------------------------------------------------------------------------
# Farbe umstellen
# ------------------------------------------------------------------------------


def umfaerben(lin, ziel_hex, kontrast=1.0, chroma=0.0, gross_glatt=None):
    """Muster und Helligkeitsverlauf behalten, Mittelfarbe auf ziel_hex setzen.
    kontrast: Exponent auf die Helligkeitsschwankung; chroma: wie viel der eigenen Farbabweichung bleibt."""
    L = lum(lin)
    m = float(L.mean())
    detail = np.power(np.maximum(L / m, 1e-4), kontrast)[..., None]
    ziel = zu_lin(hexf(ziel_hex))
    out = ziel[None, None, :] * detail
    if chroma > 0:
        eigen = lin / np.maximum(L[..., None], 1e-4)              # Farbstich pro Pixel (≈ 1 in Grau)
        eigen = eigen / eigen.reshape(-1, 3).mean(axis=0)[None, None, :]
        out = out * (1 - chroma + chroma * eigen)
    return out.astype(np.float32)


def flach(lin, wellen_px, k=1.0):
    """Großflächige Helligkeitswolken des Scans abschwächen (k = 1: ganz weg), damit sich beim Kacheln
    kein Muster aus hellen und dunklen Flecken zeigt. Feine Struktur bleibt."""
    L = lum(lin)
    B = glatt(L, wellen_px)
    return (lin * np.power(np.maximum(float(B.mean()) / np.maximum(B, 1e-5), 1e-3), k)[..., None]).astype(np.float32)


def mittel_setzen(lin, ziel_hex, staerke=1.0):
    """Farbe pro Kanal so skalieren, dass der Mittelwert (sRGB) ziel_hex wird; staerke < 1 nur teilweise."""
    ziel = zu_lin(hexf(ziel_hex))
    ist = lin.reshape(-1, 3).mean(axis=0)
    k = (ziel / np.maximum(ist, 1e-5)) ** staerke
    return (lin * k[None, None, :]).astype(np.float32)


def saettigung(lin, s):
    L = lum(lin)[..., None]
    return (L + (lin - L) * s).astype(np.float32)


def rau_umrechnen(r, mittel=None, spanne=1.0, lo=0.02, hi=1.0):
    m = float(r.mean())
    ziel = m if mittel is None else mittel
    return np.clip(ziel + (r - m) * spanne, lo, hi).astype(np.float32)


# ------------------------------------------------------------------------------
# Gebrauchsspuren (alle periodisch, gleichmäßig verteilt)
# ------------------------------------------------------------------------------


def flecken_maske(n, anzahl, r_px, seed, weich=1.0):
    """Viele kleine runde Flecken, gleichmäßig verteilt (für Macken in der Farbe, Löcher …)."""
    rng = np.random.default_rng(seed)
    m = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(anzahl):
        cx, cy = rng.uniform(0, n, 2)
        r = r_px * rng.uniform(0.5, 1.3)
        dx = (xx - cx + n / 2) % n - n / 2
        dy = (yy - cy + n / 2) % n - n / 2
        d = np.sqrt(dx * dx * rng.uniform(0.6, 1.6) + dy * dy)
        m = np.maximum(m, np.clip((r - d) / (weich + 1e-3), 0, 1))
    return m


def kratzer(n, anzahl, laenge_px, seed, breite=0.7):
    """Feine gerade Kratzer (Höhe 0–1), zufällige Richtung, mit Umlauf."""
    rng = np.random.default_rng(seed)
    m = np.zeros((n, n), np.float32)
    for _ in range(anzahl):
        x0, y0 = rng.uniform(0, n, 2)
        w = rng.uniform(0, math.pi)
        L = laenge_px * rng.uniform(0.3, 1.0)
        schritte = int(L * 2)
        t = np.linspace(0, L, max(schritte, 2))
        xs = (x0 + np.cos(w) * t).astype(int) % n
        ys = (y0 + np.sin(w) * t).astype(int) % n
        st = rng.uniform(0.3, 1.0)
        m[ys, xs] = np.maximum(m[ys, xs], st)
    if breite > 0:
        m = glatt(m, breite) * 2.0
    return np.clip(m, 0, 1)


def nass(lin, rau, n, seed, dunkel=0.35, glanz=0.55, flecken=1.0):
    """Nasse Oberfläche: dunkler (Poren voll Wasser) und glatter; leichte Wasserfilm-Unterschiede."""
    v = np.clip(0.5 + 0.25 * fbm(n, n / 6, seed, 3), 0, 1) * flecken + (1 - flecken) * 0.5
    lin = lin * (1 - dunkel * (0.75 + 0.5 * v))[..., None]
    if rau is not None:
        nr = rau.shape[0]
        vr = skalieren(v, nr) if nr != n else v
        rau = rau * (1 - glanz * (0.7 + 0.6 * vr))
    return lin.astype(np.float32), None if rau is None else np.clip(rau, 0.04, 1).astype(np.float32)


# ------------------------------------------------------------------------------
# Fliesen und Tapete (ganz aus Formeln)
# ------------------------------------------------------------------------------


def fliesen(N, meter, kw, kh, fuge, farbe, fugen_farbe, seed, versatz=0.0, fase=0.0015, glasur_rau=0.14,
            muster=0.0, wellig=0.00025, streuung=0.03, fugen_tiefe=0.0015, kanten_wulst=0.0):
    """Fliesenfeld. Maße in Metern. Gibt (lin-Farbe N×N×3, Höhe m N×N, Rauheit N×N) zurück.
    versatz: Reihen um diesen Anteil der Fliesenbreite verschoben (0,5 = Halbverband)."""
    px = meter / N
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    x = (xx + 0.5) * px
    y_auf = (N - yy - 0.5) * px                                    # von unten nach oben
    reihe = np.floor(y_auf / kh)
    xs = x + reihe * versatz * kw
    spalte = np.floor(xs / kw)
    lx = xs - spalte * kw                                         # Lage in der Fliese
    ly = y_auf - reihe * kh
    hf = fuge / 2
    dx = np.minimum(lx, kw - lx) - hf                             # Abstand zur Fugenmitte minus halbe Fuge
    dy = np.minimum(ly, kh - ly) - hf
    d = np.minimum(dx, dy)                                        # >0 auf der Fliese
    rng = np.random.default_rng(seed)
    nx = int(round(meter / kw)) + 2
    ny = int(round(meter / kh)) + 2
    zuf = rng.random((ny + 2, nx + 2, 6)).astype(np.float32)
    ri = (reihe.astype(int) % ny)
    si = (spalte.astype(int) % max(1, int(round(meter / kw))))
    z = zuf[ri, si]                                                # Zufall pro Fliese
    # Höhe: Fase an der Kante, leichte Wölbung/Neigung der Fliese, Glasur-Welligkeit
    kante = np.clip(d / max(fase, 1e-5), 0, 1)
    kante = np.sin(kante * math.pi / 2)
    h_fliese = fase * 0.7 * kante
    if kanten_wulst > 0:                                          # Metro-Fliese: gerundete, breite Kante
        h_fliese = kanten_wulst * np.sqrt(np.clip(d / (kanten_wulst * 2.5), 0, 1))
    neig_x = (z[..., 0] - 0.5) * 0.0012
    neig_y = (z[..., 1] - 0.5) * 0.0012
    h_fliese = h_fliese + neig_x * (lx / kw - 0.5) * kw + neig_y * (ly / kh - 0.5) * kh
    welle = rauschen(N, N / 10, seed + 1) * wellig + rauschen(N, N / 40, seed + 2) * wellig * 0.3
    h_fliese = h_fliese + welle
    auf = d > 0
    # Fuge: vertieft, leicht körnig
    fug_korn = rauschen(N, 1.5, seed + 3) * 0.00012
    h_fuge = -fugen_tiefe + fug_korn
    h = np.where(auf, h_fliese, h_fuge).astype(np.float32)
    # Farbe
    f = zu_lin(hexf(farbe))
    ff = zu_lin(hexf(fugen_farbe))
    var = 1 + (z[..., 2] - 0.5) * 2 * streuung
    tint = 1 + (z[..., 3] - 0.5) * streuung * 0.6
    fl = f[None, None, :] * var[..., None]
    fl[..., 0] *= tint
    fl[..., 2] /= tint
    if muster > 0:                                                 # leichte Wolken (Feinsteinzeug)
        mu = fbm(N, N / (meter / kw) / 2.5, seed + 4, 4) * muster
        mu2 = rauschen(N, 2.0, seed + 5) * muster * 0.5
        fl = fl * (1 + mu + mu2)[..., None]
    fug_schmutz = 1 + fbm(N, N / 6, seed + 6, 3) * 0.12
    fug = ff[None, None, :] * fug_schmutz[..., None]
    lin = np.where(auf[..., None], fl, fug).astype(np.float32)
    # Kante der Glasur etwas heller (Licht am Wulst) – nur leicht
    # Rauheit
    r = np.where(auf, glasur_rau + rauschen(N, N / 12, seed + 7) * 0.025 + (z[..., 4] - 0.5) * 0.03,
                 0.85 + rauschen(N, 2, seed + 8) * 0.05)
    return lin, h, np.clip(r, 0.03, 1).astype(np.float32)


def tapete(N, meter, seed):
    """Alte Mustertapete: warmer Grund, Streifen und kleines Rautenmuster mit Punkten, Bahnen à 0,53 m mit
    feinen Stößen, leicht vergilbt. Gibt (lin, Höhe m, Rauheit) zurück."""
    px = meter / N
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    x = (xx + 0.5) * px
    y = (N - yy - 0.5) * px
    bahn = meter / 2.0                                             # zwei Bahnen pro Kachel
    rep_x = bahn / 4.0                                             # Muster-Rapport waagrecht
    rep_y = meter / 8.0
    u = (x % rep_x) / rep_x
    v = (y % rep_y) / rep_y
    # breite Streifen (Grund) und schmale Zierstreifen
    zier = np.exp(-((u - 0.0) ** 2) / (2 * 0.012 ** 2)) + np.exp(-((u - 1.0) ** 2) / (2 * 0.012 ** 2))
    zier2 = np.exp(-((u - 0.06) ** 2) / (2 * 0.006 ** 2)) + np.exp(-((u - 0.94) ** 2) / (2 * 0.006 ** 2))
    # Raute mit Punkt in der Mitte des Rapports
    du = np.abs(u - 0.5)
    dv = np.abs(v - 0.5)
    raute = np.abs(du / 0.22 + dv / 0.30 - 1.0)
    raute = np.clip(1 - raute / 0.07, 0, 1)
    punkt = np.clip(1 - np.sqrt((du / 0.05) ** 2 + (dv / 0.065) ** 2), 0, 1) ** 0.5
    blatt = np.clip(1 - np.sqrt(((du - 0.0) / 0.03) ** 2 + ((np.abs(v - 0.5) - 0.42) / 0.06) ** 2), 0, 1)
    druck = np.clip(0.75 * raute + 0.9 * punkt + 0.6 * zier2 + 0.5 * blatt, 0, 1)
    glanz = np.clip(zier * 0.9, 0, 1)
    grund = zu_lin(hexf("#c4ad87"))
    dunkel = zu_lin(hexf("#a48a63"))
    hell = zu_lin(hexf("#cdb995"))
    lin = grund[None, None, :] * (1 - druck)[..., None] + dunkel[None, None, :] * druck[..., None]
    lin = lin * (1 - glanz[..., None] * 0.3) + hell[None, None, :] * glanz[..., None] * 0.3
    # Papier: feine Fasern, alt und ungleich vergilbt (gleichmäßig verteilt)
    faser = rauschen(N, 1.2, seed + 1) * 0.5 + rauschen(N, 3.0, seed + 2) * 0.5
    vergilbt = fbm(N, N / 3, seed + 3, 4) * 0.035
    lin = lin * (1 + faser * 0.025 + vergilbt)[..., None]
    lin[..., 2] *= (1 - 0.03 - vergilbt * 0.5)
    # Bahnenstöße: feine senkrechte Linie, leicht aufgestellt
    stoss_d = np.minimum(x % bahn, bahn - (x % bahn))
    stoss = np.exp(-(stoss_d / 0.0006) ** 2)
    lin = lin * (1 - 0.06 * stoss)[..., None]
    # Höhe: Prägung des Drucks, Papierstruktur, Stoß
    h = druck * 0.00008 + faser * 0.00002 + rauschen(N, 6, seed + 4) * 0.00003 + stoss * 0.00012
    r = 0.78 - glanz * 0.22 - druck * 0.06 + rauschen(N, 2, seed + 5) * 0.03
    return lin.astype(np.float32), h.astype(np.float32), np.clip(r, 0.05, 1).astype(np.float32)


# ------------------------------------------------------------------------------
# Raum-Texturen
# ------------------------------------------------------------------------------

N_FARBE, N_KLEIN = 1024, 512


def _quelle(qid, n_farbe=N_FARBE, n_klein=N_KLEIN):
    p = quellen.laden(qid)
    farbe = skalieren(bild(p["farbe"]), n_farbe)
    nrm = normal_lesen(skalieren(bild(p["normal"]), n_klein))
    rau = skalieren(bild(p["rau"], "L"), n_klein)
    return zu_lin(np.clip(farbe, 0, 1)), nrm, np.clip(rau, 0, 1)


def _detail_normal(n, px_m, seed, staerke_m, wellen=2.0):
    """Feine Zusatz-Unebenheit als Normale (Höhe staerke_m in Metern)."""
    return normal_aus_hoehe(rauschen(n, wellen, seed) * staerke_m, px_m)


def macken(lin, nrm, rau, meter, seed, anzahl=40, r_mm=4.0, farbe_hex="#d9d3c6", tiefe=0.0008):
    """Kleine Macken in gestrichener Wand: hellerer Untergrund, kleine Delle, etwas rauer."""
    N = lin.shape[0]
    n = nrm.shape[0]
    m = flecken_maske(N, anzahl, r_mm / 1000 / (meter / N), seed, weich=0.8)
    lin = lin * (1 - 0.55 * m[..., None]) + zu_lin(hexf(farbe_hex))[None, None, :] * 0.55 * m[..., None]
    mk = skalieren(m, n)
    delle = normal_aus_hoehe(-glatt(mk, 0.7) * tiefe, meter / n)
    nrm = normal_mischen(nrm, delle)
    rau = np.clip(rau + 0.08 * mk, 0, 1)
    return lin, nrm, rau


def raum_rezepte():
    """name → Funktion, die (lin-Farbe 1024², Normale 512², Rauheit 512², meter, staerke, quellen) liefert."""
    R = {}

    def rezept(name):
        def deko(fn):
            R[name] = fn
            return fn
        return deko

    @rezept("wand_raufaser")
    def _():
        q = "acg:Wallpaper001A"
        lin, nrm, rau = _quelle(q)
        lin = flach(umfaerben(lin, "#d3cdbf", kontrast=1.2, chroma=0.0), N_FARBE / 6, 0.85)
        # leicht vergilbt, kaum merklich ungleichmäßig (großflächig, gleichmäßig verteilt)
        g = fbm(N_FARBE, N_FARBE / 3, 11, 3)
        lin = lin * (1 + 0.01 * g)[..., None]
        lin[..., 2] *= (1 - 0.008 * (g + 1))
        nrm = normal_staerke(nrm, 1.1)
        rau = rau_umrechnen(rau, 0.9, 0.5)
        return lin, nrm, rau, 0.5, 0.7, [q]

    @rezept("wand_tapete")
    def _():
        meter = 1.06
        lin, h, r = tapete(N_FARBE, meter, 21)
        hk = skalieren(h, N_KLEIN)
        nrm = normal_aus_hoehe(hk, meter / N_KLEIN)
        return lin, nrm, skalieren(r, N_KLEIN), meter, 0.45, []

    @rezept("wand_farbe_kind")
    def _():
        q = "ph:beige_wall_001"
        lin, nrm, rau = _quelle(q)
        lin = flach(umfaerben(lin, "#a3bdb5", kontrast=1.3), N_FARBE / 8, 0.9)
        lin, nrm, rau = macken(lin, nrm, rau, 3.0, 31, anzahl=45, r_mm=5, farbe_hex="#d8d4ca")
        # Schrammen in Möbelhöhe gibt es nur als Decal – hier gleichmäßig wenige feine Kratzer
        k = kratzer(N_FARBE, 25, 25, 32, 0.6)
        lin = lin * (1 - 0.06 * k)[..., None]
        rau = rau_umrechnen(rau, 0.82, 0.6)
        return lin, nrm, rau, 3.0, 0.35, [q]

    @rezept("wand_farbe_schlaf")
    def _():
        q = "ph:beige_wall_001"
        lin, nrm, rau = _quelle(q)
        lin, nrm, rau = np.rot90(lin, 2).copy(), np.rot90(nrm, 2).copy() * np.array([-1, -1, 1], np.float32), \
            np.rot90(rau, 2).copy()
        lin = flach(umfaerben(lin, "#b3aa9c", kontrast=1.25), N_FARBE / 8, 0.9)
        lin, nrm, rau = macken(lin, nrm, rau, 3.0, 41, anzahl=20, r_mm=4, farbe_hex="#d5d0c5")
        rau = rau_umrechnen(rau, 0.85, 0.6)
        return lin, nrm, rau, 3.0, 0.3, [q]

    @rezept("wand_fliese_bad")
    def _():
        meter = 0.9
        lin, h, r = fliesen(N_FARBE, meter, 0.15, 0.15, 0.0025, "#dbd3c1", "#a29e97", 51, fase=0.0018,
                            glasur_rau=0.12, streuung=0.025, muster=0.01)
        nrm = normal_aus_hoehe(skalieren(h, N_KLEIN), meter / N_KLEIN)
        return lin, nrm, skalieren(r, N_KLEIN), meter, 0.8, []

    @rezept("wand_fliese_kueche")
    def _():
        meter = 0.6
        lin, h, r = fliesen(N_FARBE, meter, 0.15, 0.075, 0.002, "#d9d7d0", "#97938c", 61, versatz=0.5,
                            fase=0.0, kanten_wulst=0.0022, glasur_rau=0.1, streuung=0.02, wellig=0.0003)
        nrm = normal_aus_hoehe(skalieren(h, N_KLEIN), meter / N_KLEIN)
        return lin, nrm, skalieren(r, N_KLEIN), meter, 0.85, []

    @rezept("wand_putz_keller")
    def _():
        q = "ph:white_stucco_02"
        meter = 2.5                                              # Putzkorn etwas gröber als im Scan (1,8 m)
        lin, nrm, rau = _quelle(q)
        lin = umfaerben(lin, "#bcb6aa", kontrast=1.5, chroma=0.3)
        N = N_FARBE
        # Feuchte unten: periodisch über die Höhe – dunkelster Bereich bei v = 0 (Boden), ab 0,9 (2,25 m)
        # steigt sie wieder an, damit die Kachel oben nahtlos anschließt (Kellerwände sind niedriger)
        v = (N - np.arange(N, dtype=np.float32) - 0.5) / N
        hoehe = v[:, None]
        # wellige, weiche Oberkante (~0,6 m über dem Boden), aus großflächigem Rauschen
        rand = 0.24 + 0.035 * glatt(rauschen(N, N / 6, 71), N / 30)[N // 2][None, :]
        rauf = fbm(N, N / 8, 72, 5)
        feucht = np.clip((rand - hoehe) / 0.16 + 0.12 * rauf + 0.1, 0, 1) ** 1.4
        oben = np.clip((hoehe - 0.9) / 0.1, 0, 1) ** 1.4          # periodischer Anschluss oberhalb 2,25 m
        feucht = np.maximum(feucht, oben * np.clip(0.9 + 0.12 * rauf, 0, 1))
        rand_linie = np.exp(-((hoehe - rand - 0.02 * rauf) / 0.012) ** 2) * 0.35   # Wasserrand etwas dunkler
        salz = np.clip(rauschen(N, 3, 73) * 0.6 + fbm(N, N / 20, 74, 3) - 1.0, 0, 1) * np.clip(feucht * 1.5, 0, 1)
        dunkel = zu_lin(hexf("#857e6e"))
        a = np.clip(0.42 * feucht + rand_linie * (1 - oben), 0, 0.6)
        lin = lin * (1 - a[..., None]) + dunkel[None, None, :] * a[..., None]
        lin = lin * (1 + 0.45 * salz[..., None])                    # Salzausblühungen hell
        flecken = np.clip(fbm(N, N / 16, 75, 4) - 0.7, 0, 1) * 0.35
        lin = lin * (1 - flecken[..., None] * 0.5)
        fk = skalieren(feucht, N_KLEIN)
        rau = rau_umrechnen(rau, 0.92, 0.6) - 0.12 * fk
        nrm = normal_staerke(nrm, 1.0)
        return lin, nrm, np.clip(rau, 0, 1), meter, 0.8, [q]

    @rezept("wand_holz_dach")
    def _():
        q = "ph:hinoki_planks"
        lin, nrm, rau = _quelle(q)
        lin = saettigung(lin, 0.85)
        lin = mittel_setzen(lin, "#977855", 1.0)
        # alt und staubig: leicht nachgedunkelt, gleichmäßig
        g = fbm(N_FARBE, N_FARBE / 5, 81, 4)
        lin = lin * (1 + 0.08 * g)[..., None]
        rau = rau_umrechnen(rau, 0.82, 0.7)
        return lin, nrm, rau, 1.89, 0.8, [q]

    @rezept("boden_parkett")
    def _():
        q = "ph:wood_floor"
        lin, nrm, rau = _quelle(q)
        lin = saettigung(lin, 1.05)
        lin = mittel_setzen(lin, "#9c7a55", 0.8)
        # Gebrauchsspuren: feine Kratzer (heller, matter) und matte Laufwege (gleichmäßig verteilt)
        k = kratzer(N_FARBE, 220, 60, 91, 0.6)
        lin = lin * (1 + 0.12 * k)[..., None]
        kk = skalieren(k, N_KLEIN)
        lauf = np.clip(0.5 + 0.5 * fbm(N_KLEIN, N_KLEIN / 4, 92, 3), 0, 1)
        rau = rau_umrechnen(rau, 0.42, 0.8) + 0.18 * kk + 0.1 * lauf
        nrm = normal_mischen(nrm, normal_aus_hoehe(-glatt(kk, 0.6) * 0.00005, 1.7 / N_KLEIN))
        return lin, nrm, np.clip(rau, 0, 1), 1.7, 0.55, [q]

    @rezept("boden_laminat")
    def _():
        q = "ph:laminate_floor_02"
        lin, nrm, rau = _quelle(q)
        lin = mittel_setzen(lin, "#b9a585", 0.9)
        k = kratzer(N_FARBE, 120, 50, 101, 0.5)
        lin = lin * (1 + 0.06 * k)[..., None]
        rau = rau_umrechnen(rau, 0.45, 0.8) + 0.12 * skalieren(k, N_KLEIN)
        return lin, nrm, np.clip(rau, 0, 1), 1.7, 0.45, [q]

    @rezept("boden_teppich")
    def _():
        q = "acg:Carpet016"
        lin, nrm, rau = _quelle(q)
        lin = umfaerben(lin, "#8c8275", kontrast=1.1, chroma=0.35)
        lin = lin * (1 + 0.04 * fbm(N_FARBE, N_FARBE / 3, 111, 3))[..., None]
        rau = rau_umrechnen(rau, 0.97, 0.3)
        return lin, nrm, rau, 0.35, 0.75, [q]

    @rezept("boden_fliese")
    def _():
        meter = 1.2
        lin, h, r = fliesen(N_FARBE, meter, 0.30, 0.30, 0.004, "#a49c8f", "#77726a", 121, fase=0.0015,
                            glasur_rau=0.3, streuung=0.03, muster=0.05, fugen_tiefe=0.0012)
        # matte Laufspuren und feiner Schmutz, gleichmäßig verteilt
        g = fbm(N_FARBE, N_FARBE / 5, 122, 4)
        lin = lin * (1 - 0.03 * np.clip(g, 0, None))[..., None]
        nrm = normal_aus_hoehe(skalieren(h, N_KLEIN), meter / N_KLEIN)
        rk = skalieren(r, N_KLEIN) + 0.08 * np.clip(0.5 + 0.5 * fbm(N_KLEIN, N_KLEIN / 5, 123, 3), 0, 1)
        return lin, nrm, np.clip(rk, 0, 1), meter, 0.75, []

    @rezept("boden_beton")
    def _():
        q = "ph:concrete_floor_worn_001"
        lin, nrm, rau = _quelle(q)
        lin = saettigung(lin, 0.7)
        lin = mittel_setzen(lin, "#86827b", 1.0)
        N = N_FARBE
        # Flecken (Öl, Wasser), klein und gleichmäßig verteilt
        lin = flach(lin, N_FARBE / 10, 0.5)
        fl = np.clip(fbm(N, N / 14, 131, 4) - 1.0, 0, 1) * 0.8
        lin = lin * (1 - 0.18 * fl)[..., None]
        rau = rau_umrechnen(rau, 0.86, 0.8) - 0.12 * skalieren(fl, N_KLEIN)
        return lin, nrm, np.clip(rau, 0, 1), 3.0, 0.6, [q]

    @rezept("boden_dielen")
    def _():
        q = "ph:old_planks_02"
        lin, nrm, rau = _quelle(q)
        lin = flach(lin, N_FARBE / 6, 0.5)
        lin = saettigung(lin, 1.2)
        lin = mittel_setzen(lin, "#7a6a56", 0.9)
        N = N_FARBE
        staub = np.clip(0.4 + 0.25 * fbm(N, N / 6, 141, 4) + 0.15 * rauschen(N, 1.5, 142), 0, 1)
        staub_f = zu_lin(hexf("#9d9586"))
        lin = lin * (1 - 0.3 * staub[..., None]) + staub_f[None, None, :] * 0.3 * staub[..., None]
        rau = rau_umrechnen(rau, 0.88, 0.6) + 0.06 * skalieren(staub, N_KLEIN)
        return lin, nrm, np.clip(rau, 0, 1), 2.0, 0.85, [q]

    @rezept("decke_putz")
    def _():
        q = "ph:white_stucco"
        lin, nrm, rau = _quelle(q)
        lin = umfaerben(lin, "#d4d1c9", kontrast=1.1)
        rau = rau_umrechnen(rau, 0.93, 0.4)
        return lin, nrm, rau, 2.0, 0.5, [q]

    @rezept("decke_beton")
    def _():
        q = "ph:concrete_wall_006"
        lin, nrm, rau = _quelle(q)
        lin = saettigung(lin, 0.5)
        lin = mittel_setzen(lin, "#8d8a84", 1.0)
        L = lum(lin)
        # starke Einzelflecken des Scans abschwächen (sonst sieht man das Muster alle 2 m)
        tief = glatt(L, N_FARBE / 8)
        lin = lin * np.power(np.maximum(tief.mean() / np.maximum(tief, 1e-4), 1e-3), 0.6)[..., None]
        rau = rau_umrechnen(rau, 0.9, 0.6)
        return lin, nrm, rau, 2.0, 0.6, [q]

    @rezept("fassade_putz")
    def _():
        q = "ph:painted_plaster_wall"
        lin, nrm, rau = _quelle(q)
        lin = umfaerben(lin, "#cbc4b4", kontrast=1.15, chroma=0.15)
        N = N_FARBE
        # Regenspuren: senkrechte, feine Schlieren, gleichmäßig über die Breite
        streifen = rauschen(N, 6, 151, (1.0, 0.04)) * 0.6 + rauschen(N, 14, 152, (1.0, 0.06)) * 0.4
        streifen = np.clip(streifen - 0.3, 0, None)
        dreck = zu_lin(hexf("#8d8676"))
        a = np.clip(0.22 * streifen, 0, 0.4)
        lin = lin * (1 - a[..., None]) + dreck[None, None, :] * a[..., None]
        lin = lin * (1 + 0.04 * fbm(N, N / 4, 153, 3))[..., None]
        rau = rau_umrechnen(rau, 0.9, 0.6)
        return lin, nrm, rau, 2.0, 0.7, [q]

    @rezept("dach_ziegel")
    def _():
        q = "ph:roof_09"
        lin, nrm, rau = _quelle(q)
        L = lum(lin)
        lin = umfaerben(lin, "#3b3937", kontrast=1.35, chroma=0.0)
        g = fbm(N_FARBE, N_FARBE / 8, 161, 3)
        lin = lin * (1 + 0.06 * g)[..., None]
        lin, _ = nass(lin, None, N_FARBE, 162, dunkel=0.15)
        rau = rau_umrechnen(rau, 0.35, 0.7)                     # nass glänzend (Engobe)
        return lin, normal_staerke(nrm, 1.0), rau, 4.0, 1.0, [q]

    @rezept("pflaster")
    def _():
        q = "ph:concrete_pavers"
        lin, nrm, rau = _quelle(q)
        lin = saettigung(lin, 0.6)
        lin = mittel_setzen(lin, "#77736c", 1.0)
        lin, rau = nass(lin, rau, N_FARBE, 171, dunkel=0.3, glanz=0.55)
        return lin, nrm, rau, 1.92, 0.9, [q]

    @rezept("rasen")
    def _():
        q = "ph:leafy_grass"
        lin, nrm, rau = _quelle(q)
        lin = saettigung(lin, 0.75)
        lin = mittel_setzen(lin, "#5d6340", 0.9)
        lin, rau = nass(lin, rau, N_FARBE, 181, dunkel=0.2, glanz=0.35)
        return lin, nrm, rau, 2.0, 0.8, [q]

    @rezept("asphalt")
    def _():
        q = "ph:clean_asphalt"
        lin, nrm, rau = _quelle(q)
        lin = saettigung(lin, 0.5)
        lin = mittel_setzen(lin, "#4a4a4a", 1.0)
        lin, rau = nass(lin, rau, N_FARBE, 191, dunkel=0.3, glanz=0.6)
        return lin, nrm, rau, 2.1, 0.7, [q]

    return R


RAUM_REIHE = ["wand_raufaser", "wand_tapete", "wand_farbe_kind", "wand_farbe_schlaf", "wand_fliese_bad",
              "wand_fliese_kueche", "wand_putz_keller", "wand_holz_dach", "boden_parkett", "boden_laminat",
              "boden_teppich", "boden_fliese", "boden_beton", "boden_dielen", "decke_putz", "decke_beton",
              "fassade_putz", "dach_ziegel", "pflaster", "rasen", "asphalt"]


def raum_bauen(namen=None):
    rez = raum_rezepte()
    namen = namen or RAUM_REIHE
    json_pfad = os.path.join(REPO, "texturen", "raum.json")
    daten = {"version": 1, "raum": {}}
    if os.path.exists(json_pfad):
        with open(json_pfad, encoding="utf-8") as f:
            daten = json.load(f)
    benutzt = {}
    bericht = []
    for name in namen:
        lin, nrm, rau, meter, staerke, qs = rez[name]()
        assert lin.shape == (N_FARBE, N_FARBE, 3) and nrm.shape == (N_KLEIN, N_KLEIN, 3) and rau.shape == (N_KLEIN, N_KLEIN)
        srgb = zu_srgb(lin)
        g = GRENZEN_RAUM
        qf, bf = jpg_speichern(srgb, os.path.join(AUS_RAUM, name + "_farbe.jpg"), g["farbe"][1])
        qn, bn = jpg_speichern(normal_bild(nrm), os.path.join(AUS_RAUM, name + "_normal.jpg"), g["normal"][1],
                               voll_farbe=True)
        qr, br = jpg_speichern(rau, os.path.join(AUS_RAUM, name + "_rau.jpg"), g["rau"][1], grau=True)
        daten["raum"][name] = {"meter": round(float(meter), 3), "staerke": round(float(staerke), 2)}
        benutzt[name] = qs
        mittel = "#" + "".join("%02x" % int(round(c * 255)) for c in srgb.reshape(-1, 3).mean(axis=0))
        bericht.append("%-20s farbe q%d %6d B  normal q%d %6d B  rau q%d %5d B  mittel %s  rau %.2f" % (
            name, qf, bf, qn, bn, qr, br, mittel, float(rau.mean())))
    daten["raum"] = {k: daten["raum"][k] for k in RAUM_REIHE if k in daten["raum"]}
    with open(json_pfad, "w", encoding="utf-8", newline="\n") as f:
        json.dump(daten, f, ensure_ascii=False, indent=1)
        f.write("\n")
    gesamt = sum(os.path.getsize(os.path.join(AUS_RAUM, p)) for p in os.listdir(AUS_RAUM))
    bericht.append("Raum-Texturen zusammen: %.2f MB (höchstens %.0f MB)" % (gesamt / 1e6, RAUM_GESAMT / 1e6))
    return bericht, benutzt


def alle_quellen():
    """Alle Quellen, die die Rezepte benutzen (für quellen.py)."""
    import re
    with open(os.path.abspath(__file__), encoding="utf-8") as f:
        text = f.read()
    return sorted(set(re.findall(r'"((?:ph|acg):[A-Za-z0-9_]+)"', text)))


def main(argv):
    art = argv[1] if len(argv) > 1 else "raum"
    namen = argv[2:] or None
    if art == "raum":
        bericht, _ = raum_bauen(namen)
    elif art == "material":
        import texturen_material
        bericht = texturen_material.bauen(namen)
    else:
        raise SystemExit("raum oder material")
    print("\n".join(bericht))


if __name__ == "__main__":
    main(sys.argv)
