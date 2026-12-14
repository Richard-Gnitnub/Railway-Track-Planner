# Maryport XO3 study assets

Use these files with the [worked example](../../maryport-xo3-worked-example.md), [full crossover fit](../../maryport-xo3-full-fit.md) and [timbering chapter](../../timbering.md).

| Asset | Use |
| --- | --- |
| [Frozen R13 DXF](frozen-r13.dxf) | Import as background shapes in model millimetres. The file includes accepted Workington centreline samples, fixed board seam and fascia, toe markers and nominal cut markers. It uses simple ASCII LINE entities. The floating check line from (720, 460) to (820, 460) measures 100 mm. The cross markers and check line are drawing guides. |
| [Nominal comparison diagram](vee-comparison.svg) | Locate the study on R13 and compare the two local continuation residuals at the frozen yard cut. |
| [Numerical evidence](measurements.json) | Read raw nominal coordinates, directed headings, curvature and residuals. Eastbound signs are used throughout the file. |
| [Native Templot trial record](templot-trials.json) | Compare the regular and curviform readouts from the same B-7 seed and verify its placement and settings. |
| [Full fit diagram](full-fit.svg) | Inspect the whole crossover, the common yard host and the measured overlap at the frozen yard cut. |
| [Full fit record](full-fit.json) | Compare native branch and host fits, settings, connector cuts, the raised-track assumption and export hashes. |
| [Full fit overlay](full-fit-overlay.dxf) | Import the trial centreline layers and frozen comparison lines into Templot. Templot imported 3,919 shapes. |
| [Crossover timbering diagram](timbering-overlay.svg) | See the two native turnout timber sets against frozen R13, with three overlaps highlighted. |
| [Timber overlap record](timbering-overlay.json) | Read the measured timber-body intersections, DXF precision and pinned source hashes. |

The DXF is a cropped reference at the original room coordinates. Import at 100% with zero shifts. No background track segment is translated, scaled or refitted. Templot5 5.62.a imported all 5,010 LINE entities. Its first shape readback ran from (1092.000, 235.000) to (1091.650, 235.000), matching the DXF coordinates. The toe and cut marks identify distinct datums. The file contains no construction rail template.

The generator uses the exact archived quintic for the yard host and the accepted piecewise cubics for XO3. It finds the intersection of the yard's south gauge line and branch's north gauge line using half-gauge offsets. Both local continuations start at the corresponding branch-centreline pose and travel the same accepted arc length to the frozen yard cut. The regular-like sample carries the yard host's curvature law. The curviform-like sample holds the nominal branch's local curvature. The original comparison geometry is never written into the accepted layout.

Regenerate the reference, diagram and measurements from the planner checkout with its virtual environment.

```sh
.venv/bin/python playbook/maryport_xo3_assets.py
```

The generator verifies canonical layout SHA-256 `8e3cad0d317b4cbb1bae9f123be0cea06c26ff3f27d83420d024dca546027f6f` and archive member SHA-256 `0ed68f0a7b67b9c3ce41b051d12b2e7370d41ba569e63efe3b6b4451189b5840` before writing study files.
