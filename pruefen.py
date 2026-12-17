# -*- coding: utf-8 -*-
"""
Sturmfrei – prüft das ganze Repo (reines Python 3, ohne Blender; Pillow nur, falls vorhanden, für die
Grauwerte der Material-Texturen).

    python pruefen.py            # alles prüfen; Ausgabe „OK“ oder eine Liste der Fehler, Rückgabe 0 / 1
    python pruefen.py -v         # dazu eine Übersicht (Dreiecke pro Datei, Texturgrößen)

Geprüft wird:
  Modelle (models.json und models_<gruppe>.json)
    * Kopf: version 1, spiel „sturmfrei“, models; höchstens 130 Modelle und 3 MB pro Datei
    * id: nur a–z, 0–9 und _, höchstens 24 Zeichen, über alle Dateien nur einmal; keine alte id fehlt
    * 1–8 Teile; mat aus der Liste; farbe #rrggbb; emit 0–3 und nur bei „leuchtend“ größer als 0
    * pos ganze Zahlen (mm) zwischen −6000 und 6000; nor −127…127, eine pro Ecke; uv ganze Zahlen,
      immer dabei; idx Dreiecke mit gültigen Indizes; höchstens 65.000 Ecken pro Teil
    * ao (freiwillig): ganze Zahlen 0–255, genau eine pro Ecke; rau (freiwillig): 0–1
    * keine entarteten Dreiecke, Umlaufsinn passt zu den Normalen
    * Maße der alten Modelle gegen masse_vorher.json (10 mm, kleine Sachen 3 mm)
    * Dreiecke pro Modell unter dem Höchstwert, alle zusammen höchstens 160.000
    * neue Modelle: Unterkante Z = 0 (Deckenleiste: Oberkante Z = 0), mittig in X; Wand-Dinge mit der
      Rückseite auf Y = 0, freie Dinge mittig in Y
  Andockpunkte (andockpunkte.json): Werte in Metern mit Betrag höchstens 3, Rahmen und Teil sind Modelle
  Texturen
    * texturen/raum/<name>_farbe.jpg 1024² ≤ 250 KB, _normal.jpg 512² ≤ 120 KB, _rau.jpg 512² ≤ 80 KB,
      alle drei pro Name, echte JPGs; raum.json passt genau zu den Dateien; zusammen ≤ 9 MB
    * texturen/<mat>_farbe/_normal/_rau.jpg je 512², ≤ 100 KB; texturen.json passt genau dazu;
      Farbbild grau mit Mittelwert 128 (nur mit Pillow)
    * meter 0,1–4, staerke 0–1
    * texturen/decals.png (falls da): PNG 1024² mit Alpha, ≤ 1 MB; decals.json passt dazu
"""
import json
import math
import os
import re
import struct
import sys

REPO = os.path.dirname(os.path.abspath(__file__))

ID_MUSTER = re.compile(r"^[a-z0-9_]{1,24}$")
HEX = re.compile(r"^#[0-9a-f]{6}$")
MATERIALIEN = {"holz", "metall", "lack", "plastik", "keramik", "chrom", "stoff", "pflanze", "glas", "leuchtend",
               "buecher", "schild", "spiegel", "stein", "fliese", "beton", "leder", "gummi", "papier", "teppich"}
MODELL_FELDER = {"id", "name", "groesse", "dreiecke", "teile"}
TEIL_PFLICHT = {"mat", "farbe", "emit", "pos", "nor", "uv", "idx"}
TEIL_FREI = {"ao", "rau"}
MAX_MODELLE_DATEI = 130
MAX_BYTES_DATEI = 3_000_000
MAX_ECKEN = 65000
MAX_DREIECKE_GESAMT = 160_000

# Höchstwerte (Dreiecke pro Modell)
GROSS = {"kuechenzeile", "sofa", "doppelbett", "bett_kind", "buecherregal", "regal_kind", "kellerregal", "werkbank",
         "schreibtisch", "kleiderschrank", "fahrrad", "heizkessel"}
