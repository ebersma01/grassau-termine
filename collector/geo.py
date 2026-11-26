"""Orte: Koordinaten suchen (OpenStreetMap/Nominatim, mit Zwischenspeicher) und pruefen, ob ein
Termin in der Gegend liegt (Umkreis MAX_KM um die Ortsmitte von Grassau)."""
import json
import math
import os
import re
import time

import requests

HOME_CITY = "Grassau"
CENTER = (47.7808, 12.4497)  # Kirchplatz Grassau
MAX_KM = 50  # Wunsch Matthias 26.11.2026

# Orte im Umkreis mit ungefaehrer Ortsmitte. Treffer im Text => Termin gilt als "in der Gegend".
# Die Koordinaten bestimmen ausserdem, welcher Ort in der App neben dem Termin steht.
PLACES = {
    "Grassau": (47.7808, 12.4497), "Rottau": (47.7889, 12.3972), "Mietenkam": (47.7920, 12.4670),
    "Übersee": (47.8197, 12.4844), "Feldwies": (47.8380, 12.4600), "Marquartstein": (47.7586, 12.4642),
    "Staudach-Egerndach": (47.7833, 12.4917), "Staudach": (47.7833, 12.4917), "Egerndach": (47.7700, 12.5000),
    "Unterwössen": (47.7333, 12.4667), "Oberwössen": (47.7100, 12.4750), "Schleching": (47.7233, 12.3958),
    "Ettenhausen": (47.7300, 12.4100), "Reit im Winkl": (47.6772, 12.4703), "Bernau am Chiemsee": (47.8114, 12.3753),
    "Bernau": (47.8114, 12.3753), "Aschau im Chiemgau": (47.7764, 12.3225), "Aschau": (47.7764, 12.3225),
    "Sachrang": (47.6950, 12.2650), "Frasdorf": (47.8000, 12.2833), "Prien am Chiemsee": (47.8556, 12.3461),
    "Prien": (47.8556, 12.3461), "Rimsting": (47.8806, 12.3361), "Breitbrunn": (47.8850, 12.3900),
    "Gstadt": (47.8833, 12.4167), "Herrenchiemsee": (47.8603, 12.4019), "Herreninsel": (47.8603, 12.4019),
    "Fraueninsel": (47.8756, 12.4239), "Frauenchiemsee": (47.8756, 12.4239), "Chieming": (47.8897, 12.5222),
    "Grabenstätt": (47.8453, 12.5428), "Erlstätt": (47.8500, 12.5800), "Bergen": (47.8100, 12.5900),
    "Vachendorf": (47.8400, 12.6050), "Siegsdorf": (47.8222, 12.6458), "Traunstein": (47.8686, 12.6436),
    "Ruhpolding": (47.7647, 12.6464), "Inzell": (47.7628, 12.7517), "Seebruck": (47.9372, 12.4817),
    "Seeon": (47.9733, 12.4422), "Seeon-Seebruck": (47.9372, 12.4817), "Truchtlaching": (47.9500, 12.5100),
    "Traunreut": (47.9636, 12.5933), "Nußdorf": (47.9061, 12.5975), "Surberg": (47.8700, 12.7000),
    "Bad Endorf": (47.9103, 12.2969), "Eggstätt": (47.9250, 12.3800), "Höslwang": (47.9550, 12.3300),
    "Samerberg": (47.7833, 12.2000), "Hittenkirchen": (47.8600, 12.3200), "Kössen": (47.6700, 12.4050),
    "Walchsee": (47.6519, 12.3175), "Schwendt": (47.6300, 12.4200), "Hochfelln": (47.7639, 12.5600),
    "Rosenheim": (47.8561, 12.1289), "Kolbermoor": (47.8500, 12.0670), "Bad Aibling": (47.8640, 12.0100),
    "Stephanskirchen": (47.8550, 12.1830), "Riedering": (47.8380, 12.2080), "Söchtenau": (47.9300, 12.2300),
    "Prutting": (47.8950, 12.2050), "Halfing": (47.9530, 12.2770), "Amerang": (48.0000, 12.3050),
    "Wasserburg am Inn": (48.0600, 12.2330), "Wasserburg": (48.0600, 12.2330), "Obing": (48.0000, 12.4050),
    "Pittenhart": (47.9750, 12.3600), "Schnaitsee": (48.0700, 12.3650), "Trostberg": (48.0280, 12.5570),
    "Altenmarkt an der Alz": (48.0000, 12.5400), "Altenmarkt": (48.0000, 12.5400), "Tacherting": (48.0800, 12.5700),
    "Palling": (48.0000, 12.6400), "Tittmoning": (48.0630, 12.7680), "Waging am See": (47.9330, 12.7330),
    "Waging": (47.9330, 12.7330), "Taching": (47.9600, 12.7300), "Teisendorf": (47.8500, 12.8200),
    "Anger": (47.8000, 12.8600), "Piding": (47.7670, 12.9150), "Bad Reichenhall": (47.7250, 12.8770),
    "Bayerisch Gmain": (47.7170, 12.9000), "Schneizlreuth": (47.6900, 12.8000), "Freilassing": (47.8400, 12.9800),
    "Ainring": (47.8130, 12.9400), "Berchtesgaden": (47.6300, 13.0020), "Bischofswiesen": (47.6500, 12.9500),
    "Marktschellenberg": (47.6970, 13.0430), "Salzburg": (47.8000, 13.0440), "Wals": (47.7830, 12.9670),
    "Großgmain": (47.7230, 12.9070), "Lofer": (47.5830, 12.6950), "Unken": (47.6480, 12.7290),
    "Waidring": (47.5830, 12.5670), "St. Ulrich am Pillersee": (47.5600, 12.5700), "Fieberbrunn": (47.4770, 12.5450),
    "St. Johann in Tirol": (47.5230, 12.4240), "Kirchdorf in Tirol": (47.5570, 12.4430), "Kitzbühel": (47.4460, 12.3920),
    "Oberndorf in Tirol": (47.4980, 12.3900), "Going": (47.5150, 12.3350), "Ellmau": (47.5130, 12.3000),
    "Scheffau": (47.5300, 12.2500), "Söll": (47.5040, 12.1920), "Ebbs": (47.6300, 12.2130), "Kufstein": (47.5830, 12.1700),
    "Niederndorf": (47.6560, 12.2140), "Erl": (47.6880, 12.1820), "Kiefersfelden": (47.6130, 12.1880),
    "Oberaudorf": (47.6480, 12.1730), "Flintsbach": (47.7240, 12.1240), "Brannenburg": (47.7390, 12.1040),
    "Nußdorf am Inn": (47.7430, 12.1530), "Neubeuern": (47.7740, 12.1390), "Raubling": (47.7900, 12.1100),
    "Rohrdorf": (47.7980, 12.1700), "Bad Feilnbach": (47.7730, 12.0100), "Bayrischzell": (47.6730, 12.0130),
    "Fischbachau": (47.7170, 11.9500), "Schliersee": (47.7360, 11.8600), "Miesbach": (47.7890, 11.8340),
    "Bad Endorf": (47.9103, 12.2969), "Kienberg": (48.0400, 12.4600), "Grabenstätt": (47.8453, 12.5428),
    "Kirchanschöring": (47.9500, 12.8330), "Fridolfing": (48.0000, 12.8300),
    "Kampenwand": (47.7550, 12.3500), "Hochgern": (47.7350, 12.5100), "Chiemsee": (47.8800, 12.4300),
    "Chiemgau": (47.8000, 12.5000), "Achental": (47.7500, 12.4500),
}
# Orte klar ausserhalb: ohne Ort aus der Gegend im Text wird so ein Termin aussortiert
OUTSIDE = [
    "München", "Muenchen", "Munich", "Augsburg", "Ingolstadt", "Landshut", "Regensburg", "Passau", "Nürnberg",
    "Altötting", "Burghausen", "Mühldorf", "Erding", "Freising", "Ebersberg", "Grafing", "Holzkirchen",
    "Bad Tölz", "Tegernsee", "Garmisch", "Starnberg", "Innsbruck", "Wien", "Linz", "Graz", "Hallein",
    "Zell am See", "Saalfelden", "Wörgl", "Berlin", "Hamburg", "Köln", "Frankfurt", "Stuttgart", "Zürich",
]
_PLACE_RE = re.compile(r"(?<![A-Za-zÄÖÜäöüß])(" + "|".join(map(re.escape, sorted(PLACES, key=len, reverse=True))) + r")(?![A-Za-zäöüß])", re.I)
_OUT_RE = re.compile(r"\b(" + "|".join(map(re.escape, OUTSIDE)) + r")\b", re.I)
# Grobe Namen (Gegend, Berge) taugen nicht als Ortsangabe in der App
_COARSE = {"Chiemsee", "Chiemgau", "Achental", "Hochfelln", "Kampenwand", "Hochgern"}
_CANON = {"Prien": "Prien am Chiemsee", "Bernau": "Bernau am Chiemsee", "Aschau": "Aschau im Chiemgau",
          "Staudach": "Staudach-Egerndach", "Egerndach": "Staudach-Egerndach", "Herreninsel": "Herrenchiemsee",
          "Frauenchiemsee": "Fraueninsel", "Seebruck": "Seeon-Seebruck", "Seeon": "Seeon-Seebruck",
          "Rottau": "Grassau", "Mietenkam": "Grassau", "Feldwies": "Übersee", "Oberwössen": "Unterwössen",
          "Ettenhausen": "Schleching", "Erlstätt": "Grabenstätt", "Hittenkirchen": "Bernau am Chiemsee"}
