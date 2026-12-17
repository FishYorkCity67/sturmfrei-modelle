# Änderungen

Neueste Einträge oben. Jeder Punkt bezieht sich auf den Auftrag „Sturmfrei – realistischer Look“.

## 2026-12-17 – Punkt 3 (Nacharbeit): Schränke, Regale, Geländer, Lampen

Zwölf Modelle einzeln überarbeitet. Größe, Ursprung, Ausrichtung und Andockpunkte bleiben, `python pruefen.py`
meldet OK. Zusammen jetzt **207 Modelle, 124.561 Dreiecke**; `models.json` 1,86 MB, `models_zimmer.json` 2,03 MB.

| id | Dreiecke vorher → jetzt | was neu ist |
|---|---:|---|
| `kleiderschrank` | 826 → 2.939 | Kleidung mit Kragen, schrägen Schultern, runden Kanten und leicht gewelltem Saum (Hemden, Mäntel, eine Hose über dem Hosensteg); Drahthaken um die Stange; zwei leere Holzbügel; runde Stangenhalter; oben gefaltete Pullover, zwei Jeans und eine Stoffbox. Unten bleibt der Schrank frei. |
| `kleiderschrank_tuer` | 148 → 268 | zwei Topfscharniere auf der Rückseite (2 mm flach, Tiefe jetzt 0,049 statt 0,047) |
| `spiegelschrank` | 66 → 470 | zwei Spiegeltüren mit 4 mm Glas und gefaster, grünlicher Glaskante; unten eine offene Ablage mit Cremetiegel und Flakon; LED-Leiste unter dem Zwischenboden |
| `sicherungskasten` | 740 → 1.072 | Reiheneinbaugeräte je 17,5 mm: Hauptschalter (3 Pole), FI-Schutzschalter mit Prüftaste, 15 Leitungsschutzschalter (drei ausgelöst), Blindabdeckungen, dunkle Fuge im Ausschnitt, Aufdrucke, vier Schnellverschlüsse an der Abdeckung |
| `regal_kind` | 944 → 1.836 | Teddy mit Schnauze, Nase, Augen, Ohren (innen hell), Armen und ausgestreckten Beinen mit Sohlen; Globus mit 23,5° geneigter Achse und halbem Meridian |
| `kellerregal` | 1.520 → 2.460 | Böden aus gekantetem Blech (von unten hohl, mit Rücklauf), Schrauben an den Pfosten, Kunststofffüße. Breite 1,206 m statt 1,20 m (Schraubenköpfe). |
| `gelaender_gerade`, `gelaender_treppe` | 216 → 246 | Handlauf mit Griffkehle und runder Oberseite auf einem Obergurt, Untergurt oben gefast, Stäbe 22 mm; anreihbar wie vorher, Handlauf-Oberkante unverändert |
| `kellerlampe` | 216 → 1.504 | runde Glühbirne (Ø 60 mm) mit E27-Gewindesockel, Fassung mit Rillen und Zugentlastung, runde Deckendose mit Kabeltülle |
| `nachttischlampe` | 370 → 1.276 | gewölbter Keramikfuß, Fassung mit Drehschalter, Birne, Schirmträger mit Knauf, Schirm mit 32 Segmenten und Messingrändern |
| `stehlampe` | 850 → 1.696 | Fuß mit Hals, Fassung und Drehschalter neu, birnenförmige Birne, Schirm mit 32 Segmenten und Messingrändern |
| `deckenlampe` | 352 → 352 | Ring jetzt `lack` statt `metall` (sauber weiß statt gebürstet) |

**Für das Spiel:** `spiegelschrank` hat jetzt ein Teil `leuchtend` (emit 0, die LED-Leiste). Es kann wie die
Lampen eingeschaltet werden; bleibt es aus, ist es eine weiße Leiste. `spez.py` ist angepasst.

Nicht einzeln verändert, weil schon ausreichend detailliert: `kommode`, `kommode_flur`, `nachttisch`, `tv_board`,
`haengeschrank`, `buecherregal`, `schuhregal`, `aussenlampe`, `schreibtischlampe`, `stehlampe_alt`.

## 2026-12-17 – Punkt 6: Schmutz-Aufkleber (Decals)

