# PB-009 — Maryport full-train elevator

This chapter records the original centre-aisle trial. The [wall-side study](PB-010-maryport-wall-transfers.md) applies the later requirement to keep the viewing well clear, with all lift equipment and roads under the fixed baseboards.

A single level tray can transfer the historical reference train **285 mm** down to staging. Both fixed roads run north from the same end of the lift, so the train reverses direction as it leaves. This trial uses a separate upper cassette feed. Getting stock between the cassette and the existing railway requires separate handling. The survey datum and room outline come from the accepted Maryport R13 baseline. [R13 acceptance and geometry hash](../../layouts/maryport/decisions/r13-owner-baseline.json)

![Accepted Maryport R13 room plan with an independent train elevator, stacked fixed roads and the lift in section](../../playbook/assets/maryport-train-elevator.svg)

The checker shows the elevator at each landing and in transit. Enter your train length, stock height and measured underside depth. Try an unlocked dock, a train partly across the joint or an occupied receiving road to see which movements each condition blocks. [Interactive elevator checker](../../playbook/assets/maryport-train-elevator.html)

## Fit a full train

The lift runs north–south at x = 1,450 mm. Its tray runs from y = 240 to 1,520 mm. Each fixed road starts at y = 1,521 mm, across a nominal 1 mm rail joint, and runs to y = 2,801 mm. The two roads share the same centreline in plan at different heights. The tray and each fixed road have **1,280 mm** of rail. Allow **15 mm at each end** to leave **1,250 mm usable**.

| Check | Nominal result |
| --- | ---: |
| Historical train over couplings | 1,173.644 mm |
| Required with 20 mm stopping allowance | 1,193.644 mm |
| Spare on tray and either fixed road | **56.356 mm** |
| Upper cassette railhead relative to R13 | −130 mm |
| Lower staging railhead relative to R13 | −415 mm |
| Vertical travel | **285 mm** |

Measure the longest intended consist over couplings. The historical figure sets a reproducible test case. Both roads must be able to hold that train fully clear of the joint. For comparison, a straight drive-through version with one full holding road at each end and two nominal 1 mm joints needs **3,842 mm**. That exceeds the 3,340 mm north–south room span by **502 mm**, before allowing space at the walls. [Historical train and Maryport room dimensions](../../layouts/maryport/README.md#historical-r12-source) · [Gateway NMRA guidance on staging length and access](https://www.gatewaynmra.org/1999/designing-model-railroad-operations/#:~:text=Hidden%20Staging)

## Dock, transfer and recover

1. Dock and lock the empty tray at the upper road. With the joint aligned, drive the train south onto the tray.
2. Stop with the entire consist inside the usable standing length. Confirm that nothing spans the joint, secure the train on the tray, then protect the fixed approaches before releasing the dock.
3. Lower the tray with train movements blocked. At the lower road, prove alignment and the dock lock. Confirm that the receiving road is clear before releasing the train to reverse north.
4. To retrieve the train, load from the lower road, raise the tray and reverse north onto the upper road. The lift preserves the orientation of the consist. A locomotive that led onto the tray will trail on departure.

Treat a wrong-level, unlocked or moving tray as a closed route. A train spanning the joint blocks lift movement. An occupied destination blocks unloading. Reserve space at the dock for positive stops, repeatable rail alignment and a practical way to confirm the train is wholly aboard. Provide access to both rail ends so an operator can see, rerail or remove stock at either level. Check loaded tray deflection, guide and support space, and lock and occupancy behaviour before committing to the location.

The Proses MTE-240 demonstrates the same full-consist principle with a single moving platform feeding fixed lower storage. Rosewarne Junction documents why stable alignment and an interlock matter on a working vertical traverser. At Moor Street the model lift carries one wagon, with a lower traverser distributing wagons to the shed sidings. [Proses single-platform elevator](https://proseshobby.com/products/mte-240-model-train-elevator-lower-level-storage) · [Rosewarne Junction vertical traverser](https://www.rosewarnejunction.me.uk/vertical-traverser/#:~:text=Electrical%20Interlocking) · [Moor Street low-level goods study](PB-006-moor-street-goods.md)

## Allow for the shelf, guides and aisle

Use the R13 railhead as the zero datum. The default trial uses a **40 mm** depth to the existing underside, **70 mm** stock height, **5 mm** extra clearance and a **12 mm** new railhead-to-underside deck stack. The south **210 mm** of the moving tray runs below the R13 shelf. At the top stop the shelf leaves **90 mm** over the lift railhead, giving **15 mm** margin. The top stop has enough clearance with up to **55 mm** of measured R13 underside depth. At 60 mm it misses the target by **5 mm**. At the lower stop the shelf leaves **375 mm** over the tray. Where the fixed roads stack, the lower railhead sits **273 mm** below the assumed underside of the upper road.

The tray is 120 mm wide in plan. The trial guide structure reserves 200 mm overall and keeps four upright footprints 10 mm clear of the tray edges. At y = 900 mm the guide envelope leaves about **801 mm** to the west fascia and **750 mm** to the east fascia. The fixed road ends **89 mm** short of the north shelf, too narrow to walk through. The guide and fixed roads clear the accepted door sweep in plan. Check how operators reach both aisles with the lift, staging and actual room obstructions in place.

Both sides of the fixed lower road face the central aisle in this trial. Its 120 mm deck puts the rail centre 60 mm inside either edge. Mock up the upper and lower rail heights from the floor and try reaching the far side of the widest vehicle and the docked joint. Keep the recovery side free of guide bracing and account for the height of the upper fascia and any equipment below it.

Moving the same lift west to x = 650 mm opens up the east aisle. The west guide then comes within **1.3 mm** of the fascia at y = 900 mm, the staging edge crosses the fascia by **2.4 mm**, and one upright projects below the goods siding. The central alignment offers room to access both sides without placing a guide upright below the accepted shelves in plan.

## Compare the elevator with the longer south-east oval

| | Train elevator | Longer south-east oval |
| --- | --- | --- |
| Comparison railheads below R13 | Upper cassette 130 mm, lower staging 415 mm | Upper mouth 115 mm, lower staging 415 mm |
| Transfer | Level rails and a 285 mm lift | R600 oval, 95 mm pitch and 2.00% grade |
| Train movement | Stop wholly on the tray, wait for the dock and reverse | Run through the oval under the locomotive’s own power |
| Space to verify | Dock and guide frame, lower road access and through aisle | Inner bearings, lower staging access and clearances between decks |

The elevator avoids an uphill start and the oval’s running resistance. It adds a train-length moving assembly and consumes central aisle space. The oval’s 12 mm deck gives a **5.9 mm** nominal margin at its tightest checked crossing. The elevator needs its own checks against the R13 shelf, its guide frame and the fixed upper road over lower staging. Survey the lowest actual underside, existing legs and reachable recovery height. Carry forward the accepted centrelines and use TrackTemplate for detailed drawing. [Longer oval clearance and access](PB-007-maryport-se-helix.md#support-the-longer-oval-and-reach-the-lower-staging)

## Verify the assets

```sh
.venv/bin/railway-plan recover layouts/maryport/state.json
.venv/bin/python playbook/maryport_train_elevator.py --check
```
