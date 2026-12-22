# VeSKi – Web

Dieses Repository veröffentlicht den Browserexport des Vehicle Simulation Kit (VeSKi).
Der bearbeitbare Projektstand und die Blender-Quelldateien liegen getrennt in einem
privaten Arbeitsrepository.

Die Simulation wird nach dem ersten Deployment unter
<https://miwehle.github.io/vehicle-simulation-kit-web/> bereitgestellt.

Der Ordner `site/` wird automatisch erzeugt. Änderungen daran werden nicht von Hand
gepflegt.

## Einfach fliegen am Lake Tekapo

- [Cessna 172P](https://miwehle.github.io/vehicle-simulation-kit-web/experimental/?flight=../experimental-landscape/flight.json)
- [F-15C](https://miwehle.github.io/vehicle-simulation-kit-web/experimental/?flight=../experimental-landscape/f15-flight.json)

Beim Pages-Deploy wird das neueste veröffentlichte Tekapo-Release mit einem Tag nach dem Muster `bases-tekapo-full-detail-streaming-*` verwendet. Es liefert ein ZIP namens `tekapo_full_detail_streaming-<Version>.zip`. GitHub liefert Größe und SHA-256 des Assets. Der Deploy prüft das ZIP und erzeugt die beiden Flugprofile mit demselben Landschaftspaket.

Der Deploy erzeugt auch die [Tekapo-Downloadseite](https://miwehle.github.io/vehicle-simulation-kit-web/tekapo-downloads.html). Das gemeinsame Paket für Web und Desktop heißt `tekapo_full_detail_streaming-<Version>-bc1-web.zip`. Die Seite wählt seine höchste veröffentlichte Version unabhängig vom älteren BC1-Komplettpaket und vom JPEG-Paket für die Fluglinks. Die Downloadlinks zeigen direkt auf die Release-Assets. Kleine `-bc1-web-update.zip`-Pakete können allein in einem weiteren Tekapo-Release erscheinen. Die Downloadseite zeigt das neueste passende Update und behält das vollständige Paket für Erstinstallationen. Die direkten Fluglinks verwenden bis zum nächsten vollständigen JPEG-Release weiterhin ihr bisheriges Landschaftspaket.