TUERBLAETTER = {"zimmertuer_blatt", "kellertuer_blatt", "hintertuer_blatt", "haustuer_blatt", "kleiderschrank_tuer",
                "kuehlschrank_tuer", "sicherungskasten_tuer"}
ZARGEN = {"tuer_zarge", "haustuer_zarge"}
WINZIG = {"lichtschalter", "steckdose", "rauchmelder"}
LEBEWESEN = {"katze", "gestalt"}
HAEUSER = {"nachbarhaus_1", "nachbarhaus_2"}
# Dinge zum Aufheben und Küchenkram (alt); neue kleine Dinge erkennt die Größe (größte Abmessung ≤ 0,35 m)
KLEINKRAM = {"topf", "topf_deckel", "pfanne", "kochloeffel", "teller", "trinkglas", "besteck", "nudelpackung",
             "sossenglas", "brot", "messerblock", "handy", "taschenlampe", "batterien", "schluesselbund", "ladekabel",
             "kerze", "feuerzeug", "zettel"}
KLEIN_GRENZE_MM = 350


def hoechstwert(mid, groesst_mm, alt=False):
    if mid in GROSS or mid in HAEUSER:
        return 4000
    if mid == "fenster":
        return 1200
    if mid == "fenster_klein" or mid in TUERBLAETTER or mid.startswith("gelaender_"):
        return 800
    if mid in ZARGEN:
        return 400
    if mid in WINZIG:
        return 150
    if mid in LEBEWESEN:
        return 3000
    if mid in KLEINKRAM or (not alt and groesst_mm <= KLEIN_GRENZE_MM):
        return 600
    return 2500


# Neue Modelle, die an der Wand hängen oder stehen (Rückseite Y = 0, Vorderseite −Y)
WAND_NEU = {"sockelleiste", "sockelleiste_holz", "sockelleiste_fliese", "deckenleiste", "fensterbank_innen",
            "fensterbank_aussen", "handlauf", "heizungsrohr", "rohr_keller", "wandkalender", "gewuerzregal",
            "geschirrtuch", "klopapierhalter", "werkzeugwand", "stromzaehler", "bademantel", "gardine",
            "bilderrahmen_alt", "regenschirm", "treppenstufe_holz", "treppenstufe_beton"}
# Ursprung oben: Deckenleiste (oben in der Mitte der Wandseite), Lichterkette (linkes Ende, hängt durch)
OBEN_NULL = {"deckenleiste", "lichterkette"}


class Fehler(list):
    def __call__(self, text):
        self.append(text)


# ------------------------------------------------------------------------------
# Modelle
# ------------------------------------------------------------------------------


