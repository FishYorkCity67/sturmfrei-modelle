# Sturmfrei – Modelle

3D-Modelle für ein Haus bei Nacht: Möbel, Geräte, Türen, Fenster, Lampen und Kleinkram für ein normales
deutsches Einfamilienhaus mit Keller, Erdgeschoss, Obergeschoss und Dachboden, dazu ein paar Dinge für
den Garten. Alles ist Low-Poly und leicht stilisiert, in warmen, gedeckten Farben.

Wände, Böden, Decken und Treppenstufen baut das Spiel selbst; hier liegt alles, was im Haus steht, hängt
oder herumliegt.

Gebaut mit Blender + Claude Code. Jedes Modell entsteht per Skript aus einfachen Formen (bmesh/bpy),
ohne Bilddateien, ohne fremde Modelle.

## Dateien

| Datei | Inhalt |
|---|---|
| `models.json` | alle Modelle in einer Datei (das lädt das Spiel) |
| `models/<id>.json` | jedes Modell einzeln, gleiches Format |
| `andockpunkte.json` | wo Türblätter und Schranktüren an ihrem Rahmen sitzen |
| `previews/<id>.png` | Vorschaubild 512 × 512 |
| `blender/sturmfrei_modelle.blend` | die Blender-Datei, jedes Modell in einer Collection mit dem Namen der id |
| `scripts/` | Bau-, Export- und Prüfskripte (siehe unten) |

## Format

```json
{"version": 1, "spiel": "sturmfrei", "models": {
  "stuhl_kueche": {"id": "stuhl_kueche", "name": "Küchenstuhl", "groesse": [0.44, 0.48, 0.90], "dreiecke": 288,
    "teile": [{"mat": "holz", "farbe": "#a07850", "emit": 0,
               "pos": [x, y, z, ...], "nor": [nx, ny, nz, ...], "uv": [u, v, ...], "idx": [a, b, c, ...]}]}}}
```

- **Einheiten:** `pos` in Millimetern als ganze Zahlen, in Blender-Koordinaten. 1 Blender-Einheit = 1 m.
- **Achsen:** Z zeigt nach oben, der Boden ist Z = 0, die Vorderseite (die Seite, die man benutzt) zeigt nach −Y.
  Das Spiel rechnet um: Spiel (x, y, z) = Blender (x, z, −y).
- **`nor`:** Normale pro Ecke als ganze Zahlen −127 … 127, so wie Blender sie zeigt (weich oder flach, mit scharfen Kanten).
- **`uv`:** × 1000 als ganze Zahlen.
- **`idx`:** Dreiecke, Ecken gegen den Uhrzeigersinn von außen gesehen. Höchstens 65.000 Ecken pro Teil.
- **`teile`:** ein Teil pro Material, höchstens 6 pro Modell. `farbe` ist die Grundfarbe (sRGB), `emit` die
  Leuchtstärke 0 … 2 (nur bei `leuchtend`, sonst 0).
- **`groesse`:** tatsächliche Ausdehnung B × T × H (X × Y × Z) in Metern.

### Ursprung und Ausrichtung

| Art | Ursprung | Beispiele |
|---|---|---|
| frei | auf dem Boden in der Mitte der Grundfläche, Vorderseite nach −Y (bei Stühlen, Sofas und Betten liegen Lehne bzw. Kopfende bei +Y) | Tisch, Bett, Sofa, Herd |
| an der Wand | auf dem Boden (Z = 0), mittig in X, an der Wand (Y = 0); das Ding hängt auf seiner echten Höhe vor der Wand bei Y < 0, die Rückseite liegt genau auf Y = 0, keine Fläche zeigt in die Wand | Fenster, Heizkörper, Bilder, Schalter |
| an der Decke | auf dem Boden unter dem Ding, die Oberseite liegt bei Z = 2,50 | Deckenlampe, Rauchmelder |
| Zarge | mittig auf der Wandebene, reicht von Y −0,07 bis +0,07 | Türzarge, Haustür-Zarge |
| beweglich | am Scharnier unten; geschlossen läuft das Blatt entlang +X | Türblätter, Schranktüren |
| zum Aufheben | unten in der Mitte, so liegend oder stehend wie auf einem Tisch | Handy, Kerze |

### Materialien

