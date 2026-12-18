/*
  Abfahrtsanzeige – ESP32-C6 Zero + LCD2004 (HD44780 mit PCF8574-I2C-Modul)

  Zeigt die nächsten 4 Abfahrten einer Haltestelle:
    [Icon][Linie] [Endhaltestelle]  [Minuten]
  z.B.  ▣ 4  Bahnhofstr/HB  3'

  Daten: transport.opendata.ch (/v1/stationboard)

  Bibliotheken (Arduino Library Manager):
    - LiquidCrystal_I2C  (Frank de Brabander / johnrickman)
    - ArduinoJson        (Benoit Blanchon, Version 7.x)

  Board: "ESP32C6 Dev Module" (esp32-Core von Espressif, Version 3.x)
         Für Serial-Ausgabe über USB-C: Tools → "USB CDC On Boot" → Enabled
*/

#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <time.h>

// ===================== Konfiguration =====================

const char* WIFI_SSID = "DEIN_WLAN";
const char* WIFI_PASS = "DEIN_PASSWORT";

// Haltestelle, URL-codiert (ü = %C3%BC, Leerzeichen = %20)
const char* STATION = "Z%C3%BCrich,Bellevue";

// Präfix, der bei der Endhaltestelle weggelassen wird (Platz sparen)
const char* DEST_PREFIX = "Zürich, ";

// I2C-Pins am ESP32-C6 Zero – an deine Verdrahtung anpassen
const int PIN_SDA = 18;
const int PIN_SCL = 19;

// I2C-Adresse: 0x27 (PCF8574T) oder 0x3F (PCF8574AT)
const uint8_t LCD_ADDR = 0x27;

const uint32_t FETCH_INTERVAL_MS   = 30 * 1000;  // API-Abfrage
const uint32_t DISPLAY_INTERVAL_MS = 1000;       // Anzeige neu berechnen

// Zeitzone Schweiz inkl. Sommerzeit
const char* TZ_INFO = "CET-1CEST,M3.5.0,M10.5.0/3";

// =========================================================

const int LCD_COLS = 20;
const int LCD_ROWS = 4;
LiquidCrystal_I2C lcd(LCD_ADDR, LCD_COLS, LCD_ROWS);

struct Departure {
  int     categoryCode;   // -1 = unbekannt
  char    number[6];
  char    dest[24];       // bereits ins LCD-Zeichensatz konvertiert
  time_t  depTime;        // fahrplanmässig + Verspätung
};

const int MAX_DEP = 10;
Departure deps[MAX_DEP];
int depCount = 0;
bool lastFetchOk = false;

uint32_t lastFetch = 0;
uint32_t lastDisplay = 0;

// ---------- Eigene Zeichen (Icons), 5x8 Pixel ----------

enum Icon : uint8_t { IC_TRAM = 0, IC_BUS, IC_TRAIN, IC_BOAT, IC_CABLE };

byte glyphTram[8]  = {0b01110, 0b00100, 0b11111, 0b10101, 0b11111, 0b11111, 0b01010, 0b00000};
byte glyphBus[8]   = {0b11111, 0b10001, 0b11111, 0b11111, 0b11111, 0b11111, 0b01010, 0b00000};
byte glyphTrain[8] = {0b01110, 0b10001, 0b11111, 0b10101, 0b11111, 0b01110, 0b10001, 0b00000};
byte glyphBoat[8]  = {0b00100, 0b00110, 0b00111, 0b00100, 0b11111, 0b01110, 0b10101, 0b01010};
byte glyphCable[8] = {0b11000, 0b00110, 0b00001, 0b01110, 0b11111, 0b10101, 0b11111, 0b00000};

uint8_t iconFor(int code) {
  switch (code) {
    case 9:  return IC_TRAM;    // Tram / Metro
    case 6:  return IC_BUS;     // Bus
    case 4:  return IC_BOAT;    // Schiff
    case 7:  return IC_CABLE;   // Seilbahn / Standseilbahn
    case 0: case 1: case 2: case 3: case 5: case 8:
             return IC_TRAIN;   // alle Züge inkl. S-Bahn
    default: return '?';
  }
}

// ---------- UTF-8 → HD44780 (ROM A00) ----------
// Der Standard-Zeichensatz kennt nur ä, ö, ü (klein) und ß.
// Grossbuchstaben werden auf die Kleinbuchstaben abgebildet,
// Akzente werden entfernt.

