# Sturmfrei – Modelle

3D-Modelle für ein Haus bei Nacht: Möbel, Geräte, Türen, Fenster, Lampen und Kleinkram für ein normales
deutsches Einfamilienhaus mit Keller, Erdgeschoss, Obergeschoss und Dachboden, dazu ein paar Dinge für
den Garten. Echte Maße, gefaste Kanten, ruhige Farben, Materialien mit Rauheit, gebackenes AO; dazu Texturen
für Wände, Böden, Decken und die Modell-Materialien.

Wände, Böden, Decken und Treppenstufen baut das Spiel selbst; hier liegt alles, was im Haus steht, hängt
oder herumliegt, und die Texturen dafür.

Gebaut mit Blender + Claude Code. Jedes Modell entsteht per Skript aus einfachen Formen (bmesh/bpy).
Texturen stammen aus CC0-Scans (Poly Haven, ambientCG, siehe `QUELLEN.md`) oder entstehen per Formel.

## Dateien

| Datei | Inhalt |
|---|---|
| `models.json` | Modelle: Türen, Fenster, Licht, Küche, Küchenkram, Sachen zum Aufheben, Lebewesen, Flur, Bad, Schlafzimmer |
| `models_zimmer.json` | Modelle: Kinderzimmer, Wohnzimmer, Keller, Dachboden, Draußen (alt) – höchstens 3 MB pro Datei |
| `models_<gruppe>.json` | weitere Modelle (Bauteile, Kram, außen), gleiches Format |
| `models/<id>.json` | jedes Modell einzeln, gleiches Format |
| `texturen/<mat>_*.jpg`, `texturen/texturen.json` | Material-Texturen für die Modelle (grau, Normal, Rauheit) |
| `texturen/decals.png`, `texturen/decals.json` | 16 Schmutz-Aufkleber (Wasserfleck, Fingerspuren, Spinnweben …) |
| `models_bauteile.json`, `models_kram.json`, `models_aussen.json` | neue Bauteile, Kram für alle Räume, außen |
| `andockpunkte.json` | wo Türblätter und Schranktüren an ihrem Rahmen sitzen |
| `previews/<id>.png` | Vorschaubild 512 × 512 |
| `blender/sturmfrei_modelle.blend` | die Blender-Datei, jedes Modell in einer Collection mit dem Namen der id |
| `scripts/` | Bau-, Export- und Prüfskripte (siehe unten) |
| `texturen/raum/`, `texturen/raum.json` | Texturen für Wände, Böden, Decken und außen (Farbe, Normal, Rauheit) |
| `pruefen.py` | prüft das ganze Repo nach den Regeln des Auftrags (`python pruefen.py`) |
| `masse_vorher.json` | Maße aller Modelle vor der Überarbeitung (Vergleich in `pruefen.py`) |
| `AENDERUNGEN.md` | was wann neu ist |
| `QUELLEN.md` | fremde Quellen (nur CC0) mit Link und Lizenz |

## Format

```json
{"version": 1, "spiel": "sturmfrei", "models": {
  "stuhl_kueche": {"id": "stuhl_kueche", "name": "Küchenstuhl", "groesse": [0.44, 0.48, 0.90], "dreiecke": 288,
    "teile": [{"mat": "holz", "farbe": "#a07850", "emit": 0, "rau": 0.55,
               "pos": [x, y, z, ...], "nor": [nx, ny, nz, ...], "uv": [u, v, ...], "idx": [a, b, c, ...],
               "ao": [a0, a1, ...]}]}}}
```

- **Einheiten:** `pos` in Millimetern als ganze Zahlen, in Blender-Koordinaten. 1 Blender-Einheit = 1 m.
- **Achsen:** Z zeigt nach oben, der Boden ist Z = 0, die Vorderseite (die Seite, die man benutzt) zeigt nach −Y.
  Das Spiel rechnet um: Spiel (x, y, z) = Blender (x, z, −y).
- **`nor`:** Normale pro Ecke als ganze Zahlen −127 … 127, so wie Blender sie zeigt. Harte Teile haben
  flächengewichtete Normalen: große Flächen bleiben eben, die Fasen an den Kanten verlaufen weich.
- **`uv`:** × 1000 als ganze Zahlen; in Metern (1,0 = 1 m), bei `glas`, `leuchtend`, `schild` 0 … 1.
- **`idx`:** Dreiecke, Ecken gegen den Uhrzeigersinn von außen gesehen. Höchstens 65.000 Ecken pro Teil.
- **`teile`:** ein Teil pro Material und Farbe, höchstens 8 pro Modell. `farbe` ist die Grundfarbe (sRGB),
  `emit` die Leuchtstärke 0 … 3 (nur bei `leuchtend`, sonst 0).
- **`rau`** (freiwillig): Rauheit 0 (spiegelglatt) … 1 (ganz matt), nur wo sie vom Standard des Materials abweicht.
- **`ao`** (freiwillig): gebackenes Ambient Occlusion, eine ganze Zahl 0 … 255 pro Ecke (255 = volles Licht);
  fehlt bei leuchtenden Teilen mit `emit` > 0.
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
| `spiegel` | Spiegelglas (Standspiegel, Spiegelschrank) | Meter |
| `stein` | Fensterbank, Arbeitsplatte | Meter |
| `fliese` | Fliesen an Möbeln | Meter |
| `beton` | Keller, Sockel, Kellerstufen | Meter |
| `leder` | Sessel, Koffer, Schuhe | Meter |
| `gummi` | Reifen, Dichtungen, Fußkappen, Gummirand | Meter |
| `papier` | Zettel, Pappe, Zeitschriften, Passepartout | Meter |
| `teppich` | Teppiche, Fußmatte | Meter |

Standard-Rauheit: `holz` 0,6 · `lack` 0,35 · `metall` 0,45 · `chrom` 0,08 · `plastik` 0,5 · `keramik` 0,15 ·
`stoff` 0,95 · `pflanze` 0,7 · `glas` 0,05 · `spiegel` 0,02 · `stein` 0,4 · `fliese` 0,25 · `beton` 0,9 ·
`leder` 0,5 · `gummi` 0,85 · `papier` 0,9 · `teppich` 1,0.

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
| `kuehlschrank` | `kuehlschrank_tuer` | -0,300, -0,324, 0,020 |
<!-- /PUNKTE -->

## Annahmen

Wo die Vorgabe etwas offen ließ, gilt:

<!-- ANNAHMEN -->
- **Türzargen:** Die Zarge sitzt in einer Wandöffnung von genau 0,90 × 2,05 m (Haustür 1,00 × 2,10 m). Ihr Futter
  ist 2 cm dick, darum bleibt ein Durchgang von 0,86 × 2,03 m (Haustür 0,96 × 2,08 m) – genau passend für das
  Türblatt. Das Profil ist 6 cm breit und geht als Block durch die ganze Tiefe von Y −0,07 bis +0,07, so passt
  es zu jeder Wand bis 14 cm Dicke; vorn und hinten sitzt je eine 1,2 cm starke Bekleidung mit gerundeter
  Außenkante, die 1 cm über das Futter in den Durchgang steht (nur bei |Y| ≥ 0,058, der Durchgang bleibt frei).
  Auf der +Y-Seite steht ein schmaler Anschlag mit Gummidichtung: Die Türen öffnen nach −Y.
  Für die andere Richtung die Zarge um 180° drehen.
- **Türblätter:** Ein Türblatt liegt mit seiner Dicke mittig auf Y = 0, die Drehachse ist die Kante bei X = 0.
  Schranktüren liegen dagegen mit der Rückseite auf Y = 0 und davor (Y < 0), damit sie am Korpus anliegen.
  Die Andockpunkte in der Zarge setzen jedes Türblatt mit 5 mm Bodenluft so, dass seine Rückseite am Anschlag
  liegt. Die Haustür hat innen (−Y) einen Drücker und außen (+Y) einen festen Knauf, die Briefklappe und drei
  Edelstahl-Zierleisten. Die Zimmertür ist eine weiß lackierte Stiltür mit zwei vertieften Füllungen auf beiden
  Seiten; Drücker und Schlüsselrosette mit Bartschlüsselloch sitzen auf dem Mittelfries.
- **Geländer:** Stäbe alle 12,5 cm, die Enden sind senkrecht abgeschnitten – Stücke lassen sich lückenlos im
  Meterraster aneinandersetzen. Das Treppengeländer steigt auf 1,00 m genau 0,72 m (vier Stufen à 18 × 25 cm);
  sein Ursprung liegt auf der Treppenlinie am unteren Ende (X −0,50), der Handlauf hat seine Oberkante senkrecht
  0,90 m über der Treppenlinie.
- **Vorhang:** ein Schal, 0,70 m breit, mit eigener Stange; vor ein Fenster gehören zwei, links und rechts.
- **Sicherungskasten:** vorne offen; die Tür sitzt mit dem Scharnier unten links an der Gehäusevorderkante.
- **Kleiderschrank:** Der Korpus ist vorne offen; innen ein Boden über die ganze Breite und darunter eine
  Kleiderstange mit ein paar Kleidungsstücken, unten bleibt Platz. Davor gehören drei
  gleiche Türen (`kleiderschrank_tuer`), alle mit dem Scharnier links; die Andockpunkte heißen
  `kleiderschrank_tuer`, `kleiderschrank_tuer_2` und `kleiderschrank_tuer_3`.
- **Wecker:** Die Anzeige ist eine einzige Fläche `leuchtend` (emit 1,2, UV 0–1) in einem schwarzen Rahmen.
  Ziffern sind nicht gebaut, die Uhrzeit kann das Spiel daraufzeichnen.
