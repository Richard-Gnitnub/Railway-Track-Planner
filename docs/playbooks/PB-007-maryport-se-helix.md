# PB-007 — Maryport south-east oval helix

An independent upper cassette feed gives the south-east oval a conditional **1.5 mm** clearance margin in the worked case. The short Up-main approach reaches the existing shelf too high. The long Down-main approach gains more drop, with a clear structural route through the existing shelf footprint still to resolve. All three options are planning overlays on [accepted Maryport R13](../../layouts/maryport/state.json).

![Matched Maryport approaches and railhead profiles, with a comparison of four cassette clearance designs](../../playbook/assets/maryport-se-helix.svg)

Download the [standalone clearance checker](../../playbook/assets/maryport-se-helix.html) and open it in a browser. Choose an approach and enter stock height, extra clearance allowance, existing underside depth and new deck stack. The independent feed also lets you set its upper mouth below R13 and select a cassette clearance option. Select a clearance row to locate the constraint in plan and profile.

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

## Increase cassette clearance

The controlling space is between new decks. The original layout offers **76.5 mm** there and **85.0 mm** below the existing shelf. Lowering the entire cassette route opens more space under R13, while the 76.5 mm gap between new decks stays the same.

The checker compares these designs using 70 mm stock, 5 mm vertical allowance, 40 mm R13 underside depth and a 115 mm upper mouth drop for the default trial. The plan and profile update for the selected design. Use the deck-stack field to try a measured assembly. The comparison rows use the stack specified for each design.

| Cassette design | Pitch / grade | North–south deck length | Clear below the limiting new deck | Tightest margin | Lower staging railhead relative to R13 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, 12 mm stack | 90 mm / 2.00% | 1,665 mm | 76.5 mm | +1.5 mm | −400.0 mm |
| 8 mm stack | 90 mm / 2.00% | 1,665 mm | 80.5 mm | +5.5 mm | −400.0 mm |
| 95 mm pitch, original footprint | 95 mm / 2.11% | 1,665 mm | 81.4 mm | +6.4 mm | −415.8 mm |
| 95 mm pitch, longer oval | 95 mm / 2.00% | 1,790 mm | 80.9 mm | +5.9 mm | −415.0 mm |

An 8 mm stack needs enough stiffness within that full railhead-to-underside dimension. Place supports outside the swept envelope where possible, and include the lowest fasteners and wiring in the measurement. A measured 10 mm stack on the original route would give about **3.5 mm** margin.

Both 95 mm options give 285 mm of core rise over three turns and retain the 1,250 mm usable staging roads. For the 2.11% option, test the longest set starting uphill on R600. To stay at 2.00%, add 125 mm to each oval straight. The deck reaches 125 mm farther north and the tightest point moves to the upper approach over the oval. The 2.00% option puts the lower staging 15 mm below the original proposal. Verify reach to the lower rails and space around the longer oval.

To test a combination, select the longer oval and enter an 8 mm deck stack. With the other defaults, the active margin becomes **9.9 mm**. The assumed R13 shelf then leaves almost the same margin as the tightest new-deck gap.

## Verify the assets

```sh
.venv/bin/railway-plan recover layouts/maryport/state.json
.venv/bin/python playbook/maryport_se_helix.py --check
```
