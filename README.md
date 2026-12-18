# Abfahrtsanzeige

Eine Abfahrtsanzeige für den Schreibtisch oder die Wand, im Stil von tramli. Ein ESP32-C6-Zero holt die nächsten Abfahrten einer Haltestelle von [transport.opendata.ch](https://transport.opendata.ch/docs.html) und zeigt sie auf einem 20×4-LCD an. Strom kommt über den USB-C-Anschluss des ESP.

![Gehäuse](gehaeuse/bilder/ansicht_iso.png)

## Inhalt

| Ordner | Inhalt |
|---|---|
| `firmware/abfahrtsanzeige/` | Arduino-Sketch (WLAN, API-Abfrage, Anzeige) |
| `gehaeuse/` | Gehäuse aus SolidCraft 0.66: `.sc` (SolidCraft), `.step`, `.3mf`, Skript `gehaeuse.py` |
| `gehaeuse/stl/` | `frontschale.stl` und `deckel.stl`, schon in Druckposition |

## Teile

- LCD 2004 (HD44780-kompatibel, hier 2004CD1660Y) mit PCF8574-I2C-Modul
- Waveshare ESP32-C6-Zero
- 4 Senkkopfschrauben M2,5 × 25 (ISO 10642 / DIN 7991)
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

Aussenmasse 104 × 66 × 31 mm, zwei Teile, beide ohne Stützmaterial druckbar:

- **Frontschale:** wird mit dem Sichtfenster nach unten gedruckt. Das Display wird an vier Domen festgeschraubt.
- **Deckel:** wird mit der Rückseite nach unten gedruckt. Er hat zwei Schlüssellöcher zum Aufhängen (60 mm Abstand), eine Halterung für den ESP und Klemmdome, die die LCD-Platine halten.

Das USB-C-Kabel kommt unten an der Rückkante heraus.

**Druck:** PETG oder PLA, 0,2 mm Schichthöhe, 4 Perimeter, 15 % Infill.

**Montage:**
1. ESP mit der Bauteilseite nach vorne in die Halterung im Deckel legen, USB-C nach unten, und mit einem Tropfen Heisskleber fixieren.
2. Display mit dem Rahmen voran in die Frontschale legen.
3. Deckel aufsetzen und mit den vier M2,5-Schrauben durch die LCD-Platine in die Frontdome schrauben.

**Vor dem Druck nachmessen:** Das Gehäuse geht von Standardmassen eines LCD2004 aus: Platine 98 × 60 mm, Lochabstand 93 × 55 mm, Rahmenhöhe über der Platine 9,5 mm, I2C-Modul höchstens 12 mm hoch. Weichen die Masse ab, die Werte oben in `gehaeuse/gehaeuse.py` ändern und neu erzeugen:

```sh
pip install "solidcraft==0.66.*"
python gehaeuse/gehaeuse.py gehaeuse/
```