- **Lampen und Bildschirme:** Jedes Modell hat genau ein leuchtendes Teil. Die Birne der Nachttischlampe gehört
  zum Teil des Schirms, der Punkt am Monitor ist nur `plastik`.
- **Tastatur:** grob deutsches Layout (ISO) mit Ziffernblock; von jeder Taste sind Oberseite und Vorderkante gebaut.
- **Fenster:** Die Glasfläche ist genau X −0,60 … +0,60 und Z 0,90 … 2,15 auf Y = 0. Der 6 cm breite Rahmen
  liegt außen um das Glas (die Fensterbank ersetzt unten den Rahmen), Mittelpfosten und Flügelrahmen liegen
  vor dem Glas. Das kleine Fenster entsprechend mit X −0,30 … +0,30, Z 1,40 … 2,00. Die Fensterbank ist aus
  Stein (`stein`) mit gerundeter Vorderkante, die Dichtungen sind `gummi`.
- **Küchenzeile, Waschbecken und Badewanne:** Arbeitsplatte, Beckenrand und Wannenrand liegen auf der angegebenen
  Höhe (0,90, 0,85 und 0,58); Wasserhahn und Wannenarmatur ragen darüber hinaus.
- **Küchenzeile:** 2,40 m, von links: drei Schubladen, Spüle mit zwei Türen darunter, Geschirrspüler, Tür und
  Schublade. Fronten und die Türen des Hängeschranks sind fest (keine eigenen Modelle).
- **Herd:** Nur die vier Kochzonen sind das Teil `leuchtend` (emit 0); zum Einschalten emit hochsetzen. Das
  Uhrenfeld in der Blende ist dunkles `plastik`.
- **Kühlschrank:** Das Gehäuse ist vorne offen und innen eingerichtet: drei Glasböden, darunter zwei geschlossene
  Gemüseschubladen, etwas Inhalt.
  Die Tür `kuehlschrank_tuer` (Scharnier links) gehört an den Andockpunkt `kuehlschrank_tuer`.
- **Hängeschrank:** Unterkante genau 1,45 m; links eine Glastür (dahinter Teller, Becher und Gläser), rechts eine
  Volltür.
- **Küchen-Kleinteile:** Pfannenstiel, Laffe des Kochlöffels, Messerspitze und Gabelzinken zeigen nach vorne (−Y),
  Brot und Besteck liegen längs zu Y, das Brot ist vorne (−Y) angeschnitten. Der Topfdeckel ist ein eigenes Modell
  (Ursprung unten in der Mitte); auf den Topf gesetzt liegt er bei Z = 0,128.
- **Glas mit Inhalt:** Wasserglas und Soßenglas haben ihren Inhalt als eigenes Teil (Wasser als zweites `glas`,
  Soße als `pflanze`). Durchsichtig macht das Spiel das Material `glas`; in Blender ist es nur für die
  Vorschaubilder durchscheinend.
- **PC:** Die kleine LED ist `leuchtend` mit emit 0 (aus, wie der Monitor) – die Vorgabe nennt dort keinen Wert.
- **Sachen zum Aufheben:** Sie liegen so, wie man sie auf einem Tisch findet. Das Handy steckt in einer
  petrolfarbenen Hülle und liegt mit dem Bildschirm nach oben (`leuchtend`, emit 1,6), die Ladebuchse zeigt nach −Y.
  Die Taschenlampe liegt längs, das Licht kommt vorne (−Y) heraus; ihr Glas ist `leuchtend` mit emit 0, zum
  Einschalten hochsetzen. Batterien sind zwei Mignon-Zellen (AA). Die Kerze steht auf einem kleinen Untersetzer,
  ihre Flamme ist `leuchtend` mit emit 2. Das Ladekabel ist zu zwei Windungen aufgerollt und mit einem Klettband
  zusammengehalten, daneben liegt das Steckernetzteil. Der Zettel ist leicht gewellt; nur die Oberseite ist
  `schild`, die Unterseite `papier`.
- **Feuerzeug:** Die Vorgabe nennt ein Stabfeuerzeug, die Größe 0,03 × 0,06 × 0,012 passt aber nur zu einem
  Taschenfeuerzeug. Gebaut ist darum ein Einwegfeuerzeug, flach liegend mit dem Reibrad nach −Y.
- **Schlüsselbund:** 0,09 lang wie vorgegeben; Breite und Höhe (0,06 × 0,01) ergeben sich aus den aufgefächerten
  Schlüsseln. Am Ring hängt ein blauer Anhänger mit einem kleinen Etikett (`schild`).
- **Katze:** Sie sitzt und schaut nach −Y, grau getigert in zwei Grautönen. Der Schwanz liegt nach hinten auf dem
  Boden und biegt zur Seite, daher die Tiefe von 0,45.
- **Gestalt:** steht und schaut nach −Y; Kapuzenjacke mit Reißverschluss, Hose, Schuhe und Handschuhe, alles
  `stoff` und fast schwarz. Die Kapuze ist innen schwarz, das Gesicht ist nur diese dunkle Fläche.
- **Doppelbett:** Das Kopfteil steht an der +Y-Seite. Die Decke ist zerknittert, oben umgeschlagen und hängt an
  den Seiten und am Fußende mit gewelltem Saum herunter; quer über dem Fußende liegt ein Plaid. Die Kissen sind
  eingedrückt und leicht verdreht. Das Kinderbett hat dieselbe Art Decke.
- **Standspiegel:** Der Spiegel ist um 5° nach hinten gekippt, die Spiegelfläche (`spiegel`) zeigt nach −Y.
- **Bad:** Der Spiegelschrank hat zwei Spiegeltüren über die ganze Front; sie sind fest (keine eigenen Modelle). Die
  Badewanne steht frei: Kopfende mit schräger Rückenlehne bei −Y, Abfluss, Überlauf und Armatur (Auslauf, zwei
  Griffe, Handbrause) am Fußende (+Y).
- **Duschvorhang:** zugezogen, mit zehn Ringen an der Stange. Der Stoff ist eine einzelne Fläche, die nach −Y zeigt;
  von hinten (von der Wand aus) ist er unsichtbar.
- **Handtuchhalter:** Das Handtuch hängt vorne lang (bis Z 0,90) und hinten kurz über der Stange.
- **Garderobe und Jacke:** Die Garderobe hat fünf Haken bei X −0,36, −0,18, 0, 0,18 und 0,36. Die Jacke hängt mit
  ihrer Schlaufe über einem Haken: an dieselbe Wandstelle setzen, mit X auf einen der Haken, Höhe wie gebaut.
- **Schuhregal:** zwei Lattenböden; unten Lederschuhe (Ferse nach vorne) und Kinderschuhe mit Klettriemen, in der
  Mitte Turnschuhe. Die Deckplatte bleibt frei.
- **Festnetztelefon:** Tastentelefon mit Hörer und Spiralkabel. Die Anzeige (`leuchtend`, emit 0,4) liegt über dem
  Tastenfeld; Ziffern auf den Tasten sind nicht gebaut.
- **Wanduhr:** Das Ziffernblatt ist ein Vieleck mit 24 Ecken, Ecken auf den Achsen, UV 0–1 über das Quadrat von 0,26 m. Die
  Mitte für die Zeiger liegt bei Z 1,95; das Blatt sitzt bei Y −0,021, davor sind 2,9 cm Platz bis zur Rahmenkante.
- **Bilderrahmen:** Die Bildfläche (`schild`) liegt bei Y −0,012: hochkant 0,25 × 0,35 m hinter einem Passepartout,
  quer 0,55 × 0,35 m ohne Passepartout.
- **Fußmatte:** Kokos mit dunkler Linie auf einem Gummirand.
- **Sofa und Sessel:** Lehne an der +Y-Seite, Sitzkissen-Oberkante bei Z 0,46, Füße aus Holz. Die Rückenkissen sind
  um 14° nach hinten geneigt; die Zierkissen sind fest (keine eigenen Modelle). Sitz- und Rückenkissen haben
  Kedernähte an der oberen Kante, die Sitzkissen sind unterschiedlich tief eingesessen. Der Sessel ist aus Leder.
- **Couchtisch:** Die Platte (Z 0,42) bleibt frei; auf der Ablage unten liegen zwei Zeitschriften.
- **TV-Board und Fernseher:** Das TV-Board ist oben frei (Z 0,50); im offenen Mittelfach stehen Receiver,
  Spielkonsole und Lautsprecher, links und rechts sind feste Türen. Die Bildfläche des Fernsehers (`leuchtend`,
  emit 0, UV 0–1) ist 1,23 × 0,675 m groß, liegt bei Y −0,021 und reicht von Z 0,065 bis 0,74. Der Standfuß
  bleibt innerhalb der Tiefe von 0,08.
- **Fernbedienung:** liegt mit den Tasten nach oben, das Infrarotfenster zeigt nach −Y.
- **Bücherregal:** Die Bücher stehen als Reihen aus breiten Blöcken, Rücken nach −Y, 3 cm hinter der
  Vorderkante der Böden; die Höhenstufen sind gebaut, die einzelnen Rücken legt das Spiel auf. Nur die
  Rückenflächen sind `buecher`, Ober- und Stirnseiten der Blöcke sind schlichtes `stoff` (im Kinderregal `lack`).
  Jede Reihe hat ihre eigene UV-Gruppe: u läuft in Metern ohne Sprung von links nach rechts, v beginnt auf dem
  Boden des Fachs. In den Vorschaubildern zeichnet Blender Beispielrücken, exportiert wird nur die Grundfarbe.
  Liegende und angelehnte Bücher haben einen Leineneinband (`stoff`). Die Rückseite an der Wand hat keine Flächen.