Neue Dateien `texturen/decals.png` (1024 × 1024, RGBA, 4 × 4 Felder à 256 px, 0,45 MB) und
`texturen/decals.json`, gebaut von `scripts/decals_bauen.py` (alles per Formel, keine fremden Quellen).
`python pruefen.py` meldet OK. Jedes Feld läuft zum Rand hin ganz durchsichtig aus; Farben sind gerade
(nicht vormultipliziert) gespeichert. Bild oben = oben an der Wand. Spalte und Zeile zählen ab oben links.

| name | Feld (Spalte, Zeile) | Größe (m) | wofür |
|---|---|---|---|
| `wasserfleck` | 0, 0 | 0,8 × 0,8 | Decke: Wasserfleck mit Trockenrändern |
| `schmutz_wand` | 1, 0 | 1,0 × 0,25 | unten an der Wand, über der Sockelleiste |
| `kratzer` | 2, 0 | 0,4 × 0,3 | Wand oder Möbelkante |
| `fingerspuren` | 3, 0 | 0,25 × 0,25 | um den Lichtschalter (Mitte frei für den Schalter) |
| `bildabdruck` | 0, 1 | 0,45 × 0,55 | heller Fleck eines abgehängten Bildes, mit Nagelloch |
| `spinnweben` | 1, 1 | 0,4 × 0,4 | Raumecke oben links (Netz geht von der Feldecke oben links aus) |
| `rostspur` | 2, 1 | 0,2 × 0,6 | unter Rohren, Schrauben, Geländern |
| `kinderzeichnung` | 3, 1 | 0,4 × 0,4 | Wachsmalstift an der Wand (Haus, Sonne, Baum) |
| `schimmel` | 0, 2 | 0,5 × 0,5 | Kellerecke |
| `wasserlauf` | 1, 2 | 0,3 × 0,6 | Laufspuren unter der Fensterbank |
| `schuhabrieb` | 2, 2 | 0,5 × 0,15 | schwarze Streifen am Sockel |
| `kaffeefleck` | 3, 2 | 0,15 × 0,15 | Tisch oder Boden |
| `fussspuren_nass` | 0, 3 | 0,3 × 0,6 | nasse Fußspuren auf Fliesen (Bad, Flur) |
| `staub` | 1, 3 | 0,6 × 0,6 | Staub in Ecken und unter Möbeln |
| `klebereste` | 2, 3 | 0,2 × 0,2 | Tesafilm-Reste (Poster abgenommen) |
| `riss_putz` | 3, 3 | 0,5 × 0,5 | Riss im Putz |

**Damit ist der Auftrag (Punkte 1–6) erledigt.**

## 2026-12-17 – Punkt 5: außen (13 Modelle)

Neue Datei **`models_aussen.json`** (13 Modelle, 14.046 Dreiecke, 0,80 MB). `python pruefen.py` meldet OK.
Zusammen jetzt **207 Modelle, 116.660 Dreiecke**. Alle mit Ursprung unten in der Mitte, Vorderseite −Y.

| id | Größe X × Y × Z (m) | Dreiecke | was |
|---|---|---:|---|
| `auto_kombi` | 2,04 × 4,76 × 1,48 | 1.894 | Kombi ohne Marke, Front nach −Y, Lack nass glänzend (rau 0,2) |
| `auto_klein` | 1,94 × 3,86 × 1,48 | 1.942 | Kleinwagen ohne Marke |
| `nachbarhaus_1` | 10,0 × 9,6 × 6,0 | 3.070 | traufständig, heller Putz, dunkles Dach, grüne Haustür |
| `nachbarhaus_2` | 10,1 × 9,6 × 6,0 | 3.084 | giebelständig, beiger Putz, braunes Dach |
| `strassenlaterne` | 0,49 × 0,49 × 5,50 | 604 | Aufsatzleuchte auf konischem Mast |
| `bordstein` | 1,00 × 0,15 × 0,30 | 16 | Hochbord, Fase zur Straße (−Y) |
| `gully` | 0,50 × 0,50 × 0,06 | 222 | Gussrost mit dunklem Schacht |
| `verkehrsschild` | 0,42 × 0,08 × 2,60 | 266 | Tempo-30-Zone, Schild 42 × 60 cm |
| `gartenhaus` | 2,52 × 2,16 × 2,18 | 622 | Bretterhaus, Dachpappe, Tür mit Z-Strebe, Seitenfenster |
| `blumenkuebel` | 0,54 × 0,54 × 0,78 | 714 | Betonkübel, vertrocknete Pflanze, Laub |
| `gartenschlauch` | 0,58 × 0,50 × 0,87 | 1.700 | Schlauchwagen mit aufgewickeltem Schlauch |
| `tanne` | 2,88 × 3,07 × 6,00 | 656 | acht Astetagen |
| `laubbaum_kahl` | 5,00 × 5,00 × 5,98 | 886 | Stamm, sechs Hauptäste, Seitenäste, Zweige |

