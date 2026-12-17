# -*- coding: utf-8 -*-
"""
Sturmfrei – Vorgaben für alle Modelle (ohne Blender nutzbar).

Pro Modell:
  name     Anzeigename
  block    Gruppe für Commits und README
  art      frei       Ursprung auf dem Boden in der Mitte der Grundfläche, Vorderseite −Y
           wand       Ursprung auf dem Boden, mittig in X, an der Wand (Y = 0), Ding bei Y < 0
           zarge      wie wand, aber mittig AUF der Wandebene (Y −0,07 … +0,07)
           scharnier  Ursprung am Scharnier unten, Blatt geschlossen entlang +X
           decke      hängt an der Decke (Oberseite Z = 2,50), Ursprung auf dem Boden darunter
           treppe     Treppengeländer: X −0,50 … +0,50, Treppenlinie steigt genau 0,72
           leiter     Dachbodenleiter: unten Y −1,30 / Z 0, oben Y 0 / Z 2,50
  max      höchstens so viele Dreiecke
  groesse  Soll-Größe B × T × H in Metern (X × Y × Z); None = nicht geprüft
  tol      erlaubte Abweichung der Größe (Anteil), Standard 5 %
  z0, z1   Unterkante bzw. Oberkante (bei wand/decke)
  emit     Leuchtstärken der Teile mit Material „leuchtend“ (jede muss vorkommen, keine andere)
  hinweis  wo das Gesamtmaß bewusst über die Vorgabe hinausgeht (z. B. „T mit Drückern“)
  lehne    True: Lehne/Kopfende hinten – die Ecken im obersten Fünftel liegen im Mittel bei Y > 0
"""

import os as _os
import sys as _sys

MAX_JSON_BYTES = 3 * 1000 * 1000
MAX_MATERIALIEN = 8
MAX_EMIT = 3.0
MAX_ECKEN_PRO_TEIL = 65000
DECKE = 2.50

MATERIALIEN = ("holz", "metall", "lack", "plastik", "keramik", "chrom", "stoff",
               "pflanze", "glas", "leuchtend", "buecher", "schild",
               "spiegel", "stein", "fliese", "beton", "leder", "gummi", "papier", "teppich")

# Standard-Rauheit pro Material (so nimmt sie das Spiel, wenn ein Teil kein eigenes „rau“ hat)
RAU_STANDARD = {"holz": 0.6, "lack": 0.35, "metall": 0.45, "chrom": 0.08, "plastik": 0.5, "keramik": 0.15,
                "stoff": 0.95, "pflanze": 0.7, "glas": 0.05, "spiegel": 0.02, "stein": 0.4, "fliese": 0.25,
                "beton": 0.9, "leder": 0.5, "gummi": 0.85, "papier": 0.9, "teppich": 1.0}
UV_NULL_EINS = ("glas", "leuchtend", "schild")   # UV 0–1 über die Fläche
BUECHER_HOEHE = 0.32

# Glasflächen, die das Spiel für die Lichtflecken genau so erwartet: (x0, x1, z0, z1) auf Y = 0
GLAS_GENAU = {
    "fenster": (-0.60, 0.60, 0.90, 2.15),
    "fenster_klein": (-0.30, 0.30, 1.40, 2.00),
}

N = None


def _m(mid, name, block, art, mx, groesse, z0=None, z1=None, emit=(), tol=0.05, hinweis="", lehne=False):
    return mid, {"name": name, "block": block, "art": art, "max": mx, "groesse": groesse,
                 "z0": z0, "z1": z1, "emit": tuple(emit), "tol": tol, "hinweis": hinweis, "lehne": lehne}


B_TUEREN = "Türen, Fenster, Treppe, Licht"
B_KIND = "Kinderzimmer"
B_SCHLAF = "Schlafzimmer"
B_BAD = "Bad"
B_FLUR = "Flur"
B_KUECHE = "Küche"
B_KLEIN = "Küche: Kleinteile"
B_WOHN = "Wohnzimmer"
B_KELLER = "Keller"
B_DACH = "Dachboden"
B_DRAUSSEN = "Draußen"
B_AUFHEBEN = "Sachen zum Aufheben"
B_LEBEN = "Lebewesen"

