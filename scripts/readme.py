# -*- coding: utf-8 -*-
"""
Sturmfrei – schreibt die Modellliste und die Andockpunkte in README.md
(zwischen <!-- MODELLE --> und <!-- /MODELLE --> bzw. <!-- PUNKTE --> und <!-- /PUNKTE -->)
und gibt die Prüftabelle aus. Ohne Blender nutzbar:

    python scripts/readme.py
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import check_models  # noqa: E402
import spez  # noqa: E402

REPO = os.path.dirname(HIER)


def _de(x, n=2):
    return ("%.*f" % (n, x)).replace(".", ",")


def _tausend(n):
    return format(n, ",").replace(",", ".")


def modellliste(daten, ergebnisse, groessen):
    fertig = [mid for mid in spez.REIHENFOLGE if mid in daten["models"]]
    tris = sum(daten["models"][mid]["dreiecke"] for mid in fertig)
    zeilen = ["%d von %d Modellen, zusammen %s Dreiecke; %s." % (
        len(fertig), len(spez.REIHENFOLGE), _tausend(tris),
        ", ".join("`%s` %s MB" % (n, _de(b / 1e6)) for n, b in groessen))]
    for block in spez.BLOECKE:
        ids = [mid for mid in spez.REIHENFOLGE if spez.SPEZ[mid]["block"] == block and mid in daten["models"]]
        if not ids:
            continue
        zeilen += ["", "### " + block, "",
                   "| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |",
                   "|---|---|---:|---|---|"]
        for mid in ids:
            m = daten["models"][mid]
            w = ergebnisse[mid][2]
            gr = w.get("groesse", m["groesse"])
            bild = "previews/%s.png" % mid
            zelle = ('<img src="%s" width="128" alt="%s">' % (bild, m["name"])
                     if os.path.exists(os.path.join(REPO, bild)) else "")
            hw = spez.SPEZ[mid].get("hinweis")
            zeilen.append("| %s | **%s**<br>`%s` | %d / %d | %s%s | %s |" % (
                zelle, m["name"], mid, w.get("dreiecke", 0), spez.SPEZ[mid]["max"],
                check_models.groesse_text(gr), "<br>(%s)" % hw if hw else "",
                ", ".join(sorted(set(w.get("mats", []))))))
    offen = [mid for mid in spez.REIHENFOLGE if mid not in daten["models"]]
    if offen:
        zeilen += ["", "Noch nicht fertig (%d): %s" % (len(offen), ", ".join("`%s`" % mid for mid in offen))]
    return "\n".join(zeilen)


def punkteliste():
    pfad = os.path.join(REPO, "andockpunkte.json")
    if not os.path.exists(pfad):
        return "(noch keine)"
    with open(pfad, encoding="utf-8") as f:
        punkte = json.load(f)
    zeilen = ["| Rahmen | Teil | Scharnier-Ursprung des Teils (X, Y, Z in m, im Rahmen) |", "|---|---|---|"]
    for rahmen in spez.REIHENFOLGE:
        for teil, p in sorted(punkte.get(rahmen, {}).items()):
            zeilen.append("| `%s` | `%s` | %s |" % (rahmen, teil, ", ".join(_de(c, 3) for c in p)))
    return "\n".join(zeilen) if len(zeilen) > 2 else "(noch keine)"


def _ersetzen(text, anfang, ende, inhalt):
    a, e = text.index(anfang) + len(anfang), text.index(ende)
    return text[:a] + "\n" + inhalt + "\n" + text[e:]


def main():
    import re
    daten = {"version": 1, "spiel": "sturmfrei", "models": {}}
    groessen = []
    for name in ["models.json"] + sorted(f for f in os.listdir(REPO) if re.match(r"^models_[a-z0-9_]+\.json$", f)):
        with open(os.path.join(REPO, name), "rb") as f:
            roh = f.read()
        groessen.append((name, len(roh)))
        daten["models"].update(json.loads(roh.decode("utf-8"))["models"])
    ergebnisse, gesamt, fehlen = check_models.alle_pruefen(daten, None)
    pfad = os.path.join(REPO, "README.md")
    with open(pfad, encoding="utf-8") as f:
        text = f.read()
    text = _ersetzen(text, "<!-- MODELLE -->", "<!-- /MODELLE -->", modellliste(daten, ergebnisse, groessen))
    text = _ersetzen(text, "<!-- PUNKTE -->", "<!-- /PUNKTE -->", punkteliste())
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(check_models.tabelle(daten, ergebnisse))
    schlecht = {mid: r[0] for mid, r in ergebnisse.items() if r[0]}
    for g in gesamt:
        print("FEHLER:", g)
    for mid, f in schlecht.items():
        print("FEHLER %s: %s" % (mid, "; ".join(f)))
    return 1 if (schlecht or gesamt) else 0


if __name__ == "__main__":
    sys.exit(main())
