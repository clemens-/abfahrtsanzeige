/*
  Abfahrtsanzeige – ESP32-C6 Zero + LCD2004 (HD44780 mit PCF8574-I2C-Modul)

  Zeigt die nächsten 4 Abfahrten einer Haltestelle:
    [Icon][Linie] [Endhaltestelle]  [Minuten]
  z.B.  ▣ 4  Bahnhofstr/HB  3'

  Daten: transport.opendata.ch (/v1/stationboard)

  Haltestelle ändern: im gleichen WLAN http://abfahrtsanzeige.local oder die
  IP-Adresse öffnen, die beim Start auf dem Display steht. Die Auswahl bleibt
  nach einem Neustart erhalten.

  WLAN ändern: auf der gleichen Webseite. Findet die Anzeige ihr WLAN nicht,
  öffnet sie ein eigenes WLAN "Abfahrtsanzeige". Passwort und Adresse stehen
  dann auf dem Display.

  Bibliotheken (Arduino Library Manager):
    - LiquidCrystal_I2C  (Frank de Brabander / johnrickman)
    - ArduinoJson        (Benoit Blanchon, Version 7.x)

  Board: "ESP32C6 Dev Module" (esp32-Core von Espressif, Version 3.x)
         Für Serial-Ausgabe über USB-C: Tools → "USB CDC On Boot" → Enabled
         Tools → "Partition Scheme" → "Minimal SPIFFS (1.9MB APP with OTA/...)",
         sonst ist das Programm zu gross
*/

#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <time.h>
#include "webseite.h"

// ===================== Konfiguration =====================

// WLAN-Zugangsdaten stehen in secrets.h (nicht im Repo, siehe .gitignore).
// Sie gelten, solange auf der Webseite kein anderes WLAN gespeichert wurde.
#if __has_include("secrets.h")
#include "secrets.h"
#else
const char* WIFI_SSID = "DEIN_WLAN";
const char* WIFI_PASS = "DEIN_PASSWORT";
#endif

// Haltestelle, solange auf der Webseite noch keine gewählt wurde
const char* DEFAULT_STATION = "Zürich, Bellevue";

// Name der Webseite im WLAN: http://<HOSTNAME>.local
const char* HOSTNAME = "abfahrtsanzeige";

// Eigenes WLAN, wenn das eingestellte nicht erreichbar ist
const char* AP_SSID = "Abfahrtsanzeige";

// I2C-Pins am ESP32-C6 Zero – an deine Verdrahtung anpassen
const int PIN_SDA = 0;
const int PIN_SCL = 1;

// I2C-Adresse: 0x27 (PCF8574T) oder 0x3F (PCF8574AT)
const uint8_t LCD_ADDR = 0x27;

const uint32_t FETCH_INTERVAL_MS   = 30 * 1000;  // API-Abfrage
const uint32_t DISPLAY_INTERVAL_MS = 1000;       // Anzeige neu berechnen
const uint32_t SCROLL_STEP_MS      = 400;        // lange Ziele: Zeit pro Zeichen
const uint32_t WIFI_TIMEOUT_MS     = 20 * 1000;  // Verbindungsversuch
const uint32_t WIFI_RETRY_MS       = 60 * 1000;  // neuer Versuch, solange das eigene WLAN läuft

// Zeitzone Schweiz inkl. Sommerzeit
const char* TZ_INFO = "CET-1CEST,M3.5.0,M10.5.0/3";

// =========================================================

const int LCD_COLS = 20;
const int LCD_ROWS = 4;
const int DEST_COL = 5;         // Ziel: erste Spalte und Breite
const int DEST_WIDTH = 11;
const int SCROLL_PAUSE = 4;     // Schritte Pause am Anfang und am Ende
LiquidCrystal_I2C lcd(LCD_ADDR, LCD_COLS, LCD_ROWS);

struct Departure {
  int     categoryCode;   // -1 = unbekannt
  char    number[6];
  char    dest[64];       // bereits ins LCD-Zeichensatz konvertiert
  time_t  depTime;        // fahrplanmässig + Verspätung
};

const int MAX_DEP = 10;
Departure deps[MAX_DEP];
int depCount = 0;
int shown[LCD_ROWS] = {-1, -1, -1, -1};   // Index in deps je Zeile, -1 = keine Abfahrt
bool lastFetchOk = false;