| Material | wofür | UV |
|---|---|---|
| `holz` | Tische, Türen, Schränke, Regale | Meter (Box-Projektion, 1 UV = 1 m) |
| `metall` | Beine, Gestelle, Heizkörper, Geräte | Meter |
| `lack` | lackierte Fronten, Haustür, Kühlschrank (glatt, glänzend) | Meter |
| `plastik` | Gehäuse, Mülltonne, Kleinkram | Meter |
| `keramik` | Toilette, Waschbecken, Wanne, Teller, Blumentopf (sehr glänzend) | Meter |
| `chrom` | Wasserhahn, Spiegel, Griffe, Besteck (spiegelnd) | Meter |
| `stoff` | Sofa, Bettzeug, Teppich, Vorhang, Jacke, Rucksack (matt) | Meter |
| `pflanze` | Blätter, Hecke | Meter |
| `glas` | Fensterscheiben, Glas in Türen – das Spiel zeichnet dort Nachthimmel und Regen | 0 … 1 über die ganze Scheibe |
| `leuchtend` | Bildschirme, Lampenschirme, Anzeigen, Flamme | 0 … 1 über die Fläche |
| `buecher` | Vorderkante der Regalböden mit Büchern – das Spiel legt Buchrücken drauf | u in Metern, v 0 … 1 über 0,32 m Höhe |
| `schild` | Bild im Rahmen, Poster, Ziffernblatt, Zettel, Etikett – das Spiel legt Bild oder Schrift drauf | 0 … 1 über die Fläche |

In Blender heißen die Materialien `typ.variante` (zum Beispiel `holz.eiche`), weil Blender jeden Namen nur
einmal erlaubt. Exportiert wird nur der Teil vor dem Punkt.

## Andockpunkte

Wo das bewegliche Teil mit seinem Ursprung (Scharnier unten) im Rahmen sitzt, gemessen vom Ursprung des
Rahmens. Dieselben Zahlen stehen in `andockpunkte.json`.

<!-- PUNKTE -->
<!-- /PUNKTE -->

## Annahmen

Wo die Vorgabe etwas offen ließ, gilt:

<!-- ANNAHMEN -->
- **Türzargen:** Die Zarge sitzt in einer Wandöffnung von genau 0,90 × 2,05 m (Haustür 1,00 × 2,10 m). Ihr Futter
  ist 2 cm dick, darum bleibt ein Durchgang von 0,86 × 2,03 m (Haustür 0,96 × 2,08 m) – genau passend für das
  Türblatt. Das Profil ist 6 cm breit und geht als Block durch die ganze Tiefe von Y −0,07 bis +0,07, so passt
  es zu jeder Wand bis 14 cm Dicke. Auf der +Y-Seite steht ein schmaler Anschlag: Die Türen öffnen nach −Y.
  Für die andere Richtung die Zarge um 180° drehen.
- **Türblätter:** Ein Türblatt liegt mit seiner Dicke mittig auf Y = 0, die Drehachse ist die Kante bei X = 0.
  Schranktüren liegen dagegen mit der Rückseite auf Y = 0 und davor (Y < 0), damit sie am Korpus anliegen.
- **Fenster:** Die Glasfläche ist genau X −0,60 … +0,60 und Z 0,90 … 2,15 auf Y = 0. Der 6 cm breite Rahmen
  liegt außen um das Glas (die Fensterbank ersetzt unten den Rahmen), Mittelpfosten und Flügelrahmen liegen
  vor dem Glas. Das kleine Fenster entsprechend mit X −0,30 … +0,30, Z 1,40 … 2,00.
- **Küchenzeile und Waschbecken:** Arbeitsplatte bzw. Beckenrand liegen auf der angegebenen Höhe (0,90 bzw. 0,85);
  der Wasserhahn ragt darüber hinaus.
- **PC:** Die kleine LED ist `leuchtend` mit emit 0 (aus, wie der Monitor) – die Vorgabe nennt dort keinen Wert.
<!-- /ANNAHMEN -->

## Modelle

<!-- MODELLE -->
<!-- /MODELLE -->

## Skripte

Alle Skripte liegen in `scripts/` und laufen in Blender 5.2 (die Prüfung auch ohne Blender):

| Skript | Aufgabe |
|---|---|
| `spez.py` | Vorgaben pro Modell: Name, Art, Größe, Höhe, Dreieck-Grenze, Leuchtstärken |
| `bau.py` | Bau-Bibliothek (Kästen mit Fase, Profile, Drehkörper, Polster, Höhenfelder, UVs) |
| `modelle_*.py` | ein Bauplan pro Modell, nach Räumen |
| `build_models.py` | baut die Modelle in Blender neu (`build_models.bauen()` oder einzelne ids) |
| `export_models.py` | schreibt `models/<id>.json`, `models.json`, `andockpunkte.json` und die Vorschaubilder |
| `check_models.py` | prüft `models.json`: Format, Materialien, Dreiecke, Maße, Lage, Glasflächen, Dateigröße |
| `pruefbilder.py` | Kontrollbilder beim Bauen (Nachbau aus models.json, Rückansicht, Türen im Rahmen) |
| `readme.py` | schreibt die Modellliste und die Andockpunkte in diese README |

```
blender -b blender/sturmfrei_modelle.blend --python scripts/export_models.py
python scripts/check_models.py
```
