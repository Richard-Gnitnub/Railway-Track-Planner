# PB-002 worked example — A 2,150 mm turnout ladder

Chris Mears reduced Ian Futers's passenger plans to a shared approach and two berths, then used a train length to compare what each arrangement could do. This original example takes the service ladder from [PB-002](PB-002-three-point.md) and gives it a shelf outline, fixed turnouts, centre-line geometry and standing marks. [Prince Street, *Track planning from Gladstone to Victoria Park*](https://princestreet.wordpress.com/2011/12/07/track-planning-from-gladstone-to-victoria-park/) · [Prince Street, *Design. Edit. Design. Repeat.*](https://princestreet.wordpress.com/2015/02/07/design-edit-design-repeat/)

![Two dimensioned shelf plans at a common scale. The mixed B6, B7 and B8 ladder leaves about 505 mm on its shortest road. The all-B8 ladder leaves about 382 mm.](../../playbook/assets/futers-worked-ladder.svg)

## Set the limits

All dimensions are in model millimetres. This exercise assumes **00-BF**, 4 mm/ft, 16.5 mm gauge and a 1.3 mm crossing flangeway. Pick an unjoggled REA B switch with a regular RAM 1:6, 1:7 or 1:8 vee. The main road through each turnout is straight. Use **500 mm** as the minimum running centre-line radius and **50 mm** between parallel track centres. Those are exercise settings. [00-BF dimensions](https://85a.uk/00-sf/dimensions.php) · [Turnout geometry](../../playbook/turnout-geometry.md)

The visible shelf is **2,150 × 250 mm**. A straight **520 mm staging lead** connects to C beyond the left edge and lies outside that footprint. The first toe is 70 mm into the shelf at a centre line 50 mm from the edge. All four stops are 20 mm short of the far edge. Size each berth for a **480 mm** self-propelled set over couplings plus **20 mm** stopping allowance. The staging lead can also hold the whole set clear of the first turnout for an A-to-C-to-B reversal. [Arrangements and movement checks](PB-002-three-point.md)

## Fit the roads

These reference values come from straight-host Templot5 5.62.a templates with automatic regular entry. The virtual lead is the distance from the switch toe to the theoretical fine point. The radius is the reported minimum on the centre line. The drawing reconstructs each branch from the information panel's rounded circle centres and radii, a nominal 1:32 switch toe deflection and the regular crossing tangent. [Native readback and drawing coordinates](../../playbook/assets/futers-b-turnouts.json) · [Martin Wynne on reported radii](https://85a.uk/templot/archive/topics/topic_397.php)

| Turnout | Virtual lead | Minimum native centre-line radius | Turnout-road exit angle |
| --- | ---: | ---: | ---: |
| B6 | 197.27 mm | 863.09 mm | 9.46° |
| B7 | 211.34 mm | 1,224.18 mm | 8.13° |
| B8 | 224.56 mm | 1,683.21 mm | 7.13° |

Take the angled branch at **300 mm** along the host from its toe, beyond the vee joint in each template. Extend it on its tangent, then use an opposite-hand **600 mm** circular arc to reach the next parallel road. Put the next toe **45 mm** after that arc ends. This makes the straight entry to each following turnout explicit. A longer vee can increase the radius within a turnout while consuming more shelf length at the same centre spacing.

For B6, the branch is about **33.73 mm** from the host at the 300 mm datum. At exit angle `θ = arctan(1/6)`, the return arc supplies `600 × (1 − cos θ)`, about **8.16 mm**, of the 50 mm offset. The tangent supplies the remaining offset in about **49.3 mm** of travel. The return arc meets the parallel road about **447.3 mm** from the toe, at zero heading. Calculate the same quantities for B7 and B8 before choosing the sequence. [Templot Companion, crossing forms](https://85a.uk/templot/companion/real_track.php)

## Check radius and room to stand

For this comparison put each standing mark at the first station where its adjacent road runs parallel. The last return governs both S1 and S2, so they share the shortest standing length. These are provisional planning datums. TrackTemplate handles detailed drawings and CAD. Check actual fouling positions, swept stock clearance, couplers through the reverse bends and the switch toe deflection before using the marks.

| Candidate | Tightest running radius | Shortest standing length | Result |
| --- | ---: | ---: | --- |
| B6, B7, B8 with 600 mm returns | 600 mm | 505.4 mm | Passes both exercise limits. |
| B8, B8, B8 with 600 mm returns | 600 mm | 381.6 mm | Radius passes. Standing length fails. |
| B6, B7, B8 with 450 mm returns | 450 mm | 537.8 mm | Standing length passes. Radius fails. |

For the mixed ladder, the successive toes are near **70, 562 and 1,095 mm** from the shelf entrance. The last return reaches parallel near **1,625 mm**, leaving about **5 mm** over the required standing length.

Regenerate the original plan with `.venv/bin/python playbook/futers_worked.py` from the repository root. The branch coordinates are drawing samples. The return radius, tangent joins and standing lengths use the analytic curves in the planner.
