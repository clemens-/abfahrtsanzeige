#pragma once
// Webseite für Haltestelle und WLAN, wird vom ESP unter "/" ausgeliefert
const char WEBSEITE[] PROGMEM = R"HTML(<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Abfahrtsanzeige</title>
<style>
:root{color-scheme:light dark}
body{font:17px/1.45 system-ui,sans-serif;max-width:30rem;margin:0 auto;padding:1.5rem 1rem}
h1{font-size:1.4rem;margin:0 0 1rem}
h2{font-size:1.15rem;margin:2.5rem 0 .5rem}
label{display:block;margin:.8rem 0 .3rem}
#form{display:flex;gap:.5rem}
#wlan input{width:100%;box-sizing:border-box}
#wlan button{margin-top:1rem}
input{flex:1;min-width:0}
input,button{font:inherit;padding:.6rem .8rem;border:1px solid #888;border-radius:.4rem}
button{cursor:pointer}
ul{list-style:none;padding:0;margin:1rem 0}
li button{width:100%;text-align:left;margin-bottom:.4rem}
</style>
</head>
<body>
<h1>Abfahrtsanzeige</h1>
<p>Aktuelle Haltestelle: <strong id="aktuell">…</strong></p>
<form id="form">
<input id="q" type="search" aria-label="Neue Haltestelle" placeholder="z. B. Zürich, Bellevue" minlength="2" maxlength="60" required>
<button>Suchen</button>
</form>
<p id="status" role="status"></p>
<ul id="liste"></ul>
<h2>WLAN</h2>
<p>Eingestelltes WLAN: <strong id="ssidAktuell">…</strong></p>
<form id="wlan">
<label for="ssid">Name des neuen WLANs (2,4 GHz)</label>
<input id="ssid" maxlength="32" autocapitalize="off" autocorrect="off" spellcheck="false" autocomplete="off" required>
<label for="pass">Passwort (bei offenem WLAN leer lassen)</label>
<input id="pass" type="password" minlength="8" maxlength="63" autocomplete="off">
<button>WLAN wechseln</button>
</form>
<p id="wlanStatus" role="status"></p>
<script>
const $ = id => document.getElementById(id);
async function api(url, opt) {
  let r;
  try { r = await fetch(url, opt); } catch (e) { throw new Error("Die Anzeige ist nicht erreichbar."); }
  const d = await r.json();
  if (!r.ok) throw new Error(d.error);
  return d;
}
async function waehlen(st) {
  $("status").textContent = "Speichern…";
  try {
    const d = await api("/api/haltestelle", {method: "POST", body: new URLSearchParams(st)});
    $("aktuell").textContent = d.name;
    $("liste").replaceChildren();
    $("q").value = "";
    $("status").textContent = "Gespeichert. Die Anzeige lädt die neuen Abfahrten.";
  } catch (e) { $("status").textContent = e.message; }
}
$("form").onsubmit = async ev => {
  ev.preventDefault();
  $("status").textContent = "Suchen…";
  $("liste").replaceChildren();
  try {
    const treffer = await api("/api/suche?q=" + encodeURIComponent($("q").value));
    $("status").textContent = treffer.length ? "Haltestelle antippen:" : "Keine Haltestelle gefunden.";
    for (const st of treffer) {
      const b = document.createElement("button");
      b.textContent = st.name;
      b.onclick = () => waehlen(st);
      const li = document.createElement("li");
      li.append(b);
      $("liste").append(li);
    }
  } catch (e) { $("status").textContent = e.message; }
};
$("wlan").onsubmit = async ev => {
  ev.preventDefault();
  $("wlanStatus").textContent = "Senden…";
  try {
    const d = await api("/api/wlan", {method: "POST", body: new URLSearchParams({ssid: $("ssid").value, pass: $("pass").value})});
    $("pass").value = "";
    $("wlanStatus").textContent = "Die Anzeige wechselt jetzt zu «" + d.ssid + "». Klappt es, zeigt das Display die neue Adresse. Sonst kehrt sie ins bisherige WLAN zurück, lade dann diese Seite neu.";
  } catch (e) { $("wlanStatus").textContent = e.message; }
};
api("/api/wlan").then(d => {
  $("ssidAktuell").textContent = d.ssid + (d.connected ? "" : " (nicht verbunden)");
  $("wlanStatus").textContent = d.error;
}, e => $("wlanStatus").textContent = e.message);
api("/api/haltestelle").then(d => $("aktuell").textContent = d.name, e => $("status").textContent = e.message);
</script>
</body>
</html>)HTML";
