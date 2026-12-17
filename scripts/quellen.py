# -*- coding: utf-8 -*-
"""
Sturmfrei – lädt die CC0-Quellen für die Texturen (ohne Blender, nur Python).

    python -I scripts/quellen.py            # alle Quellen holen, die noch fehlen
    python -I scripts/quellen.py ph:wood_floor acg:Wallpaper001A

Quellen (nur CC0):
  ph:<id>   Poly Haven   https://polyhaven.com/a/<id>   – 2K-JPG: Farbe (diff), Normal (nor_gl), Rauheit (rough)
  acg:<id>  ambientCG    https://ambientcg.com/a/<id>   – 2K-JPG-Zip: Color, NormalGL, Roughness

Die Rohdateien landen in _roh/<quelle>_<id>/ (steht in .gitignore, kommt nicht ins Repo).
Jede Quelle hat ihren eigenen Ordner; aus den Zips werden nur die drei Bilder ausgepackt.
"""
import io
import json
import os
import sys
import urllib.request
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
ROH = os.environ.get("STURMFREI_ROH") or os.path.join(REPO, "_roh")
KOPF = {"User-Agent": "texture-fetch/1.0"}

# Quelle → (Titel, Link) für QUELLEN.md; die Größe in Metern kommt bei Poly Haven aus der API
LIZENZ = "CC0 1.0 (gemeinfrei)"


def _holen(url):
    req = urllib.request.Request(url, headers=KOPF)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def ordner(qid):
    q, aid = qid.split(":", 1)
    return os.path.join(ROH, "%s_%s" % (q, aid))


def link(qid):
    q, aid = qid.split(":", 1)
    return ("https://polyhaven.com/a/%s" % aid) if q == "ph" else ("https://ambientcg.com/a/%s" % aid)


def dateien(qid):
    """Pfade der drei Bilder (farbe, normal, rau) einer geladenen Quelle."""
    d = ordner(qid)
    return {k: os.path.join(d, k + ".jpg") for k in ("farbe", "normal", "rau")}


def info(qid):
    """Name und Größe (m) der Quelle, aus info.json im Quell-Ordner."""
    p = os.path.join(ordner(qid), "info.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def laden(qid):
    d = ordner(qid)
    ziel = dateien(qid)
    if all(os.path.exists(p) for p in ziel.values()) and os.path.exists(os.path.join(d, "info.json")):
        return ziel
    os.makedirs(d, exist_ok=True)
    q, aid = qid.split(":", 1)
    if q == "ph":
        files = json.loads(_holen("https://api.polyhaven.com/files/" + aid))
        meta = json.loads(_holen("https://api.polyhaven.com/info/" + aid))
        schluessel = {"farbe": ("Diffuse", "diffuse", "diff"), "normal": ("nor_gl",), "rau": ("Rough", "rough")}
        for k, namen in schluessel.items():
            key = next(n for n in namen if n in files)
            daten = _holen(files[key]["2k"]["jpg"]["url"])
            with open(ziel[k], "wb") as f:
                f.write(daten)
        dims = meta.get("dimensions") or [0, 0]
        inf = {"name": meta.get("name", aid), "meter": round(max(dims) / 1000.0, 3) if dims else None,
               "autoren": sorted((meta.get("authors") or {}).keys()), "link": link(qid), "lizenz": LIZENZ}
    elif q == "acg":
        roh = _holen("https://ambientcg.com/get?file=%s_2K-JPG.zip" % aid)
        with zipfile.ZipFile(io.BytesIO(roh)) as z:
            namen = z.namelist()
            wahl = {"farbe": "_Color.jpg", "normal": "_NormalGL.jpg", "rau": "_Roughness.jpg"}
            for k, endung in wahl.items():
                treffer = [n for n in namen if n.endswith(endung) and "/" not in n and "\\" not in n]
                if not treffer:
                    raise RuntimeError("%s: %s fehlt im Zip (%s)" % (qid, endung, namen))
                with open(ziel[k], "wb") as f:
                    f.write(z.read(treffer[0]))
        inf = {"name": aid, "meter": None, "autoren": ["ambientCG (Lennart Demes)"], "link": link(qid),
               "lizenz": LIZENZ}
    else:
        raise ValueError(qid)
    with open(os.path.join(d, "info.json"), "w", encoding="utf-8") as f:
        json.dump(inf, f, ensure_ascii=False, indent=1)
    return ziel


def main(argv):
    ids = argv[1:]
    if not ids:
        import texturen_bauen  # noqa: E402 – Liste aller benutzten Quellen
        ids = texturen_bauen.alle_quellen()
    for qid in ids:
        try:
            laden(qid)
            print("ok ", qid, info(qid).get("meter"))
        except Exception as e:  # noqa: BLE001
            print("FEHLER", qid, e)


if __name__ == "__main__":
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    main(sys.argv)