- **Stehlampe:** Nur der Schirm samt Birne ist `leuchtend` (emit 0).
- **Zimmerpflanze:** Drachenbaum mit drei Stämmen im Terrakottatopf; Blätter oben `blatt`, unten etwas dunkler.
- **Großer Teppich:** 2,30 × 1,70 m, dazu Fransen an den Schmalseiten (zusammen 2,40 m). Das Muster liegt
  1 mm erhaben auf dem Teppich.
- **Waschmaschine:** Frontlader. Hinter dem gewölbten Bullauge (`glas`) sitzen Gummimanschette und Trommel mit drei
  Rippen; ihre Flächen zeigen nach innen. Die Vorgabe nennt keinen emit-Wert, darum leuchtet nichts: Die Anzeige
  ist dunkles `plastik`.
- **Kellerregal:** Steckregal aus verzinktem Stahl mit fünf Böden (Oberkanten Z 0,10 / 0,52 / 0,94 / 1,36 / 1,80)
  und Kreuzstreben hinten. Darauf stehen Umzugskartons (`stoff` wie der einzelne Karton), Farbeimer mit
  Papieretikett (`schild`) und Einmachgläser mit rotem Inhalt (`plastik`). Der oberste Boden bleibt frei.
- **Heizkessel:** Standkessel, Gehäuse 1,22 m hoch, Bedienfeld mit Anzeige (`leuchtend`, emit 0,5). Oben kommen drei
  Kupferleitungen, die Gasleitung und das Abgasrohr heraus und biegen nach hinten (+Y) zur Wand ab, alles innerhalb
  von 0,60 × 0,60 × 1,40.
- **Werkbank:** Die Arbeitsplatte liegt genau auf Z 0,90. Der Schraubstock vorne links mit eingespannter Leiste ragt
  bis Z 0,995 hinaus, darum steht in der Liste H 1,00. Auf der Platte liegen Hammer, zwei Schraubendreher und ein
  Maulschlüssel, der größte Teil bleibt frei; unten stehen ein Werkzeugkasten und ein paar Bretter.
- **Umzugskarton:** zugeklappt, Klebeband längs über die Naht und an den Stirnseiten herunter, vorne ein Etikett
  (`schild`), an den Seiten Grifflöcher.
- **Kinderfahrrad:** 20-Zoll-Räder (0,50 m), längs zu Y, das Vorderrad bei −Y. Es steht gerade, ohne Ständer und ohne
  Stützräder; die Breite von 0,57 ist der Lenker.
- **Dachbodenleiter:** drei Teile aus Kiefer mit Gelenkblechen. Die Oberkante der Holme (die Kletterseite) läuft genau
  von Y −1,30 / Z 0 nach Y 0 / Z 2,50; unten sind die Holme waagrecht abgeschnitten (schwarze Fußkappen), oben
  senkrecht bei Y = 0. Zehn waagrechte Stufen im Abstand von 22,7 cm, mit Rillen. Luke und Rahmen gehören nicht dazu.
  Die Leiter wird nicht mittig gesetzt, ihr Ursprung liegt auf dem Boden unter dem oberen Ende.
- **Alter Koffer:** liegt flach, Griff und Schlösser vorne (−Y). Zwei Lederriemen mit Messingschnallen, Ecken aus
  Messing, Aufkleber (`schild`) auf dem Deckel.
- **Schaukelstuhl:** Lehne an der +Y-Seite, um 16° nach hinten geneigt. Die Kufen haben ihren tiefsten Punkt bei
  Z 0 unter der Sitzmitte; Sitz- und Rückenkissen sind `stoff`.
- **Möbel unter einem Laken:** nur das Laken, als Hülle über einem Ohrensessel (Sitz, Armlehnen, Ohren) mit Falten bis
  auf den Boden. Darunter ist nichts gebaut; von unten ist die Hülle offen.
- **Mülltonne:** 240-Liter-Tonne für Restmüll. Räder, Griff und Deckelscharniere hinten (+Y), vorne die Griffleiste
  am Deckel, der Schüttungskamm und ein Etikett (`schild`). Die Tiefe von 0,74 schließt die Griffleiste ein.
- **Gartenstuhl und Gartentisch:** Lattenmöbel aus Holz. Die Stuhllehne steht hinten (+Y) und ist um 15° geneigt.
  Der Tisch hat sieben Latten quer zu Y, vier Beine mit H-Strebe und in der Mitte einen Stopfen fürs Schirmloch.
- **Außenlampe:** Laterne an einem Arm mit Zierstrebe, die Scheiben werden nach oben weiter. Nur die drei Scheiben
  vorne und an den Seiten sind `leuchtend` (emit 0), die Rückwand zur Mauer ist Metall. Unterkante Z 1,90, Oberkante
  (Knauf) Z 2,20.
- **Briefkasten:** Einwurf oben unter der Klappe, darunter die Entnahmetür mit Namensschild (`schild`), Sichtschlitzen,
  Scharnieren und Schloss. Die Klappe hat eine offene Rückkante, damit keine Fläche zur Wand zeigt.
- **Gartenzaun und Hecke:** Beide sind genau 2,00 m lang (X −1,00 … +1,00) und lassen sich im 2-m-Raster
  lückenlos aneinanderreihen. Beim Zaun stehen die Pfosten bei X ±0,50, so bleibt der Pfostenabstand auch über die
  Stückgrenze 1 m. Die Querriegel laufen über die ganze Länge und sind an den Enden offen. Die 20 Latten haben ein
  Raster von 0,10 m und an beiden Enden eine halbe Lücke. Die unregelmäßige Oberfläche der Hecke wiederholt sich
  alle 2 m, die Ränder bei X −1,00 und +1,00 sind gleich. Die Stirnseiten sind geschlossen, damit das Ende einer
  Reihe nicht hohl aussieht.
- **Baum:** Laubbaum ohne Blätter, Stamm mit Wurzelansätzen, Mitteltrieb, fünf Hauptäste, Seitenäste und Zweige,
  alles `holz`. Der Stamm steht im Ursprung, die Krone füllt 2,50 × 2,50 × 5,00 aus.
<!-- /ANNAHMEN -->

## Modelle

<!-- MODELLE -->
207 von 207 Modellen, zusammen 124.561 Dreiecke; `models.json` 1,86 MB, `models_aussen.json` 0,80 MB, `models_bauteile.json` 0,06 MB, `models_kram.json` 1,57 MB, `models_zimmer.json` 2,03 MB.

### Türen, Fenster, Treppe, Licht

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/fenster.png" width="128" alt="Fenster"> | **Fenster**<br>`fenster` | 798 / 1200 | 1,40 × 0,20 × 1,36 | glas, gummi, lack, metall, plastik, stein |
| <img src="previews/fenster_klein.png" width="128" alt="Kleines Fenster"> | **Kleines Fenster**<br>`fenster_klein` | 426 / 800 | 0,76 × 0,12 × 0,69 | glas, gummi, lack, metall, plastik, stein |
| <img src="previews/vorhang.png" width="128" alt="Vorhang"> | **Vorhang**<br>`vorhang` | 884 / 2500 | 0,698 × 0,098 × 2,306 | metall, stoff |
| <img src="previews/heizkoerper.png" width="128" alt="Heizkörper"> | **Heizkörper**<br>`heizkoerper` | 1152 / 2500 | 0,90 × 0,10 × 0,61 | chrom, lack, metall, plastik |
| <img src="previews/tuer_zarge.png" width="128" alt="Türzarge"> | **Türzarge**<br>`tuer_zarge` | 108 / 400 | 0,98 × 0,14 × 2,09 | gummi, lack |
| <img src="previews/zimmertuer_blatt.png" width="128" alt="Zimmertür"> | **Zimmertür**<br>`zimmertuer_blatt` | 764 / 800 | 0,87 × 0,17 × 2,02<br>(T mit Drückern) | lack, metall, plastik |
| <img src="previews/kellertuer_blatt.png" width="128" alt="Kellertür"> | **Kellertür**<br>`kellertuer_blatt` | 552 / 800 | 0,87 × 0,16 × 2,02<br>(T mit Drücker und Riegel) | holz, metall |
| <img src="previews/hintertuer_blatt.png" width="128" alt="Hintertür zum Garten"> | **Hintertür zum Garten**<br>`hintertuer_blatt` | 464 / 800 | 0,87 × 0,18 × 2,02<br>(T mit Drückern) | glas, holz, metall, plastik |
| <img src="previews/haustuer_zarge.png" width="128" alt="Haustür-Zarge"> | **Haustür-Zarge**<br>`haustuer_zarge` | 108 / 400 | 1,08 × 0,14 × 2,14 | gummi, lack |
| <img src="previews/haustuer_blatt.png" width="128" alt="Haustür"> | **Haustür**<br>`haustuer_blatt` | 548 / 800 | 0,97 × 0,18 × 2,07<br>(T mit Knauf und Drücker) | glas, lack, metall, plastik |
| <img src="previews/gelaender_gerade.png" width="128" alt="Geländer (gerade)"> | **Geländer (gerade)**<br>`gelaender_gerade` | 246 / 800 | 1,000 × 0,060 × 0,950 | holz |
| <img src="previews/gelaender_treppe.png" width="128" alt="Treppengeländer"> | **Treppengeländer**<br>`gelaender_treppe` | 246 / 800 | 1,000 × 0,060 × 1,620 | holz |
| <img src="previews/deckenlampe.png" width="128" alt="Deckenlampe"> | **Deckenlampe**<br>`deckenlampe` | 352 / 2500 | 0,40 × 0,40 × 0,12 | lack, leuchtend |
| <img src="previews/kellerlampe.png" width="128" alt="Kellerlampe"> | **Kellerlampe**<br>`kellerlampe` | 1504 / 2500 | 0,070 × 0,070 × 0,482 | leuchtend, metall, plastik |
| <img src="previews/rauchmelder.png" width="128" alt="Rauchmelder"> | **Rauchmelder**<br>`rauchmelder` | 112 / 150 | 0,120 × 0,120 × 0,040 | leuchtend, plastik |
| <img src="previews/lichtschalter.png" width="128" alt="Lichtschalter"> | **Lichtschalter**<br>`lichtschalter` | 116 / 150 | 0,080 × 0,010 × 0,080 | plastik |
| <img src="previews/steckdose.png" width="128" alt="Steckdose"> | **Steckdose**<br>`steckdose` | 80 / 150 | 0,080 × 0,010 × 0,080 | plastik |
| <img src="previews/sicherungskasten.png" width="128" alt="Sicherungskasten"> | **Sicherungskasten**<br>`sicherungskasten` | 1072 / 2500 | 0,35 × 0,12 × 0,50 | plastik, schild |
| <img src="previews/sicherungskasten_tuer.png" width="128" alt="Sicherungskasten-Tür"> | **Sicherungskasten-Tür**<br>`sicherungskasten_tuer` | 90 / 800 | 0,350 × 0,026 × 0,500<br>(T mit Griff) | plastik, schild |

### Kinderzimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/bett_kind.png" width="128" alt="Kinderbett"> | **Kinderbett**<br>`bett_kind` | 1448 / 4000 | 1,00 × 2,05 × 0,60 | holz, stoff |
| <img src="previews/nachttisch.png" width="128" alt="Nachttisch"> | **Nachttisch**<br>`nachttisch` | 212 / 2500 | 0,45 × 0,40 × 0,50 | holz, lack |
| <img src="previews/nachttischlampe.png" width="128" alt="Nachttischlampe"> | **Nachttischlampe**<br>`nachttischlampe` | 1276 / 2500 | 0,18 × 0,18 × 0,35 | keramik, leuchtend, metall |
| <img src="previews/wecker.png" width="128" alt="Digitalwecker"> | **Digitalwecker**<br>`wecker` | 82 / 2500 | 0,120 × 0,062 × 0,070 | leuchtend, plastik |
| <img src="previews/schreibtisch.png" width="128" alt="Schreibtisch"> | **Schreibtisch**<br>`schreibtisch` | 488 / 4000 | 1,40 × 0,67 × 0,75 | holz, lack, metall, plastik |
| <img src="previews/schreibtischstuhl.png" width="128" alt="Drehstuhl"> | **Drehstuhl**<br>`schreibtischstuhl` | 968 / 2500 | 0,55 × 0,56 × 0,94 | chrom, plastik, stoff |
| <img src="previews/monitor.png" width="128" alt="Monitor"> | **Monitor**<br>`monitor` | 134 / 2500 | 0,55 × 0,18 × 0,42 | leuchtend, plastik |
| <img src="previews/tastatur.png" width="128" alt="Tastatur"> | **Tastatur**<br>`tastatur` | 654 / 2500 | 0,440 × 0,140 × 0,030 | plastik |
| <img src="previews/maus.png" width="128" alt="Maus"> | **Maus**<br>`maus` | 224 / 2500 | 0,060 × 0,103 × 0,040 | plastik |
| <img src="previews/pc_tower.png" width="128" alt="PC"> | **PC**<br>`pc_tower` | 134 / 2500 | 0,20 × 0,45 × 0,42 | leuchtend, metall, plastik |
| <img src="previews/kleiderschrank.png" width="128" alt="Kleiderschrank"> | **Kleiderschrank**<br>`kleiderschrank` | 2939 / 4000 | 1,50 × 0,60 × 2,00 | holz, lack, metall, stoff |
| <img src="previews/kleiderschrank_tuer.png" width="128" alt="Kleiderschrank-Tür"> | **Kleiderschrank-Tür**<br>`kleiderschrank_tuer` | 268 / 800 | 0,497 × 0,049 × 1,900<br>(T mit Griff) | lack, metall |
| <img src="previews/regal_kind.png" width="128" alt="Regal"> | **Regal**<br>`regal_kind` | 1836 / 4000 | 0,80 × 0,30 × 1,80 | buecher, lack, plastik, stoff |
| <img src="previews/poster.png" width="128" alt="Poster"> | **Poster**<br>`poster` | 58 / 2500 | 0,600 × 0,010 × 0,850 | metall, schild |
| <img src="previews/teppich_rund.png" width="128" alt="Runder Teppich"> | **Runder Teppich**<br>`teppich_rund` | 624 / 2500 | 1,600 × 1,600 × 0,020 | teppich |
| <img src="previews/rucksack.png" width="128" alt="Schulrucksack"> | **Schulrucksack**<br>`rucksack` | 406 / 2500 | 0,31 × 0,21 × 0,46 | plastik, stoff |

### Schlafzimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/doppelbett.png" width="128" alt="Doppelbett"> | **Doppelbett**<br>`doppelbett` | 2446 / 4000 | 1,81 × 2,10 × 0,60 | holz, stoff |
| <img src="previews/kommode.png" width="128" alt="Kommode"> | **Kommode**<br>`kommode` | 590 / 2500 | 1,01 × 0,45 × 0,85 | holz, metall |
| <img src="previews/standspiegel.png" width="128" alt="Standspiegel"> | **Standspiegel**<br>`standspiegel` | 568 / 2500 | 0,50 × 0,40 × 1,70 | holz, metall, spiegel |

### Bad

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/toilette.png" width="128" alt="Toilette"> | **Toilette**<br>`toilette` | 582 / 2500 | 0,38 × 0,65 × 0,81 | chrom, keramik, plastik |
| <img src="previews/waschbecken.png" width="128" alt="Waschbecken"> | **Waschbecken**<br>`waschbecken` | 736 / 2500 | 0,60 × 0,45 × 0,98<br>(H mit Wasserhahn, Beckenrand 0,85) | chrom, holz, keramik, plastik |
| <img src="previews/spiegelschrank.png" width="128" alt="Spiegelschrank"> | **Spiegelschrank**<br>`spiegelschrank` | 470 / 2500 | 0,60 × 0,15 × 0,70 | glas, keramik, lack, leuchtend, metall, plastik, spiegel |
| <img src="previews/badewanne.png" width="128" alt="Badewanne"> | **Badewanne**<br>`badewanne` | 872 / 2500 | 0,75 × 1,70 × 0,69<br>(H mit Armatur, Wannenrand 0,58) | chrom, keramik |
| <img src="previews/duschvorhang.png" width="128" alt="Duschvorhang"> | **Duschvorhang**<br>`duschvorhang` | 1008 / 2500 | 1,700 × 0,040 × 1,900 | chrom, stoff |
| <img src="previews/handtuchhalter.png" width="128" alt="Handtuchhalter"> | **Handtuchhalter**<br>`handtuchhalter` | 376 / 2500 | 0,600 × 0,099 × 0,450 | chrom, stoff |

### Flur

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/garderobe_wand.png" width="128" alt="Garderobe"> | **Garderobe**<br>`garderobe_wand` | 1342 / 2500 | 0,90 × 0,12 × 0,10 | holz, metall |
| <img src="previews/jacke_haengend.png" width="128" alt="Jacke am Haken"> | **Jacke am Haken**<br>`jacke_haengend` | 746 / 2500 | 0,49 × 0,15 × 0,80 | stoff |
| <img src="previews/schuhregal.png" width="128" alt="Schuhregal"> | **Schuhregal**<br>`schuhregal` | 1164 / 2500 | 0,80 × 0,30 × 0,50 | holz, leder, plastik, stoff |
| <img src="previews/kommode_flur.png" width="128" alt="Flurkommode"> | **Flurkommode**<br>`kommode_flur` | 768 / 2500 | 0,90 × 0,35 × 0,80 | holz, lack, metall |
| <img src="previews/festnetztelefon.png" width="128" alt="Festnetztelefon"> | **Festnetztelefon**<br>`festnetztelefon` | 894 / 2500 | 0,199 × 0,202 × 0,089 | leuchtend, plastik |
| <img src="previews/schluesselbrett.png" width="128" alt="Schlüsselbrett"> | **Schlüsselbrett**<br>`schluesselbrett` | 546 / 2500 | 0,300 × 0,031 × 0,200 | holz, metall |
| <img src="previews/wanduhr.png" width="128" alt="Wanduhr"> | **Wanduhr**<br>`wanduhr` | 262 / 2500 | 0,300 × 0,050 × 0,300 | holz, schild |
| <img src="previews/bilderrahmen.png" width="128" alt="Bilderrahmen (hoch)"> | **Bilderrahmen (hoch)**<br>`bilderrahmen` | 50 / 2500 | 0,400 × 0,030 × 0,500 | holz, papier, schild |
| <img src="previews/bilderrahmen_quer.png" width="128" alt="Bilderrahmen (quer)"> | **Bilderrahmen (quer)**<br>`bilderrahmen_quer` | 42 / 2500 | 0,600 × 0,030 × 0,400 | lack, schild |
| <img src="previews/fussmatte.png" width="128" alt="Fußmatte"> | **Fußmatte**<br>`fussmatte` | 80 / 2500 | 0,600 × 0,400 × 0,015 | gummi, teppich |

