# Abfahrtsanzeige

Eine Abfahrtsanzeige für den Schreibtisch oder die Wand, im Stil von tramli. Ein ESP32-C6-Zero holt die nächsten Abfahrten einer Haltestelle von [transport.opendata.ch](https://transport.opendata.ch/docs.html) und zeigt sie auf einem 20×4-LCD an. Strom kommt über den USB-C-Anschluss des ESP.

![Gehäuse](gehaeuse/bilder/ansicht_iso.png)

## Inhalt

| Ordner | Inhalt |
|---|---|
| `firmware/abfahrtsanzeige/` | Arduino-Sketch (WLAN, API-Abfrage, Anzeige) |
| `gehaeuse/` | Gehäuse aus SolidCraft 0.66: `.sc` (SolidCraft), `.step`, `.3mf`, Skript `gehaeuse.py` |
| `gehaeuse/stl/` | `frontteil.stl` und `keil.stl`, schon in Druckposition |

## Teile

- LCD 2004 (HD44780-kompatibel, hier 2004CD1660Y) mit PCF8574-I2C-Modul
- Waveshare ESP32-C6-Zero
- 4 Zylinderschrauben M2,5 × 20 (ISO 4762 / DIN 912)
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

![Seitenansicht](gehaeuse/bilder/ansicht_seite.png)

Strangprofil im Stil von tramli: grosse 45°-Fasen oben und unten an der Front, das Hinterteil ist ein Keil. Auf dessen Unterseite steht die Anzeige um 15° nach hinten geneigt auf dem Tisch. Die Rückwand des Keils steht dabei senkrecht und hat zwei Schlüssellöcher (60 mm Abstand) für die Wandmontage; an der Wand zeigt die Anzeige dann leicht nach unten. Der USB-C-Stecker führt rechts (von vorne gesehen) seitlich hinaus.

Aussenmasse 104 × 66 mm, Standfläche 104 × 34 mm, Tiefe 31 mm oben bis 46 mm unten. Zwei Teile, beide ohne Stützmaterial druckbar:

- **Frontteil:** wird mit der Sichtseite nach unten gedruckt. Das Display liegt mit dem Rahmen an der Front an.
- **Keil:** wird auf der Rückwand liegend gedruckt. Er enthält die Halterung für den ESP, die USB-C-Öffnung, die Schlüssellöcher und vier Klemmdome, die die LCD-Platine gegen die Frontdome drücken.

**Druck:** PETG oder PLA, 0,2 mm Schichthöhe, 4 Perimeter, 15 % Infill. Über der USB-Öffnung entsteht eine kurze Brücke (13,5 mm).

**Montage:**
1. ESP mit der Bauteilseite nach vorne in die Halterung an der Rückwand des Keils legen, USB-C zur rechten Seitenwand, und mit einem Tropfen Heisskleber fixieren.
2. Kabel direkt an das I2C-Modul löten, Display mit dem Rahmen voran in das Frontteil legen.
3. Keil aufsetzen und mit den vier M2,5-Schrauben durch Keil und LCD-Platine in die Frontdome schrauben. Die beiden unteren Schrauben erreicht man durch Nuten in der Standfläche.

**Vor dem Druck nachmessen:** Das Gehäuse geht von Standardmassen eines LCD2004 aus: Platine 98 × 60 mm, Lochabstand 93 × 55 mm, Rahmenhöhe über der Platine 9,5 mm, I2C-Modul höchstens 12 mm hoch. Weichen die Masse ab, die Werte oben in `gehaeuse/gehaeuse.py` ändern (dort auch Neigung `STAND_DEG`) und neu erzeugen:

```sh
pip install "solidcraft==0.66.*"
python gehaeuse/gehaeuse.py gehaeuse/
```
