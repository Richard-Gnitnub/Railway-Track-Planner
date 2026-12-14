# PB-006 — One-wagon undercroft

The goods-only model uses a **1,480 × 320 mm** footprint, including the feed cassette, for an upper receiving road, a wagon lift and a lower shed. Both levels share the same footprint. The upper approach sweeps round an R3,200 curve. The lower road bends towards the fascia on an R3,300 curve, leaving both unloading spots on straight track.

![Matched-scale upper and lower plans, with an R3,200 upper approach and a 106 mm vertical wagon lift](../../playbook/assets/moor-street-undercroft.svg)

Shed A provides the precedent. Wagons came down from the upper goods yard, with capstans and a separate horizontal traverser distributing them below. This model condenses that operation into a single lower road with two tandem wagon spots. A hand-operated rope or wagon handler represents the capstan. The road entrance at the open fascia gives the loading scene a Park Street side. [GWR account of the lift and lower shed](https://www.warwickshirerailways.com/gwr/moorstreet-gwr-article2.htm) · [Prototype section and photo](https://www.warwickshirerailways.com/gwr/gwrms1204.htm)

| Check | Model | Trial requirement |
| --- | ---: | ---: |
| Shared board and staging envelope | 1,480 × **320 mm** | Depth under 600 mm |
| Tightest running radius | **3,200 mm** | At least 500 mm |
| Upper cassette staging | 350 mm | 90 mm pilot + two 72 mm wagons + 20 mm stop allowance |
| Lift rail between end reserves | 104 mm | One 72 mm wagon + 20 mm stop allowance |
| Lower wagon spots | 106 mm each | One 72 mm wagon + 20 mm stop allowance at each spot |
| Railhead drop and nominal space below the upper deck | 106 and 93 mm | 56 mm test van before reach, obstructions and mechanism checks |

1. The pilot pushes the leading wagon to the upper landing and uncouples behind the cage mouth. Draw the wagon onto the locked lift. Hold the remaining stock on the upper road.
2. Close both landing stops and secure the wagon before lowering. Open the lower mouth after the lift seats and locks at the lower rail height and the fixed road is clear.
3. Draw the first wagon to the far spot with the rope. Spot the second wagon nearer the lift. The near wagon blocks access to the far wagon, so collect it first and return it via the lift.

The 112 mm cage has 4 mm reserved at each end. It takes wagons up to 84 mm with the 20 mm stopping allowance. A 90 mm wagon needs 110 mm and fails by 6 mm. The route checks also block a lift in transit, an unlocked or wrong-height landing, an occupied receiving road and an occupied near spot during a far-spot move.

The plan reserves a 52 mm cage frame width and a 1 mm nominal rail break at each landing. The 93 mm headroom uses a 13 mm upper railhead-to-underside stack. Design fascia access around the wagon and rope, and keep the roof over the shed removable. Confirm the actual loaded profile, reach, landing registration and bottom overtravel before fitting the mechanism. Use TrackTemplate for detailed track drawing.

Regenerate the illustration with `.venv/bin/python playbook/moor_street_undercroft.py`. Add `--check` to verify the committed artwork and the geometry and operating cases.