def _int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _kreuz(a, b, c):
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def modell_pruefen(mid, m, F, alt_ids=()):
    """Prüft ein Modell. Gibt (dreiecke, box_mm) zurück; box = [x0, y0, z0, x1, y1, z1]."""
    if not isinstance(m, dict):
        F("%s: kein Objekt" % mid)
        return 0, None
    extra = set(m) - MODELL_FELDER
    if extra:
        F("%s: unbekannte Felder %s" % (mid, ", ".join(sorted(extra))))
    if "id" in m and m["id"] != mid:
        F("%s: id im Modell ist %r" % (mid, m["id"]))
    teile = m.get("teile")
    if not isinstance(teile, list) or not 1 <= len(teile) <= 8:
        F("%s: 1 bis 8 Teile erwartet (%s)" % (mid, len(teile) if isinstance(teile, list) else teile))
        return 0, None
    tris = 0
    mn = [math.inf] * 3
    mx = [-math.inf] * 3
    entartet = verdreht = 0
    for ti, t in enumerate(teile):
        wo = "%s Teil %d (%s)" % (mid, ti, t.get("mat") if isinstance(t, dict) else "?")
        if not isinstance(t, dict):
            F(wo + ": kein Objekt")
            continue
        fehlt = TEIL_PFLICHT - set(t)
        if fehlt:
            F(wo + ": es fehlt " + ", ".join(sorted(fehlt)))
            continue
        unbekannt = set(t) - TEIL_PFLICHT - TEIL_FREI
        if unbekannt:
            F(wo + ": unbekannte Felder " + ", ".join(sorted(unbekannt)))
        mat = t["mat"]
        if mat not in MATERIALIEN:
            F(wo + ": Material %r gibt es nicht" % mat)
        if not isinstance(t["farbe"], str) or not HEX.match(t["farbe"]):
            F(wo + ": farbe %r ist kein #rrggbb" % t["farbe"])
        e = t["emit"]
        if not isinstance(e, (int, float)) or isinstance(e, bool) or not 0 <= e <= 3:
            F(wo + ": emit %r nicht in 0–3" % e)
        elif e > 0 and mat != "leuchtend":
            F(wo + ": emit > 0, aber Material ist nicht „leuchtend“")
        if "rau" in t:
            r = t["rau"]
            if not isinstance(r, (int, float)) or isinstance(r, bool) or not 0 <= r <= 1:
                F(wo + ": rau %r nicht in 0–1" % r)
        pos, nor, uv, idx = t["pos"], t["nor"], t["uv"], t["idx"]
        if not all(isinstance(a, list) for a in (pos, nor, uv, idx)):
            F(wo + ": pos/nor/uv/idx müssen Listen sein")
            continue
        nv = len(pos) // 3
        if len(pos) % 3 or len(nor) != len(pos) or len(uv) != 2 * nv or len(idx) % 3 or not idx:
            F(wo + ": Längen passen nicht (pos %d, nor %d, uv %d, idx %d)" % (len(pos), len(nor), len(uv), len(idx)))
            continue
        if nv > MAX_ECKEN:
            F(wo + ": %d Ecken (höchstens %d)" % (nv, MAX_ECKEN))
        if not all(_int(x) for x in pos) or not all(_int(x) for x in nor) or not all(_int(x) for x in uv) \
                or not all(_int(x) for x in idx):
            F(wo + ": pos, nor, uv und idx müssen ganze Zahlen sein")
            continue
        if min(pos) < -6000 or max(pos) > 6000:
            F(wo + ": pos außerhalb −6000…6000 mm")
        if min(nor) < -127 or max(nor) > 127:
            F(wo + ": nor außerhalb −127…127")
        if min(idx) < 0 or max(idx) >= nv:
            F(wo + ": Index außerhalb")
            continue
        if "ao" in t:
            ao = t["ao"]
            if not isinstance(ao, list) or len(ao) != nv:
                F(wo + ": ao braucht genau eine Zahl pro Ecke (%d statt %d)" % (len(ao) if isinstance(ao, list) else -1, nv))
            elif not all(_int(x) and 0 <= x <= 255 for x in ao):
                F(wo + ": ao nur ganze Zahlen 0–255")
        P = [(pos[3 * i], pos[3 * i + 1], pos[3 * i + 2]) for i in range(nv)]
        N = [(nor[3 * i], nor[3 * i + 1], nor[3 * i + 2]) for i in range(nv)]
        for p in P:
            for a in range(3):
                if p[a] < mn[a]:
                    mn[a] = p[a]
                if p[a] > mx[a]:
                    mx[a] = p[a]
        for j in range(0, len(idx), 3):
            a, b, c = idx[j], idx[j + 1], idx[j + 2]
            g = _kreuz(P[a], P[b], P[c])
            if g == (0, 0, 0):
                entartet += 1
                continue
            s = (N[a][0] + N[b][0] + N[c][0], N[a][1] + N[b][1] + N[c][1], N[a][2] + N[b][2] + N[c][2])
            if g[0] * s[0] + g[1] * s[1] + g[2] * s[2] < 0 and N[a] == N[b] == N[c]:
                verdreht += 1
        tris += len(idx) // 3
    if entartet:
        F("%s: %d entartete Dreiecke" % (mid, entartet))
    if verdreht:
        F("%s: %d flache Dreiecke mit Umlaufsinn gegen die Normale" % (mid, verdreht))
    if "dreiecke" in m and m["dreiecke"] != tris:
        F("%s: dreiecke = %s, gezählt %d" % (mid, m["dreiecke"], tris))
    if not tris:
        return 0, None
    box = [mn[0], mn[1], mn[2], mx[0], mx[1], mx[2]]
    if "groesse" in m:
        gr = [(box[3] - box[0]) / 1000, (box[4] - box[1]) / 1000, (box[5] - box[2]) / 1000]
        if not isinstance(m["groesse"], list) or len(m["groesse"]) != 3 or \
                any(abs(a - b) > 0.0015 for a, b in zip(m["groesse"], gr)):
            F("%s: groesse %s passt nicht zu den Ecken %s" % (mid, m["groesse"], [round(g, 3) for g in gr]))
    groesst = max(box[3] - box[0], box[4] - box[1], box[5] - box[2])
    grenze = hoechstwert(mid, groesst, mid in alt_ids)
    if tris > grenze:
        F("%s: %d Dreiecke (höchstens %d)" % (mid, tris, grenze))
    return tris, box