WebServer server(80);
Preferences prefs;
bool reloadNeeded = false;      // Abfahrten sofort neu laden (neue Haltestelle, neues WLAN)

String stationId;               // leer = Suche über den Namen
String stationName;
String destPrefix;              // Ort, der bei der Endhaltestelle weggelassen wird

String wifiSsid;
String wifiPass;
String newSsid;                 // auf der Webseite eingegeben, noch nicht geprüft
String newPass;
bool wifiChangeRequested = false;
String wifiError;               // letzter fehlgeschlagener Wechsel, für die Webseite
bool apActive = false;          // eigenes WLAN läuft
char apPass[9] = "";            // bei jedem Start neu, steht auf dem Display
uint32_t lastWifiTry = 0;

uint32_t lastFetch = 0;
uint32_t lastDisplay = 0;
uint32_t lastScroll = 0;

// ---------- Eigene Zeichen (Icons), 5x8 Pixel ----------

enum Icon : uint8_t { IC_TRAM = 0, IC_BUS, IC_TRAIN, IC_BOAT, IC_CABLE };

byte glyphTram[8]  = {0b01110, 0b00100, 0b11111, 0b10101, 0b11111, 0b11111, 0b01010, 0b00000};
byte glyphBus[8]   = {0b11111, 0b10001, 0b11111, 0b11111, 0b11111, 0b11111, 0b10001, 0b00000};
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

void loadWifi() {
  wifiSsid = prefs.getString("ssid", WIFI_SSID);
  wifiPass = prefs.getString("pass", WIFI_PASS);
}

// Versucht die Verbindung, blockiert höchstens WIFI_TIMEOUT_MS
bool tryWifi(const String& ssid, const String& pass) {
  lcd.clear();
  lcd.print("WLAN verbinden...");
  WiFi.mode(apActive ? WIFI_AP_STA : WIFI_STA);
  WiFi.disconnect();
  uint32_t start = millis();          // warten, bis die alte Verbindung wirklich weg ist
  while (WiFi.status() == WL_CONNECTED && millis() - start < 2000) delay(50);

  WiFi.begin(ssid.c_str(), pass.length() ? pass.c_str() : nullptr);
  start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < WIFI_TIMEOUT_MS) delay(250);
  lastWifiTry = millis();

  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WLAN fehlgeschlagen");
    WiFi.setAutoReconnect(false);     // Suchen im Hintergrund würde das eigene WLAN stören
    WiFi.disconnect();
    return false;
  }
  WiFi.setAutoReconnect(true);
  Serial.printf("WLAN ok, IP %s\n", WiFi.localIP().toString().c_str());
  return true;
}

// Nach jeder neuen Verbindung: eigenes WLAN aus, Name und Uhrzeit setzen
void onWifiConnected() {
  if (apActive) {
    WiFi.softAPdisconnect(true);
    apActive = false;
  }
  MDNS.end();
  if (MDNS.begin(HOSTNAME)) MDNS.addService("http", "tcp", 80);
  if (!timeValid()) syncTime();
  reloadNeeded = true;
}

void startAp() {
  if (!apActive) {
    if (!apPass[0]) snprintf(apPass, sizeof(apPass), "%08lu", (unsigned long)(esp_random() % 100000000UL));
    WiFi.mode(WIFI_AP_STA);
    apActive = WiFi.softAP(AP_SSID, apPass);
  }
  lcd.clear();
  if (!apActive) {
    lcd.print("Kein WLAN");
    return;
  }
  lcd.print("Kein WLAN. Verbinde:");
  lcd.setCursor(0, 1);
  lcd.print(AP_SSID);
  lcd.setCursor(0, 2);
  lcd.print("Passwort: ");
  lcd.print(apPass);
  lcd.setCursor(0, 3);
  lcd.print("http://");
  lcd.print(WiFi.softAPIP().toString());
}

// Verbindet mit dem gespeicherten WLAN, sonst startet das eigene
void connectWifi() {
  if (tryWifi(wifiSsid, wifiPass)) {
    bool wasAp = apActive;
    onWifiConnected();
    if (wasAp) showAddress();
  } else {
    startAp();
  }
}