**Lichter**

- Autos: Scheinwerfer (`#e8e6df`) und Rückleuchten (`#7a1d18`) sind `leuchtend` mit **emit 0** – zum Einschalten
  hochsetzen. Kennzeichen vorn und hinten sind `schild` (UV 0–1, 52 × 11 cm) – Schrift legt das Spiel auf.
- Nachbarhäuser: einzelne Fenster und die Türlampe sind `leuchtend` mit **emit 1,2** in warmem Licht (`#e9c48a`),
  die übrigen Fenster dunkles `glas`. Einige Rollläden sind halb oder ganz unten.
- Straßenlaterne: Leuchtenglas `leuchtend` mit **emit 2,0** (an).
- Verkehrsschild: Vorderseite `schild` (UV 0–1) – das Tempo-30-Zone-Bild legt das Spiel auf.

**Abweichungen von der Vorgabe (bitte beachten)**

- **Höhe der Häuser 6,0 m statt etwa 8 m und Laubbaum 6,0 m statt 7 m:** Das Format erlaubt für jede Koordinate
  höchstens ±6000 mm (Ursprung unten). Darum sind die Nachbarhäuser anderthalbgeschossig (Obergeschoss-Fenster in
  den Giebeln, First 6,0 m) und der Baum 6 m hoch. Wer sie größer will, kann sie im Spiel einheitlich skalieren
  (Haus × 1,3 ergibt 7,8 m, Baum × 1,17 ergibt 7 m).
- **Autos:** Länge entlang Y (Front −Y). Die Breite in der Liste ist mit Außenspiegeln; die Karosserie selbst ist
  1,80 m (Kombi) bzw. 1,70 m (Kleinwagen) breit, Länge 4,70 bzw. 3,80 m (mit Stoßfängern und Kennzeichen 4,76 bzw.
  3,86 m), Höhe 1,48 m.
- Das Walmdach für `nachbarhaus_2` ist durch ein Satteldach mit Giebel zur Straße ersetzt (ein Walmdach hätte
  bei 6 m Höhe keinen Platz für das Obergeschoss gelassen).
- Rauheit nass: Autolack 0,2, Dächer 0,3, Dachpappe 0,5, Laternenmast 0,35.

## 2026-12-17 – Punkt 4: neue Bauteile und Kram (79 Modelle)

`python pruefen.py` meldet OK. Zusammen jetzt **194 Modelle, 102.614 Dreiecke**.

| Datei | Inhalt | Modelle | Dreiecke | Größe |
|---|---|---:|---:|---:|
| `models_bauteile.json` | Bauteile zum Aufreihen | 11 | 1.258 | 0,06 MB |
| `models_kram.json` | Kram für alle Räume | 68 | 32.427 | 1,57 MB |

Alle neuen Modelle haben AO, gefaste Kanten, Material-Rauheit wie oben und sehen auch ohne Texturen gut aus.
Bilder: `previews/<id>.png`, Liste mit Größen in der README.

**Lage (wichtig für den Einbau)**

- **Bauteile:** Ursprung unten in der Mitte der Wandseite, Wand bei Y = 0, Vorderseite −Y, Länge entlang X
  (−0,5 … +0,5 m, Fensterbänke −0,7 … +0,7). Zum Strecken nur X skalieren. Profile sind entlang X gezogen, die
  UVs laufen in Metern; beim Strecken also u mitskalieren oder die Kachelung anpassen.
  Ausnahme **`deckenleiste`**: Ursprung **oben** (Z = 0 an der Decke), das Profil hängt bis Z −0,08.