### Küche

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/kuechenzeile.png" width="128" alt="Küchenzeile"> | **Küchenzeile**<br>`kuechenzeile` | 2164 / 4000 | 2,40 × 0,61 × 1,19<br>(H mit Wasserhahn, Arbeitsplatte 0,90) | chrom, lack, metall, plastik, stein, stoff |
| <img src="previews/herd.png" width="128" alt="Herd"> | **Herd**<br>`herd` | 964 / 2500 | 0,60 × 0,61 × 0,90 | chrom, glas, keramik, lack, leuchtend, plastik |
| <img src="previews/kuehlschrank.png" width="128" alt="Kühlschrank"> | **Kühlschrank**<br>`kuehlschrank` | 446 / 2500 | 0,60 × 0,65 × 1,80 | glas, lack, plastik, schild |
| <img src="previews/kuehlschrank_tuer.png" width="128" alt="Kühlschranktür"> | **Kühlschranktür**<br>`kuehlschrank_tuer` | 290 / 800 | 0,597 × 0,086 × 1,780<br>(T mit Griff) | gummi, lack, metall, plastik |
| <img src="previews/haengeschrank.png" width="128" alt="Hängeschrank"> | **Hängeschrank**<br>`haengeschrank` | 788 / 2500 | 1,20 × 0,36 × 0,70 | glas, keramik, lack, metall |
| <img src="previews/mikrowelle.png" width="128" alt="Mikrowelle"> | **Mikrowelle**<br>`mikrowelle` | 282 / 2500 | 0,46 × 0,35 × 0,28 | glas, metall, plastik |
| <img src="previews/wasserkocher.png" width="128" alt="Wasserkocher"> | **Wasserkocher**<br>`wasserkocher` | 528 / 2500 | 0,16 × 0,22 × 0,24 | glas, metall, plastik |
| <img src="previews/toaster.png" width="128" alt="Toaster"> | **Toaster**<br>`toaster` | 216 / 2500 | 0,28 × 0,17 × 0,19 | metall, plastik |
| <img src="previews/esstisch.png" width="128" alt="Esstisch"> | **Esstisch**<br>`esstisch` | 150 / 2500 | 1,60 × 0,90 × 0,75 | holz, stoff |
| <img src="previews/stuhl_kueche.png" width="128" alt="Küchenstuhl"> | **Küchenstuhl**<br>`stuhl_kueche` | 290 / 2500 | 0,44 × 0,48 × 0,90 | holz, stoff |
| <img src="previews/muelleimer_kueche.png" width="128" alt="Treteimer"> | **Treteimer**<br>`muelleimer_kueche` | 334 / 2500 | 0,29 × 0,31 × 0,60 | metall, plastik |
| <img src="previews/fressnapf.png" width="128" alt="Fressnapf"> | **Fressnapf**<br>`fressnapf` | 340 / 2500 | 0,180 × 0,180 × 0,060 | keramik, pflanze |

### Küche: Kleinteile

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/topf.png" width="128" alt="Kochtopf"> | **Kochtopf**<br>`topf` | 360 / 600 | 0,31 × 0,24 × 0,13<br>(B mit Griffen, Topf 0,24 Ø) | metall, plastik |
| <img src="previews/topf_deckel.png" width="128" alt="Topfdeckel"> | **Topfdeckel**<br>`topf_deckel` | 384 / 600 | 0,242 × 0,242 × 0,040 | glas, metall, plastik |
| <img src="previews/pfanne.png" width="128" alt="Pfanne"> | **Pfanne**<br>`pfanne` | 298 / 600 | 0,290 × 0,458 × 0,060 | metall, plastik |
| <img src="previews/kochloeffel.png" width="128" alt="Kochlöffel"> | **Kochlöffel**<br>`kochloeffel` | 220 / 600 | 0,060 × 0,300 × 0,018 | holz |
| <img src="previews/teller.png" width="128" alt="Teller"> | **Teller**<br>`teller` | 360 / 600 | 0,260 × 0,260 × 0,030 | keramik |
| <img src="previews/trinkglas.png" width="128" alt="Wasserglas"> | **Wasserglas**<br>`trinkglas` | 240 / 600 | 0,070 × 0,070 × 0,120 | glas |
| <img src="previews/besteck.png" width="128" alt="Gabel und Messer"> | **Gabel und Messer**<br>`besteck` | 134 / 600 | 0,040 × 0,210 × 0,010 | chrom |
| <img src="previews/nudelpackung.png" width="128" alt="Spaghetti"> | **Spaghetti**<br>`nudelpackung` | 50 / 600 | 0,090 × 0,052 × 0,260 | pflanze, schild |
| <img src="previews/sossenglas.png" width="128" alt="Tomatensoße"> | **Tomatensoße**<br>`sossenglas` | 458 / 600 | 0,082 × 0,082 × 0,130 | glas, metall, pflanze, schild |
| <img src="previews/brot.png" width="128" alt="Brot"> | **Brot**<br>`brot` | 122 / 600 | 0,12 × 0,28 × 0,11 | pflanze |
| <img src="previews/messerblock.png" width="128" alt="Messerblock"> | **Messerblock**<br>`messerblock` | 286 / 600 | 0,12 × 0,20 × 0,26 | holz, metall, plastik |

### Wohnzimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/sofa.png" width="128" alt="Sofa"> | **Sofa**<br>`sofa` | 2500 / 4000 | 2,22 × 0,97 × 0,87 | holz, stoff |
| <img src="previews/sessel.png" width="128" alt="Sessel"> | **Sessel**<br>`sessel` | 1160 / 2500 | 0,92 × 0,92 × 0,89 | holz, leder, stoff |
| <img src="previews/couchtisch.png" width="128" alt="Couchtisch"> | **Couchtisch**<br>`couchtisch` | 408 / 2500 | 1,10 × 0,60 × 0,42 | holz, papier |
| <img src="previews/tv_board.png" width="128" alt="TV-Board"> | **TV-Board**<br>`tv_board` | 558 / 2500 | 1,80 × 0,42 × 0,50 | holz, lack, metall, plastik |
| <img src="previews/fernseher.png" width="128" alt="Fernseher"> | **Fernseher**<br>`fernseher` | 184 / 2500 | 1,250 × 0,080 × 0,750 | leuchtend, metall, plastik |
| <img src="previews/fernbedienung.png" width="128" alt="Fernbedienung"> | **Fernbedienung**<br>`fernbedienung` | 440 / 2500 | 0,050 × 0,171 × 0,020 | plastik |
| <img src="previews/buecherregal.png" width="128" alt="Bücherregal"> | **Bücherregal**<br>`buecherregal` | 1366 / 4000 | 1,00 × 0,32 × 2,00 | buecher, holz, keramik, pflanze, stoff |
| <img src="previews/stehlampe.png" width="128" alt="Stehlampe"> | **Stehlampe**<br>`stehlampe` | 1696 / 2500 | 0,40 × 0,40 × 1,65 | leuchtend, metall |
| <img src="previews/zimmerpflanze.png" width="128" alt="Zimmerpflanze"> | **Zimmerpflanze**<br>`zimmerpflanze` | 1214 / 2500 | 0,53 × 0,55 × 1,08 | holz, keramik, pflanze |
| <img src="previews/teppich_gross.png" width="128" alt="Großer Teppich"> | **Großer Teppich**<br>`teppich_gross` | 178 / 2500 | 2,400 × 1,700 × 0,020 | teppich |

### Keller

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/waschmaschine.png" width="128" alt="Waschmaschine"> | **Waschmaschine**<br>`waschmaschine` | 940 / 2500 | 0,60 × 0,61 × 0,85 | chrom, glas, lack, metall, plastik |
| <img src="previews/kellerregal.png" width="128" alt="Kellerregal"> | **Kellerregal**<br>`kellerregal` | 2460 / 4000 | 1,21 × 0,41 × 1,80 | glas, gummi, metall, papier, plastik, schild |
| <img src="previews/heizkessel.png" width="128" alt="Heizkessel"> | **Heizkessel**<br>`heizkessel` | 1436 / 4000 | 0,60 × 0,61 × 1,40 | lack, leuchtend, metall, plastik |
| <img src="previews/werkbank.png" width="128" alt="Werkbank"> | **Werkbank**<br>`werkbank` | 1813 / 4000 | 1,50 × 0,60 × 0,99<br>(H mit Schraubstock, Arbeitsplatte 0,90) | holz, metall, plastik |
| <img src="previews/karton.png" width="128" alt="Umzugskarton"> | **Umzugskarton**<br>`karton` | 52 / 2500 | 0,41 × 0,30 × 0,30 | papier, plastik, schild |
| <img src="previews/fahrrad.png" width="128" alt="Kinderfahrrad"> | **Kinderfahrrad**<br>`fahrrad` | 1672 / 4000 | 0,57 × 1,48 × 0,95 | gummi, lack, metall, plastik |

