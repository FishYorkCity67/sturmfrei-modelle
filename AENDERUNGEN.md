# Änderungen

Neueste Einträge oben. Jeder Punkt bezieht sich auf den Auftrag „Sturmfrei – realistischer Look“.

## 2026-12-17 – Punkt 2: Material-Texturen

**Neue Dateien:** `texturen/<mat>_farbe.jpg`, `texturen/<mat>_normal.jpg`, `texturen/<mat>_rau.jpg` für 12 Materialien,
`texturen/texturen.json`, `scripts/texturen_material.py`. Alle 512 × 512, nahtlos, JPG, jedes höchstens 100 KB
(zusammen 2,11 MB). `python pruefen.py` meldet OK.

| mat | meter | staerke | Struktur | Streuung Grau | Mittel `_rau` |
|---|---:|---:|---|---:|---:|
| `holz` | 1,0 | 0,6 | Nussbaum-Furnier, Maserung **entlang v** | 16,6 | 0,60 |
| `lack` | 0,5 | 0,3 | Orangenhaut, feine Putzkratzer | 3,4 | 0,35 |
| `metall` | 0,4 | 0,5 | gebürstet **entlang u**, Kratzer, Wischspuren | 8,0 | 0,45 |
| `plastik` | 0,5 | 0,4 | leicht fleckig, feine Spritzguss-Narbung | 4,1 | 0,50 |
| `stoff` | 0,27 | 0,8 | Leinen-Gewebe | 17,8 | 0,95 |
| `leder` | 0,4 | 0,7 | Narbung mit feinen Falten | 14,0 | 0,50 |
| `teppich` | 0,35 | 0,8 | Schlingen | 17,7 | 1,00 |
| `papier` | 0,3 | 0,4 | Fasern, Körnung | 5,0 | 0,90 |
| `stein` | 0,6 | 0,4 | Granit, gesprenkelt | 21,7 | 0,40 |
| `keramik` | 0,5 | 0,25 | Glasur, winzige Poren | 2,6 | 0,15 |
| `gummi` | 0,4 | 0,6 | feine Körnung | 10,2 | 0,85 |
| `beton` | 1,5 | 0,7 | Beton mit Kratzern | 17,7 | 0,90 |

**Hinweise für den Einbau**

- `_farbe` ist reines Grau mit Mittelwert 128 (Streuung siehe Tabelle, auf der 0–255-Skala). Gedacht ist
  `Farbe = Teil-Farbe × Bild / 128` (also × 2 bei Werten 0–1), dann bleibt die Teil-Farbe im Mittel gleich.
- `_rau` hat als Mittelwert genau die Standard-Rauheit des Materials. Hat ein Teil ein eigenes `rau`, passt
  `rau_teil × bild / mittel` (Mittel siehe Tabelle); ohne `rau` kann das Bild direkt benutzt werden.
- Die Modelle haben UVs in Metern (Box-Projektion: auf senkrechten Flächen läuft v nach oben). Darum ist die
  Holzmaserung entlang v gelegt: senkrecht auf Türen, Schränken und Regalseiten; auf Tischplatten läuft sie
  entlang Y.
- Material-Texturen für `chrom`, `glas`, `spiegel`, `pflanze`, `buecher`, `schild` und `leuchtend` gibt es
  nicht (glatt bzw. vom Spiel gezeichnet). `fliese` kann `keramik` benutzen.

## 2026-12-17 – Punkt 1: Raum-Texturen

**Neue Dateien**

| Datei | Inhalt |
|---|---|
| `texturen/raum/<name>_farbe.jpg` | 21 Farbbilder, 1024 × 1024, echte Farben (sRGB) |
| `texturen/raum/<name>_normal.jpg` | 21 Normal-Maps, 512 × 512, OpenGL-Stil (Grün = oben) |
| `texturen/raum/<name>_rau.jpg` | 21 Rauheits-Bilder, 512 × 512, Graustufen (weiß = rau) |
| `texturen/raum.json` | `meter` und `staerke` pro Textur |
| `pruefen.py` | prüft alle Regeln des Auftrags (Modelle, Andockpunkte, Texturen, Decals) – reines Python |
| `masse_vorher.json` | kleinster und größter Punkt (mm) aller 115 Modelle **vor** der Überarbeitung |
| `QUELLEN.md` | jede fremde Quelle mit Link, Autor und Lizenz (alles CC0) |
| `scripts/quellen.py` | lädt die CC0-Scans nach `_roh/` (nicht im Repo) |
| `scripts/texturen_bauen.py` | baut alle Texturen aus den Scans bzw. aus Formeln |

Alle Raum-Texturen zusammen: **6,80 MB** (Grenze 9 MB). `python pruefen.py` meldet OK.

**Texturen** (neue Namen = ids für `raum.json`)

