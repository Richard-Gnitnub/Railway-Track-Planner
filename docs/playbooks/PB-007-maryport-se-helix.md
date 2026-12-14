# PB-007 — Maryport south-east oval helix

An independent upper cassette feed gives the south-east oval a conditional **1.5 mm** clearance margin in the worked case. The short Up-main approach reaches the existing shelf too high. The long Down-main approach gains more drop, with a clear structural route through the existing shelf footprint still to resolve. All three options are planning overlays on [accepted Maryport R13](../../layouts/maryport/state.json).

![Matched Maryport plans and railhead profiles comparing the cassette feed, short Up-main lead and long Down-main lead](../../playbook/assets/maryport-se-helix.svg)

Download the [standalone clearance checker](../../playbook/assets/maryport-se-helix.html) and open it in a browser. Choose an approach and enter stock height, extra clearance allowance, existing underside depth and new deck stack. The independent feed also lets you set its upper mouth below R13. Select a clearance row to locate the constraint in plan and profile.

## Work the approaches

The R600 oval runs north–south, with **50 mm** from the outer deck edge to the south and east walls. Its deck occupies **1,665 mm north–south by 1,300 mm east–west**. Two 365 mm straights connect the semicircles. Each of the three turns runs 4,500 mm horizontally and rises or falls 90 mm at 2%. The two helix mouths share their plan position and bearing, with **270 mm** between their railheads. The approaches use tangent straights and arcs and 300 mm linear transitions between level track and grade. [Helix geometry and pitch](PB-007-helices.md)

| Approach | Upper lead | Upper mouth / level lower staging relative to R13 | Vertical result with trial dimensions |
| --- | ---: | ---: | --- |
| Independent upper cassette | 1.88 m | −115 / −400 mm | 85.0 mm below the existing shelf at the limiting overlap. The tightest new-deck clearance is 76.5 mm, giving 1.5 mm margin. |
| Short east Up-main lead | 1.81 m | −29.6 / −314.6 mm | The helix is 39.6 mm below R13 at the first shelf overlap. A 40 mm underside reaches the new railhead. |
| Long wall-side Down-main lead | 6.05 m | −115.0 / −424.0 mm | 96.1 mm clear at the first fixed rail overlap. The south mouth is 0.05 mm short of the 75 mm target. The upper lead also needs a continuous clear corridor through the shelf footprint. |

**Independent feed.** The level cassette road enters from the aisle, eases down and feeds the south-facing upper mouth. The lower lead continues south through 50 mm of tangent before an R600 U-turn to staging below the west side. Each level staging road gives **1,250 mm usable** after end reserves and fits the historical 1,173.6 mm reference train plus 20 mm stopping allowance. Allow separate handling to transfer stock from the existing railway.

**Live connections.** The east Up option reserves a south-facing takeoff on a fixed tangent and reaches the upper mouth through opposed R600 curves separated by 260 mm of straight track. The north Down option reserves a west-facing takeoff, follows the north, west and south sides of the room and enters the south tangent heading east. Its lower lead runs north along the east side and reaches 1,250 mm of usable staging. A normal arrival to the north takeoff from the east uses the fitted lift-out with the door closed. Both live takeoffs need pointwork designed around the fixed host centreline. [R13 lift-out operation](../../layouts/maryport/operations.md#door-and-lift-out)

## Check the vertical envelope

Use R13 railhead as the trial zero. Enter the distance down to the lowest underside, beam, wire or bracket wherever the new track overlaps the existing shelf. The default is **40 mm**, with **70 mm** stock, **5 mm** extra allowance and a **12 mm** new railhead-to-underside assembly. Nominal space within the regular core is 90 − 12 = 78 mm. The clearance check also compares separate passes at bends and joins. A projection of 2 mm below the assumed new assembly exceeds the independent route’s tightest margin.

The overlay samples the new centrelines at intervals of at most 3 mm against the R13 board outline and track bands. The provisional stock half-width is 27 mm and the new deck half-width is 50 mm. The rail-overlap row and the shelf row measure different plan constraints. Use the shelf row to test a continuous underside and survey any open route through a board footprint separately. The input dimensions describe the review case. Site heights, support positions, vehicle sweep and coupler motion need measurement. Fit pointwork and construction details in TrackTemplate. [R13 acceptance and geometry hash](../../layouts/maryport/decisions/r13-owner-baseline.json) · [Around-room incline alternative](PB-008-room-incline.md)

## Verify the assets

```sh
.venv/bin/railway-plan recover layouts/maryport/state.json
.venv/bin/python playbook/maryport_se_helix.py --check
```