- **Kram:** Ursprung unten in der Mitte. Was an der Wand hängt oder lehnt (`regenschirm`, `geschirrtuch`,
  `gewuerzregal`, `wandkalender`, `gardine`, `bademantel`, `klopapierhalter`, `werkzeugwand`, `stromzaehler`,
  `bilderrahmen_alt`), liegt mit der Rückseite genau auf Y = 0 und steht bzw. hängt ab Z = 0 – das Spiel setzt
  es auf die passende Höhe (Bademantel: Schlaufe oben bei Z 1,10 an einen Haken; Geschirrtuch: Falz oben bei
  Z 0,40 über einen Griff, dessen Vorderkante etwa 2 cm vor der Front liegt).
- **`lichterkette`**: Ursprung am **linken Ende oben**; das Kabel läuft entlang +X bis X 2,00 und hängt in der
  Mitte 15 cm durch (Z 0 … −0,18). 20 Birnen sind `leuchtend` mit emit 1,5.
- **`laptop`**: Bildschirm `leuchtend` emit 1,2 (UV 0–1). **`schreibtischlampe`**, **`stehlampe_alt`**: Birne
  `leuchtend` emit 0 (zum Einschalten hochsetzen).

**Neue ids**

| Gruppe | ids |
|---|---|
| Bauteile | `sockelleiste`, `sockelleiste_holz`, `sockelleiste_fliese`, `deckenleiste`, `fensterbank_innen`, `fensterbank_aussen`, `treppenstufe_holz`, `treppenstufe_beton`, `handlauf`, `heizungsrohr`, `rohr_keller` |
| Flur | `schuhe_sneaker`, `schuhe_stiefel`, `hausschuhe`, `regenschirm`, `post_stapel` |
| Küche | `obstschale`, `kaffeemaschine`, `kuechenrolle`, `geschirrtuch`, `spuelmittel`, `schneidebrett`, `tasse`, `gewuerzregal`, `wandkalender`, `kraeutertopf`, `geschirr_spuele`, `brotkasten` |
| Wohnzimmer | `kissen_sofa`, `decke_gefaltet`, `zeitschriften`, `vase_blumen`, `fotorahmen_tisch`, `spielkonsole`, `controller`, `lautsprecher`, `kabel_boden`, `gardine` |
| Dein Zimmer | `kleidung_haufen`, `ball`, `kopfhoerer`, `lichterkette`, `getraenkedose`, `chipstuete`, `spielzeugkiste`, `schulbuecher`, `turnschuhe`, `kissen_bett` |
| Schlafzimmer | `waeschekorb`, `bademantel`, `buch_offen`, `brille` |
| Bad und Gäste-WC | `zahnputzbecher`, `seifenspender`, `shampoo`, `klopapierhalter`, `badematte`, `handtuch_gefaltet` |
| Arbeitszimmer | `drucker`, `laptop`, `ordner_reihe`, `papierstapel`, `schreibtischlampe`, `stiftebecher` |
| Keller | `werkzeugwand`, `farbeimer`, `klappleiter`, `waeschestaender`, `eimer_mopp`, `staubsauger`, `getraenkekiste`, `einmachglaeser`, `konserven`, `kartoffelsack`, `stromzaehler` |
| Dachboden | `schaukelpferd`, `kisten_stapel`, `stehlampe_alt`, `bilderrahmen_alt` |

**Bilder und Schrift, die das Spiel auflegen kann (`schild`, UV 0–1):** Adressfenster (`post_stapel`),
Etiketten (`spuelmittel`, `shampoo`, `farbeimer`, `ordner_reihe`, `chipstuete`, `kisten_stapel`), Kalenderbild
(`wandkalender`, das Kalendarium darunter ist `papier` mit Linien), Foto (`fotorahmen_tisch`), Zeitschriften-Titel
(`zeitschriften`), bedrucktes Blatt (`papierstapel`), Zählerschild (`stromzaehler`), Ölbild (`bilderrahmen_alt`).

**Dreieck-Grenzen:** Kleine Dinge (größte Abmessung bis 0,35 m) höchstens 600, alles andere 2.500 – `pruefen.py`
erkennt das an der Größe.

## 2026-12-17 – Punkt 3 (erster Stand): alle 115 Modelle überarbeitet

`python pruefen.py` meldet OK. Alle 115 alten ids sind da, keine umbenannt, Maße innerhalb von 1 cm (kleine
Sachen 3 mm) von `masse_vorher.json`, Ursprung, Ausrichtung und Andockpunkte unverändert.
Zusammen **68.929 Dreiecke** (vorher 46.463).