### Dachboden

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/dachbodenleiter.png" width="128" alt="Dachbodenleiter"> | **Dachbodenleiter**<br>`dachbodenleiter` | 592 / 2500 | 0,60 × 1,30 × 2,50 | gummi, holz, metall, plastik |
| <img src="previews/alter_koffer.png" width="128" alt="Alter Koffer"> | **Alter Koffer**<br>`alter_koffer` | 1074 / 2500 | 0,68 × 0,45 × 0,25 | leder, metall, schild |
| <img src="previews/schaukelstuhl.png" width="128" alt="Schaukelstuhl"> | **Schaukelstuhl**<br>`schaukelstuhl` | 1134 / 2500 | 0,60 × 0,90 × 1,05 | holz, stoff |
| <img src="previews/laken_moebel.png" width="128" alt="Möbel unter einem Laken"> | **Möbel unter einem Laken**<br>`laken_moebel` | 1043 / 2500 | 1,00 × 0,80 × 1,20 | stoff |

### Draußen

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/muelltonne.png" width="128" alt="Mülltonne"> | **Mülltonne**<br>`muelltonne` | 1196 / 2500 | 0,58 × 0,74 × 1,07 | gummi, metall, plastik, schild |
| <img src="previews/gartenstuhl.png" width="128" alt="Gartenstuhl"> | **Gartenstuhl**<br>`gartenstuhl` | 756 / 2500 | 0,55 × 0,60 × 0,86 | holz, metall |
| <img src="previews/gartentisch.png" width="128" alt="Gartentisch"> | **Gartentisch**<br>`gartentisch` | 616 / 2500 | 0,90 × 0,90 × 0,72 | holz, plastik |
| <img src="previews/aussenlampe.png" width="128" alt="Außenlampe"> | **Außenlampe**<br>`aussenlampe` | 374 / 2500 | 0,18 × 0,22 × 0,30 | leuchtend, metall |
| <img src="previews/briefkasten.png" width="128" alt="Briefkasten"> | **Briefkasten**<br>`briefkasten` | 216 / 2500 | 0,30 × 0,10 × 0,40 | chrom, lack, plastik, schild |
| <img src="previews/gartenzaun_stueck.png" width="128" alt="Gartenzaun"> | **Gartenzaun**<br>`gartenzaun_stueck` | 392 / 2500 | 2,000 × 0,060 × 1,000 | holz |
| <img src="previews/hecke_stueck.png" width="128" alt="Hecke"> | **Hecke**<br>`hecke_stueck` | 880 / 2500 | 2,00 × 0,60 × 1,60 | pflanze |
| <img src="previews/baum.png" width="128" alt="Kahler Baum"> | **Kahler Baum**<br>`baum` | 670 / 2500 | 2,50 × 2,50 × 5,00 | holz |

### Sachen zum Aufheben

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/handy.png" width="128" alt="Handy"> | **Handy**<br>`handy` | 273 / 600 | 0,072 × 0,151 × 0,010 | leuchtend, metall, plastik |
| <img src="previews/taschenlampe.png" width="128" alt="Taschenlampe"> | **Taschenlampe**<br>`taschenlampe` | 370 / 600 | 0,040 × 0,160 × 0,040 | gummi, leuchtend, plastik |
| <img src="previews/batterien.png" width="128" alt="Batterien"> | **Batterien**<br>`batterien` | 494 / 600 | 0,030 × 0,050 × 0,015 | metall, plastik |
| <img src="previews/schluesselbund.png" width="128" alt="Schlüsselbund"> | **Schlüsselbund**<br>`schluesselbund` | 420 / 600 | 0,094 × 0,066 × 0,009 | metall, plastik, schild |
| <img src="previews/ladekabel.png" width="128" alt="Ladekabel"> | **Ladekabel**<br>`ladekabel` | 394 / 600 | 0,115 × 0,059 × 0,020 | metall, plastik |
| <img src="previews/kerze.png" width="128" alt="Kerze"> | **Kerze**<br>`kerze` | 370 / 600 | 0,070 × 0,070 × 0,120 | leuchtend, metall, plastik |
| <img src="previews/feuerzeug.png" width="128" alt="Feuerzeug"> | **Feuerzeug**<br>`feuerzeug` | 158 / 600 | 0,030 × 0,060 × 0,012 | metall, plastik |
| <img src="previews/zettel.png" width="128" alt="Zettel"> | **Zettel**<br>`zettel` | 254 / 600 | 0,150 × 0,100 × 0,005 | papier, schild |

### Lebewesen

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/katze.png" width="128" alt="Katze"> | **Katze**<br>`katze` | 888 / 3000 | 0,20 × 0,46 × 0,28 | plastik, stoff |
| <img src="previews/gestalt.png" width="128" alt="Person mit Kapuze"> | **Person mit Kapuze**<br>`gestalt` | 1570 / 3000 | 0,55 × 0,35 × 1,85 | stoff |

### Bauteile

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/sockelleiste.png" width="128" alt="Sockelleiste"> | **Sockelleiste**<br>`sockelleiste` | 26 / 2500 | 1,000 × 0,015 × 0,060 | lack |
| <img src="previews/sockelleiste_holz.png" width="128" alt="Sockelleiste Holz"> | **Sockelleiste Holz**<br>`sockelleiste_holz` | 38 / 2500 | 1,000 × 0,015 × 0,060 | holz |
| <img src="previews/sockelleiste_fliese.png" width="128" alt="Sockelfliese"> | **Sockelfliese**<br>`sockelleiste_fliese` | 26 / 2500 | 1,000 × 0,010 × 0,080 | fliese |
| <img src="previews/deckenleiste.png" width="128" alt="Deckenleiste (Stuck)"> | **Deckenleiste (Stuck)**<br>`deckenleiste` | 34 / 2500 | 1,000 × 0,080 × 0,080 | lack |
| <img src="previews/fensterbank_innen.png" width="128" alt="Fensterbank innen"> | **Fensterbank innen**<br>`fensterbank_innen` | 30 / 2500 | 1,400 × 0,220 × 0,030 | stein |
| <img src="previews/fensterbank_aussen.png" width="128" alt="Fensterbank außen"> | **Fensterbank außen**<br>`fensterbank_aussen` | 78 / 2500 | 1,400 × 0,181 × 0,020<br>(H mit Tropfkante) | metall, plastik |
| <img src="previews/treppenstufe_holz.png" width="128" alt="Treppenstufe Holz"> | **Treppenstufe Holz**<br>`treppenstufe_holz` | 34 / 2500 | 1,000 × 0,300 × 0,040 | holz |
| <img src="previews/treppenstufe_beton.png" width="128" alt="Treppenstufe Beton"> | **Treppenstufe Beton**<br>`treppenstufe_beton` | 18 / 2500 | 1,00 × 0,28 × 0,18 | beton |
| <img src="previews/handlauf.png" width="128" alt="Handlauf"> | **Handlauf**<br>`handlauf` | 524 / 2500 | 1,000 × 0,082 × 0,100<br>(T und H mit Wandhaltern) | holz, metall |
| <img src="previews/heizungsrohr.png" width="128" alt="Heizungsrohr"> | **Heizungsrohr**<br>`heizungsrohr` | 158 / 2500 | 0,026 × 0,043 × 1,000<br>(B und T mit Rohrschelle) | lack, plastik |
| <img src="previews/rohr_keller.png" width="128" alt="Kellerrohr"> | **Kellerrohr**<br>`rohr_keller` | 292 / 2500 | 1,000 × 0,060 × 0,040<br>(T und H mit Rohrschellen) | metall |

### Kram: Flur

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/schuhe_sneaker.png" width="128" alt="Sneaker (Paar)"> | **Sneaker (Paar)**<br>`schuhe_sneaker` | 540 / 600 | 0,26 × 0,28 × 0,11 | gummi, leder, stoff |
| <img src="previews/schuhe_stiefel.png" width="128" alt="Winterstiefel (Paar)"> | **Winterstiefel (Paar)**<br>`schuhe_stiefel` | 580 / 600 | 0,27 × 0,29 × 0,33 | gummi, leder, stoff |
| <img src="previews/hausschuhe.png" width="128" alt="Hausschuhe"> | **Hausschuhe**<br>`hausschuhe` | 320 / 600 | 0,227 × 0,273 × 0,074 | gummi, stoff |
| <img src="previews/regenschirm.png" width="128" alt="Regenschirm (angelehnt)"> | **Regenschirm (angelehnt)**<br>`regenschirm` | 562 / 2500 | 0,056 × 0,326 × 0,875 | holz, metall, plastik, stoff |
| <img src="previews/post_stapel.png" width="128" alt="Post"> | **Post**<br>`post_stapel` | 67 / 600 | 0,244 × 0,178 × 0,018 | papier, schild |