# Reihenfolge = Bau-Reihenfolge (Wichtigstes zuerst)
_LISTE = [
    # --- Türen, Fenster, Treppe, Licht -------------------------------------------------------
    _m("fenster", "Fenster", B_TUEREN, "wand", 700, (1.40, 0.20, 1.36), z0=0.85),
    _m("fenster_klein", "Kleines Fenster", B_TUEREN, "wand", 300, (0.76, 0.12, 0.69), z0=1.36),
    _m("vorhang", "Vorhang", B_TUEREN, "wand", 1200, (0.70, 0.10, 2.30), z1=2.40),
    _m("heizkoerper", "Heizkörper", B_TUEREN, "wand", 1200, (0.90, 0.10, 0.60), z0=0.15),
    _m("tuer_zarge", "Türzarge", B_TUEREN, "zarge", 200, (0.98, 0.14, 2.09)),
    _m("zimmertuer_blatt", "Zimmertür", B_TUEREN, "scharnier", 300, (0.86, 0.16, 2.02), tol=0.1, hinweis="T mit Drückern"),
    _m("kellertuer_blatt", "Kellertür", B_TUEREN, "scharnier", 300, (0.86, 0.15, 2.02), tol=0.1, hinweis="T mit Drücker und Riegel"),
    _m("hintertuer_blatt", "Hintertür zum Garten", B_TUEREN, "scharnier", 300, (0.86, 0.17, 2.02), tol=0.1, hinweis="T mit Drückern"),
    _m("haustuer_zarge", "Haustür-Zarge", B_TUEREN, "zarge", 200, (1.08, 0.14, 2.14)),
    _m("haustuer_blatt", "Haustür", B_TUEREN, "scharnier", 300, (0.96, 0.18, 2.07), tol=0.1, hinweis="T mit Knauf und Drücker"),
    _m("gelaender_gerade", "Geländer (gerade)", B_TUEREN, "frei", 300, (1.00, 0.06, 0.95)),
    _m("gelaender_treppe", "Treppengeländer", B_TUEREN, "treppe", 300, (1.00, 0.06, 1.62)),
    _m("deckenlampe", "Deckenlampe", B_TUEREN, "decke", 150, (0.40, 0.40, 0.12), emit=(0,)),
    _m("kellerlampe", "Kellerlampe", B_TUEREN, "decke", 150, (0.07, 0.07, 0.44), emit=(0,), tol=0.25),
    _m("rauchmelder", "Rauchmelder", B_TUEREN, "decke", 80, (0.12, 0.12, 0.04), emit=(0.6,)),
    _m("lichtschalter", "Lichtschalter", B_TUEREN, "wand", 80, (0.08, 0.01, 0.08), z0=1.05),
    _m("steckdose", "Steckdose", B_TUEREN, "wand", 80, (0.08, 0.01, 0.08), z0=0.30),
    _m("sicherungskasten", "Sicherungskasten", B_TUEREN, "wand", 1200, (0.35, 0.12, 0.50), z0=1.30),
    _m("sicherungskasten_tuer", "Sicherungskasten-Tür", B_TUEREN, "scharnier", 300, (0.35, 0.025, 0.50), tol=0.1, hinweis="T mit Griff"),
    # --- Kinderzimmer ----------------------------------------------------------------------------
    _m("bett_kind", "Kinderbett", B_KIND, "frei", 1200, (1.00, 2.05, 0.60), lehne=True),
    _m("nachttisch", "Nachttisch", B_KIND, "frei", 1200, (0.45, 0.40, 0.50)),
    _m("nachttischlampe", "Nachttischlampe", B_KIND, "frei", 1200, (0.18, 0.18, 0.35), emit=(0,)),
    _m("wecker", "Digitalwecker", B_KIND, "frei", 1200, (0.12, 0.06, 0.07), emit=(1.2,)),
    _m("schreibtisch", "Schreibtisch", B_KIND, "frei", 1200, (1.40, 0.65, 0.75)),
    _m("schreibtischstuhl", "Drehstuhl", B_KIND, "frei", 1200, (0.55, 0.55, 0.95), lehne=True),
    _m("monitor", "Monitor", B_KIND, "frei", 1200, (0.55, 0.18, 0.42), emit=(0,)),
    _m("tastatur", "Tastatur", B_KIND, "frei", 1200, (0.44, 0.14, 0.03)),
    _m("maus", "Maus", B_KIND, "frei", 1200, (0.06, 0.10, 0.04)),
    _m("pc_tower", "PC", B_KIND, "frei", 1200, (0.20, 0.45, 0.42), emit=(0,)),
    _m("kleiderschrank", "Kleiderschrank", B_KIND, "frei", 1200, (1.50, 0.60, 2.00)),
    _m("kleiderschrank_tuer", "Kleiderschrank-Tür", B_KIND, "scharnier", 300, (0.50, 0.045, 1.90), tol=0.1, hinweis="T mit Griff"),
    _m("regal_kind", "Regal", B_KIND, "wand", 1200, (0.80, 0.30, 1.80), z0=0.0),
    _m("poster", "Poster", B_KIND, "wand", 80, (0.60, 0.01, 0.85), z0=1.10),
    _m("teppich_rund", "Runder Teppich", B_KIND, "frei", 1200, (1.60, 1.60, 0.02)),
    _m("rucksack", "Schulrucksack", B_KIND, "frei", 1200, (0.32, 0.20, 0.45)),
    # --- Küche ------------------------------------------------------------------------------------
    # Arbeitsplatte genau auf 0,90; der Wasserhahn ragt darüber (Höhe wird nicht geprüft)
    _m("kuechenzeile", "Küchenzeile", B_KUECHE, "wand", 1200, (2.40, 0.60, 1.18), z0=0.0, tol=0.08, hinweis="H mit Wasserhahn, Arbeitsplatte 0,90"),
    _m("herd", "Herd", B_KUECHE, "frei", 1200, (0.60, 0.60, 0.90), emit=(0,)),
    _m("kuehlschrank", "Kühlschrank", B_KUECHE, "frei", 1200, (0.60, 0.65, 1.80)),
    _m("kuehlschrank_tuer", "Kühlschranktür", B_KUECHE, "scharnier", 300, (0.60, 0.085, 1.78), tol=0.1, hinweis="T mit Griff"),
    _m("haengeschrank", "Hängeschrank", B_KUECHE, "wand", 1200, (1.20, 0.35, 0.70), z0=1.45),
    _m("mikrowelle", "Mikrowelle", B_KUECHE, "frei", 1200, (0.46, 0.35, 0.28)),
    _m("wasserkocher", "Wasserkocher", B_KUECHE, "frei", 1200, (0.16, 0.22, 0.24)),
    _m("toaster", "Toaster", B_KUECHE, "frei", 1200, (0.28, 0.17, 0.19)),
    _m("esstisch", "Esstisch", B_KUECHE, "frei", 1200, (1.60, 0.90, 0.75)),
    _m("stuhl_kueche", "Küchenstuhl", B_KUECHE, "frei", 300, (0.44, 0.48, 0.90), lehne=True),
    _m("muelleimer_kueche", "Treteimer", B_KUECHE, "frei", 1200, (0.30, 0.30, 0.60)),
    _m("fressnapf", "Fressnapf", B_KUECHE, "frei", 1200, (0.18, 0.18, 0.06)),
    # Topf: 0,24 ist der Durchmesser, die Griffe stehen seitlich über (Breite nicht geprüft)
    _m("topf", "Kochtopf", B_KLEIN, "frei", 400, (0.31, 0.24, 0.13), hinweis="B mit Griffen, Topf 0,24 Ø"),
    _m("topf_deckel", "Topfdeckel", B_KLEIN, "frei", 400, (0.24, 0.24, 0.04)),
    _m("pfanne", "Pfanne", B_KLEIN, "frei", 400, (0.28, 0.46, 0.06)),
    _m("kochloeffel", "Kochlöffel", B_KLEIN, "frei", 400, (0.06, 0.30, 0.02), tol=0.15),
    _m("teller", "Teller", B_KLEIN, "frei", 400, (0.26, 0.26, 0.03)),
    _m("trinkglas", "Wasserglas", B_KLEIN, "frei", 400, (0.07, 0.07, 0.12)),
    _m("besteck", "Gabel und Messer", B_KLEIN, "frei", 400, (0.04, 0.21, 0.01)),
    _m("nudelpackung", "Spaghetti", B_KLEIN, "frei", 400, (0.09, 0.05, 0.26)),
    _m("sossenglas", "Tomatensoße", B_KLEIN, "frei", 400, (0.08, 0.08, 0.13)),
    _m("brot", "Brot", B_KLEIN, "frei", 400, (0.12, 0.28, 0.11)),
    _m("messerblock", "Messerblock", B_KLEIN, "frei", 400, (0.12, 0.20, 0.26)),
    # --- Sachen zum Aufheben --------------------------------------------------------------------
    _m("handy", "Handy", B_AUFHEBEN, "frei", 400, (0.07, 0.15, 0.01), emit=(1.6,)),
    _m("taschenlampe", "Taschenlampe", B_AUFHEBEN, "frei", 400, (0.04, 0.16, 0.04), emit=(0,)),
    _m("batterien", "Batterien", B_AUFHEBEN, "frei", 400, (0.03, 0.05, 0.015)),
    _m("schluesselbund", "Schlüsselbund", B_AUFHEBEN, "frei", 400, (0.09, 0.06, 0.010), tol=0.15),
    _m("ladekabel", "Ladekabel", B_AUFHEBEN, "frei", 400, (0.12, 0.06, 0.02)),
    _m("kerze", "Kerze", B_AUFHEBEN, "frei", 400, (0.07, 0.07, 0.12), emit=(2,)),
    _m("feuerzeug", "Feuerzeug", B_AUFHEBEN, "frei", 400, (0.03, 0.06, 0.012)),
    _m("zettel", "Zettel", B_AUFHEBEN, "frei", 400, (0.15, 0.10, 0.006), tol=0.2),
    # --- Lebewesen ---------------------------------------------------------------------------------
    _m("katze", "Katze", B_LEBEN, "frei", 900, (0.20, 0.45, 0.28)),
    _m("gestalt", "Person mit Kapuze", B_LEBEN, "frei", 1500, (0.55, 0.35, 1.85)),
    # --- Schlafzimmer ------------------------------------------------------------------------------
    _m("doppelbett", "Doppelbett", B_SCHLAF, "frei", 1200, (1.80, 2.10, 0.60), lehne=True),
    _m("kommode", "Kommode", B_SCHLAF, "frei", 1200, (1.00, 0.45, 0.85)),
    _m("standspiegel", "Standspiegel", B_SCHLAF, "frei", 1200, (0.50, 0.40, 1.70)),
    # --- Bad -----------------------------------------------------------------------------------------
    _m("toilette", "Toilette", B_BAD, "wand", 1200, (0.38, 0.65, 0.80), z0=0.0),
    # Vorgabe 0,85 ist die Waschtisch-Oberkante; der Wasserhahn ragt darüber (Gesamthöhe 0,99)
    _m("waschbecken", "Waschbecken", B_BAD, "wand", 1200, (0.60, 0.45, 0.99), z0=0.0, tol=0.08, hinweis="H mit Wasserhahn, Beckenrand 0,85"),
    _m("spiegelschrank", "Spiegelschrank", B_BAD, "wand", 1200, (0.60, 0.15, 0.70), z0=1.15),
    # Vorgabe 0,58 ist der Wannenrand; die Armatur auf dem Rand ragt darüber (Gesamthöhe 0,69)
    _m("badewanne", "Badewanne", B_BAD, "frei", 1200, (0.75, 1.70, 0.69), tol=0.08, hinweis="H mit Armatur, Wannenrand 0,58"),
    _m("duschvorhang", "Duschvorhang", B_BAD, "wand", 1200, (1.70, 0.04, 1.90), z1=2.00),
    _m("handtuchhalter", "Handtuchhalter", B_BAD, "wand", 1200, (0.60, 0.10, 0.45), z0=0.90),
    # --- Flur ---------------------------------------------------------------------------------------
    _m("garderobe_wand", "Garderobe", B_FLUR, "wand", 1200, (0.90, 0.12, 0.10), z0=1.60),
    _m("jacke_haengend", "Jacke am Haken", B_FLUR, "wand", 1200, (0.50, 0.15, 0.80), z1=1.68),
    _m("schuhregal", "Schuhregal", B_FLUR, "frei", 1200, (0.80, 0.30, 0.50)),
    _m("kommode_flur", "Flurkommode", B_FLUR, "frei", 1200, (0.90, 0.35, 0.80)),
    _m("festnetztelefon", "Festnetztelefon", B_FLUR, "frei", 1200, (0.20, 0.20, 0.09), emit=(0.4,)),
    _m("schluesselbrett", "Schlüsselbrett", B_FLUR, "wand", 1200, (0.30, 0.03, 0.20), z0=1.40),
    _m("wanduhr", "Wanduhr", B_FLUR, "wand", 1200, (0.30, 0.05, 0.30), z0=1.80),
    _m("bilderrahmen", "Bilderrahmen (hoch)", B_FLUR, "wand", 80, (0.40, 0.03, 0.50), z0=1.35),
    _m("bilderrahmen_quer", "Bilderrahmen (quer)", B_FLUR, "wand", 80, (0.60, 0.03, 0.40), z0=1.40),
    _m("fussmatte", "Fußmatte", B_FLUR, "frei", 1200, (0.60, 0.40, 0.015)),
    # --- Wohnzimmer ---------------------------------------------------------------------------------
    _m("sofa", "Sofa", B_WOHN, "frei", 1200, (2.20, 0.95, 0.85), lehne=True),
    _m("sessel", "Sessel", B_WOHN, "frei", 1200, (0.90, 0.90, 0.90), lehne=True),
    _m("couchtisch", "Couchtisch", B_WOHN, "frei", 1200, (1.10, 0.60, 0.42)),
    _m("tv_board", "TV-Board", B_WOHN, "frei", 1200, (1.80, 0.42, 0.50)),
    _m("fernseher", "Fernseher", B_WOHN, "frei", 1200, (1.25, 0.08, 0.75), emit=(0,)),
    _m("fernbedienung", "Fernbedienung", B_WOHN, "frei", 1200, (0.05, 0.17, 0.02)),
    _m("buecherregal", "Bücherregal", B_WOHN, "wand", 1200, (1.00, 0.32, 2.00), z0=0.0),
    _m("stehlampe", "Stehlampe", B_WOHN, "frei", 1200, (0.40, 0.40, 1.65), emit=(0,)),
    _m("zimmerpflanze", "Zimmerpflanze", B_WOHN, "frei", 1200, (0.55, 0.55, 1.10)),
    _m("teppich_gross", "Großer Teppich", B_WOHN, "frei", 1200, (2.40, 1.70, 0.02)),
    # --- Keller -------------------------------------------------------------------------------------
    _m("waschmaschine", "Waschmaschine", B_KELLER, "frei", 1200, (0.60, 0.60, 0.85)),
    _m("kellerregal", "Kellerregal", B_KELLER, "frei", 1200, (1.20, 0.40, 1.80)),
    _m("heizkessel", "Heizkessel", B_KELLER, "frei", 1200, (0.60, 0.60, 1.40), emit=(0.5,)),
    # Arbeitsplatte auf 0,90 wie verlangt; der Schraubstock mit eingespannter Leiste ragt darüber hinaus
    _m("werkbank", "Werkbank", B_KELLER, "frei", 1200, (1.50, 0.60, 1.00), hinweis="H mit Schraubstock, Arbeitsplatte 0,90"),
    _m("karton", "Umzugskarton", B_KELLER, "frei", 1200, (0.40, 0.30, 0.30)),
    _m("fahrrad", "Kinderfahrrad", B_KELLER, "frei", 1200, (0.55, 1.50, 0.95)),
    # --- Dachboden ----------------------------------------------------------------------------------
    _m("dachbodenleiter", "Dachbodenleiter", B_DACH, "leiter", 1200, (0.60, 1.30, 2.50)),
    _m("alter_koffer", "Alter Koffer", B_DACH, "frei", 1200, (0.70, 0.45, 0.25)),
    _m("schaukelstuhl", "Schaukelstuhl", B_DACH, "frei", 1200, (0.60, 0.90, 1.05), lehne=True),
    _m("laken_moebel", "Möbel unter einem Laken", B_DACH, "frei", 1200, (1.00, 0.80, 1.20)),
    # --- Draußen ------------------------------------------------------------------------------------
    _m("muelltonne", "Mülltonne", B_DRAUSSEN, "frei", 1200, (0.58, 0.73, 1.07)),
    _m("gartenstuhl", "Gartenstuhl", B_DRAUSSEN, "frei", 1200, (0.55, 0.60, 0.85), lehne=True),
    _m("gartentisch", "Gartentisch", B_DRAUSSEN, "frei", 1200, (0.90, 0.90, 0.72)),
    _m("aussenlampe", "Außenlampe", B_DRAUSSEN, "wand", 1200, (0.18, 0.22, 0.30), z0=1.90, emit=(0,)),
    _m("briefkasten", "Briefkasten", B_DRAUSSEN, "wand", 1200, (0.30, 0.10, 0.40), z0=1.10),
    _m("gartenzaun_stueck", "Gartenzaun", B_DRAUSSEN, "frei", 1200, (2.00, 0.06, 1.00)),
    _m("hecke_stueck", "Hecke", B_DRAUSSEN, "frei", 1200, (2.00, 0.60, 1.60)),
    _m("baum", "Kahler Baum", B_DRAUSSEN, "frei", 700, (2.50, 2.50, 5.00)),
]

