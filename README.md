# Abfahrtsanzeige

Eine Abfahrtsanzeige für den Schreibtisch oder die Wand, im Stil von tramli. Ein ESP32-C6-Zero holt die nächsten Abfahrten einer Haltestelle von [transport.opendata.ch](https://transport.opendata.ch/docs.html) und zeigt sie auf einem 20×4-LCD an. Strom kommt über den USB-C-Anschluss des ESP.

![Gehäuse](gehaeuse/bilder/ansicht_iso.png)

## Inhalt

| Ordner | Inhalt |
|---|---|
| `firmware/abfahrtsanzeige/` | Arduino-Sketch (WLAN, API-Abfrage, Anzeige) |
| `gehaeuse/` | Gehäuse aus SolidCraft 0.66: `.sc` (SolidCraft), `.step`, `.3mf`, Skript `gehaeuse.py` |
| `gehaeuse/stl/` | `frontteil.stl`, `rueckwand.stl` und `keil.stl`, schon in Druckposition |

## Teile

- LCD 2004 (HD44780-kompatibel, hier 2004CD1660Y) mit PCF8574-I2C-Modul
- Waveshare ESP32-C6-Zero
- 4 Zylinderschrauben M2,5 × 20 (ISO 4762 / DIN 912) für Rückwand und Display
- 2 Schrauben M2,5 × 8 (Zylinder- oder Linsenkopf) für den Keil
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

Strangprofil im Stil von tramli mit flachen 35°-Fasen oben und unten an der Front. Die Anzeige steht um 15° nach hinten geneigt auf dem Tisch. Hinten stützt ein schmaler Keil, der nur so breit ist wie der ESP (31 mm). Der USB-C-Stecker führt seitlich aus dem Keil und bleibt von vorne verdeckt.

Aussenmasse 104 × 66 mm, Tiefe 31 mm plus Keil (gesamt 46 mm). Drei Teile, alle ohne Stützmaterial druckbar:

| Teil | Druckseite | Inhalt |
|---|---|---|
| Frontteil | Sichtseite | Fenster 79 × 27 mm, vier Dome für die LCD-Platine |
| Rückwand | Rückseite | Standfläche, vier Klemmdome, Durchbruch zum Keil |
| Keil | Standfläche | Tasche für den ESP, USB-C-Öffnung rechts |

**Druck:** PETG oder PLA, 0,2 mm Schichthöhe, 4 Perimeter, 15 % Infill. Die Fasen des Frontteils hängen beim Druck 55° über; mit gutem Bauteillüfter geht das ohne Stützen, sonst die Aussenwände etwas langsamer drucken.

**Montage:**
1. Keil mit zwei Schrauben M2,5 × 8 von innen an die Rückwand schrauben.
2. ESP mit der Bauteilseite nach vorne in die Tasche legen, USB-C nach rechts (von vorne gesehen), und mit einem Tropfen Heisskleber fixieren.
3. Kabel direkt an das I2C-Modul löten, Display mit dem Rahmen voran in das Frontteil legen.
4. Rückwand aufsetzen und mit den vier M2,5 × 20 durch die LCD-Platine in die Frontdome schrauben.

**CAD:** `abfahrtsanzeige_gehaeuse.sc` ist vollständig bemasst: jede Skizze ist bestimmt, die Masse liegen im 0,5-mm-Raster (Ausnahmen: LCD-Platine 13,6, Kernloch 2,1, Steckermitte 35,4). `gehaeuse/gehaeuse.py` erzeugt die Datei neu:

```sh
pip install "solidcraft==0.66.*"
python gehaeuse/gehaeuse.py gehaeuse/
```

**Vor dem Druck nachmessen:** Das Gehäuse geht von Standardmassen eines LCD2004 aus: Platine 98 × 60 mm, Lochabstand 93 × 55 mm, Rahmenhöhe über der Platine 9,5 mm, I2C-Modul höchstens 12 mm hoch.
