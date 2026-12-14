# PB-010 — Maryport wall-side transfers

Keep the Maryport viewing well free of tracks, staging and cassettes. The new lift and fixed roads sit entirely below the **fixed** R13 baseboard footprint. Only the helix core may project into the well. The checker shows the depth of that projection so the owner can judge the trade-off. The existing main lines, turnouts and doorway lift-out retain their accepted geometry. [R13 acceptance and geometry hash](../../layouts/maryport/decisions/r13-owner-baseline.json)

![Matched-scale Maryport R13 plans comparing a west-wall elevator, the R600 helix and the longer oval](../../playbook/assets/maryport-wall-routes.svg)

Open the [offline wall-side checker](../../playbook/assets/maryport-wall-routes.html). Switch between elevators and helices. Each option shows the fixed shelf, viewing well, trial footprint and the checks for that position.

## Fit a train elevator beneath the shelf

The **west-wall elevator** is the first candidate to survey. Its rail is 382 mm from the west wall. A level tray carries the full 1,173.644 mm reference train from an upper fixed road to a lower one. Both roads share the same alignment in plan and meet the north end of the lift. The train reverses on departure. The 1,280 mm tray and berths each leave 1,250 mm usable between end reserves. That gives **56.356 mm** spare after the reference train and 20 mm stopping allowance.

All three trials use an upper railhead **130 mm below R13** and lower railhead **415 mm below R13**, giving 285 mm of travel. The upper opening is 90 mm with a 40 mm assumed depth below R13. Allow 70 mm for stock and 5 mm for clearance, leaving 15 mm nominal margin. The 12 mm upper road stack leaves 273 mm headroom over the lower road, before brackets or equipment.

| Wall trial | Usable tray and roads | Spare after stopping allowance | Inside fixed board edge | Reach to far side of stock |
| --- | ---: | ---: | ---: | ---: |
| West, full length | 1,250 mm | 56.4 mm | 10.5 mm | 347.7 mm · passes |
| East, full length | 1,250 mm | 56.4 mm | 18.9 mm | 398.2 mm · fails |
| East, shortened | 1,210 mm | 16.4 mm | 19.5 mm | 342.9 mm · passes |

The reach trial allows 350 mm from the fascia to the far side of stock. The west and shortened east trials leave just **2.3 mm** and **7.1 mm** under that limit. The edge figures include the entire 200 mm lift guide reservation and both stacked road footprints.

The roads stay fixed in operation. Plan to load and recover stock through fascia access. No cassette or drawer travels into the well. This is an independent feed below R13, with no rail connection to the accepted mains in the study. Measure the longest actual consist before reducing berth length. Survey existing legs and braces, the lowest underside, the guide mounting space and how far a hand must reach to the far side of stock at both rail heights. The projected clearance at the door uses the accepted sweep. Check the whole leaf and any furniture or services at the lower levels on site. [Original lift operation and movement checks](PB-009-maryport-train-elevator.md#dock-transfer-and-recover)

## Measure what each helix puts into the well

The checker compares a pose against each side wall for the four circular cores and for each oval variant with its long axis running either way. It screens positions every 50 mm along the wall, plus both extreme positions. Among the door-clear trials it keeps the position with the smallest overhang. A second trial puts the deck against the wall to show the effect of removing the 50 mm set-back. Each intrusion measures the greatest horizontal distance from the accepted fascia to the deck or rail at one-millimetre north–south intervals.

| Helix core | Core grade | Deck into well, west | Deck into well, east |
| --- | ---: | ---: | ---: |
| R600 circle | 2.39% | 774 mm | 890 mm |
| R750 circle | 1.91% | 1,096 mm | 1,200 mm |
| R950 circle | 1.81% | 1,527 mm | 1,600 mm |
| R750/R810 twin circle | 1.91% / 1.77% | 1,209 mm | 1,300 mm |
| 90 mm oval, north–south | 2.00% | 827 mm | 900 mm |
| 95 mm oval, original north–south footprint | 2.11% | 827 mm | 900 mm |
| 95 mm longer oval, north–south | 2.00% | 838 mm | 900 mm |
| 95 mm longer oval, east–west | 2.00% | 1,264 mm | 1,380 mm |

The west **R600 circle** is the smallest trial. Its deck reaches **711 mm** into the well even in the wall-contact trial. The longer north–south oval’s west trial puts its rail centreline **788 mm** into the well. A rectangle entirely inside the R13 fascia intersects the outer deck perimeter for every room-contained position and orientation of the studied cores. Moving a helix along the wall can reduce its projection. The tested sizes still cross the well.

The R600 circle’s three turns reach 270 mm at 2.39%, above the 2% trial grade. The north–south 90 mm oval is the least intrusive trial that meets 2%. The longer 95 mm oval adds 5 mm of pitch and about 11 mm of west-side projection. Its earlier south-east fit had 5.9 mm nominal clearance margin at its tightest crossing. Changing the wall position needs a new approach and vertical clearance check. [Circular access and grade](PB-007-maryport-circular-access.md) · [Longer oval clearances](PB-007-maryport-se-helix.md#support-the-longer-oval-and-reach-the-lower-staging)

The placement screen shows the helix cores only. Upper feed, lower exits, approaches, layover roads and recovery equipment must remain below the fixed baseboard footprint in any further design. The [earlier room incline](PB-008-room-incline.md) is a separate route concept, with door and support checks still required.

## Reproduce the plans

```sh
.venv/bin/railway-plan recover layouts/maryport/state.json
.venv/bin/python playbook/maryport_wall_routes.py --check
```

The generator uses the accepted R13 feature coordinates. Detailed track and support drawings follow in TrackTemplate after selecting a route and measuring the room.