// Wechselt auf das WLAN von der Webseite. Gespeichert wird erst, wenn es klappt.
void changeWifi() {
  delay(500);                         // Antwort an den Browser noch ausliefern
  if (tryWifi(newSsid, newPass)) {
    wifiSsid = newSsid;
    wifiPass = newPass;
    bool saved = prefs.putString("ssid", wifiSsid) == wifiSsid.length() &&
                 prefs.putString("pass", wifiPass) == wifiPass.length();
    wifiError = saved ? "" : "Das WLAN konnte nicht gespeichert werden.";
    onWifiConnected();
    showAddress();
  } else {
    wifiError = "Verbindung mit «" + newSsid + "» fehlgeschlagen. Name und Passwort prüfen.";
    connectWifi();                    // zurück ins bisherige WLAN
  }
  newPass = "";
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

// ---------- Haltestelle ----------

// Ort aus dem Namen: "Zürich, Bellevue" und "Zürich HB" -> "Zürich, "
void updateDestPrefix() {
  int end = stationName.indexOf(',');
  if (end < 0) end = stationName.indexOf(' ');
  destPrefix = (end < 0 ? stationName : stationName.substring(0, end)) + ", ";
}

void loadStation() {
  stationId = prefs.getString("id", "");
  stationName = prefs.getString("name", DEFAULT_STATION);
  updateDestPrefix();
}

String urlEncode(const String& in) {
  String out;
  char hex[4];
  for (size_t i = 0; i < in.length(); i++) {
    uint8_t c = in[i];
    if (isalnum(c) || c == '-' || c == '_' || c == '.' || c == '~') {
      out += (char)c;
    } else {
      snprintf(hex, sizeof(hex), "%%%02X", c);
      out += hex;
    }
  }
  return out;
}

// ---------- API-Abfrage ----------

// Lädt JSON von transport.opendata.ch, nur die Felder aus filter
bool getJson(const String& path, JsonDocument& filter, JsonDocument& doc) {
  if (WiFi.status() != WL_CONNECTED) return false;

  WiFiClientSecure client;
  client.setInsecure();               // kein Zertifikats-Check (einfach, für Hobby ok)

  HTTPClient http;
  http.setTimeout(10000);
  http.useHTTP10(true);               // keine Chunks, damit der Stream reines JSON ist
  if (!http.begin(client, "https://transport.opendata.ch/v1/" + path)) return false;

  int status = http.GET();
  if (status != HTTP_CODE_OK) {
    Serial.printf("HTTP-Fehler %d\n", status);
    http.end();
    return false;
  }
  DeserializationError err = deserializeJson(doc, http.getStream(),
                                             DeserializationOption::Filter(filter));
  http.end();
  if (err) {
    Serial.printf("JSON-Fehler: %s\n", err.c_str());
    return false;
  }
  return true;
}

bool fetchDepartures() {
  String path = stationId.length() ? "stationboard?id=" + stationId
                                   : "stationboard?station=" + urlEncode(stationName);
  path += "&limit=" + String(MAX_DEP) +
          "&fields[]=stationboard/categoryCode"
          "&fields[]=stationboard/number"
          "&fields[]=stationboard/to"
          "&fields[]=stationboard/stop/departureTimestamp"
          "&fields[]=stationboard/stop/delay";

  // Filter: nur diese Felder in den RAM laden (auch falls fields[] ignoriert wird)
  JsonDocument filter;
  JsonObject f = filter["stationboard"][0].to<JsonObject>();
  f["categoryCode"] = true;
  f["number"] = true;
  f["to"] = true;
  f["stop"]["departureTimestamp"] = true;
  f["stop"]["delay"] = true;

  JsonDocument doc;
  if (!getJson(path, filter, doc)) return false;

  depCount = 0;
  for (int& s : shown) s = -1;        // gilt erst wieder nach updateDisplay()
  size_t prefixLen = destPrefix.length();

  for (JsonObject item : doc["stationboard"].as<JsonArray>()) {
    if (depCount >= MAX_DEP) break;
    Departure& d = deps[depCount];

    d.categoryCode = item["categoryCode"] | -1;

    const char* num = item["number"] | "";
    strncpy(d.number, num, sizeof(d.number) - 1);
    d.number[sizeof(d.number) - 1] = '\0';

    const char* to = item["to"] | "";
    if (strncmp(to, destPrefix.c_str(), prefixLen) == 0) to += prefixLen;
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

// Sichtbarer Ausschnitt des Ziels, immer DEST_WIDTH Zeichen. Zu lange Ziele laufen
// nach links durch, mit Pause am Anfang und am Ende, und beginnen dann von vorne.
void destWindow(const Departure& d, char* out) {
  int len = strlen(d.dest);
  int offset = 0;
  int extra = len - DEST_WIDTH;
  if (extra > 0) {
    int step = (millis() / SCROLL_STEP_MS) % (extra + 2 * SCROLL_PAUSE);
    offset = constrain(step - SCROLL_PAUSE, 0, extra);
  }
  for (int i = 0; i < DEST_WIDTH; i++) {
    out[i] = offset + i < len ? d.dest[offset + i] : ' ';
  }
}

// Schreibt nur die Ziele neu, die nicht in die Spalte passen
void scrollDestinations() {
  char buf[DEST_WIDTH + 1];
  buf[DEST_WIDTH] = '\0';
  for (int row = 0; row < LCD_ROWS; row++) {
    if (shown[row] < 0 || strlen(deps[shown[row]].dest) <= (size_t)DEST_WIDTH) continue;
    destWindow(deps[shown[row]], buf);
    lcd.setCursor(DEST_COL, row);
    lcd.print(buf);
  }
}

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

  // Ziel (scrollt, wenn es länger als die Spalte ist)
  destWindow(*d, &buf[DEST_COL]);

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
  for (int& s : shown) s = -1;

  for (int i = 0; i < depCount && row < LCD_ROWS; i++) {
    // bereits abgefahrene Kurse überspringen (mehr als 30 s vorbei)
    if (deps[i].depTime < now - 30) continue;
    shown[row] = i;
    drawLine(row++, &deps[i], now);
  }

  if (row == 0) {
    lcd.setCursor(0, 0);
    lcd.print(lastFetchOk ? "Keine Abfahrten     " : "Keine Daten         ");
    row = 1;
  }
  while (row < LCD_ROWS) drawLine(row++, nullptr, now);
}

// ---------- Webseite ----------

void sendJson(int status, JsonDocument& doc) {
  String body;
  serializeJson(doc, body);
  server.send(status, "application/json; charset=utf-8", body);
}

void sendError(int status, const char* message) {
  JsonDocument doc;
  doc["error"] = message;
  sendJson(status, doc);
}

void handleGetStation() {
  JsonDocument doc;
  doc["id"] = stationId;
  doc["name"] = stationName;
  sendJson(200, doc);
}

void handleSearch() {
  String q = server.arg("q");
  q.trim();
  if (q.length() < 2 || q.length() > 80) return sendError(400, "Bitte 2 bis 80 Zeichen eingeben.");

  JsonDocument filter;
  filter["stations"][0]["id"] = true;
  filter["stations"][0]["name"] = true;
  JsonDocument doc;
  if (!getJson("locations?type=station&query=" + urlEncode(q), filter, doc)) {
    return sendError(502, "Die Fahrplanauskunft antwortet nicht.");
  }
  JsonDocument out;
  JsonArray list = out.to<JsonArray>();
  for (JsonObject st : doc["stations"].as<JsonArray>()) {
    const char* id = st["id"] | "";
    const char* name = st["name"] | "";
    if (!*id || !*name) continue;     // Adressen haben keine id
    JsonObject o = list.add<JsonObject>();
    o["id"] = id;
    o["name"] = name;
  }
  sendJson(200, out);
}

void handleSetStation() {
  String id = server.arg("id");
  String name = server.arg("name");
  name.trim();
  bool ok = id.length() > 0 && id.length() <= 12 && name.length() > 0 && name.length() <= 100;
  for (size_t i = 0; i < id.length(); i++) ok = ok && isdigit((uint8_t)id[i]);
  if (!ok) return sendError(400, "Ungültige Haltestelle.");

  if (!prefs.putString("id", id) || !prefs.putString("name", name)) {
    return sendError(500, "Speichern fehlgeschlagen.");
  }
  stationId = id;
  stationName = name;
  updateDestPrefix();
  reloadNeeded = true;                // loop() lädt die neuen Abfahrten
  Serial.printf("Haltestelle: %s (%s)\n", name.c_str(), id.c_str());
  handleGetStation();
}

void handleGetWifi() {
  JsonDocument doc;                   // das Passwort wird nie ausgegeben
  doc["ssid"] = wifiSsid;
  doc["connected"] = WiFi.status() == WL_CONNECTED;
  doc["error"] = wifiError;
  sendJson(200, doc);
}

void handleSetWifi() {
  String ssid = server.arg("ssid");
  String pass = server.arg("pass");
  if (ssid.length() < 1 || ssid.length() > 32) {
    return sendError(400, "Der WLAN-Name muss 1 bis 32 Zeichen lang sein.");
  }
  if (pass.length() != 0 && (pass.length() < 8 || pass.length() > 63)) {
    return sendError(400, "Das Passwort muss 8 bis 63 Zeichen lang sein.");
  }
  newSsid = ssid;
  newPass = pass;
  wifiError = "";
  wifiChangeRequested = true;         // loop() wechselt nach dieser Antwort
  JsonDocument doc;
  doc["ssid"] = ssid;
  sendJson(202, doc);
}

void startServer() {
  server.on("/", HTTP_GET, []() { server.send_P(200, "text/html; charset=utf-8", WEBSEITE); });
  server.on("/api/haltestelle", HTTP_GET, handleGetStation);
  server.on("/api/haltestelle", HTTP_POST, handleSetStation);
  server.on("/api/suche", HTTP_GET, handleSearch);
  server.on("/api/wlan", HTTP_GET, handleGetWifi);
  server.on("/api/wlan", HTTP_POST, handleSetWifi);
  server.onNotFound([]() { sendError(404, "Nicht gefunden."); });
  server.begin();
}

void showAddress() {
  lcd.clear();
  lcd.print("Haltestelle w\xE1hlen:");
  lcd.setCursor(0, 1);
  lcd.print(HOSTNAME);
  lcd.setCursor(0, 2);
  lcd.print(".local oder");
  lcd.setCursor(0, 3);
  lcd.print(WiFi.localIP().toString());
  delay(4000);
}

// ---------- Setup / Loop ----------

void setup() {
  Serial.begin(115200);
  prefs.begin("anzeige", false);
  loadStation();
  loadWifi();
  WiFi.persistent(false);             // Zugangsdaten verwaltet der Sketch selbst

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
  startServer();
  if (!apActive) showAddress();
}

void loop() {
  if (wifiChangeRequested) {
    wifiChangeRequested = false;
    changeWifi();
  } else if (WiFi.status() != WL_CONNECTED) {
    // Mit eigenem WLAN nur neu versuchen, wenn gerade niemand damit verbunden ist
    if (!apActive || (WiFi.softAPgetStationNum() == 0 && millis() - lastWifiTry >= WIFI_RETRY_MS)) {
      connectWifi();
    }
  }
  server.handleClient();

  if (apActive) {                     // Display zeigt die Zugangsdaten, keine Abfahrten
    delay(10);
    return;
  }

  uint32_t ms = millis();

  if (reloadNeeded) {
    reloadNeeded = false;
    depCount = 0;                     // alte Haltestelle nicht weiter anzeigen
    lcd.clear();
    lcd.print("Lade Abfahrten...");
    lastFetch = ms;
    lastFetchOk = fetchDepartures();
    lastDisplay = ms - DISPLAY_INTERVAL_MS;   // gleich neu zeichnen
  }

  if (ms - lastFetch >= FETCH_INTERVAL_MS) {
    lastFetch = ms;
    lastFetchOk = fetchDepartures();
    lastDisplay = ms - DISPLAY_INTERVAL_MS;   // gleich neu zeichnen
  }

  if (ms - lastDisplay >= DISPLAY_INTERVAL_MS) {
    lastDisplay = ms;
    if (timeValid()) updateDisplay();
  }

  if (ms - lastScroll >= SCROLL_STEP_MS) {
    lastScroll = ms;
    scrollDestinations();
  }

  delay(10);
}