void toLcdCharset(const char* in, char* out, size_t outSize) {
  size_t o = 0;
  const uint8_t* p = (const uint8_t*)in;
  while (*p && o < outSize - 1) {
    uint8_t c = *p;
    if (c < 0x80) {                       // ASCII
      out[o++] = (char)c;
      p++;
    } else if (c == 0xC3 && p[1]) {       // Latin-1-Bereich
      uint8_t d = p[1];
      char r;
      switch (d) {
        case 0xA4: case 0x84: r = (char)0xE1; break; // ä Ä
        case 0xB6: case 0x96: r = (char)0xEF; break; // ö Ö
        case 0xBC: case 0x9C: r = (char)0xF5; break; // ü Ü
        case 0x9F:            r = (char)0xE2; break; // ß
        case 0xA8: case 0xA9: case 0xAA: case 0xAB: r = 'e'; break;
        case 0x88: case 0x89: case 0x8A: case 0x8B: r = 'E'; break;
        case 0xA0: case 0xA1: case 0xA2:            r = 'a'; break;
        case 0x80: case 0x81: case 0x82:            r = 'A'; break;
        case 0xB4: case 0xB2: case 0xB3:            r = 'o'; break;
        case 0xB9: case 0xBA: case 0xBB:            r = 'u'; break;
        case 0xAC: case 0xAD: case 0xAE: case 0xAF: r = 'i'; break;
        case 0xA7:            r = 'c'; break;
        default:              r = '?'; break;
      }
      out[o++] = r;
      p += 2;
    } else {                              // sonstige Multibyte-Zeichen überspringen
      p++;
      while ((*p & 0xC0) == 0x80) p++;
      out[o++] = '?';
    }
  }
  out[o] = '\0';
}

// ---------- WLAN & Zeit ----------

void connectWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("WLAN verbinden...");
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  uint32_t start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 20000) {
    delay(250);
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("WLAN ok, IP %s\n", WiFi.localIP().toString().c_str());
  } else {
    Serial.println("WLAN fehlgeschlagen");
  }
}

bool timeValid() {
  return time(nullptr) > 1700000000;  // nach Nov. 2023 = NTP hat geantwortet
}

void syncTime() {
  configTzTime(TZ_INFO, "ch.pool.ntp.org", "pool.ntp.org");
  lcd.setCursor(0, 1);
  lcd.print("Zeit holen...      ");
  uint32_t start = millis();
  while (!timeValid() && millis() - start < 15000) delay(200);
}

// ---------- API-Abfrage ----------

bool fetchDepartures() {
  if (WiFi.status() != WL_CONNECTED) return false;

  String url = String("https://transport.opendata.ch/v1/stationboard?station=") + STATION +
               "&limit=" + MAX_DEP +
               "&fields[]=stationboard/categoryCode"
               "&fields[]=stationboard/number"
               "&fields[]=stationboard/to"
               "&fields[]=stationboard/stop/departureTimestamp"
               "&fields[]=stationboard/stop/delay";

  WiFiClientSecure client;
  client.setInsecure();               // kein Zertifikats-Check (einfach, für Hobby ok)

  HTTPClient http;
  http.setTimeout(10000);
  if (!http.begin(client, url)) return false;

  int status = http.GET();
  if (status != HTTP_CODE_OK) {
    Serial.printf("HTTP-Fehler %d\n", status);
    http.end();
    return false;
  }

  // Filter: nur diese Felder in den RAM laden (auch falls fields[] ignoriert wird)
  JsonDocument filter;
  JsonObject f = filter["stationboard"][0].to<JsonObject>();
  f["categoryCode"] = true;
  f["number"] = true;
  f["to"] = true;
  f["stop"]["departureTimestamp"] = true;
  f["stop"]["delay"] = true;

  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, http.getStream(),
                                             DeserializationOption::Filter(filter));
  http.end();
  if (err) {
    Serial.printf("JSON-Fehler: %s\n", err.c_str());
    return false;
  }

  depCount = 0;
  size_t prefixLen = strlen(DEST_PREFIX);

  for (JsonObject item : doc["stationboard"].as<JsonArray>()) {
    if (depCount >= MAX_DEP) break;
    Departure& d = deps[depCount];

    d.categoryCode = item["categoryCode"] | -1;

    const char* num = item["number"] | "";
    strncpy(d.number, num, sizeof(d.number) - 1);
    d.number[sizeof(d.number) - 1] = '\0';

    const char* to = item["to"] | "";
    if (strncmp(to, DEST_PREFIX, prefixLen) == 0) to += prefixLen;
    toLcdCharset(to, d.dest, sizeof(d.dest));

    long ts    = item["stop"]["departureTimestamp"] | 0L;
    int  delayMin = item["stop"]["delay"] | 0;      // null → 0
    if (ts == 0) continue;
    d.depTime = (time_t)ts + delayMin * 60;

    depCount++;
  }

  // Nach effektiver Abfahrtszeit sortieren (Verspätungen können die Reihenfolge ändern)
  for (int i = 1; i < depCount; i++) {
    Departure key = deps[i];
    int j = i - 1;
    while (j >= 0 && deps[j].depTime > key.depTime) {
      deps[j + 1] = deps[j];
      j--;
    }
    deps[j + 1] = key;
  }

  Serial.printf("%d Abfahrten geladen\n", depCount);
  return true;
}

