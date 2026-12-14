# PB-007 — Maryport south-east circular helix access

The **R750 single-track circle** is the only circular trial here that fits both a 2% core grade and a 350 mm far-side staging reach. Its nominal vertical margin is **1.5 mm**. The [longer oval](PB-007-maryport-se-helix.md#support-the-longer-oval-and-reach-the-lower-staging) gives **5.9 mm** under the same trial dimensions. All proposals overlay the fixed [accepted Maryport R13](../../layouts/maryport/state.json).

![Four matched Maryport plans comparing circular helix approaches, inboard supports and lower staging](../../playbook/assets/maryport-se-circular-access.svg)

Download the [interactive checker](../../playbook/assets/maryport-se-helix.html#circles-r750) and open it in a browser. Choose **South-east circular comparison**, then select a case. Switch between support positions, lower staging access, the drawer stroke and the limiting clearance point on the plan. The checker accepts measured stock height, allowance, underside, deck stack and reach.

## Compare the lower exits

All four cores rise 270 mm. The three singles are 50 mm from the east and south walls at the deck edge. The twin circle is 60 mm from the east wall and 50 mm from the south wall. The review uses a separate upper cassette feed and a proposed lower road at a different height. The upper mouth is 115 mm below the R13 railhead in the base trial. See the [helix comparison](PB-007-helices.md) for the original core parameters.

| Circle | Core grade | Tightest nominal vertical margin | Far-side staging reach | Trial outcome |
| --- | ---: | ---: | ---: | --- |
| R600 single | 2.39% | +1.2 mm | 326 mm west | Reach fits. Grade exceeds 2%. |
| R750 single | 1.91% | +1.5 mm | 254 mm east | Grade and reach fit. The vertical margin is small. |
| R950 single | 1.81% | +11.1 mm | 389 mm east | Grade and vertical margin fit. Fixed front access exceeds the reach trial. |
| R750/R810 twin | 1.91% / 1.77% | About +1.5 mm | 416 / 476 mm east | Grades fit. Both fixed staging roads exceed the reach trial. |

**R600.** The upper and lower mouths share the west tangent. The independent lower exit makes a westward R600 return and reaches the same west staging position used in the longer oval study. The 2.39% result leaves this version outside the 2% design target.

**R750.** A tight R600 lower return that cuts inside the circle fails the vertical check by **23.6 mm**. The checked alternative follows a lower R750 semicircle, then uses two opposed R600 curves with a 260 mm straight between them. The 230 mm inward shift puts the east staging at x=2,420 mm and reduces the far-side reach to **254 mm**. The study rejects one inboard bearing near the exit. Test deflection over the resulting longer bearer interval, about **1,178 mm** along the core.

**R950.** Two and a half turns put the lower mouth on the opposite side. A 105 mm inward shift after the exit puts the east staging at x=2,545 mm. Its far-side reach still exceeds 350 mm. Survey an alternative access position along the east side before choosing this option.

**Twin circle.** The 60 mm centres retain **6 mm** nominal lateral clearance with the two 27 mm half-envelopes. The two concentric lower exits reach a common level of **439.5 mm below R13**. Reserve an unobstructed route to both lower roads. The outer berth is the harder one to reach.

## Reserve supports and screen a draw-out tray

The support footprints are inboard of the running envelope. The tightest tested bearing clearance is about **10.5 mm** in plan for the single tracks and **4.5 mm** for the twin circle. Measure existing legs, braces and the lowest underside before fitting an independent carrier. Bearing locations and intervals describe the plan geometry. Loads, stiffness and fasteners need their own design.

The drawer screen checks the far edge of the fascia, the entire sideways sweep, trial post footprints, projected deck headroom and the existing door swing. It uses a 100 mm single-road tray or a common 160 mm twin-road tray, with a 10 mm trial space behind the tray at full travel. The west R600 tray clears in plan at **375 mm** travel, with **26 mm** behind it. All three east-side tray sweeps enter the accepted door swing. The R750 and twin tray also fail the nominal deck headroom check, at **69.5 mm** and **67.5 mm** above the moving railhead. The R950 sweep intersects a proposed post. Keep those drawers out of the design as drawn. For a cleared arrangement, withdraw a loaded tray only after the train is wholly on it and the approach is isolated. [Support and access study for the oval](PB-007-maryport-se-helix.md#support-the-longer-oval-and-reach-the-lower-staging)

The clearance model uses 70 mm stock, 5 mm extra vertical allowance, a 40 mm R13 railhead-to-underside depth and a 12 mm new deck stack in the base case. The reach trial measures to the far side of stock in plan. Survey the lowest support and try actual coupling and retrieval at staging height. Fit the construction details in TrackTemplate.

```sh
.venv/bin/railway-plan recover layouts/maryport/state.json
.venv/bin/python playbook/maryport_se_helix.py --check
```