_TOWNS = {n: c for n, c in PLACES.items() if n not in _COARSE and n not in _CANON}
for _n, _c in PLACES.items():
    _TOWNS.setdefault(_CANON.get(_n, _n), _c)


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def in_area(text):
    return bool(_PLACE_RE.search(text or ""))


def mentions_outside(text):
    m = _OUT_RE.search(text or "")
    return m.group(1) if m else None


def region_of(text, lat=None, lng=None):
    """Name des naechstgelegenen Ortes (z. B. 'Grassau', 'Prien am Chiemsee'), sonst ''."""
    if lat and lng:
        return min(_TOWNS, key=lambda n: km((lat, lng), _TOWNS[n]))
    for m in _PLACE_RE.finditer(text or ""):
        name = next((p for p in PLACES if p.lower() == m.group(1).lower()), m.group(1))
        if name not in _COARSE:
            return _CANON.get(name, name)
    return ""


class Geocoder:
    """Nominatim (OpenStreetMap). Hoechstens eine Anfrage pro Sekunde, Ergebnisse werden in
    data/geocache.json gespeichert, damit jede Adresse nur einmal gesucht wird."""

    def __init__(self, path, max_new=150):
        self.path = path
        self.max_new = max_new
        self.new = 0
        self.last = 0
        try:
            with open(path, encoding="utf-8") as f:
                self.cache = json.load(f)
        except (OSError, json.JSONDecodeError):
            self.cache = {}

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=0, sort_keys=True)
        os.replace(tmp, self.path)

    def lookup(self, query):
        if not query:
            return None
        key = query.strip().lower()
        if key in self.cache:
            return self.cache[key]
        if self.new >= self.max_new or os.environ.get("NO_GEOCODE"):
            return None
        wait = 1.1 - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        self.last = time.time()
        self.new += 1
        res = None
        try:
            r = requests.get("https://nominatim.openstreetmap.org/search", params={
                "q": query, "format": "json", "limit": 1, "countrycodes": "de,at",
                "viewbox": "11.8,48.2,13.1,47.4", "bounded": 0,
            }, headers={"User-Agent": "ChiemgauEventsCollector/1.0 (private, non-commercial)"}, timeout=20)
            data = r.json()
            if data:
                res = {"lat": round(float(data[0]["lat"]), 5), "lng": round(float(data[0]["lon"]), 5),
                       "address": data[0].get("display_name", "")}
        except Exception:
            return None
        self.cache[key] = res
        return res