### Kram: Küche

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/obstschale.png" width="128" alt="Obstschale"> | **Obstschale**<br>`obstschale` | 570 / 600 | 0,27 × 0,27 × 0,12 | keramik, pflanze |
| <img src="previews/kaffeemaschine.png" width="128" alt="Filterkaffeemaschine"> | **Filterkaffeemaschine**<br>`kaffeemaschine` | 562 / 600 | 0,20 × 0,24 × 0,33 | glas, metall, plastik |
| <img src="previews/kuechenrolle.png" width="128" alt="Küchenrolle"> | **Küchenrolle**<br>`kuechenrolle` | 540 / 600 | 0,14 × 0,14 × 0,32 | holz, metall, papier |
| <img src="previews/geschirrtuch.png" width="128" alt="Geschirrtuch (über dem Griff)"> | **Geschirrtuch (über dem Griff)**<br>`geschirrtuch` | 336 / 2500 | 0,220 × 0,045 × 0,396 | stoff |
| <img src="previews/spuelmittel.png" width="128" alt="Spülmittel"> | **Spülmittel**<br>`spuelmittel` | 262 / 600 | 0,068 × 0,046 × 0,220 | plastik, schild |
| <img src="previews/schneidebrett.png" width="128" alt="Schneidebrett"> | **Schneidebrett**<br>`schneidebrett` | 252 / 2500 | 0,400 × 0,250 × 0,022 | holz |
| <img src="previews/tasse.png" width="128" alt="Becher"> | **Becher**<br>`tasse` | 288 / 600 | 0,114 × 0,078 × 0,095 | keramik, pflanze |
| <img src="previews/gewuerzregal.png" width="128" alt="Gewürzregal"> | **Gewürzregal**<br>`gewuerzregal` | 1706 / 2500 | 0,400 × 0,090 × 0,250 | glas, holz, metall, pflanze |
| <img src="previews/wandkalender.png" width="128" alt="Wandkalender"> | **Wandkalender**<br>`wandkalender` | 348 / 2500 | 0,300 × 0,010 × 0,450 | metall, papier, schild |
| <img src="previews/kraeutertopf.png" width="128" alt="Kräutertopf"> | **Kräutertopf**<br>`kraeutertopf` | 463 / 600 | 0,13 × 0,14 × 0,20 | keramik, pflanze |
| <img src="previews/geschirr_spuele.png" width="128" alt="Geschirr in der Spüle"> | **Geschirr in der Spüle**<br>`geschirr_spuele` | 456 / 2500 | 0,357 × 0,253 × 0,098 | keramik, pflanze |
| <img src="previews/brotkasten.png" width="128" alt="Brotkasten"> | **Brotkasten**<br>`brotkasten` | 198 / 2500 | 0,40 × 0,28 × 0,21 | holz, lack, plastik |

### Kram: Wohnzimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/kissen_sofa.png" width="128" alt="Sofakissen"> | **Sofakissen**<br>`kissen_sofa` | 220 / 2500 | 0,47 × 0,14 × 0,47 | stoff |
| <img src="previews/decke_gefaltet.png" width="128" alt="Gefaltete Decke"> | **Gefaltete Decke**<br>`decke_gefaltet` | 518 / 2500 | 0,415 × 0,351 × 0,093 | stoff |
| <img src="previews/zeitschriften.png" width="128" alt="Zeitschriften"> | **Zeitschriften**<br>`zeitschriften` | 42 / 600 | 0,275 × 0,325 × 0,021 | papier, schild |
| <img src="previews/vase_blumen.png" width="128" alt="Vase mit Blumen"> | **Vase mit Blumen**<br>`vase_blumen` | 856 / 2500 | 0,23 × 0,24 × 0,43 | keramik, pflanze |
| <img src="previews/fotorahmen_tisch.png" width="128" alt="Fotorahmen"> | **Fotorahmen**<br>`fotorahmen_tisch` | 56 / 600 | 0,150 × 0,078 × 0,196 | holz, papier, schild |
| <img src="previews/spielkonsole.png" width="128" alt="Spielkonsole"> | **Spielkonsole**<br>`spielkonsole` | 160 / 600 | 0,300 × 0,250 × 0,061 | plastik |
| <img src="previews/controller.png" width="128" alt="Controller"> | **Controller**<br>`controller` | 388 / 600 | 0,150 × 0,079 × 0,048 | gummi, plastik |
| <img src="previews/lautsprecher.png" width="128" alt="Lautsprecher"> | **Lautsprecher**<br>`lautsprecher` | 414 / 600 | 0,15 × 0,23 × 0,30 | holz, metall, plastik |
| <img src="previews/kabel_boden.png" width="128" alt="Kabel (2 m)"> | **Kabel (2 m)**<br>`kabel_boden` | 664 / 2500 | 1,020 × 0,445 × 0,022 | metall, plastik |
| <img src="previews/gardine.png" width="128" alt="Gardine (Store)"> | **Gardine (Store)**<br>`gardine` | 1568 / 2500 | 1,400 × 0,053 × 2,300 | stoff |

### Kram: Dein Zimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/kleidung_haufen.png" width="128" alt="Kleiderhaufen"> | **Kleiderhaufen**<br>`kleidung_haufen` | 418 / 2500 | 0,53 × 0,33 × 0,18 | stoff |
| <img src="previews/ball.png" width="128" alt="Fußball"> | **Fußball**<br>`ball` | 528 / 600 | 0,22 × 0,22 × 0,22 | leder |
| <img src="previews/kopfhoerer.png" width="128" alt="Kopfhörer"> | **Kopfhörer**<br>`kopfhoerer` | 532 / 600 | 0,216 × 0,154 × 0,091 | leder, metall, plastik |
| <img src="previews/lichterkette.png" width="128" alt="Lichterkette (2 m)"> | **Lichterkette (2 m)**<br>`lichterkette` | 1528 / 2500 | 2,001 × 0,022 × 0,177 | leuchtend, plastik |
| <img src="previews/getraenkedose.png" width="128" alt="Getränkedose"> | **Getränkedose**<br>`getraenkedose` | 324 / 600 | 0,066 × 0,066 × 0,115 | lack, metall |
| <img src="previews/chipstuete.png" width="128" alt="Chipstüte"> | **Chipstüte**<br>`chipstuete` | 234 / 600 | 0,186 × 0,258 × 0,060 | plastik, schild |
| <img src="previews/spielzeugkiste.png" width="128" alt="Spielzeugkiste"> | **Spielzeugkiste**<br>`spielzeugkiste` | 530 / 2500 | 0,50 × 0,35 × 0,34 | holz, lack, plastik |
| <img src="previews/schulbuecher.png" width="128" alt="Schulbücher"> | **Schulbücher**<br>`schulbuecher` | 184 / 600 | 0,270 × 0,226 × 0,095 | papier |
| <img src="previews/turnschuhe.png" width="128" alt="Turnschuhe (Paar)"> | **Turnschuhe (Paar)**<br>`turnschuhe` | 540 / 600 | 0,26 × 0,28 × 0,11 | gummi, stoff |
| <img src="previews/kissen_bett.png" width="128" alt="Kopfkissen"> | **Kopfkissen**<br>`kissen_bett` | 124 / 2500 | 0,62 × 0,42 × 0,10 | stoff |

### Kram: Schlafzimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/waeschekorb.png" width="128" alt="Wäschekorb"> | **Wäschekorb**<br>`waeschekorb` | 536 / 2500 | 0,43 × 0,34 × 0,52 | plastik, stoff |
| <img src="previews/bademantel.png" width="128" alt="Bademantel (hängend)"> | **Bademantel (hängend)**<br>`bademantel` | 463 / 2500 | 0,73 × 0,15 × 1,10 | stoff |
| <img src="previews/buch_offen.png" width="128" alt="Offenes Buch"> | **Offenes Buch**<br>`buch_offen` | 28 / 600 | 0,300 × 0,200 × 0,034 | papier, stoff |
| <img src="previews/brille.png" width="128" alt="Brille"> | **Brille**<br>`brille` | 272 / 600 | 0,124 × 0,077 × 0,018 | glas, metall, plastik |

### Kram: Bad und Gäste-WC

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/zahnputzbecher.png" width="128" alt="Zahnputzbecher"> | **Zahnputzbecher**<br>`zahnputzbecher` | 328 / 600 | 0,079 × 0,078 × 0,195 | keramik, plastik |
| <img src="previews/seifenspender.png" width="128" alt="Seifenspender"> | **Seifenspender**<br>`seifenspender` | 306 / 600 | 0,066 × 0,068 × 0,174 | chrom, keramik, plastik |
| <img src="previews/shampoo.png" width="128" alt="Shampoo (3 Flaschen)"> | **Shampoo (3 Flaschen)**<br>`shampoo` | 474 / 600 | 0,210 × 0,043 × 0,221 | plastik, schild |
| <img src="previews/klopapierhalter.png" width="128" alt="Klopapierhalter"> | **Klopapierhalter**<br>`klopapierhalter` | 352 / 600 | 0,15 × 0,13 × 0,17 | chrom, papier |
| <img src="previews/badematte.png" width="128" alt="Badematte"> | **Badematte**<br>`badematte` | 196 / 2500 | 0,800 × 0,500 × 0,015 | teppich |
| <img src="previews/handtuch_gefaltet.png" width="128" alt="Handtuch (gefaltet)"> | **Handtuch (gefaltet)**<br>`handtuch_gefaltet` | 76 / 600 | 0,300 × 0,259 × 0,098 | stoff |

### Kram: Arbeitszimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/drucker.png" width="128" alt="Drucker"> | **Drucker**<br>`drucker` | 298 / 2500 | 0,42 × 0,41 × 0,28 | papier, plastik |
| <img src="previews/laptop.png" width="128" alt="Laptop (aufgeklappt)"> | **Laptop (aufgeklappt)**<br>`laptop` | 392 / 600 | 0,33 × 0,27 × 0,23 | leuchtend, metall, plastik |
| <img src="previews/ordner_reihe.png" width="128" alt="Ordner (5)"> | **Ordner (5)**<br>`ordner_reihe` | 380 / 2500 | 0,40 × 0,29 × 0,33 | papier, plastik, schild |
| <img src="previews/papierstapel.png" width="128" alt="Papierstapel"> | **Papierstapel**<br>`papierstapel` | 86 / 600 | 0,225 × 0,315 × 0,050 | metall, papier, schild |
| <img src="previews/schreibtischlampe.png" width="128" alt="Schreibtischlampe"> | **Schreibtischlampe**<br>`schreibtischlampe` | 740 / 2500 | 0,15 × 0,36 × 0,41 | leuchtend, metall |
| <img src="previews/stiftebecher.png" width="128" alt="Stiftebecher"> | **Stiftebecher**<br>`stiftebecher` | 364 / 600 | 0,072 × 0,072 × 0,177 | holz, metall, plastik |

