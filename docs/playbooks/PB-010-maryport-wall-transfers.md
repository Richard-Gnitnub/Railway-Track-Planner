# PB-010 — Maryport wall-side transfers

Keep the Maryport viewing well free of tracks, staging and cassettes. The new lift and fixed roads sit entirely below the **fixed** R13 baseboard footprint. Only the helix core may project into the well. The checker shows the depth of that projection so the owner can judge the trade-off. The existing main lines, turnouts and doorway lift-out retain their accepted geometry. [R13 acceptance and geometry hash](../../layouts/maryport/decisions/r13-owner-baseline.json)

![Matched-scale Maryport R13 plans comparing a west-wall elevator, the R600 helix and the longer oval](../../playbook/assets/maryport-wall-routes.svg)

Open the [offline wall-side checker](../../playbook/assets/maryport-wall-routes.html). Switch between the east coastal shelf, east lift connections, elevators and helices. Each option shows the fixed shelf, viewing well, trial footprint and the checks for that position.

## Fit a train elevator beneath the shelf

The **west-wall elevator** is the first candidate to survey. Its rail is 382 mm from the west wall. A level tray carries the full 1,173.644 mm reference train from an upper fixed road to a lower one. Both roads share the same alignment in plan and meet the north end of the lift. The train reverses on departure. The 1,280 mm tray and berths each leave 1,250 mm usable between end reserves. That gives **56.356 mm** spare after the reference train and 20 mm stopping allowance.

All three trials use an upper railhead **130 mm below R13** and lower railhead **415 mm below R13**, giving 285 mm of travel. The upper opening is 90 mm with a 40 mm assumed depth below R13. Allow 70 mm for stock and 5 mm for clearance, leaving 15 mm nominal margin. The 12 mm upper road stack leaves 273 mm headroom over the lower road, before brackets or equipment.

| Wall trial | Usable tray and roads | Spare after stopping allowance | Inside fixed board edge | Reach to far side of stock |
| --- | ---: | ---: | ---: | ---: |
| West, full length | 1,250 mm | 56.4 mm | 10.5 mm | 347.7 mm · passes |
| East, full length | 1,250 mm | 56.4 mm | 18.9 mm | 398.2 mm · fails |
| East, shortened | 1,210 mm | 16.4 mm | 19.5 mm | 342.9 mm · passes |

The reach trial allows 350 mm from the fascia to the far side of stock. The west and shortened east trials leave just **2.3 mm** and **7.1 mm** under that limit. The edge figures include the entire 200 mm lift guide reservation and both stacked road footprints.

