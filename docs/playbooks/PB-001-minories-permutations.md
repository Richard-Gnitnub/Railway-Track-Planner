# PB-001 — Four Minories permutations

The [worked Minories throat](PB-001-minories.md#worked-00-bf-plan) lets trains arrive from A and depart via D at any of its three platforms. A P1 departure can use a disjoint turnout path from an arrival at P2 or P3. The four designs below retain the three berths and all six passenger movements. Each changes the use of a lead, the type of pointwork or the destinations the station serves.

All five studies use 00-BF, a 720 mm passenger set plus 20 mm stopping room, a 500 mm minimum running radius and a 600 mm overall depth cap. Measurements include staging strips. The drawings check model track centres, a common test-body envelope and platform setbacks as in the [Futers studies](PB-002-three-point.md#how-the-dimensioned-studies-are-checked). A disjoint passenger path still needs a fitted stock sweep and compatible turnout settings.

| Design | Overall length × depth | Conservative radius floor | Shortest passenger berth | Disjoint arrival–departure pairs |
| --- | ---: | ---: | ---: | ---: |
| [Worked Minories](PB-001-minories.md#worked-00-bf-plan) | 4,057.7 × 538.9 mm | 611.7 mm | 788.4 mm | 2 |
| [Single lead](#single-lead) | 3,292.7 × 411.3 mm | 611.7 mm | 788.4 mm | 0 |
| [Parcels kick-back](#parcels-kick-back) | 4,084.0 × 571.6 mm | 634.0 mm | 788.4 mm | 2 |
| [Outside double slip](#outside-double-slip) | 3,821.1 × 496.3 mm | 611.7 mm | 743.4 mm | 0 |
| [Through freight](#through-freight) | 4,688.4 × 538.9 mm | 611.7 mm | 788.4 mm | 2 |

## Single lead

East Surrey N Gauge tried removing a crossover from a Minories-inspired throat and considered using the second entry as a locomotive road. This study uses one bidirectional common lead C, one B8 crossover and the B7 fan. It saves **765.0 mm in length** while retaining the reference study’s usable platform lengths. [East Surrey N Gauge’s planning sketches](https://esngblog.com/2020/11/29/a-minories-of-my-own-1-planning/)

![Dimensioned single-lead Minories with one B8 crossover, a loco pocket and six passenger routes over a common approach](../../playbook/assets/minories-single-lead.svg)

C reaches P1 over XA and P2 or P3 over the fan. All departures return through C. Give an arrival and a departure separate time on the lead, even with both platforms available. H, on the old departure alignment, gives **112.5 mm** for a 90 mm engine and 20 mm stopping room. A light engine from H can reach C by reversing on P1. A train at the P1 clearance mark can obstruct that reversal.

## Parcels kick-back

One of Freezer’s published variations linked a two-road parcels depot to a reversing siding. This adaptation puts a B6 entrance EP on the P1 road. A second B6 at KP uses H as the common leg, and the B7 at TP divides the two depot roads. The passenger throat retains its original route choices. [East Surrey N Gauge’s account of the two-road depot](https://esngblog.com/2016/12/18/minories-1-the-original-design/)

![Dimensioned parcels variation with two reversing depot roads, a headshunt and the three passenger platforms](../../playbook/assets/minories-parcels.svg)

1. Bring the parcels train from A through XA and EP into H. Stop the whole cut clear of KP.
2. Reverse through KP and TP into Q1 or Q2. The 70 mm centres across the parcels dock leave each dock edge 24 mm from its track centre.
3. Draw the cut into H for departure. Reverse the locomotive-led consist through KP, EP and the P1 road to D. Use a second locomotive at the throat end for the handover when required.

The **470.3 mm** usable lead H fits a 90 mm loco, 260 mm of vans and 20 mm stopping room. It also holds a second 90 mm loco for the handover, which needs 460 mm. Reserving 110 mm of H for a parked pilot leaves **360.3 mm**. That is **9.7 mm short** of the ordinary coupled move. Q1 and Q2 give 460.9 and 448.5 mm respectively. When a parcels move reserves XA or the P1 throat, check it against passenger routes before admitting another train.

## Outside double slip

Freezer’s June 1976 *Minories Mk II* included a double slip, goods facilities and a longer throat. The study here isolates the slip idea in a three-platform passenger throat. Its 1:6 diamond has two fully outside slip roads in Gauge O Guild terminology. The nominal centre-lines let A reach P1 via a diagonal or P2 and P3 via the upper slip road. P1 leaves via the lower slip road. P2 and P3 depart via the other diagonal. [Railway Modeller, June 1976](https://pocketmags.com/railway-modeller-magazine/june-1976) · [Discussion of the Mk II plan](https://www.rmweb.co.uk/topic/60091-theory-of-general-minories/page/13/) · [Gauge O Guild pointwork guide](https://www.gaugeoguild.com/manual/02_2_2_Pointwork.pdf#page=9)

![Dimensioned Minories outside double slip with its four possible paths and three platform berths](../../playbook/assets/minories-outside-slip.svg)

The developed switch ports are 800 mm apart. R850 outer slip curves and R900 approach curves feed the diamond. The additional vee intersections work out at about 1:12.08 in the developed frame. The nominal gauge envelopes have a conservative 5.4 mm separation over the diamond core. The model reserves the whole slip for one move at a time. This also serialises the two outer paths that have distinct centre-lines. Fit the outside vees, switch lengths, gauge faces, check rails and actual interlocking in TrackTemplate. [Templot discussion of an outside slip](https://85a.uk/templot/archive/topics/topic_2931.php)

The overall plan saves **236.6 mm** against the worked throat. P3 has **743.4 mm** usable, just 3.4 mm above the common requirement. A 730 mm set with the same stopping allowance needs 750 mm and fails there by 6.6 mm.

## Through freight

The Model Railway Club developed its Minories to allow non-passenger trains through the station to an eastern freight connection. This study retains the worked passenger throat and extends P1 to a tangent 660 mm freight stage E. P1 retains its passenger stopping mark on the through road. The added stage increases overall length by **630.7 mm**. Depth stays at 538.9 mm. [Model Railway Club’s freight extension](https://themodelrailwayclub.org/layouts/minories/)

![Dimensioned Minories with P1 extended to eastern freight staging and the original passenger throat](../../playbook/assets/minories-through-freight.svg)

Eastbound freight uses **A, XA, P1 and E**. Westbound freight uses **E, P1 and D**. E holds a 580 mm train plus 20 mm stopping room. A train standing in P1 blocks both through moves. With P1 clear, a westbound freight has the same separate turnout path as a P1 departure and can be paired with an arrival to P2 or P3, subject to the detailed sweep check.

Regenerate the drawings with `.venv/bin/python playbook/minories_permutations.py`. Add `--check` to verify the committed assets and their geometry and route checks.