**Wichtig: zweite Modell-Datei.** Mit AO und mehr Details wäre `models.json` über 3 MB gekommen. Darum stehen die
alten Modelle jetzt in zwei Dateien – gleiche ids, gleiches Format, das Spiel muss beide laden:

| Datei | Räume | Modelle | Dreiecke | Größe |
|---|---|---:|---:|---:|
| `models.json` | Türen/Fenster/Licht, Küche, Küchenkram, Aufheben, Lebewesen, Flur, Bad, Schlafzimmer | 71 | 35.975 | 1,77 MB |
| `models_zimmer.json` | Kinderzimmer, Wohnzimmer, Keller, Dachboden, Draußen | 44 | 32.954 | 1,72 MB |

Nach `models_zimmer.json` umgezogen: `bett_kind`, `nachttisch`, `nachttischlampe`, `wecker`, `schreibtisch`,
`schreibtischstuhl`, `monitor`, `tastatur`, `maus`, `pc_tower`, `kleiderschrank`, `kleiderschrank_tuer`, `regal_kind`,
`poster`, `teppich_rund`, `rucksack`, `sofa`, `sessel`, `couchtisch`, `tv_board`, `fernseher`, `fernbedienung`,
`buecherregal`, `stehlampe`, `zimmerpflanze`, `teppich_gross`, `waschmaschine`, `kellerregal`, `heizkessel`,
`werkbank`, `karton`, `fahrrad`, `dachbodenleiter`, `alter_koffer`, `schaukelstuhl`, `laken_moebel`, `muelltonne`,
`gartenstuhl`, `gartentisch`, `aussenlampe`, `briefkasten`, `gartenzaun_stueck`, `hecke_stueck`, `baum`.

**Neu in jedem Teil**

- `ao`: gebackenes AO, eine Zahl 0–255 pro Ecke (255 = volles Licht). Gebacken mit Cycles, Typ AO, 64 Samples,
  Abstand 0,3 m (Modelle bis 0,35 m Größe: 0,05 m), jedes Modell allein, alle Teile zusammen. Weil die Bausteine
  eines Modells als getrennte Flächen aneinanderliegen, wird eine verschweißte Kopie gebacken und das Ergebnis über
  die Position auf die Ecken übertragen (sonst gäbe es falsche Nullen an jeder Naht). Ecken, die im Inneren eines
  anderen Teils liegen, haben ehrlich 0 – sie sind unsichtbar. Leuchtende Teile mit emit > 0 haben kein `ao`.
  Gedacht ist: nur das Umgebungslicht (Ambient) mit `ao / 255` multiplizieren, nicht das Licht der Taschenlampe.
- `rau`: nur, wo die Rauheit vom Standard des Materials abweicht (z. B. Türlack 0,4, Fenstergriff 0,3, Edelstahl-
  griffe 0,25, Arbeitsplatte 0,35, Koffer-Leder 0,6, Pappe 0,85).
- bis zu 8 Teile pro Modell; `emit` bis 3 (benutzt wird weiterhin höchstens 2).

**Für alle Modelle (Bau-Bibliothek)**

- **Fasen:** jeder Kasten bekommt automatisch eine Fase (12 % der kleinsten Kante, 1–5 mm, ganze Millimeter),
  außer an Seiten, die an der Wand oder in einem anderen Teil liegen.
- **Glatte Normalen:** harte Teile werden weich schattiert, Kanten über 50° bleiben scharf; dazu flächengewichtete
  Normalen: große Flächen bleiben eben, die Fasen dazwischen verlaufen weich und fangen das Licht wie runde Kanten.
- **Mehr Segmente** für Rundes (etwa das 1,5-Fache, durch 4 teilbar), kleine Teile gezielt sparsam.
- **Ruhige, echte Farben:** Sättigung über 50 % gedämpft, Weiß höchstens `#e0ddd6` (Helligkeit), Schwarz nicht unter
  `#1e1e1e`; Palette neu abgestimmt (z. B. Senf, Terrakotta, Orange, Rot deutlich gedeckter).
- Jedes Modell sieht auch ohne Texturen gut aus (Modus „Schnell“): Fasen, Normalen, Farben und AO tragen allein.

**Neue Materialien vergeben**