### Kram: Keller

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/werkzeugwand.png" width="128" alt="Werkzeugwand"> | **Werkzeugwand**<br>`werkzeugwand` | 918 / 2500 | 1,000 × 0,065 × 0,600 | holz, metall, plastik |
| <img src="previews/farbeimer.png" width="128" alt="Farbeimer"> | **Farbeimer**<br>`farbeimer` | 418 / 2500 | 0,30 × 0,30 × 0,35 | lack, metall, plastik, schild |
| <img src="previews/klappleiter.png" width="128" alt="Klappleiter"> | **Klappleiter**<br>`klappleiter` | 716 / 2500 | 0,46 × 0,72 × 1,22 | gummi, metall, plastik |
| <img src="previews/waeschestaender.png" width="128" alt="Wäscheständer"> | **Wäscheständer**<br>`waeschestaender` | 944 / 2500 | 1,10 × 0,52 × 0,89 | lack, stoff |
| <img src="previews/eimer_mopp.png" width="128" alt="Eimer mit Mopp"> | **Eimer mit Mopp**<br>`eimer_mopp` | 530 / 2500 | 0,35 × 0,27 × 1,20 | glas, metall, plastik, stoff |
| <img src="previews/staubsauger.png" width="128" alt="Staubsauger"> | **Staubsauger**<br>`staubsauger` | 464 / 2500 | 0,34 × 0,49 × 0,85 | metall, plastik |
| <img src="previews/getraenkekiste.png" width="128" alt="Getränkekiste"> | **Getränkekiste**<br>`getraenkekiste` | 1372 / 2500 | 0,40 × 0,30 × 0,29 | glas, metall, plastik |
| <img src="previews/einmachglaeser.png" width="128" alt="Einmachgläser"> | **Einmachgläser**<br>`einmachglaeser` | 552 / 600 | 0,298 × 0,092 × 0,179 | glas, gummi, metall, pflanze |
| <img src="previews/konserven.png" width="128" alt="Konserven"> | **Konserven**<br>`konserven` | 432 / 600 | 0,172 × 0,072 × 0,209 | metall, papier |
| <img src="previews/kartoffelsack.png" width="128" alt="Kartoffelsack"> | **Kartoffelsack**<br>`kartoffelsack` | 444 / 2500 | 0,48 × 0,32 × 0,45 | pflanze, stoff |
| <img src="previews/stromzaehler.png" width="128" alt="Stromzähler"> | **Stromzähler**<br>`stromzaehler` | 142 / 2500 | 0,30 × 0,16 × 0,45 | glas, metall, plastik, schild |

### Kram: Dachboden

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/schaukelpferd.png" width="128" alt="Schaukelpferd"> | **Schaukelpferd**<br>`schaukelpferd` | 886 / 2500 | 0,34 × 0,85 × 0,73 | holz, leder, stoff |
| <img src="previews/kisten_stapel.png" width="128" alt="Kistenstapel"> | **Kistenstapel**<br>`kisten_stapel` | 156 / 2500 | 0,61 × 0,46 × 0,80 | papier, plastik, schild |
| <img src="previews/stehlampe_alt.png" width="128" alt="Alte Stehlampe (ohne Schirm)"> | **Alte Stehlampe (ohne Schirm)**<br>`stehlampe_alt` | 1200 / 2500 | 0,33 × 0,33 × 1,66 | leuchtend, metall, plastik |
| <img src="previews/bilderrahmen_alt.png" width="128" alt="Alter Bilderrahmen (angelehnt)"> | **Alter Bilderrahmen (angelehnt)**<br>`bilderrahmen_alt` | 84 / 2500 | 0,60 × 0,20 × 0,79 | holz, metall, schild |

### Außen

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/auto_kombi.png" width="128" alt="Kombi"> | **Kombi**<br>`auto_kombi` | 1894 / 2500 | 2,04 × 4,76 × 1,48<br>(B mit Außenspiegeln, Karosserie 1,80) | glas, gummi, lack, leuchtend, metall, plastik, schild |
| <img src="previews/auto_klein.png" width="128" alt="Kleinwagen"> | **Kleinwagen**<br>`auto_klein` | 1942 / 2500 | 1,94 × 3,86 × 1,48<br>(B mit Außenspiegeln, Karosserie 1,70) | glas, gummi, lack, leuchtend, metall, plastik, schild |
| <img src="previews/nachbarhaus_1.png" width="128" alt="Nachbarhaus (traufständig)"> | **Nachbarhaus (traufständig)**<br>`nachbarhaus_1` | 2262 / 4000 | 10,00 × 9,57 × 6,00<br>(H 6,0 statt 8 wegen der Formatgrenze 6000 mm) | beton, glas, lack, leuchtend, metall |
| <img src="previews/nachbarhaus_2.png" width="128" alt="Nachbarhaus (giebelständig)"> | **Nachbarhaus (giebelständig)**<br>`nachbarhaus_2` | 2262 / 4000 | 10,15 × 9,50 × 6,00<br>(H 6,0 statt 8 wegen der Formatgrenze 6000 mm) | beton, glas, lack, leuchtend, metall |
| <img src="previews/strassenlaterne.png" width="128" alt="Straßenlaterne"> | **Straßenlaterne**<br>`strassenlaterne` | 604 / 2500 | 0,49 × 0,49 × 5,50 | leuchtend, metall |
| <img src="previews/bordstein.png" width="128" alt="Bordstein"> | **Bordstein**<br>`bordstein` | 16 / 2500 | 1,00 × 0,15 × 0,30 | beton |
| <img src="previews/gully.png" width="128" alt="Gully"> | **Gully**<br>`gully` | 222 / 2500 | 0,500 × 0,500 × 0,060 | metall, plastik |
| <img src="previews/verkehrsschild.png" width="128" alt="Verkehrsschild Tempo-30-Zone"> | **Verkehrsschild Tempo-30-Zone**<br>`verkehrsschild` | 266 / 2500 | 0,420 × 0,076 × 2,600 | metall, schild |
| <img src="previews/gartenhaus.png" width="128" alt="Gartenhaus"> | **Gartenhaus**<br>`gartenhaus` | 622 / 2500 | 2,52 × 2,16 × 2,18 | glas, gummi, holz, metall |
| <img src="previews/blumenkuebel.png" width="128" alt="Blumenkübel (vertrocknet)"> | **Blumenkübel (vertrocknet)**<br>`blumenkuebel` | 714 / 2500 | 0,54 × 0,54 × 0,78 | beton, pflanze |
| <img src="previews/gartenschlauch.png" width="128" alt="Schlauchwagen"> | **Schlauchwagen**<br>`gartenschlauch` | 1700 / 2500 | 0,58 × 0,50 × 0,87 | gummi, plastik |
| <img src="previews/tanne.png" width="128" alt="Tanne"> | **Tanne**<br>`tanne` | 656 / 2500 | 2,88 × 3,07 × 6,00 | holz, pflanze |
| <img src="previews/laubbaum_kahl.png" width="128" alt="Laubbaum im Winter"> | **Laubbaum im Winter**<br>`laubbaum_kahl` | 886 / 2500 | 5,00 × 5,00 × 5,98<br>(H 6,0 statt 7 wegen der Formatgrenze 6000 mm) | holz |
<!-- /MODELLE -->

## Skripte

Alle Skripte liegen in `scripts/` und laufen in Blender 5.2 (die Prüfung auch ohne Blender):

| Skript | Aufgabe |
|---|---|
| `spez.py` | Vorgaben pro Modell: Name, Art, Größe, Höhe, Dreieck-Grenze, Leuchtstärken, Datei |
| `bau.py` | Bau-Bibliothek (Kästen mit automatischer Fase, Profile, Drehkörper, Polster, Höhenfelder, UVs, Farben, gewichtete Normalen, Vorschau-Materialien mit Texturen) |
| `modelle_*.py` | ein Bauplan pro Modell, nach Räumen |
| `build_models.py` | baut die Modelle in Blender neu (`build_models.bauen()` oder einzelne ids) |
| `ao_backen.py` | backt AO in die Ecken (Cycles, 64 Samples, 0,3 m bzw. 0,05 m bei kleinen Dingen) |
| `export_models.py` | schreibt `models/<id>.json`, `models*.json`, `andockpunkte.json` und die Vorschaubilder |
| `ablauf.py` | alles in einem Lauf: bauen → AO backen → exportieren → (Vorschauen) → speichern |
| `check_models.py` | prüft die Modelle gegen `spez.py`: Format, Materialien, Dreiecke, Maße, Lage, Glasflächen |
| `pruefbilder.py` | Kontrollbilder beim Bauen (Nachbau aus models.json, Rückansicht, Türen im Rahmen) |
| `readme.py` | schreibt die Modellliste und die Andockpunkte in diese README |
| `quellen.py` | lädt die CC0-Scans für die Texturen nach `_roh/` (ohne Blender) |
| `texturen_bauen.py`, `texturen_material.py` | bauen die Raum- und Material-Texturen (ohne Blender, Pillow + numpy) |

```
blender -b blender/sturmfrei_modelle.blend --python scripts/ablauf.py -- --vorschau --speichern
python scripts/readme.py
python pruefen.py
```