The independent wall-lift trials use fixed roads below R13. Plan to load and recover stock through fascia access. No cassette or drawer travels into the well. Measure the longest actual consist before reducing berth length. Survey existing legs and braces, the lowest underside, the guide mounting space and how far a hand must reach to the far side of stock at both rail heights. The projected clearance at the door uses the accepted sweep. Check the whole leaf and any furniture or services at the lower levels on site. [Original lift operation and movement checks](PB-009-maryport-train-elevator.md#dock-transfer-and-recover)

## Connect the east lift to R13

The preferred link **extends the open end of the existing headshunt**. Move the proposed lift to x = 2,420 mm, with its south dock at y = 905.1 mm, and raise its upper dock to the R13 railhead. A 41.2 mm tangent and R600 curve give a 743.3 mm level extension to the dock. The extension starts on the accepted end bearing. The accepted headshunt and both main lines stay in place. The lift needs a new aperture in the shelf beside the mains, with guides and deck support designed around the opening. It travels **415 mm** between the R13 railhead and the lower berth. [Headshunt feed in the checker](../../playbook/assets/maryport-wall-routes.html#east-headshunt-connection)

![Three matched Maryport plans showing a headshunt extension, an in-line Up-main lift and a rejected direct ramp](../../playbook/assets/maryport-east-lift-r13.svg)

1. **Reverse clear of XO3.** Approach from the Up main via XO3, stand wholly in the goods siding, then reverse towards the headshunt. The nominal turnout model supplies two separate moves. The screened section of goods siding gives about **2,208 mm** to stand clear, subject to checking the real fouling point and actual stock. The normal headshunt requirement remains a locomotive and stopping room. The full train passes through the headshunt to the lift, without using it as a standing berth. [R13 turnout topology](../../layouts/maryport/operations.md#turnout-facing)
2. **Load at the top dock.** Continue north onto the 1,240 mm tray. The 1,210 mm usable tray holds the full 1,173.644 mm reference train with **16.4 mm** spare after the 20 mm stopping allowance. Secure the whole train and protect both throats before releasing the dock.
3. **Unload under the shelf.** Reverse south at the lower dock onto a fixed 1,210 mm usable road. It follows the curve in plan, then runs under the headshunt towards the yard. There is **zero** viewing-well intrusion and no cassette movement. The screened geometry leaves **20 mm** to the edge of the fixed shelf and about **590 mm** to the door sweep. The tightest new approach is only **4.3 mm** clear of the Up main's trial stock envelope after allowing for both trains. Mock up that passing clearance, dock alignment and the lower berth before drilling or cutting.

| Other route | Finding |
| --- | --- |
| [In-line Up-main lift](../../playbook/assets/maryport-wall-routes.html#east-inline-up) | A narrow 1,240 mm tray fits on the exact accepted Up tangent. Install two indexed joints in the Up rail and a shelf aperture. The lower train continues south along a fixed road under the Up curve. The 45 mm tray leaves only 3 mm to the adjacent Down stock envelope. Protect both Up ends and hold Down clear during a transfer. |
| [Direct ramp to the offset lift](../../playbook/assets/maryport-wall-routes.html#east-offset-ramp) | A 742 mm trial fits in plan, with only 8.8 mm of drop at 2% with eased ends. The 130 mm descent to the unchanged upper dock would need 6.80 m. |
| [Reuse the north-east door insert](../../playbook/assets/maryport-wall-routes.html#east-door-insert) | The existing Up and Down spans carry 833.1 mm and 881.8 mm of rail. A full reference train with allowance needs 1,193.6 mm. The insert still has to be removed to open the door. |

Both level connections are planning proposals. Survey the underside, board opening, adjacent stock, staging reach and protection before building either arrangement. Use TrackTemplate for the detailed geometry.

## Widen the east shelf for the coastal pair

Widen the straight east shelf from **450 to 500 mm** in the coastal proposal. Keep the wall edge fixed and move the scenic fascia **50 mm** towards the viewing well. The full-width panel runs from y = 1,050 to 2,325 mm. The widening tapers from y = 925 mm and back to the accepted edge at y = 2,450 mm. The proposal overlay preserves the accepted R13 board and track records. [Coastal shelf in the checker](../../playbook/assets/maryport-wall-routes.html#east-coastal-shelf-500)

![Maryport plan and cross-section showing the wider east shelf, seafront pair, fixed cliff and hidden train lift](../../playbook/assets/maryport-coastal-shelf.svg)

| At y = 1,695 mm | Accepted edge | Widened trial |
| --- | ---: | ---: |
| Shelf depth | 450 mm | 500 mm |
| Cross-aisle width between fascias | 1,807.4 mm | 1,757.4 mm |
| Space from fascia to the nearest stock envelope on the proposed scenic track | 23 mm | 73 mm |

The width comparison uses a 27 mm half-width for the trial stock. The visible tracks run on a gentle curve at **60 mm centres**. The seafront side has space for a sea wall and a strip of water. The fixed cliff sits between the visible pair and the **52.5 mm** centres of the straight hidden pair. The proposed extension stays about **319 mm** short of the door sweep in plan. Keep the supports within the existing footprint if the as-built frame can carry the overhang.

The 1,240 mm hidden tray fits the shared 1,286 mm accepted tangent, leaving about **46 mm** of straight in total beyond its ends. The north and south junctions therefore need space beyond the shared straight. The drawn blue rails test the coastal scene only. At each end the roads alternate Up, Down, Up, Down from the fascia to the wall. Splitting both mains into those pairs with separate flat routes needs a crossing or a different throat arrangement. Fit both throats before counting the coastal pair as a bypass. Keep the approximate **400 mm** drop as a trial until the lower roads are fitted.

The wider edge also increases horizontal reach. At the section shown, the far side of stock on the outer hidden road would be about **400 mm** from the fascia, beyond the **350 mm** recovery trial. Make the cliff or its roof removable and verify an actual recovery route before the scenic face is fixed. At the hidden pair's existing centres, two 27 mm trial half-widths overlap by 1.5 mm. Check real stock before planning to load both roads at once.

### Single-track alternative inspired by Avalanche Alley

Near Parton the Cumbrian Coast Line follows the sea wall on the single-track section known as Avalanche Alley. The model option uses that arrangement for the visible scene, with the twin-track lift behind the cliff. [Railway and Canal Historical Society route notes](https://www.rchs.org.uk/wp-content/uploads/2017/01/RCHS-NW-GROUP-2016-RAIL-TOUR-NOTES-final.pdf#page=12)

![Matched plan and shelf section showing one visible line by the water and the same two hidden lift roads](../../playbook/assets/maryport-coastal-single.svg)

On the same **500 mm** shelf, keep the cliff-side scenic road and use the space vacated by the foreground road for the shore and sea wall. At the comparison section, the available width outside the stock envelope rises from **73 to 133 mm**. The fixed cliff, door clearance and two hidden lift roads retain their trial positions. [Single-track coastal option in the checker](../../playbook/assets/maryport-wall-routes.html#east-coastal-shelf-500-single)

The single coastal route takes one train at a time. Hold an opposing train at its approach until the first one clears the route. The ends need a route into the single line from the relevant main and a way back onto the correct main. The throat work still has to establish turnout positions, any crossover or crossing, and stopping space before the single line can serve as the bypass.

## Shape the coast for a Class 37 and three Mk3s

Size the lift to the four vehicles **as coupled**. The Bachmann OO Class 37 lists 245 mm. Hornby lists 303 mm for the chosen Mk3 example, giving 1,154 mm when the four listed lengths are added. Oxford Rail lists 322 mm for its Mk3a example, giving a second sum of 1,211 mm. Neither catalogue sum measures the actual coupled rake. In the checker, start with the 1,174 mm compact trial or the 1,220 mm long trial, or enter the measured rake from end to end in running configuration. [Bachmann Class 37](https://www.bachmann.co.uk/product/category/153/class-37-0-centre-headcode-37305-br-blue/35-303) · [Hornby Mk3](https://uk.hornby.com/products/br-mk3-trailer-standard-opencoach-d-42168-era-8-r40003a) · [Oxford Rail Mk3a](https://uk.hornby.com/products/mk3a-coach-tso-br-intercity-swallow-12022-or763to002c)

| Coupled trial | Add stopping allowance | Add end reserves | Minimum tray length |
| --- | ---: | ---: | ---: |
| 1,174 mm compact | 20 mm | 15 mm at each end | 1,224 mm |
| 1,220 mm long | 20 mm | 15 mm at each end | 1,270 mm |

The earlier 1,240 mm tray leaves 16 mm spare on the compact trial and comes up 30 mm short on the long trial. The checker reports length and junction clearance separately. A tray with enough standing length can still foul a route at its end.

![Maryport east-wall lift proposals and the central sea-wall section for a Class 37 with three Mk3 coaches](../../playbook/assets/maryport-class37-coast.svg)

### Double access from both mains

The twin tray can be drawn 1,270 mm long on the common east tangent, leaving 1,240 mm usable and zero spare with the long train and stopping allowance. The double-access option tests a turnout from the Down to the coastal route as well as the connection from the Up. The added Down road crosses the Up, so the crossing needs to be on fixed rails outside the tray, with stock also clear at the dock. The south lead passes its individual plan screen. The north trial places the crossing beyond the tray but the branch still overlaps the tray by about **40 mm** after the stock allowance. A nominal **20 mm** wallward shift of the tray alone leaves about **24 mm** overlap. Moving the north toe closer to the door fails the shelf clearance check. This remains a blocked throat fit and a useful length comparison. [Double-access option in the checker](../../playbook/assets/maryport-wall-routes.html#east-class37-double)

### Single east approaches and a longer lift

The singled option gives each end one choice between the scenic route and the hidden lift road. It carries one rake at a time. The eastern Up aligns 14 mm closer to the wall between the fixed approach datums. The **1,280 mm single-road tray** gives **1,250 mm usable** and **10 mm spare** after the long trial plus stopping allowance. The R600 scenic leads have **324 mm** of straight at the north reverse and **447 mm** at the south. At least **3 mm** remains between the Mk3 trial envelope and the moving deck. The lower staging connection and real stock recovery still need fitting.

**Start the singling at XO2 on the north board and XO1 on the south board.** Use the existing crossovers to feed the Up going east. That single line continues to the two scenic junctions. The Down east of the crossovers drops out of through service in this proposal. Mark the operational closure immediately beyond the crossover, with the final rail cut and fouling protection determined from the detailed pointwork. XO3 and its goods route stay on the active Up. The north route still uses the fitted north-east insert with the door closed.

Set the route before sending a train into either singled approach, and hold opposing movements until it clears. The section around the coast remains open when the lift is down if both end turnouts are set for the scenic route. Retain the fixed R13 records for comparison and verify the new rail positions and pointwork in TrackTemplate before working on the boards. [Singled option in the checker](../../playbook/assets/maryport-wall-routes.html#east-class37-single)

### Keep the wall-side road on the north board

The wall-side track on the north board lies at y = 3,157.5 mm, **52.5 mm** closer to the wall than the inner track. The accepted source labels these rails Down and Up respectively. This proposal follows the physical wall-side track on the north board and retains the existing south-board single route from XO1. [North wall-side option in the checker](../../playbook/assets/maryport-wall-routes.html#east-class37-north-wall)

![The north wall-side proposal with a close-up of the transfer after XO2 and the north lift approach](../../playbook/assets/maryport-class37-north-wall.svg)

Keep XO2's routing. From its shared outward leg, a **465.0 mm** run with R600 reverse curves and a 305 mm tangent shifts the single line 52.5 mm towards the wall. This leaves **21.4 mm** of straight between XO2's toe and the new curves, and **21.4 mm** between the curves and the fixed door joint. Continue over the fitted wall-side rail of the door insert. The door stays closed for this route. The two superseded parallel stretches in the transition area are out of through service. Check the actual XO2 switch footprint and rail joints in detailed design.

The tray stays level and runs at **1.95° in plan** along the east shelf. The **1,330 mm raw** deck gives **1,300 mm usable** after end reserves, leaving **60 mm** after the 1,220 mm coupled train and the 20 mm stop allowance. This adds 50 mm of raw and usable length to the previous singled trial. The straight starts tangentially on the existing proposed south curve about 28 mm before its former endpoint, on the east shelf. The south-board route and its connection at XO1 stay in place. The widened shelf and central sea wall stay within the existing study footprint.

The trial coastal coach envelope clears the empty raised deck by **4.6 mm**. Hold coastal trains while the raised lift is occupied until passing clearance has been checked with actual stock. Check recovery access, guide structure and the lower dock before choosing a build geometry.

### Leave the water below the track

Use the existing bow of the single coastal road through the central scene. Follow it with a gently varying wall, set back at least 46 mm from the track centre. At the comparison section there is about **111 mm** from the fascia to the sea wall for water and shingle. Keep the track above the water and use the fixed cliff behind it to conceal the lift. Keep the scenic cap removable. Finish the cliff noses and the portals when the end pointwork and recovery paths are fitted.

The scenic wall leaves 16 mm beyond a conservative 30 mm coach band at its narrowest horizontal section. That band screens a 305 × 36 mm rigid coach with 210 mm bogie centres, static throw on R600 and 2 mm allowance. The 210 mm is a rounded OO representation of the 16 m Mk3 prototype dimension. Increasing the earlier Up-only curve trial from 27 to 30 mm uses up its previous 1.9 mm north tray margin and 2.0 mm shelf margin. Measure the actual coaches, pivots and coupler swing before fitting the portals and close crossings. [British Rail Mk3 diagram dimensions](https://gbtrains.uk/stock/ic125/) · [Previous Up-only trial](https://github.com/Richard-Gnitnub/Railway-Track-Planner/pull/27)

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
