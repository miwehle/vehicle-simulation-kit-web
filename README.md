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

Der Deploy erzeugt auch die [Tekapo-Downloadseite](https://miwehle.github.io/vehicle-simulation-kit-web/tekapo-downloads.html). Für BC1 verwendet sie das veröffentlichte Asset `tekapo_full_detail_streaming-<Version>-bc1.zip` mit der höchsten Paketversion. Die JPEG-Version für die Fluglinks wird separat gewählt. Die Downloadlinks zeigen direkt auf die Release-Assets.