SPEZ = dict(_LISTE)
REIHENFOLGE = [mid for mid, _ in _LISTE]

# Datei, in die ein Modell exportiert wird. Höchstens 3 MB pro Datei: Die alten Modelle stehen darum nach Räumen
# in models.json (Türen/Fenster/Licht, Küche, Kleinteile, Aufheben, Lebewesen, Flur, Bad, Schlafzimmer) und
# models_zimmer.json (Kinderzimmer, Wohnzimmer, Keller, Dachboden, Draußen); ids bleiben gleich.
DATEI_FUER_BLOCK = {B_KIND: "models_zimmer.json", B_WOHN: "models_zimmer.json", B_KELLER: "models_zimmer.json",
                    B_DACH: "models_zimmer.json", B_DRAUSSEN: "models_zimmer.json"}
ALT = set(SPEZ)
for _mid in SPEZ:
    SPEZ[_mid]["datei"] = DATEI_FUER_BLOCK.get(SPEZ[_mid]["block"], "models.json")


def _hoechstwerte():
    """Dreieck-Grenzen wie in pruefen.py (eine Quelle für beide)."""
    repo = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
    if repo not in _sys.path:
        _sys.path.insert(0, repo)
    import pruefen
    for mid, s in SPEZ.items():
        gr = [g for g in (s["groesse"] or ()) if g is not None]
        groesst = int(round(max(gr) * 1000)) if gr else 10 ** 6
        s["max"] = pruefen.hoechstwert(mid, groesst, alt=mid in ALT)


