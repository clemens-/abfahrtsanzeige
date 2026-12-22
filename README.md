# Abfahrtsanzeige

Eine Abfahrtsanzeige für den Schreibtisch oder die Wand, im Stil von tramli. Ein ESP32-C6-Zero holt die nächsten Abfahrten einer Haltestelle von [transport.opendata.ch](https://transport.opendata.ch/docs.html) und zeigt sie auf einem 20×4-LCD an. Strom kommt über den USB-C-Anschluss des ESP.

![Gehäuse](gehaeuse/bilder/ansicht_iso.png)

**Programm auf die Anzeige laden:** Die [Schritt-für-Schritt-Anleitung](#anleitung-das-programm-auf-die-anzeige-laden) erklärt alles von der Installation bis zu den ersten Abfahrten.

## Inhalt

| Ordner | Inhalt |
|---|---|
| `firmware/` | Arduino-Sketch (WLAN, API-Abfrage, Anzeige) und Webseite für die Einstellungen (`webseite.h`) |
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
Display SDA → GPIO 0
Display SCL → GPIO 1
```

Die Kabel werden direkt an das I2C-Modul gelötet. Für Dupont-Stecker hat das Gehäuse keinen Platz.

## Anleitung: das Programm auf die Anzeige laden

In der Anzeige steckt ein winziger Computer, der **ESP32**. Er braucht ein Programm, damit er weiss, was er tun soll. Das Programm auf den ESP32 zu laden heisst **flashen**. Dafür reichen ein Computer, ein USB-Kabel und das kostenlose Programm Arduino IDE.

Die Schritte 1 bis 3 sind nur beim ersten Mal nötig. Für eine neue Version des Programms reichen die Schritte 4 bis 6. Das WLAN und die Haltestelle merkt sich die Anzeige.

| Schritt | Was passiert? |
|---|---|
| 1 | Arduino IDE installieren |
| 2 | ESP32 in der Arduino IDE einrichten |
| 3 | Zwei Libraries installieren |
| 4 | Programm herunterladen |
| 5 | Programm öffnen und Einstellungen wählen |
| 6 | Programm auf die Anzeige laden |
| 7 | WLAN und Haltestelle einstellen |

**Das brauchst du:**

- [ ] die Anzeige
- [ ] einen Computer mit Windows und Internet
- [ ] ein USB-C-Kabel, das auch Daten überträgt (manche Kabel können nur laden)
- [ ] den Namen und das Passwort deines WLANs (2,4 GHz)
- [ ] ein Handy oder Tablet

Die Anleitung verwendet die englischen Namen aus der Arduino IDE. Was du anklicken sollst, steht hier **fett**.

### Schritt 1: Die Arduino IDE installieren

Die Arduino IDE ist das Programm, mit dem du flashst.

1. Öffne die Seite <https://www.arduino.cc/en/software>.
2. Lade die **Arduino IDE** für Windows herunter. Sie kostet nichts. Fragt die Seite nach einer Spende, kann man auch ohne Spende herunterladen.
3. Öffne die heruntergeladene Datei und klicke dich durch die Installation.
4. Starte die Arduino IDE.
5. Beim ersten Start lädt sie noch einige Teile nach. Fragt Windows dabei nach einer Erlaubnis, prüfe, ob die Anfrage von der Arduino IDE kommt, und bestätige sie dann.

### Schritt 2: Den ESP32 einrichten

Die Arduino IDE kennt den ESP32 noch nicht. Darum sagst du ihr zuerst, wo sie die nötigen Dateien findet, und installierst sie dann.

1. Klicke oben links auf **File** und dann auf **Preferences**.
2. Unten gibt es das Feld **Additional boards manager URLs**. Kopiere diese Zeile hinein:

   ```
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```

   Steht dort schon etwas? Dann lass es stehen, schreibe ein Komma dahinter und kopiere die Zeile nach dem Komma hinein.

3. Klicke auf **OK**.
4. Klicke oben auf **Tools**, dann auf **Board**, dann auf **Boards Manager...**. Links geht eine Liste auf.
5. Tippe oben in das Suchfeld: `esp32`
6. Suche den Eintrag **esp32** von **Espressif Systems**. Der Eintrag «Arduino ESP32 Boards» ist der falsche. Wähle die Version **4.0.0** und klicke auf **INSTALL**.
7. Jetzt heisst es warten. Das kann viele Minuten dauern. Fertig ist es, wenn beim Eintrag **installed** steht.

### Schritt 3: Zwei Libraries installieren

Eine **Library** (deutsch: Bibliothek) ist ein Paket mit fertigen Programmteilen. So muss man nicht alles selbst schreiben. Das Programm der Anzeige braucht zwei Libraries, die du einmal installierst:

| Library | von | Wofür? |
|---|---|---|
| **LiquidCrystal I2C** | Frank de Brabander | schreibt Text auf das Display |
| **ArduinoJson** | Benoit Blanchon | liest die Abfahrten aus dem Internet |

So geht es:

1. Klicke oben auf **Tools** und dann auf **Manage Libraries...**. Links geht eine Liste auf.
2. Tippe in das Suchfeld: `LiquidCrystal I2C`
3. Es gibt viele Libraries, die fast gleich heissen. Nimm die mit dem Namen **Frank de Brabander**.
4. Klicke dort auf **INSTALL** und warte, bis **installed** erscheint.
5. Lösche den Text im Suchfeld und tippe: `ArduinoJson`
6. Nimm die mit dem Namen **Benoit Blanchon**. Die Versionsnummer muss mit einer **7** anfangen.
7. Klicke auf **INSTALL** und warte wieder auf **installed**.

Alle anderen Libraries sind beim ESP32 aus Schritt 2 schon dabei.

### Schritt 4: Das Programm holen

Liegt der Ordner `abfahrtsanzeige` schon auf deinem Computer? Dann mach bei Schritt 5 weiter.

1. Öffne <https://github.com/clemens-/abfahrtsanzeige>.
2. Klicke auf den grünen Knopf **Code** und dann auf **Download ZIP**.
3. Klicke die heruntergeladene Datei mit der **rechten** Maustaste an und wähle **Alle extrahieren**.

### Schritt 5: Das Programm öffnen und alles einstellen

1. Klicke in der Arduino IDE auf **File** und dann auf **Open...**.
2. Gehe in den Ordner `abfahrtsanzeige` und dort in den Ordner `firmware`. Nach dem ZIP-Download heisst der erste Ordner `abfahrtsanzeige-main`.
3. Öffne die Datei `firmware.ino`. Jetzt siehst du den Text des Programms. Du musst daran nichts ändern.
   - Oben gibt es zwei Reiter: `firmware.ino` und `webseite.h`. Fehlt `webseite.h`, ist der Ordner nicht vollständig. Mach dann Schritt 4 noch einmal.
4. Stecke das USB-C-Kabel in die Anzeige und in den Computer.
5. Klicke auf **Tools**, dann **Board**, dann **esp32**, und wähle **ESP32C6 Dev Module**. Die Liste ist lang und du musst scrollen.
6. Klicke auf **Tools**, dann **Port**, und wähle den Eintrag mit **COM** und einer Zahl, zum Beispiel `COM14`. Bei dir kann es eine andere Zahl sein.
   - Stehen mehrere da? Ziehe das Kabel heraus und schau, welcher verschwindet. Stecke es wieder ein. Das ist der richtige.
7. Klicke auf **Tools**, dann **Partition Scheme**, und wähle **Minimal SPIFFS (1.9MB APP with OTA/128KB SPIFFS)**. Das ist wichtig: Sonst hat das Programm keinen Platz.

**Kontrolle:** Klicke noch einmal auf **Tools**. Stimmt alles?

- [ ] Board: **ESP32C6 Dev Module**
- [ ] Port: **COM** mit einer Zahl
- [ ] Partition Scheme: **Minimal SPIFFS**

### Schritt 6: Das Programm auf die Anzeige laden

1. Klicke oben links auf den runden Knopf mit dem **Pfeil nach rechts** (→). Er heisst **Upload**.
2. Warte. Beim ersten Mal kann das **15 Minuten** oder länger dauern. Der Computer übersetzt das Programm in die Sprache des ESP32. Danach geht es meistens schneller.
3. Lass das Kabel die ganze Zeit stecken.
4. Unten läuft Text durch. Steht am Schluss `Hard resetting`, dann ist das Programm auf der Anzeige. Sie startet von selbst neu.

Eine Warnung, dass `LiquidCrystal I2C` vielleicht nicht zu deinem Board passt, kannst du ignorieren. Bricht das Hochladen mit einem Fehler ab, hilft die Tabelle [Wenn etwas nicht klappt](#wenn-etwas-nicht-klappt).

### Schritt 7: WLAN und Haltestelle einstellen

Die Anzeige holt die Abfahrten aus dem Internet. Dafür braucht sie dein WLAN.

Schau auf das Display. Zeigt es schon Abfahrten? Dann kennt die Anzeige dein WLAN bereits, und du kannst gleich die Haltestelle einstellen.

Steht dort nach etwa einer halben Minute **Kein WLAN. Verbinde:**? Dann geht es so weiter:

1. Nimm das Handy und öffne die WLAN-Einstellungen.
2. Wähle das WLAN **Abfahrtsanzeige**. Dieses WLAN macht die Anzeige selbst.
3. Tippe das Passwort ein. Es steht auf dem Display und hat 8 Ziffern.
4. Sagt das Handy, dass es hier kein Internet gibt? Das stimmt, bleib trotzdem verbunden.
5. Öffne auf dem Handy den Browser und tippe oben die Adresse ein, die auf dem Display steht: `http://192.168.4.1`
6. Gib unter **WLAN** den Namen und das Passwort deines WLANs ein. Achte auf grosse und kleine Buchstaben.
7. Tippe auf **WLAN wechseln**.
8. Verbinde das Handy wieder mit deinem normalen WLAN.

Klappt die Verbindung, zeigt das Display vier Sekunden lang die Adresse der Webseite und danach die Abfahrten. Erscheint wieder **Kein WLAN**, stimmt meistens der Name oder das Passwort nicht. Wiederhole dann die Punkte 1 bis 7.

**Haltestelle wählen:** Am Anfang zeigt die Anzeige die Haltestelle «Zürich, Bellevue». So stellst du eine andere ein:

1. Öffne auf dem Handy im gleichen WLAN die Adresse <http://abfahrtsanzeige.local>.
2. Tippe den Namen der Haltestelle ein, am besten mit dem Ort, zum Beispiel `Bern Bahnhof`.
3. Tippe auf **Suchen** und dann auf die richtige Haltestelle in der Liste.

Die Anzeige lädt gleich die neuen Abfahrten. Sie merkt sich WLAN und Haltestelle, auch wenn du sie ausschaltest.

**So liest du das Display:** Jede Zeile ist eine Abfahrt. Links stehen ein Symbol (zum Beispiel Tram, Bus oder Zug) und die Linie, in der Mitte das Ziel und rechts die Minuten bis zur Abfahrt. `>>` heisst, dass die Abfahrt jetzt ist. Lange Ziele laufen von rechts nach links durch.

### Wenn etwas nicht klappt

| Das siehst du | Das hilft |
|---|---|
| Unter **Port** steht kein **COM** | Stecke das Kabel aus und wieder ein. Nimm sonst ein anderes USB-C-Kabel, denn manche können nur laden. |
| `LiquidCrystal_I2C.h: No such file or directory` | Die erste Library fehlt. Mach Schritt 3 noch einmal. |
| `ArduinoJson.h: No such file or directory` | Die zweite Library fehlt. Mach Schritt 3 noch einmal. |
| `Sketch too big` oder `text section exceeds available space` | Stelle **Partition Scheme** ein wie in Schritt 5. |
| `Could not open COM...` oder `port is busy` | Ein anderes Programm benutzt den Anschluss. Schliesse es, stecke das Kabel neu ein und prüfe den **Port**. |
| `Failed to connect` | Halte auf dem ESP32 den kleinen Knopf **BOOT** gedrückt. Drücke kurz **RESET** und lass dann **BOOT** los. Klicke wieder auf **Upload**. Drücke am Schluss noch einmal **RESET**. Steckt der ESP32 im Gehäuse, musst du es dafür öffnen. |
| Das Display leuchtet, zeigt aber keine Schrift | Der Kontrast stimmt nicht. Hinten am Display sitzt auf dem I2C-Modul ein kleiner Drehregler, meistens blau. Drehe ihn langsam mit einem kleinen Schraubenzieher, bis die Schrift erscheint. |
| Das Display zeigt immer wieder **Kein WLAN** | Prüfe Name und Passwort. Das WLAN muss **2,4 GHz** haben, reine 5-GHz-Netze kann der ESP32 nicht empfangen. |
| `abfahrtsanzeige.local` geht nicht auf | Ist das Handy im gleichen WLAN? Stecke die Anzeige aus und wieder ein. Beim Start zeigt sie kurz eine Adresse mit Zahlen. Tippe diese in den Browser ein. |

## Firmware

Technische Angaben in Kurzform. Die ausführliche Anleitung steht oben.

Bibliotheken: `LiquidCrystal I2C` (Frank de Brabander) und `ArduinoJson` (Version 7). ESP32-Core von Espressif: 4.0.0. Board: «ESP32C6 Dev Module» mit diesen Einstellungen unter «Tools»:

- «Partition Scheme»: «Minimal SPIFFS (1.9MB APP with OTA/128KB SPIFFS)», sonst ist das Programm zu gross
- «USB CDC On Boot»: Enabled, nur für den Serial-Monitor nötig

Die WLAN-Zugangsdaten lassen sich über die Webseite eingeben oder für den ersten Start in `firmware/secrets.h` eintragen. Diese Datei ist freiwillig, der Sketch läuft auch ohne sie. Sie ist in `.gitignore` und gehört nicht ins Repo:

```cpp
#pragma once
const char* WIFI_SSID = "WLAN-NAME";
const char* WIFI_PASS = "WLAN-PASSWORT";
```

Pins und `LCD_ADDR` (0x27 oder 0x3F) stehen oben im Sketch. Er heisst `firmware.ino`, weil die Arduino IDE verlangt, dass Sketch und Ordner gleich heissen.

### Haltestelle ändern

Im gleichen WLAN <http://abfahrtsanzeige.local> öffnen, oder die IP-Adresse, die beim Start vier Sekunden auf dem Display steht. Dort eine Haltestelle suchen und antippen. Die Auswahl bleibt nach einem Neustart erhalten. Die Seite hat kein Passwort, jedes Gerät im WLAN kann Haltestelle und WLAN ändern.

### WLAN ändern

Auf der gleichen Seite Name und Passwort des neuen WLANs eingeben (2,4 GHz). Die Anzeige speichert es erst, wenn die Verbindung klappt, sonst kehrt sie ins bisherige WLAN zurück. Ein gespeichertes WLAN hat Vorrang vor `secrets.h`.

Ist das WLAN nicht erreichbar, öffnet die Anzeige ein eigenes WLAN «Abfahrtsanzeige». Passwort und Adresse stehen auf dem Display, dort lässt sich das neue WLAN eintragen. Solange niemand damit verbunden ist, versucht sie jede Minute wieder das gespeicherte WLAN.

## Gehäuse

![Seitenansicht](gehaeuse/bilder/ansicht_seite.png) ![Rückseite](gehaeuse/bilder/ansicht_hinten.png)

Profil im Stil von tramli mit flachen 38°-Fasen oben und unten an der Front. Die Anzeige steht um 15° nach hinten geneigt auf dem Tisch. Hinten stützt ein schmaler Keil (32 mm), der nur so breit ist, wie der ESP es braucht. Der USB-C-Stecker führt seitlich aus dem Keil und bleibt von vorne verdeckt. Von vorne gesehen liegt der USB-Anschluss links.

Aussenmasse 83 × 54,5 mm, Tiefe 31 mm plus Keil (gesamt 48 mm). Die untere Fase läuft bis auf die Standebene, so ist die ganze Unterseite eine glatte Fläche. Zwei Teile, beide ohne Stützmaterial druckbar:

| Teil | Druckseite | Inhalt |
|---|---|---|
| Frontteil | Sichtseite | Fenster 62 × 24 mm, vier Auflagen mit Zentrierstiften für die LCD-Platine, Tasche für die Einhängezunge, Schraubdom unten |
| Rückteil | Standfläche | Rückplatte, schräge Bodenwand und Keil in einem Teil; Einhängezunge oben, Lasche mit Senkbohrung unten, vier Klemmrippen, ESP-Halterung mit USB-C-Öffnung |

![Rückteil von innen](gehaeuse/bilder/rueckteil_innen.png)

**Display:** Die vier Löcher der LCD-Platine dienen nur noch zur Lage: Stifte Ø3,6 auf den Auflagen greifen hinein (Löcher Ø4 auf 70 × 40 mm). Geschraubt wird das Display nicht mehr. Beim Schliessen drücken vier Klemmrippen am Rückteil die Platine mit 0,2 mm Vorspannung gegen die Auflagen.

**Rückteil:** Oben greift eine Zunge über die ganze Breite in eine Nut unter der Deckwand. Das Rückteil wird dort eingehängt und nach unten zugeklappt. Unten sitzt eine Lasche bündig in einer Aussparung des Frontteils. Eine Senkschraube M2 × 8 von der Standfläche her hält sie fest und verhindert so das Aufklappen. Der Kopf liegt versenkt, nichts steht über die Standfläche hinaus.

![Schnitt durch die Schraube](gehaeuse/bilder/schnitt_schraube.png)

**ESP-Halterung:** Der ESP (Platine 23,7 × 18,2 mm ohne Buchse) steht im Keil senkrecht, Bauteilseite nach vorne, USB-C zur Seite. Hinter und unter der Platine bleiben 2,5 mm frei für überstehende Drahtenden. Auf der USB-Seite steckt das Platinenende in zwei C-förmigen Führungen an den Ecken (Schlitz 2,0 mm für die 1,6 mm dicke Platine, ausserhalb der Lötpads). Der Schlitzgrund ist mit R1 ausgerundet statt scharfkantig: die Platinenkanten liegen auf dem Bogen auf, so dass auch eine vom Drucker verrundete Innenecke die Platine nicht klemmt. Auf der anderen Seite rastet ein Federarm mit Rastnase ein (0,45 mm Luft zur Platinenkante, 0,1 mm zur Platinenfläche), ein Anschlag hinter der Platine hält den Abstand zur Rückwand. In der Mitte stützt ein waagrechter Steg die Platine von hinten, zwischen den Lötpads an den Rändern.

![ESP-Halterung](gehaeuse/bilder/esp_halterung.png) Die Öffnung für den Stecker ist ein Langloch 13 × 7 mm, das der Kontur der Buchse folgt (gleiche Mitte, gleiche Form, rundum 2 mm grösser), damit auch der Steckerkörper (nach USB-C-Norm höchstens 12,35 × 6,5 mm) durch die 2,5 mm dicke Wand bis an die Buchse reicht.

**Federarm:** 1,2 mm dick, 20,7 mm lang, am Fuss mit R1 verrundet. Beim Einrasten biegt er sich 0,75 mm durch, das gibt am Fuss 0,37 % Dehnung (PETG etwa 7 MPa, mit Kerbfaktor 1,3 der Verrundung etwa 10 MPa; ohne Verrundung wären es mit Kerbfaktor 2,5 etwa 18 MPa). Weil der Arm stehend gedruckt wird, liegt die Biegespannung quer zu den Schichten. Mit Verrundung bleibt sie bei etwa der Hälfte der Schichthaftung. Die Rastkraft liegt bei etwa 0,6 N. PETG ist hier zäher als PLA.

**Druck:** PETG oder PLA, 0,2 mm Schichthöhe, 4 Perimeter, 15 % Infill. Die Fasen des Frontteils hängen beim Druck 55° über; mit gutem Bauteillüfter geht das ohne Stützen, sonst die Aussenwände etwas langsamer drucken.

**Montage:**
1. ESP einsetzen: USB-Ende schräg in die beiden Führungen schieben, so dass die Buchse im Langloch sitzt, dann das andere Ende nach hinten drücken, bis der Federarm einrastet.
2. Kabel direkt an das I2C-Modul löten.
3. Display von hinten mit dem Rahmen voran in das Frontteil legen, die Löcher auf die Zentrierstifte.
4. Rückteil mit der Zunge oben in die Nut einhängen und nach unten zuklappen.
5. Senkschraube M2 × 8 von unten durch die Lasche in den Schraubdom drehen.

**CAD:** `abfahrtsanzeige_gehaeuse.sc` ist vollständig bemasst: jede Skizze ist bestimmt, die Masse liegen im 0,5-mm-Raster. Funktionale Ausnahmen sind im Skript kommentiert (Spiel 0,2 bis 0,3 mm, Klemmmass 13,4, Stift 3,6, Kernloch 1,6, Buchsenmitte 9,3, Schlitz 2,0, Platinenlage im Keil, Federarm und Rastnase). Die Skizzen der ESP-Halterung liegen im Tischsystem mit Ursprung an der hinteren Kante der Standfläche. 32 Einträge im Verlauf (10 Skizzen, 22 Features). `gehaeuse/gehaeuse.py` erzeugt die Datei neu:

```sh
pip install "solidcraft==0.66.*"
python gehaeuse/gehaeuse.py gehaeuse/
```

**Masse des Displays:** Platine 77 × 47 × 1,6 mm, Löcher Ø4 auf 70 × 40 mm, Rahmenhöhe über der Platine 9,5 mm (nachgemessen). Sichtbereich 60 × 22 mm mittig (bestätigt). Aus dem Datenblatt der Bauform (Winstar WH2004D): Glas 32,6 mm hoch. Angenommen: Glas höchstens so breit wie die Platine und mittig, I2C-Modul höchstens 12 mm hoch. Beim ESP32-C6-Zero: Platine 23,7 × 18,2 mm ohne Buchse (nachgemessen), 1,6 mm dick, Buchse 8,94 × 3,26 mm und 1,8 mm vorstehend.