def modelle_pruefen(F, uebersicht):
    vorher_pfad = os.path.join(REPO, "masse_vorher.json")
    alt_ids = set()
    if os.path.exists(vorher_pfad):
        with open(vorher_pfad, encoding="utf-8") as f:
            alt_ids = set(json.load(f)["models"])
    dateien = ["models.json"] + sorted(f for f in os.listdir(REPO)
                                       if re.match(r"^models_[a-z0-9_]+\.json$", f))
    alle = {}
    gesamt = 0
    for name in dateien:
        pfad = os.path.join(REPO, name)
        if not os.path.exists(pfad):
            F("%s fehlt" % name)
            continue
        groesse = os.path.getsize(pfad)
        if groesse > MAX_BYTES_DATEI:
            F("%s: %.2f MB (höchstens 3 MB)" % (name, groesse / 1e6))
        try:
            with open(pfad, encoding="utf-8") as f:
                d = json.load(f)
        except ValueError as e:
            F("%s: kein gültiges JSON (%s)" % (name, e))
            continue
        if not isinstance(d, dict) or d.get("version") != 1 or d.get("spiel") != "sturmfrei" or \
                not isinstance(d.get("models"), dict) or set(d) != {"version", "spiel", "models"}:
            F("%s: Kopf muss genau version 1, spiel „sturmfrei“ und models sein" % name)
            continue
        if len(d["models"]) > MAX_MODELLE_DATEI:
            F("%s: %d Modelle (höchstens %d)" % (name, len(d["models"]), MAX_MODELLE_DATEI))
        tris_datei = 0
        for mid, m in d["models"].items():
            if not ID_MUSTER.match(mid):
                F("%s: id %r (nur a–z, 0–9, _; höchstens 24 Zeichen)" % (name, mid))
            if mid in alle:
                F("id %s steht doppelt (%s und %s)" % (mid, alle[mid][0], name))
                continue
            tris, box = modell_pruefen(mid, m, F, alt_ids)
            alle[mid] = (name, box, tris)
            tris_datei += tris
        gesamt += tris_datei
        uebersicht.append("%-22s %3d Modelle %7d Dreiecke %5.2f MB" % (name, len(d["models"]), tris_datei,
                                                                         groesse / 1e6))
    if gesamt > MAX_DREIECKE_GESAMT:
        F("alle Modelle zusammen %d Dreiecke (höchstens %d)" % (gesamt, MAX_DREIECKE_GESAMT))
    uebersicht.append("zusammen %d Modelle, %d Dreiecke (höchstens %d)" % (len(alle), gesamt, MAX_DREIECKE_GESAMT))

    # Maße gegen masse_vorher.json
    vorher_pfad = os.path.join(REPO, "masse_vorher.json")
    alt = {}
    if not os.path.exists(vorher_pfad):
        F("masse_vorher.json fehlt")
    else:
        with open(vorher_pfad, encoding="utf-8") as f:
            alt = json.load(f)["models"]
        for mid, v in alt.items():
            if mid not in alle:
                F("alte id %s fehlt" % mid)
                continue
            box = alle[mid][1]
            if box is None:
                continue
            tol = 3 if v.get("klein") else 10
            for i, achse in enumerate(("x0", "y0", "z0")):
                if abs(box[i] - v["min"][i]) > tol:
                    F("%s: %s = %d mm, vorher %d (± %d)" % (mid, achse, box[i], v["min"][i], tol))
            for i, achse in enumerate(("x1", "y1", "z1")):
                if abs(box[3 + i] - v["max"][i]) > tol:
                    F("%s: %s = %d mm, vorher %d (± %d)" % (mid, achse, box[3 + i], v["max"][i], tol))

    # Lage der neuen Modelle
    for mid, (name, box, _) in alle.items():
        if mid in alt or box is None:
            continue
        if mid in OBEN_NULL:
            if abs(box[5]) > 0:
                F("%s: Oberkante muss Z = 0 sein (%d mm)" % (mid, box[5]))
        elif abs(box[2]) > 0:
            F("%s: Unterkante muss Z = 0 sein (%d mm)" % (mid, box[2]))
        if mid == "lichterkette":
            if box[0] != 0:
                F("%s: linkes Ende muss bei X = 0 liegen (%d mm)" % (mid, box[0]))
        elif abs(box[0] + box[3]) > 3:
            F("%s: nicht mittig in X (%d … %d mm)" % (mid, box[0], box[3]))
        if mid in WAND_NEU:
            if box[4] != 0:
                F("%s: Rückseite (Wandseite) muss auf Y = 0 liegen (%d mm)" % (mid, box[4]))
        elif abs(box[1] + box[4]) > 3:
            F("%s: nicht mittig in Y (%d … %d mm)" % (mid, box[1], box[4]))
    return alle