| name | meter | staerke | was | Mittelfarbe |
|---|---:|---:|---|---|
| `wand_raufaser` | 0,5 | 0,7 | Raufaser, leicht vergilbtes Weiß | `#d2cebf` |
| `wand_tapete` | 1,06 | 0,45 | alte Mustertapete: Rauten mit Punkt, Zierstreifen, 2 Bahnen à 53 cm mit Stoß | `#c2ac84` |
| `wand_farbe_kind` | 3,0 | 0,35 | glatt gestrichen, hell Blaugrün, kleine Macken | `#a2beb4` |
| `wand_farbe_schlaf` | 3,0 | 0,3 | glatt gestrichen, Graubeige | `#b2ab9d` |
| `wand_fliese_bad` | 0,9 | 0,8 | Fliesen 15 × 15 cm, cremeweiß, graue Fugen (6 × 6 pro Kachel) | `#dbd0bf` |
| `wand_fliese_kueche` | 0,6 | 0,85 | Metro-Fliesen 7,5 × 15 cm im Halbverband, gewölbte Kanten | `#d7d3cc` |
| `wand_putz_keller` | 2,5 | 0,8 | rauer Kalkputz, Feuchterand und Salzausblühungen unten | `#b6b0a4` |
| `wand_holz_dach` | 1,89 | 0,8 | raue Bretter, waagrecht | `#967754` |
| `boden_parkett` | 1,7 | 0,55 | Eiche, Dielen längs zu v, feine Kratzer, matte Laufwege | `#967450` |
| `boden_laminat` | 1,7 | 0,45 | helles Laminat | `#b5a081` |
| `boden_teppich` | 0,35 | 0,75 | kurzer Schlingen-Teppich, Taupe | `#8c8275` |
| `boden_fliese` | 1,2 | 0,75 | Bodenfliesen 30 × 30 cm, warmgrau, Fuge 4 mm (4 × 4 pro Kachel) | `#a29a8d` |
| `boden_beton` | 3,0 | 0,6 | alter Betonboden, Kratzer, kleine Flecken | `#85817a` |
| `boden_dielen` | 2,0 | 0,85 | alte raue Dielen mit Staub, Bretter längs zu v | `#7c6e5b` |
| `decke_putz` | 2,0 | 0,5 | feiner weißer Putz | `#d3d0ca` |
| `decke_beton` | 2,0 | 0,6 | Betondecke mit Schalungsankerlöchern und Schalbrett-Spuren | `#8c8983` |
| `fassade_putz` | 2,0 | 0,7 | heller Außenputz mit feinen senkrechten Regenspuren | `#c9c2b2` |
| `dach_ziegel` | 4,0 | 1,0 | dunkle Tondachziegel (anthrazit), nass glänzend | `#343331` |
| `pflaster` | 1,92 | 0,9 | Verbundpflaster (Doppel-T), grau, nass | `#63605a` |
| `rasen` | 2,0 | 0,8 | nasser Winterrasen mit etwas Laub | `#565a3b` |
| `asphalt` | 2,1 | 0,7 | Straßenasphalt, nass | `#3e3e3e` |

**Hinweise für den Einbau**

- **Oben im Bild = oben an der Wand** (v wächst nach oben). So sind auch die Normal-Maps gebaut (OpenGL, Grün = oben).
  Wird ein Bild ohne `UNPACK_FLIP_Y` geladen, liegt Bildzeile 0 bei v = 0; dann v umdrehen, sonst stehen
  Feuchterand und Regenspuren auf dem Kopf.
- **Kellerputz:** Der Feuchterand liegt im unteren Viertel der Kachel (bis etwa 0,6 m) und ist bei v = 0 am
  dunkelsten. Die Wand-UVs sollten also mit v = 0 am Boden anfangen. Damit die Kachel nahtlos bleibt, wird es ab
  v = 0,9 (2,25 m) nach oben wieder feucht – in Kellern unter 2,25 m Höhe sieht man das nicht.
- **Rauheit:** Die `_rau`-Bilder enthalten den echten Wert (0 = spiegelglatt, 255 = ganz matt), nicht den Standard
  des Materials. Mittelwerte: Wände 0,82–0,93, Fliesen 0,13–0,36 (Glasur und Fuge), Parkett 0,47, Laminat 0,45,
  Dach 0,35 (nass), Pflaster 0,40 (nass), Asphalt 0,26 (nass), Rasen 0,45 (nass).
- Keine auffälligen Einzelstellen: Große Helligkeitswolken der Scans sind herausgerechnet, Macken, Kratzer und
  Flecken sind klein und gleichmäßig verteilt.
- **Fliesen** passen genau ins Raster: Kachelkante = Fugenmitte. Bei `wand_fliese_bad` und `boden_fliese` liegen also
  Fugen genau auf u, v = 0; wenn die Fliesen an einer Raumecke mit einer ganzen Fliese anfangen sollen, die UVs
  dort bei 0 beginnen lassen.

**Neue oder geänderte ids:** keine Modelle geändert. Neue Textur-Namen siehe Tabelle.
