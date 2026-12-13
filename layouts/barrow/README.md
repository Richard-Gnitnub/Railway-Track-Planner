# Barrow source intake

**R17** is the approved Barrow-in-Furness alignment. **R19** remains an engineers' yard study. Barrow is a separate layout with its own geometry, decisions and constraints. The R17 lock specifies 60 mm between P1 and D1 at TO3 and 55 mm between the parallel D1 and D2 roads. TO3 uses a nominal 1:7.1 crossing. [Barrow owner-private Site](https://barrow-in-furness-layout.smokyburr8.chatgpt.site/)

The exact `source/Barrow_R17_Approved_Baseline.zip` came from the read-only source of Site v2 at `594137ee0342b871043fecb74af389a417d6f0b8`. Its SHA-256 is `1417ba5d0058821e8e4a551dc662ce5e8ce7160af4925f058e2948be2652c999`, matching the Site's `scripts/download-hashes.json`. The archive includes the native FreeCAD model, the lock with exact pointwork datums and ordered-wire fingerprint, the pointwork drawings and the original verifier. Keep the native model authoritative for Barrow. The Site's display data remain derived.

A fresh source-verifier run passed all four file hashes, the ordered native wire hash, all seven switch toes and theoretical crossings, both spacing properties, and the measured 60 mm P1 to D1 datum. The ten locked wires are made entirely of line segments. `source/r17-wires.json` stores every ordered native vertex and reproduces the native fingerprint exactly. Run the following commands to replay the checks on Linux with the FreeCAD 1.1.4 Flatpak installed.

```sh
barrow_temp=$(mktemp -d)
unzip -q layouts/barrow/source/Barrow_R17_Approved_Baseline.zip -d "$barrow_temp"
flatpak run --filesystem="$barrow_temp:ro" --env=QT_QPA_PLATFORM=offscreen \
  --command=python3 org.freecad.FreeCAD \
  "$barrow_temp/Barrow_R17_Approved_Baseline/verify_r17.py" --freecad-lib /app/freecad/lib
cp scripts/extract_barrow_r17.py "$barrow_temp/"
flatpak run --filesystem="$barrow_temp:ro" --env=QT_QPA_PLATFORM=offscreen \
  --command=python3 org.freecad.FreeCAD "$barrow_temp/extract_barrow_r17.py" \
  "$barrow_temp/Barrow_R17_Approved_Baseline/Barrow_OO_R17_TO3_60mm_Centres.FCStd" \
  --freecad-lib /app/freecad/lib > "$barrow_temp/r17-wires.json"
cmp "$barrow_temp/r17-wires.json" layouts/barrow/source/r17-wires.json
```

The standalone planner verifies the source and projects the running roads, sidings, crossovers, room, platforms and pointwork datums without FreeCAD. All projected elements are fixed. Endpoint tangents come from the adjacent source chord. The 640 mm import diagnostic uses the lowest recorded pointwork radius. It does not establish a minimum for every Barrow route. The planner has no active Barrow revision pointer pending the operational port mapping and planner acceptance.

```sh
.venv/bin/python -m railway_track_planner.barrow layouts/barrow/source --layout > /tmp/barrow-r17.json
```
