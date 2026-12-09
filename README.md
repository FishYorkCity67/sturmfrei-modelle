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
| Rahmen | Teil | Scharnier-Ursprung des Teils (X, Y, Z in m, im Rahmen) |
|---|---|---|
| `tuer_zarge` | `hintertuer_blatt` | -0,430, -0,005, 0,005 |
| `tuer_zarge` | `kellertuer_blatt` | -0,430, 0,000, 0,005 |
| `tuer_zarge` | `zimmertuer_blatt` | -0,430, 0,000, 0,005 |
| `haustuer_zarge` | `haustuer_blatt` | -0,480, -0,010, 0,005 |
| `sicherungskasten` | `sicherungskasten_tuer` | -0,175, -0,120, 1,300 |
| `kleiderschrank` | `kleiderschrank_tuer` | -0,750, -0,300, 0,080 |
| `kleiderschrank` | `kleiderschrank_tuer_2` | -0,250, -0,300, 0,080 |
| `kleiderschrank` | `kleiderschrank_tuer_3` | 0,250, -0,300, 0,080 |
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
  Die Andockpunkte in der Zarge setzen jedes Türblatt mit 5 mm Bodenluft so, dass seine Rückseite am Anschlag
  liegt. Die Haustür hat innen (−Y) einen Drücker und außen (+Y) einen festen Knauf und die Briefklappe.
- **Geländer:** Stäbe alle 12,5 cm, die Enden sind senkrecht abgeschnitten – Stücke lassen sich lückenlos im
  Meterraster aneinandersetzen. Das Treppengeländer steigt auf 1,00 m genau 0,72 m (vier Stufen à 18 × 25 cm);
  sein Ursprung liegt auf der Treppenlinie am unteren Ende (X −0,50), der Handlauf hat seine Oberkante senkrecht
  0,90 m über der Treppenlinie.
- **Vorhang:** ein Schal, 0,70 m breit, mit eigener Stange; vor ein Fenster gehören zwei, links und rechts.
- **Sicherungskasten:** vorne offen; die Tür sitzt mit dem Scharnier unten links an der Gehäusevorderkante.
- **Kleiderschrank:** Der Korpus ist vorne offen (innen Fachböden, Wäsche, Kleiderstange). Davor gehören drei
  gleiche Türen (`kleiderschrank_tuer`), alle mit dem Scharnier links; die Andockpunkte heißen
  `kleiderschrank_tuer`, `kleiderschrank_tuer_2` und `kleiderschrank_tuer_3`.
- **Wecker:** Die Anzeige zeigt fest „23:41“; die Ziffern sind das Material `leuchtend` (emit 1,2).
- **Tastatur:** grob deutsches Layout (ISO) mit Ziffernblock; von jeder Taste sind Oberseite und Vorderkante gebaut.
- **Fenster:** Die Glasfläche ist genau X −0,60 … +0,60 und Z 0,90 … 2,15 auf Y = 0. Der 6 cm breite Rahmen
  liegt außen um das Glas (die Fensterbank ersetzt unten den Rahmen), Mittelpfosten und Flügelrahmen liegen
  vor dem Glas. Das kleine Fenster entsprechend mit X −0,30 … +0,30, Z 1,40 … 2,00.
- **Küchenzeile und Waschbecken:** Arbeitsplatte bzw. Beckenrand liegen auf der angegebenen Höhe (0,90 bzw. 0,85);
  der Wasserhahn ragt darüber hinaus.
- **PC:** Die kleine LED ist `leuchtend` mit emit 0 (aus, wie der Monitor) – die Vorgabe nennt dort keinen Wert.
<!-- /ANNAHMEN -->

## Modelle

<!-- MODELLE -->
35 von 115 Modellen, zusammen 8.779 Dreiecke, `models.json` 0,50 MB.

