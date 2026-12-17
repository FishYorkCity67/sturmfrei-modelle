# -*- coding: utf-8 -*-
"""
Sturmfrei – prüft models.json ohne Blender.

    python scripts/check_models.py [models.json]

Geprüft wird:
  * Format: nur die Felder id, name, groesse, dreiecke, teile; pro Teil mat, farbe, emit, pos, nor, uv, idx;
    passende Längen, gültige Indizes, höchstens 65.000 Ecken pro Teil, alle Zahlen in pos/nor/uv/idx ganzzahlig
  * Materialnamen (nur die 12 erlaubten), höchstens 6 Teile pro Modell, Farbe #rrggbb,
    emit nur bei „leuchtend“ und genau mit den Werten aus spez.py
  * Dreiecke: Anzahl stimmt, Grenze aus spez.py eingehalten, keine entarteten Dreiecke,
    Umlaufsinn passt zu den Normalen (gegen den Uhrzeigersinn von außen)
  * Größe laut spez.py (± 5 %, wo nichts anderes steht) und die Lage pro Art:
      frei       Grundfläche mittig um den Ursprung, Unterkante Z = 0
      wand       Rückseite genau auf Y = 0, nichts dahinter, keine Fläche zur Wand, mittig in X,
                 Unter- bzw. Oberkante wie vorgegeben
      zarge      genau Y −0,07 … +0,07, mittig in X, Durchgang frei
      scharnier  Ursprung am Scharnier (X ≈ 0), Blatt nach +X, Unterkante Z = 0
      decke      Oberkante genau Z = 2,50
      treppe     X genau −0,50 … +0,50, Handlauf oben genau 0,72 + 0,90 über dem Ursprung
      leiter     unten Z = 0 bei Y ≈ −1,30, oben Z = 2,50 bei Y ≈ 0
  * UV: glas, leuchtend, schild in 0–1; buecher v in 0–1
  * Fenster: Glasflächen genau nach Vorgabe (ein Rechteck auf Y = 0, UV 0–1)
  * Dateigröße models.json ≤ 3 MB
"""
import json
import math
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import spez  # noqa: E402

HEX = re.compile(r"^#[0-9a-f]{6}$")
FELDER = {"id", "name", "groesse", "dreiecke", "teile"}
TEIL_FELDER = {"mat", "farbe", "emit", "pos", "nor", "uv", "idx"}

# Freier Durchgang der Zargen (halbe Breite, Höhe): dort darf im Bereich des Türblatts nichts sein
DURCHGANG = {"tuer_zarge": (0.43, 2.03), "haustuer_zarge": (0.48, 2.08)}