def andockpunkte_pruefen(F, alle):
    pfad = os.path.join(REPO, "andockpunkte.json")
    if not os.path.exists(pfad):
        F("andockpunkte.json fehlt")
        return
    with open(pfad, encoding="utf-8") as f:
        d = json.load(f)
    for rahmen, teile in d.items():
        if rahmen not in alle:
            F("andockpunkte: Rahmen %s ist kein Modell" % rahmen)
        if not isinstance(teile, dict):
            F("andockpunkte: %s ist kein Objekt" % rahmen)
            continue
        for teil, p in teile.items():
            basis = re.sub(r"_\d+$", "", teil)
            if teil not in alle and basis not in alle:
                F("andockpunkte: Teil %s (%s) ist kein Modell" % (teil, rahmen))
            if not isinstance(p, list) or len(p) != 3 or not all(isinstance(x, (int, float)) and abs(x) <= 3 for x in p):
                F("andockpunkte: %s/%s braucht [x, y, z] in Metern mit Betrag höchstens 3" % (rahmen, teil))


# ------------------------------------------------------------------------------
# Texturen
# ------------------------------------------------------------------------------

SOF = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpg_info(pfad):
    """(breite, höhe, kanäle) aus dem JPEG-Kopf, None wenn es kein JPEG ist."""
    with open(pfad, "rb") as f:
        d = f.read()
    if d[:2] != b"\xff\xd8":
        return None
    i = 2
    while i < len(d) - 9:
        if d[i] != 0xFF:
            i += 1
            continue
        marker = d[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7 or marker == 0xFF:
            i += 1 if marker == 0xFF else 2
            continue
        laenge = struct.unpack(">H", d[i + 2:i + 4])[0]
        if marker in SOF:
            h, w = struct.unpack(">HH", d[i + 5:i + 9])
            return w, h, d[i + 9]
        i += 2 + laenge
    return None


def png_info(pfad):
    with open(pfad, "rb") as f:
        d = f.read(33)
    if d[:8] != b"\x89PNG\r\n\x1a\n" or d[12:16] != b"IHDR":
        return None
    w, h = struct.unpack(">II", d[16:24])
    return w, h, d[25]


def _grau_mittel(pfad):
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(pfad).convert("RGB")
    px = list(im.resize((64, 64)).getdata())
    mittel = sum(sum(p) for p in px) / (3 * len(px))
    bunt = max(max(p) - min(p) for p in px)
    return mittel, bunt


def satz_pruefen(F, ordner, liste_json, schluessel, grenzen, art, uebersicht, gesamt_max=None, grau=False):
    pfad_json = os.path.join(REPO, "texturen", liste_json)
    if not os.path.isdir(ordner):
        F("%s fehlt" % os.path.relpath(ordner, REPO))
        return
    namen_dateien = {}
    for f in os.listdir(ordner):
        if not f.lower().endswith(".jpg"):
            continue
        mt = re.match(r"^([a-z0-9_]+)_(farbe|normal|rau)\.jpg$", f)
        if not mt:
            F("%s/%s: Name passt nicht (<name>_farbe|normal|rau.jpg)" % (os.path.relpath(ordner, REPO), f))
            continue
        namen_dateien.setdefault(mt.group(1), set()).add(mt.group(2))
    if not os.path.exists(pfad_json):
        F("texturen/%s fehlt" % liste_json)
        return
    with open(pfad_json, encoding="utf-8") as f:
        d = json.load(f)
    if d.get("version") != 1 or not isinstance(d.get(schluessel), dict):
        F("texturen/%s: version 1 und %s erwartet" % (liste_json, schluessel))
        return
    eintraege = d[schluessel]
    for name in sorted(set(eintraege) | set(namen_dateien)):
        if name not in eintraege:
            F("texturen/%s: %s fehlt (Bilder sind da)" % (liste_json, name))
            continue
        e = eintraege[name]
        if not isinstance(e, dict) or set(e) != {"meter", "staerke"}:
            F("texturen/%s: %s braucht genau meter und staerke" % (liste_json, name))
        else:
            if not isinstance(e["meter"], (int, float)) or not 0.1 <= e["meter"] <= 4:
                F("texturen/%s: %s meter %r nicht in 0,1–4" % (liste_json, name, e["meter"]))
            if not isinstance(e["staerke"], (int, float)) or not 0 <= e["staerke"] <= 1:
                F("texturen/%s: %s staerke %r nicht in 0–1" % (liste_json, name, e["staerke"]))
        fehlen = {"farbe", "normal", "rau"} - namen_dateien.get(name, set())
        if fehlen:
            F("%s: Bilder fehlen: %s" % (name, ", ".join(sorted(fehlen))))
        for teil, (px, maxb) in grenzen.items():
            p = os.path.join(ordner, "%s_%s.jpg" % (name, teil))
            if not os.path.exists(p):
                continue
            info = jpg_info(p)
            if info is None:
                F("%s: kein JPG" % os.path.relpath(p, REPO))
                continue
            if info[0] != px or info[1] != px:
                F("%s: %d × %d statt %d × %d" % (os.path.relpath(p, REPO), info[0], info[1], px, px))
            if os.path.getsize(p) > maxb:
                F("%s: %d Byte (höchstens %d)" % (os.path.relpath(p, REPO), os.path.getsize(p), maxb))
            if grau and teil == "farbe":
                gm = _grau_mittel(p)
                if gm is not None:
                    if abs(gm[0] - 128) > 4:
                        F("%s: Mittelwert %.1f statt 128" % (os.path.relpath(p, REPO), gm[0]))
                    if gm[1] > 6:
                        F("%s: nicht grau (Farbabweichung %d)" % (os.path.relpath(p, REPO), gm[1]))
    summe = sum(os.path.getsize(os.path.join(ordner, f)) for f in os.listdir(ordner) if f.lower().endswith(".jpg"))
    uebersicht.append("%s: %d Texturen, %.2f MB" % (art, len(namen_dateien), summe / 1e6))
    if gesamt_max and summe > gesamt_max:
        F("%s zusammen %.2f MB (höchstens %.0f MB)" % (art, summe / 1e6, gesamt_max / 1e6))


def decals_pruefen(F):
    png = os.path.join(REPO, "texturen", "decals.png")
    js = os.path.join(REPO, "texturen", "decals.json")
    if not os.path.exists(png) and not os.path.exists(js):
        return
    if not os.path.exists(png) or not os.path.exists(js):
        F("decals.png und decals.json gehören zusammen")
        return
    info = png_info(png)
    if info is None:
        F("texturen/decals.png ist kein PNG")
    else:
        if info[:2] != (1024, 1024):
            F("texturen/decals.png: %d × %d statt 1024 × 1024" % info[:2])
        if info[2] not in (4, 6):
            F("texturen/decals.png: ohne Alpha (Farbtyp %d)" % info[2])
    if os.path.getsize(png) > 1_000_000:
        F("texturen/decals.png: %d Byte (höchstens 1 MB)" % os.path.getsize(png))
    with open(js, encoding="utf-8") as f:
        d = json.load(f)
    if d.get("version") != 1 or not isinstance(d.get("decals"), dict):
        F("texturen/decals.json: version 1 und decals erwartet")
        return
    belegt = {}
    for name, v in d["decals"].items():
        if not ID_MUSTER.match(name):
            F("decals.json: Name %r" % name)
        if not isinstance(v, list) or len(v) != 4 or not all(isinstance(x, (int, float)) for x in v):
            F("decals.json: %s braucht [spalte, zeile, breite_m, hoehe_m]" % name)
            continue
        s, z, b, h = v
        if not (_int(s) and _int(z) and 0 <= s <= 3 and 0 <= z <= 3):
            F("decals.json: %s spalte/zeile 0–3" % name)
        if not (0 < b <= 4 and 0 < h <= 4):
            F("decals.json: %s Größe in Metern 0–4" % name)
        if (s, z) in belegt:
            F("decals.json: %s und %s im selben Feld" % (belegt[(s, z)], name))
        belegt[(s, z)] = name


def main(argv):
    F = Fehler()
    uebersicht = []
    alle = modelle_pruefen(F, uebersicht)
    andockpunkte_pruefen(F, alle)
    satz_pruefen(F, os.path.join(REPO, "texturen", "raum"), "raum.json", "raum",
                 {"farbe": (1024, 250_000), "normal": (512, 120_000), "rau": (512, 80_000)},
                 "Raum-Texturen", uebersicht, gesamt_max=9_000_000)
    if os.path.exists(os.path.join(REPO, "texturen", "texturen.json")) or any(
            f.endswith(".jpg") for f in os.listdir(os.path.join(REPO, "texturen")) if os.path.isfile(
                os.path.join(REPO, "texturen", f))):
        satz_pruefen(F, os.path.join(REPO, "texturen"), "texturen.json", "texturen",
                     {"farbe": (512, 100_000), "normal": (512, 100_000), "rau": (512, 100_000)},
                     "Material-Texturen", uebersicht, grau=True)
    decals_pruefen(F)
    if "-v" in argv:
        print("\n".join(uebersicht))
    if F:
        for f in F:
            print("FEHLER:", f)
        print("%d Fehler" % len(F))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