### Türen, Fenster, Treppe, Licht

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/fenster.png" width="128" alt="Fenster"> | **Fenster**<br>`fenster` | 356 / 700 | 1,40 × 0,20 × 1,36 | glas, lack, metall, plastik |
| <img src="previews/fenster_klein.png" width="128" alt="Kleines Fenster"> | **Kleines Fenster**<br>`fenster_klein` | 198 / 300 | 0,76 × 0,12 × 0,69 | glas, lack, metall, plastik |
| <img src="previews/vorhang.png" width="128" alt="Vorhang"> | **Vorhang**<br>`vorhang` | 716 / 1200 | 0,696 × 0,098 × 2,306 | metall, stoff |
| <img src="previews/heizkoerper.png" width="128" alt="Heizkörper"> | **Heizkörper**<br>`heizkoerper` | 313 / 1200 | 0,90 × 0,10 × 0,61 | chrom, metall, plastik |
| <img src="previews/tuer_zarge.png" width="128" alt="Türzarge"> | **Türzarge**<br>`tuer_zarge` | 66 / 200 | 0,98 × 0,14 × 2,09 | holz, plastik |
| <img src="previews/zimmertuer_blatt.png" width="128" alt="Zimmertür"> | **Zimmertür**<br>`zimmertuer_blatt` | 252 / 300 | 0,87 × 0,17 × 2,02<br>(T mit Drückern) | chrom, holz, plastik |
| <img src="previews/kellertuer_blatt.png" width="128" alt="Kellertür"> | **Kellertür**<br>`kellertuer_blatt` | 282 / 300 | 0,87 × 0,15 × 2,02<br>(T mit Drücker und Riegel) | holz, metall |
| <img src="previews/hintertuer_blatt.png" width="128" alt="Hintertür zum Garten"> | **Hintertür zum Garten**<br>`hintertuer_blatt` | 264 / 300 | 0,87 × 0,18 × 2,02<br>(T mit Drückern) | chrom, glas, holz, plastik |
| <img src="previews/haustuer_zarge.png" width="128" alt="Haustür-Zarge"> | **Haustür-Zarge**<br>`haustuer_zarge` | 66 / 200 | 1,08 × 0,14 × 2,14 | holz, plastik |
| <img src="previews/haustuer_blatt.png" width="128" alt="Haustür"> | **Haustür**<br>`haustuer_blatt` | 274 / 300 | 0,97 × 0,18 × 2,07<br>(T mit Knauf und Drücker) | chrom, glas, lack, plastik |
| <img src="previews/gelaender_gerade.png" width="128" alt="Geländer (gerade)"> | **Geländer (gerade)**<br>`gelaender_gerade` | 200 / 300 | 1,000 × 0,060 × 0,950 | holz |
| <img src="previews/gelaender_treppe.png" width="128" alt="Treppengeländer"> | **Treppengeländer**<br>`gelaender_treppe` | 200 / 300 | 1,000 × 0,060 × 1,620 | holz |
| <img src="previews/deckenlampe.png" width="128" alt="Deckenlampe"> | **Deckenlampe**<br>`deckenlampe` | 132 / 150 | 0,40 × 0,40 × 0,12 | leuchtend, metall |
| <img src="previews/kellerlampe.png" width="128" alt="Kellerlampe"> | **Kellerlampe**<br>`kellerlampe` | 140 / 150 | 0,070 × 0,070 × 0,482 | leuchtend, plastik |
| <img src="previews/rauchmelder.png" width="128" alt="Rauchmelder"> | **Rauchmelder**<br>`rauchmelder` | 72 / 80 | 0,120 × 0,120 × 0,040 | leuchtend, plastik |
| <img src="previews/lichtschalter.png" width="128" alt="Lichtschalter"> | **Lichtschalter**<br>`lichtschalter` | 36 / 80 | 0,080 × 0,010 × 0,080 | plastik |
| <img src="previews/steckdose.png" width="128" alt="Steckdose"> | **Steckdose**<br>`steckdose` | 80 / 80 | 0,080 × 0,010 × 0,080 | plastik |
| <img src="previews/sicherungskasten.png" width="128" alt="Sicherungskasten"> | **Sicherungskasten**<br>`sicherungskasten` | 300 / 1200 | 0,35 × 0,12 × 0,50 | plastik, schild |
| <img src="previews/sicherungskasten_tuer.png" width="128" alt="Sicherungskasten-Tür"> | **Sicherungskasten-Tür**<br>`sicherungskasten_tuer` | 78 / 300 | 0,350 × 0,026 × 0,500<br>(T mit Griff) | plastik, schild |

### Kinderzimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/bett_kind.png" width="128" alt="Kinderbett"> | **Kinderbett**<br>`bett_kind` | 560 / 1200 | 1,00 × 2,05 × 0,60 | holz, stoff |
| <img src="previews/nachttisch.png" width="128" alt="Nachttisch"> | **Nachttisch**<br>`nachttisch` | 154 / 1200 | 0,45 × 0,40 × 0,50 | holz, lack |
| <img src="previews/nachttischlampe.png" width="128" alt="Nachttischlampe"> | **Nachttischlampe**<br>`nachttischlampe` | 232 / 1200 | 0,18 × 0,18 × 0,35 | keramik, leuchtend, metall |
| <img src="previews/wecker.png" width="128" alt="Digitalwecker"> | **Digitalwecker**<br>`wecker` | 100 / 1200 | 0,120 × 0,062 × 0,070 | leuchtend, plastik |
| <img src="previews/schreibtisch.png" width="128" alt="Schreibtisch"> | **Schreibtisch**<br>`schreibtisch` | 276 / 1200 | 1,40 × 0,66 × 0,75 | holz, lack, metall, plastik |
| <img src="previews/schreibtischstuhl.png" width="128" alt="Drehstuhl"> | **Drehstuhl**<br>`schreibtischstuhl` | 688 / 1200 | 0,55 × 0,56 × 0,94 | chrom, plastik, stoff |
| <img src="previews/monitor.png" width="128" alt="Monitor"> | **Monitor**<br>`monitor` | 122 / 1200 | 0,55 × 0,18 × 0,42 | leuchtend, plastik |
| <img src="previews/tastatur.png" width="128" alt="Tastatur"> | **Tastatur**<br>`tastatur` | 442 / 1200 | 0,440 × 0,140 × 0,030 | plastik |
| <img src="previews/maus.png" width="128" alt="Maus"> | **Maus**<br>`maus` | 136 / 1200 | 0,060 × 0,103 × 0,040 | plastik |
| <img src="previews/pc_tower.png" width="128" alt="PC"> | **PC**<br>`pc_tower` | 106 / 1200 | 0,20 × 0,45 × 0,42 | leuchtend, metall, plastik |
| <img src="previews/kleiderschrank.png" width="128" alt="Kleiderschrank"> | **Kleiderschrank**<br>`kleiderschrank` | 694 / 1200 | 1,50 × 0,60 × 2,00 | lack, metall, stoff |
| <img src="previews/kleiderschrank_tuer.png" width="128" alt="Kleiderschrank-Tür"> | **Kleiderschrank-Tür**<br>`kleiderschrank_tuer` | 112 / 300 | 0,497 × 0,047 × 1,900<br>(T mit Griff) | lack, metall |
| <img src="previews/regal_kind.png" width="128" alt="Regal"> | **Regal**<br>`regal_kind` | 648 / 1200 | 0,80 × 0,30 × 1,80 | buecher, lack, plastik, stoff |
| <img src="previews/poster.png" width="128" alt="Poster"> | **Poster**<br>`poster` | 50 / 80 | 0,600 × 0,010 × 0,850 | metall, schild |
| <img src="previews/teppich_rund.png" width="128" alt="Runder Teppich"> | **Runder Teppich**<br>`teppich_rund` | 156 / 1200 | 1,600 × 1,600 × 0,020 | stoff |
| <img src="previews/rucksack.png" width="128" alt="Schulrucksack"> | **Schulrucksack**<br>`rucksack` | 278 / 1200 | 0,31 × 0,21 × 0,45 | plastik, stoff |

Noch nicht fertig (80): `kuechenzeile`, `herd`, `kuehlschrank`, `kuehlschrank_tuer`, `haengeschrank`, `mikrowelle`, `wasserkocher`, `toaster`, `esstisch`, `stuhl_kueche`, `muelleimer_kueche`, `fressnapf`, `topf`, `topf_deckel`, `pfanne`, `kochloeffel`, `teller`, `trinkglas`, `besteck`, `nudelpackung`, `sossenglas`, `brot`, `messerblock`, `handy`, `taschenlampe`, `batterien`, `schluesselbund`, `ladekabel`, `kerze`, `feuerzeug`, `zettel`, `katze`, `gestalt`, `doppelbett`, `kommode`, `standspiegel`, `toilette`, `waschbecken`, `spiegelschrank`, `badewanne`, `duschvorhang`, `handtuchhalter`, `garderobe_wand`, `jacke_haengend`, `schuhregal`, `kommode_flur`, `festnetztelefon`, `schluesselbrett`, `wanduhr`, `bilderrahmen`, `bilderrahmen_quer`, `fussmatte`, `sofa`, `sessel`, `couchtisch`, `tv_board`, `fernseher`, `fernbedienung`, `buecherregal`, `stehlampe`, `zimmerpflanze`, `teppich_gross`, `waschmaschine`, `kellerregal`, `heizkessel`, `werkbank`, `karton`, `fahrrad`, `dachbodenleiter`, `alter_koffer`, `schaukelstuhl`, `laken_moebel`, `muelltonne`, `gartenstuhl`, `gartentisch`, `aussenlampe`, `briefkasten`, `gartenzaun_stueck`, `hecke_stueck`, `baum`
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