def _dreieck_normale(a, b, c):
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _ist_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def modell_pruefen(m):
    """Gibt (fehler, hinweise, werte) zurück."""
    fehler, hinweise = [], []
    mid = m.get("id")
    info = spez.SPEZ.get(mid)
    if info is None:
        return ["unbekannte id %r" % mid], [], {}
    fehlt = FELDER - set(m)
    extra = set(m) - FELDER
    if fehlt:
        fehler.append("Felder fehlen: %s" % ", ".join(sorted(fehlt)))
    if extra:
        fehler.append("unbekannte Felder: %s" % ", ".join(sorted(extra)))
    teile = m.get("teile", [])
    if len(teile) > spez.MAX_MATERIALIEN:
        fehler.append("%d Teile/Materialien (höchstens %d)" % (len(teile), spez.MAX_MATERIALIEN))
    art = info["art"]
    tris = 0
    mn = [math.inf] * 3
    mx = [-math.inf] * 3
    verdreht_flach = verdreht_weich = entartet = zur_wand = im_durchgang = 0
    mats, emits = [], []
    glas_ok = False
    for t in teile:
        mat = t.get("mat")
        mats.append(mat)
        if set(t) - {"ao", "rau"} != TEIL_FELDER:
            fehler.append("%s: Felder %s" % (mat, ", ".join(sorted((set(t) - {"ao", "rau"}) ^ TEIL_FELDER))))
        if "rau" in t and not (isinstance(t["rau"], (int, float)) and 0 <= t["rau"] <= 1):
            fehler.append("%s: rau %r nicht in 0–1" % (mat, t["rau"]))
        if "ao" in t and (len(t["ao"]) * 3 != len(t.get("pos", [])) or
                          not all(_ist_int(a) and 0 <= a <= 255 for a in t["ao"])):
            fehler.append("%s: ao passt nicht (eine Zahl 0–255 pro Ecke)" % mat)
        if mat not in spez.MATERIALIEN:
            fehler.append("Material %r ist nicht erlaubt" % mat)
        if not HEX.match(str(t.get("farbe", ""))):
            fehler.append("Farbe %r ist kein #rrggbb" % t.get("farbe"))
        emit = t.get("emit", 0)
        if not isinstance(emit, (int, float)) or emit < 0 or emit > spez.MAX_EMIT:
            fehler.append("emit %r außerhalb 0–%g" % (emit, spez.MAX_EMIT))
        elif mat == "leuchtend":
            emits.append(round(float(emit), 2))
        elif emit:
            fehler.append("%s hat emit %s (nur „leuchtend“ leuchtet)" % (mat, emit))
        pos, nor, uv, idx = t.get("pos", []), t.get("nor", []), t.get("uv", []), t.get("idx", [])
        nv = len(pos) // 3
        if len(pos) % 3 or len(nor) != len(pos) or len(uv) != 2 * nv or len(idx) % 3:
            fehler.append("%s: Längen von pos/nor/uv/idx passen nicht" % mat)
            continue
        if nv > spez.MAX_ECKEN_PRO_TEIL:
            fehler.append("%s: %d Ecken (höchstens %d)" % (mat, nv, spez.MAX_ECKEN_PRO_TEIL))
        if not all(_ist_int(x) for x in pos + nor + uv + idx):
            fehler.append("%s: nicht alle Zahlen ganzzahlig" % mat)
            continue
        if idx and (max(idx) >= nv or min(idx) < 0):
            fehler.append("%s: Index außerhalb" % mat)
            continue
        if nor and (max(nor) > 127 or min(nor) < -127):
            fehler.append("%s: Normale außerhalb −127…127" % mat)
        P = [(pos[3 * i], pos[3 * i + 1], pos[3 * i + 2]) for i in range(nv)]
        Nn = [(nor[3 * i], nor[3 * i + 1], nor[3 * i + 2]) for i in range(nv)]
        for p in P:
            for a in range(3):
                mn[a] = min(mn[a], p[a])
                mx[a] = max(mx[a], p[a])
        if mat in spez.UV_NULL_EINS and uv and (min(uv) < -1 or max(uv) > 1001):
            fehler.append("%s: UV nicht in 0–1" % mat)
        if mat == "buecher":
            vs = uv[1::2]
            if vs and (min(vs) < -1 or max(vs) > 1001):
                fehler.append("buecher: v nicht in 0–1")
        if mid in DURCHGANG:
            hx, hz = DURCHGANG[mid]
            for p in P:
                if abs(p[0]) < hx * 1000 - 0.5 and p[2] < hz * 1000 - 0.5 and abs(p[1]) < 19.5:
                    im_durchgang += 1
        for j in range(0, len(idx), 3):
            a, b, c = idx[j], idx[j + 1], idx[j + 2]
            g = _dreieck_normale(P[a], P[b], P[c])
            if g == (0, 0, 0):
                entartet += 1
                continue
            s = (Nn[a][0] + Nn[b][0] + Nn[c][0], Nn[a][1] + Nn[b][1] + Nn[c][1], Nn[a][2] + Nn[b][2] + Nn[c][2])
            if g[0] * s[0] + g[1] * s[1] + g[2] * s[2] < 0:
                if Nn[a] == Nn[b] == Nn[c]:
                    verdreht_flach += 1
                else:
                    verdreht_weich += 1
            if art == "wand":
                lg = math.sqrt(g[0] ** 2 + g[1] ** 2 + g[2] ** 2)
                if g[1] / lg > 0.9 and min(P[a][1], P[b][1], P[c][1]) >= -2:
                    zur_wand += 1
        tris += len(idx) // 3
        if mid in spez.GLAS_GENAU and mat == "glas":
            gx0, gx1, gz0, gz1 = (int(round(v * 1000)) for v in spez.GLAS_GENAU[mid])
            xs, ys, zs = [p[0] for p in P], [p[1] for p in P], [p[2] for p in P]
            us, vs = uv[0::2], uv[1::2]
            glas_ok = (min(xs) == gx0 and max(xs) == gx1 and min(zs) == gz0 and max(zs) == gz1
                       and min(ys) == 0 and max(ys) == 0 and len(idx) == 6
                       and min(us) == 0 and max(us) == 1000 and min(vs) == 0 and max(vs) == 1000
                       and all(n[1] == -127 for n in Nn))
    if tris != m.get("dreiecke"):
        fehler.append("dreiecke = %s, gezählt %d" % (m.get("dreiecke"), tris))
    if tris > info["max"]:
        fehler.append("%d Dreiecke (höchstens %d)" % (tris, info["max"]))
    if entartet:
        fehler.append("%d entartete Dreiecke" % entartet)
    if verdreht_flach:
        fehler.append("%d flache Dreiecke mit Umlaufsinn gegen die Normale" % verdreht_flach)
    if verdreht_weich:
        hinweise.append("%d weiche Dreiecke mit Umlaufsinn gegen die Normale" % verdreht_weich)
    if zur_wand:
        # neue Dinge, die an der Wand lehnen oder hängen (Schirm, Tuch, Bademantel), berühren sie: nur ein Hinweis
        (fehler if mid in spez.ALT else hinweise).append("%d Dreiecke zeigen bei Y = 0 in die Wand" % zur_wand)
    if im_durchgang:
        fehler.append("%d Ecken im Durchgang der Zarge" % im_durchgang)
    if mid in spez.GLAS_GENAU and not glas_ok:
        x0, x1, z0, z1 = spez.GLAS_GENAU[mid]
        fehler.append("Glasfläche nicht genau X %g … %g / Z %g … %g auf Y = 0 (ein Rechteck, UV 0–1)" % (x0, x1, z0, z1))
    soll_emit = sorted(round(float(e), 2) for e in info["emit"])
    if sorted(set(emits)) != sorted(set(soll_emit)):
        fehler.append("leuchtend mit emit %s, erwartet %s" % (sorted(set(emits)) or "–", soll_emit or "keins"))
    if not tris:
        return fehler + ["keine Dreiecke"], hinweise, {}

    box = [mn[0] / 1000, mn[1] / 1000, mn[2] / 1000, mx[0] / 1000, mx[1] / 1000, mx[2] / 1000]
    gr = [round(box[3] - box[0], 3), round(box[4] - box[1], 3), round(box[5] - box[2], 3)]
    if m.get("groesse") and any(abs(a - b) > 0.0015 for a, b in zip(m["groesse"], gr)):
        fehler.append("groesse %s passt nicht zu den Ecken %s" % (m["groesse"], gr))
    # Größe ± tol
    for i, achse in enumerate("BTH"):
        soll = info["groesse"][i]
        if soll is None:
            continue
        erlaubt = max(info["tol"] * soll, 0.0015)
        if abs(gr[i] - soll) > erlaubt + 1e-9:
            fehler.append("%s = %.3f (soll %.3f ± %.3f)" % (achse, gr[i], soll, erlaubt))
    # Lage
    cx, cy = (box[0] + box[3]) / 2, (box[1] + box[4]) / 2

    def nahe(wert, soll, tol, text):
        if abs(wert - soll) > tol + 1e-9:
            fehler.append("%s = %.4f (soll %.4f)" % (text, wert, soll))

    sb = spez.soll_box(mid)
    if art == "frei":
        nahe(cx, 0, 0.0015, "Mitte X")
        nahe(cy, 0, 0.0015, "Mitte Y")
        nahe(box[2], 0, 0.0005, "Unterkante")
    elif art == "wand":
        nahe(box[4], 0, 0.0005, "Rückseite Y")
        nahe(cx, 0, 0.0015, "Mitte X")
        if info["z0"] is not None:
            nahe(box[2], info["z0"], 0.0005 if info["z0"] == 0 else 0.005, "Unterkante")
        if info["z1"] is not None:
            nahe(box[5], info["z1"], 0.005, "Oberkante")
    elif art == "zarge":
        nahe(box[1], -0.07, 0.0005, "Y vorne")
        nahe(box[4], 0.07, 0.0005, "Y hinten")
        nahe(cx, 0, 0.0005, "Mitte X")
        nahe(box[2], 0, 0.0005, "Unterkante")
    elif art == "scharnier":
        if box[0] < -0.015 or box[0] > 0.0005:
            fehler.append("Scharnier nicht bei X = 0 (x0 = %.3f)" % box[0])
        nahe(box[2], 0, 0.0005, "Unterkante")
    elif art == "decke":
        nahe(box[5], spez.DECKE, 0.0005, "Oberkante")
        nahe(cx, 0, 0.0015, "Mitte X")
        nahe(cy, 0, 0.0015, "Mitte Y")
    elif art == "treppe":
        nahe(box[0], -0.50, 0.0005, "X links")
        nahe(box[3], 0.50, 0.0005, "X rechts")
        nahe(box[2], 0, 0.0005, "Unterkante")
        nahe(box[5], 1.62, 0.0005, "Handlauf oben")
        nahe(cy, 0, 0.0015, "Mitte Y")
    elif art == "kette":
        nahe(box[0], 0, 0.0005, "linkes Ende X")
        nahe(box[5], 0, 0.0005, "Oberkante")
        nahe(cy, 0, 0.0015, "Mitte Y")
    elif art == "leiter":
        nahe(box[2], 0, 0.0005, "Unterkante")
        nahe(box[5], spez.DECKE, 0.0005, "Oberkante")
        nahe(cx, 0, 0.0015, "Mitte X")
        nahe(box[1], sb[1], 0.06, "unten Y")
        nahe(box[4], sb[4], 0.06, "oben Y")
    if info.get("lehne"):
        # Lehne bzw. Kopfende hinten: die Ecken im obersten Fünftel liegen im Mittel hinter der Mitte
        grenze = mx[2] - 0.2 * (mx[2] - mn[2])
        ys = [t["pos"][i + 1] for t in teile for i in range(0, len(t["pos"]), 3) if t["pos"][i + 2] >= grenze]
        if ys and sum(ys) / len(ys) <= cy * 1000:
            fehler.append("Lehne/Kopfende liegt nicht hinten (+Y)")
    werte = {"dreiecke": tris, "box": box, "groesse": gr, "mats": mats}
    return fehler, hinweise, werte


