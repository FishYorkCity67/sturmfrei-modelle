# -*- coding: utf-8 -*-
"""
Sturmfrei – ganzer Ablauf in einem Blender-Lauf: bauen → AO backen → exportieren → speichern.

    blender -b blender/sturmfrei_modelle.blend --python scripts/ablauf.py -- [ids] [Optionen]

    ids             Komma-Liste der Modelle, die neu gebaut und gebacken werden (ohne: alle)
    --ohne-bau      nicht neu bauen (nur backen/exportieren)
    --ohne-ao       kein AO backen
    --vorschau      Vorschaubilder der gebauten Modelle neu rendern (previews/<id>.png)
    --speichern     blender/sturmfrei_modelle.blend speichern (komprimiert, ohne private Pfade)

Exportiert wird immer alles (models.json, models_<gruppe>.json, models/<id>.json, andockpunkte.json).
"""
import json
import os
import sys

import bpy


def _skripte():
    f = globals().get("__file__")
    if f and os.path.isfile(f):
        return os.path.dirname(os.path.abspath(f))
    return os.path.join(os.path.expanduser("~"), "sturmfrei-modelle", "scripts")


SKRIPTE = _skripte()
if SKRIPTE not in sys.path:
    sys.path.insert(0, SKRIPTE)

import ao_backen  # noqa: E402
import build_models  # noqa: E402
import export_models  # noqa: E402


def main(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    ids = None
    for i, a in enumerate(args):
        if not a.startswith("--") and (i == 0 or args[i - 1] not in ("--ordner", "--nur")):
            ids = [x for x in a.split(",") if x]
    if "--ohne-bau" not in args:
        bericht = build_models.bauen(ids)
        for z in bericht:
            if z.get("fehler") or z.get("zu_viel"):
                print("BAU", json.dumps(z, ensure_ascii=False))
        print("gebaut:", len(bericht))
    if "--ohne-ao" not in args:
        b = ao_backen.backen(ids)
        print("AO gebacken:", len(b), "Modelle,", round(sum(x["s"] for x in b), 1), "s")
        for x in b:
            if not x["ok"]:
                print("AO FEHLER", x)
    erg = export_models.export_json()
    print("Export: %d Modelle, %d Dreiecke, %.2f MB" % (erg["modelle"], erg["dreiecke"], erg["bytes"] / 1e6))
    for mid, f in erg["fehler"].items():
        print("WARNUNG %s: %s" % (mid, "; ".join(f)))
    for g in erg["gesamt"]:
        print("WARNUNG:", g)
    if "--vorschau" in args:
        ordner = args[args.index("--ordner") + 1] if "--ordner" in args else None
        nur = None
        if "--nur" in args:
            nur = [x for x in args[args.index("--nur") + 1].split(",") if x]
        job = export_models.VorschauJob(ids=nur or ids, ordner=ordner)
        while not job.schritt():
            pass
        print("Vorschauen:", len(job.fertig))
    if "--speichern" in args:
        import tempfile
        s = export_models.blend_speichern(pruef_kopie=os.path.join(tempfile.gettempdir(), "sturmfrei_pruef.blend"))
        print("gespeichert:", s["datei"], s["mb"], "MB", "private Pfade:" if s["funde"] else "", s["funde"] or "")


if __name__ == "__main__":
    main(sys.argv)
