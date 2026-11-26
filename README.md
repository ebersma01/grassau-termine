# Grassau Termine

Veranstaltungskalender für Grassau am Chiemsee und die Umgebung (etwa 50 km: Chiemsee, Chiemgau,
Achental, Traunstein, Rosenheim, Wasserburg bis Kufstein und Salzburg), als Web-App für Browser und iPhone.

Die App ist ein Ableger von [München Termine](https://github.com/ebersma01/muenchen-termine) und
funktioniert genauso.

- `app/` – die Web-App (wird über GitHub Pages veröffentlicht)
- `collector/` – der Sammler, der die Quellen durchsucht und `app/data/events.json` schreibt
- `.github/workflows/collect.yml` – sammelt täglich neue Termine, auch von Hand startbar
- `.github/workflows/pages.yml` – stellt die App nach jeder Änderung online

## Termine sofort neu sammeln

GitHub → Reiter **Actions** → **Termine sammeln** → **Run workflow**. Nach einigen Minuten ist die App aktualisiert.

## Auf dem iPhone installieren

Die App-Adresse in Safari öffnen → Teilen-Symbol → **Zum Home-Bildschirm**.
