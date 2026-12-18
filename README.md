# Abfahrtsanzeige

Eine Abfahrtsanzeige für den Schreibtisch oder die Wand, im Stil von tramli. Ein ESP32-C6-Zero holt die nächsten Abfahrten einer Haltestelle von [transport.opendata.ch](https://transport.opendata.ch/docs.html) und zeigt sie auf einem 20×4-LCD an. Strom kommt über den USB-C-Anschluss des ESP.

![Gehäuse](gehaeuse/bilder/ansicht_iso.png)

## Inhalt

| Ordner | Inhalt |
|---|---|
| `firmware/abfahrtsanzeige/` | Arduino-Sketch (WLAN, API-Abfrage, Anzeige) |
| `gehaeuse/` | Gehäuse aus SolidCraft 0.66: `.sc` (SolidCraft), `.step`, `.3mf`, Skript `gehaeuse.py` |
| `gehaeuse/stl/` | `frontteil.stl` und `rueckteil.stl`, schon in Druckposition |

## Teile

- LCD 2004 in kompakter Bauform (HD44780-kompatibel, hier 2004CD1660Y, Platine 77 × 47 mm) mit PCF8574-I2C-Modul
- Waveshare ESP32-C6-Zero
- 1 Senkschraube M2 × 8 (ISO 7046 / DIN 965)
- USB-C-Kabel und Netzteil (5 V)

## Verdrahtung

Ohne Pegelwandler, SDA und SCL gehen direkt an den ESP:

```
Display GND → GND
Display VCC → 5V
Display SDA → GPIO 18
Display SCL → GPIO 19
```

Die Kabel werden direkt an das I2C-Modul gelötet. Für Dupont-Stecker hat das Gehäuse keinen Platz.

## Firmware

Bibliotheken: `LiquidCrystal_I2C` und `ArduinoJson` (Version 7). Board: «ESP32C6 Dev Module», für den Serial-Monitor «USB CDC On Boot» auf Enabled. Oben im Sketch WLAN, Haltestelle (`STATION`, URL-codiert), Pins und `LCD_ADDR` (0x27 oder 0x3F) anpassen.

## Gehäuse

![Seitenansicht](gehaeuse/bilder/ansicht_seite.png) ![Rückseite](gehaeuse/bilder/ansicht_hinten.png)

Profil im Stil von tramli mit flachen 38°-Fasen oben und unten an der Front. Die Anzeige steht um 15° nach hinten geneigt auf dem Tisch. Hinten stützt ein schmaler Keil (33,5 mm), der nur so breit ist, wie der ESP es braucht. Der USB-C-Stecker führt seitlich aus dem Keil und bleibt von vorne verdeckt. Von vorne gesehen liegt der USB-Anschluss links.

Aussenmasse 83 × 54,5 mm, Tiefe 31 mm plus Keil (gesamt 48 mm). Die untere Fase läuft bis auf die Standebene, so ist die ganze Unterseite eine glatte Fläche. Zwei Teile, beide ohne Stützmaterial druckbar:

| Teil | Druckseite | Inhalt |
|---|---|---|
| Frontteil | Sichtseite | Fenster 62 × 24 mm, vier Auflagen mit Zentrierstiften für die LCD-Platine, Tasche für die Einhängezunge, Schraubdom unten |
| Rückteil | Standfläche | Rückplatte, schräge Bodenwand und Keil in einem Teil; Einhängezunge oben, Lasche mit Senkbohrung unten, vier Klemmrippen, ESP-Halterung mit USB-C-Öffnung |

![Rückteil von innen](gehaeuse/bilder/rueckteil_innen.png)

**Display:** Die vier Löcher der LCD-Platine dienen nur noch zur Lage: Stifte Ø3,6 auf den Auflagen greifen hinein (Löcher Ø4 auf 70 × 40 mm). Geschraubt wird das Display nicht mehr. Beim Schliessen drücken vier Klemmrippen am Rückteil die Platine mit 0,2 mm Vorspannung gegen die Auflagen.

**Rückteil:** Oben greift eine Zunge über die ganze Breite in eine Nut unter der Deckwand. Das Rückteil wird dort eingehängt und nach unten zugeklappt. Unten sitzt eine Lasche bündig in einer Aussparung des Frontteils. Eine Senkschraube M2 × 8 von der Standfläche her hält sie fest und verhindert so das Aufklappen. Der Kopf liegt versenkt, nichts steht über die Standfläche hinaus.

![Schnitt durch die Schraube](gehaeuse/bilder/schnitt_schraube.png)

**ESP-Halterung:** Der ESP (Platine 23,7 × 18,2 mm ohne Buchse) steht im Keil senkrecht, Bauteilseite nach vorne, USB-C zur Seite. Hinter und unter der Platine bleiben 2,5 mm frei für überstehende Drahtenden. Auf der USB-Seite steckt das Platinenende in zwei C-förmigen Führungen an den Ecken (Schlitz 1,2 mm, ausserhalb der Lötpads). Auf der anderen Seite rastet ein Federarm mit Rastnase ein, ein Anschlag hinter der Platine hält den Abstand zur Rückwand. In der Mitte stützt ein waagrechter Steg die Platine von hinten, zwischen den Lötpads an den Rändern.

![ESP-Halterung](gehaeuse/bilder/esp_halterung.png) Die Öffnung für den Stecker ist ein Langloch 13 × 7 mm, das der Kontur der Buchse folgt (gleiche Mitte, gleiche Form, rundum 2 mm grösser), damit auch der Steckerkörper (nach USB-C-Norm höchstens 12,35 × 6,5 mm) durch die 2,5 mm dicke Wand bis an die Buchse reicht.

**Federarm:** 1,2 mm dick, 20,7 mm lang, am Fuss mit R1 verrundet. Beim Einrasten biegt er sich 0,75 mm durch, das gibt am Fuss 0,37 % Dehnung (PETG etwa 7 MPa, mit Kerbfaktor 1,3 der Verrundung etwa 10 MPa; ohne Verrundung wären es mit Kerbfaktor 2,5 etwa 18 MPa). Weil der Arm stehend gedruckt wird, liegt die Biegespannung quer zu den Schichten. Mit Verrundung bleibt sie bei etwa der Hälfte der Schichthaftung. Die Rastkraft liegt bei etwa 0,6 N. PETG ist hier zäher als PLA.

**Druck:** PETG oder PLA, 0,2 mm Schichthöhe, 4 Perimeter, 15 % Infill. Die Fasen des Frontteils hängen beim Druck 55° über; mit gutem Bauteillüfter geht das ohne Stützen, sonst die Aussenwände etwas langsamer drucken.

**Montage:**
1. ESP einsetzen: USB-Ende schräg in die beiden Führungen schieben, so dass die Buchse im Langloch sitzt, dann das andere Ende nach hinten drücken, bis der Federarm einrastet.
2. Kabel direkt an das I2C-Modul löten.
3. Display von hinten mit dem Rahmen voran in das Frontteil legen, die Löcher auf die Zentrierstifte.
4. Rückteil mit der Zunge oben in die Nut einhängen und nach unten zuklappen.
5. Senkschraube M2 × 8 von unten durch die Lasche in den Schraubdom drehen.

**CAD:** `abfahrtsanzeige_gehaeuse.sc` ist vollständig bemasst: jede Skizze ist bestimmt, die Masse liegen im 0,5-mm-Raster. Funktionale Ausnahmen sind im Skript kommentiert (Spiel 0,2 bis 0,3 mm, Klemmmass 13,4, Stift 3,6, Kernloch 1,6, Buchsenmitte 9,9, Platinenlage im Keil, Federarm und Rastnase). Die Skizzen der ESP-Halterung liegen im Tischsystem mit Ursprung an der hinteren Kante der Standfläche. 32 Einträge im Verlauf (10 Skizzen, 22 Features). `gehaeuse/gehaeuse.py` erzeugt die Datei neu:

```sh
pip install "solidcraft==0.66.*"
python gehaeuse/gehaeuse.py gehaeuse/
```

**Masse des Displays:** Platine 77 × 47 × 1,6 mm, Löcher Ø4 auf 70 × 40 mm, Rahmenhöhe über der Platine 9,5 mm (nachgemessen). Sichtbereich 60 × 22 mm mittig (bestätigt). Aus dem Datenblatt der Bauform (Winstar WH2004D): Glas 32,6 mm hoch. Angenommen: Glas höchstens so breit wie die Platine und mittig, I2C-Modul höchstens 12 mm hoch. Beim ESP32-C6-Zero: Platine 23,7 × 18,2 mm ohne Buchse (nachgemessen), angenommen 1 mm dick, Buchse 8,94 × 3,26 mm und 1,8 mm vorstehend.