_hoechstwerte()

# Reihenfolge der Abschnitte in der README
BLOECKE = [B_TUEREN, B_KIND, B_SCHLAF, B_BAD, B_FLUR, B_KUECHE, B_KLEIN, B_WOHN, B_KELLER,
           B_DACH, B_DRAUSSEN, B_AUFHEBEN, B_LEBEN]


def ids_im_block(*bloecke):
    return [mid for mid in REIHENFOLGE if SPEZ[mid]["block"] in bloecke]


def soll_box(mid):
    """Erwartete Grenzen (x0, y0, z0, x1, y1, z1) aus Art und Größe; None, wo nichts feststeht."""
    s = SPEZ[mid]
    b, t, h = s["groesse"]
    art = s["art"]
    hb = None if b is None else b / 2
    if art == "frei":
        return (-hb if hb else None, -t / 2 if t else None, 0.0, hb, t / 2 if t else None, h)
    if art == "wand":
        z0, z1 = s["z0"], s["z1"]
        if z0 is None and z1 is not None and h is not None:
            z0 = z1 - h
        if z1 is None and z0 is not None and h is not None:
            z1 = z0 + h
        return (-hb if hb else None, -t if t else None, z0, hb, 0.0, z1)
    if art == "decke":
        return (-hb, -t / 2, DECKE - h, hb, t / 2, DECKE)
    if art == "zarge":
        return (-hb, -0.07, 0.0, hb, 0.07, h)
    if art == "scharnier":
        return (0.0, None, 0.0, b, None, h)
    if art == "treppe":
        return (-0.50, -t / 2, 0.0, 0.50, t / 2, 1.62)
    if art == "leiter":
        return (-hb, -1.30, 0.0, hb, 0.0, DECKE)
    raise ValueError(art)


assert len(SPEZ) == len(_LISTE), "doppelte id"
assert all(SPEZ[m]["block"] in BLOECKE for m in SPEZ)