// ---------- Anzeige ----------

// Spalten: 0 Icon | 1-3 Linie | 4 leer | 5-15 Ziel (11) | 16 leer | 17-19 Minuten
void drawLine(int row, const Departure* d, time_t now) {
  char buf[LCD_COLS + 1];
  memset(buf, ' ', LCD_COLS);
  buf[LCD_COLS] = '\0';

  lcd.setCursor(0, row);
  if (!d) {
    lcd.print(buf);
    return;
  }

  // Linie (max. 3 Zeichen)
  for (int i = 0; i < 3 && d->number[i]; i++) buf[1 + i] = d->number[i];

  // Ziel (max. 11 Zeichen)
  for (int i = 0; i < 11 && d->dest[i]; i++) buf[5 + i] = d->dest[i];

  // Minuten bis Abfahrt
  long mins = (long)(d->depTime - now) / 60;
  char t[4];
  if (mins <= 0)      snprintf(t, sizeof(t), " >>");
  else if (mins > 99) snprintf(t, sizeof(t), "99+");
  else                snprintf(t, sizeof(t), "%2ld'", mins);
  memcpy(&buf[17], t, 3);

  // Icon separat schreiben (eigenes Zeichen 0–4)
  lcd.write(iconFor(d->categoryCode));
  lcd.print(&buf[1]);
}

void updateDisplay() {
  time_t now = time(nullptr);
  int row = 0;

  for (int i = 0; i < depCount && row < LCD_ROWS; i++) {
    // bereits abgefahrene Kurse überspringen (mehr als 30 s vorbei)
    if (deps[i].depTime < now - 30) continue;
    drawLine(row++, &deps[i], now);
  }

  if (row == 0) {
    lcd.setCursor(0, 0);
    lcd.print(lastFetchOk ? "Keine Abfahrten     " : "Keine Daten         ");
    row = 1;
  }
  while (row < LCD_ROWS) drawLine(row++, nullptr, now);
}

// ---------- Setup / Loop ----------

void setup() {
  Serial.begin(115200);

  Wire.begin(PIN_SDA, PIN_SCL);
  lcd.init();
  lcd.backlight();
  lcd.createChar(IC_TRAM,  glyphTram);
  lcd.createChar(IC_BUS,   glyphBus);
  lcd.createChar(IC_TRAIN, glyphTrain);
  lcd.createChar(IC_BOAT,  glyphBoat);
  lcd.createChar(IC_CABLE, glyphCable);

  lcd.clear();
  lcd.print("Abfahrtsanzeige");

  connectWifi();
  syncTime();

  lcd.clear();
  lastFetchOk = fetchDepartures();
  lastFetch = millis();
  updateDisplay();
}

void loop() {
  uint32_t ms = millis();

  if (WiFi.status() != WL_CONNECTED) {
    connectWifi();
    lcd.clear();
  }

  if (ms - lastFetch >= FETCH_INTERVAL_MS) {
    lastFetch = ms;
    lastFetchOk = fetchDepartures();
  }

  if (ms - lastDisplay >= DISPLAY_INTERVAL_MS) {
    lastDisplay = ms;
    if (timeValid()) updateDisplay();
  }

  delay(10);
}