def _de(x, n=2):
    return ("%.*f" % (n, x)).replace(".", ",")


def groesse_text(gr):
    st = 3 if min(gr) < 0.1 else 2
    return " × ".join(_de(g, st) for g in gr)


def tabelle(daten, ergebnisse):
    zeilen = ["| Modell | Name | Dreiecke | max | Größe B × T × H (m) | Materialien | Prüfung |",
              "|---|---|---:|---:|---|---|---|"]
    for mid in spez.REIHENFOLGE:
        if mid not in daten["models"]:
            continue
        m = daten["models"][mid]
        fehler, hinweise, w = ergebnisse[mid]
        gr = w.get("groesse", [0, 0, 0])
        mats = ", ".join(sorted(set(w.get("mats", []))))
        hw = spez.SPEZ[mid].get("hinweis")
        zeilen.append("| `%s` | %s | %d | %d | %s%s | %s | %s |" % (
            mid, m.get("name", ""), w.get("dreiecke", 0), spez.SPEZ[mid]["max"], groesse_text(gr),
            " (%s)" % hw if hw else "", mats,
            "ok" if not fehler else "**" + "; ".join(fehler) + "**"))
    return "\n".join(zeilen)


def alle_pruefen(daten, json_bytes=None):
    ergebnisse = {}
    gesamt = []
    if set(daten) != {"version", "spiel", "models"} or daten.get("version") != 1 or daten.get("spiel") != "sturmfrei":  # noqa: E501
        gesamt.append("Kopf: genau version 1, spiel „sturmfrei“ und models erwartet")
    for mid, m in daten.get("models", {}).items():
        if m.get("id") != mid:
            gesamt.append("%s: id im Modell ist %r" % (mid, m.get("id")))
        if mid not in spez.SPEZ:
            gesamt.append("%s: zusätzliches Modell, steht nicht in der Vorgabe" % mid)
        ergebnisse[mid] = modell_pruefen(m)
    fehlen = [mid for mid in spez.REIHENFOLGE if mid not in daten.get("models", {})]
    if json_bytes is not None and json_bytes > spez.MAX_JSON_BYTES:
        gesamt.append("models.json ist %.2f MB (höchstens 3 MB)" % (json_bytes / 1e6))
    return ergebnisse, gesamt, fehlen


def main(argv):
    pfad = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(HIER), "models.json")
    with open(pfad, "rb") as f:
        roh = f.read()
    daten = json.loads(roh.decode("utf-8"))
    ergebnisse, gesamt, fehlen = alle_pruefen(daten, len(roh))
    print(tabelle(daten, ergebnisse))
    print()
    tris = sum(w.get("dreiecke", 0) for _, _, w in ergebnisse.values())
    print("Modelle: %d, Dreiecke gesamt: %d, models.json: %.2f MB" % (len(ergebnisse), tris, len(roh) / 1e6))
    for mid, (fehler, hinweise, _) in ergebnisse.items():
        for h in hinweise:
            print("Hinweis %s: %s" % (mid, h))
    if fehlen:
        print("Fehlen noch (%d): %s" % (len(fehlen), ", ".join(fehlen)))
    schlecht = {mid: f for mid, (f, _, _) in ergebnisse.items() if f}
    for g in gesamt:
        print("FEHLER:", g)
    for mid, f in schlecht.items():
        print("FEHLER %s: %s" % (mid, "; ".join(f)))
    return 1 if (schlecht or gesamt) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