| mat | Modelle |
|---|---|
| `spiegel` | `standspiegel`, `spiegelschrank` |
| `stein` | `fenster`, `fenster_klein` (Fensterbank), `kuechenzeile` (Arbeitsplatte, Wandabschluss) |
| `leder` | `sessel`, `alter_koffer`, `schuhregal` (Lederschuhe) |
| `gummi` | `fenster`, `fenster_klein`, `tuer_zarge`, `haustuer_zarge`, `kuehlschrank_tuer` (Dichtungen), `fahrrad` (Reifen), `muelltonne` (Räder), `dachbodenleiter` (Fußkappen), `fussmatte` (Rand), `taschenlampe` (Griff) |
| `papier` | `zettel` (Rückseite), `karton`, `kellerregal` (Kartons), `couchtisch` (Zeitschriften), `bilderrahmen` (Passepartout) |
| `teppich` | `teppich_gross`, `teppich_rund`, `fussmatte` |

Außerdem: weiße Türen und Zargen, Heizkörper und Herd sind jetzt `lack` (vorher `holz` bzw. `metall`),
Griffe aus Edelstahl `metall` statt `chrom`.

**Einzeln überarbeitet**

- `zimmertuer_blatt`: Stiltür mit zwei vertieften Füllungen und abgeschrägten Profilleisten auf beiden Seiten,
  runde Rosetten, Drücker mit flach-ovalem Querschnitt, Schlüsselrosette mit Bartschlüsselloch, Bänder mit Kappen.
- `tuer_zarge`, `haustuer_zarge`: Bekleidung vorn und hinten (1,2 cm, gerundete Außenkante, Schattenfuge zum
  Futter), Anschlag mit Gummidichtung.
- `hintertuer_blatt`, `haustuer_blatt`: neue Drücker, Edelstahl; Haustür außen mit drei Zierleisten.
- `fenster`, `fenster_klein`: Blendrahmen mit Stufe und gerundeten Kanten, Flügel mit gerundetem Profil und
  Schattennut, Glasleiste mit Schräge, Gummidichtung zum Glas, neuer Griff (Rosette, Hals, ovaler Hebel),
  Steinfensterbank mit gerundeter Vorderkante. Die Glasfläche ist unverändert exakt.
- `heizkoerper`: Kompaktheizkörper aus Lack mit Rinnenprofil alle 33 mm, Seitenblenden, Abdeckung mit 22
  Lüftungsschlitzen, Wandkonsolen, Thermostatventil mit Skalenring und geripptem Kopf, Rohranschlüsse in die Wand.
- `kuechenzeile`: Steinarbeitsplatte (4 cm, Oberkante 0,90, gerundete Vorderkante), Wandabschlussleiste,
  Edelstahlspüle als gerundetes Becken mit Rand und Ablauf, Abtropffläche mit Rippen, Fronten mit 3–4 mm Fugen
  vor dunklem Korpus, zurückgesetzte Sockelblende, Stangengriffe mit Haltern, Einhebel-Mischbatterie, Schwamm.
- `haengeschrank`, `herd`, `kuehlschrank_tuer`: Stangengriffe, Email-Lack, Knebel mit Griffmulde, Gummidichtung.
- `sofa`, `sessel`: Kedernähte an Sitz- und Rückenkissen, Sitzkissen unterschiedlich tief eingesessen, ruhige
  Zierkissen; Sessel aus Leder.
- `doppelbett`, `bett_kind`: zerknitterte Bettdecke (lange Falten und kleine Knitter, gewellter Saum),
  eingedrückte, leicht verdrehte Kopfkissen.
- `lichtschalter`: abgerundeter Rahmen mit Fase, leicht gekippte Wippe. `deckenlampe`, `teppich_rund`, `wanduhr`:
  feiner gerundet (24–48 Segmente).
- Farben gedämpft u. a. bei `esstisch` (Leinenläufer statt Terrakotta), `handtuchhalter`, `vorhang`, Zierkissen,
  Plaid, Kochzonen (`#4a2a22`, aus).

**Noch offen in Punkt 3:** weitere Einzelarbeit an Schränken, Regalen, Geländern, Lampen und dem Rest (bisher nur die
allgemeinen Verbesserungen oben). Erledigt im Eintrag „Punkt 3 (Nacharbeit)“ ganz oben.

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
