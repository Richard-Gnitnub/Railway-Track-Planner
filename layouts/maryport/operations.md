# Maryport R13 operational topology

The turnout record binds to the accepted R13 geometry hash. It describes routes and operating conditions over the existing centrelines. The original layout and the exact archive retain their geometry and provenance. [Accepted R13 decision](decisions/r13-owner-baseline.json) · [Turnout record](operations-r13.json)

## Turnout facing

`before` and `after` refer to increasing chainage in the corresponding stored host centreline. From the common leg, a train can take either the host continuation or the diverging branch. A train approaching from either branch can reach the common leg. The two branches have no direct path through the turnout.

| Turnout | Host | Common side | Diverging branch endpoint |
| --- | --- | --- | --- |
| T1 | Down main | Before | Platform line start |
| T2 | Down main | After | Platform line end |
| XO1 Down | Down main | After | XO1 start |
| XO1 Up | Up main | Before | XO1 end |
| XO2 Down | Down main | Before | XO2 start |
| XO2 Up | Up main | After | XO2 end |
| XO3 Up | Up main | Before | XO3 start |
| XO3 yard | Goods siding | After | XO3 end |

The T1, T2, XO1 and XO2 entries use the archived toe datums and branch directions carried forward from the native layout. The original builder reflected the southern group to obtain the northern group. At the T1 and T2 toes, the display samples have a short backward chord. The facing evidence uses the continuing branch and the native turnout orientation. XO3 uses the accepted nominal toe and branch directions in the closer alignment. The contact radii identify the recorded host and branch contact at each toe in the sampled plan. [Historical source and replay](historical-xo3/README.md)

At the R13 yard toe, the headshunt and XO3 both leave towards the east and south. The common leg leads towards the deeper goods siding. An approach from XO3 can enter the goods siding. A later movement to the headshunt requires a reversal after clearing the turnout. The R12 operating description placed the headshunt on the common leg and applies to that historical geometry. R13 provides nominal connectivity. Native blades, flangeways and actual reversing clearance still require verification. [R13 source status](README.md)

## Door and lift-out

The source fixes both Up and Down insert endpoints at the original west and east cut faces. With the insert fitted, the door stays closed and both rail spans are available. Lift the insert clear of its pins and stow it before opening the door. With the insert removed, both rail spans are unavailable. The sweep checks both fixed approaches and the fixed geometry. A fitted insert and open door are incompatible in the source geometry. [R12 release drawings](https://br-baseboards.smokyburr8.chatgpt.site/#model) · [Original verification](source/Maryport_R12_Verification.json)

The fitted-open assessment returns an error status with three blocking clearance findings. Both main-line centre routes and the fitted deck intersect the sweep. In the removed state, the rail sections are absent from route search and the sweep is checked against the retained approaches and benchwork. The archived raw validation remains available. The operating assessment excludes a sampled route contact only inside its declared turnout area and reports contacts elsewhere.

Run the fitted assessment from the repository root after project setup.

```sh
.venv/bin/railway-plan maryport layouts/maryport/state.json --lift-out fitted --door closed
```

Add `--from-port NE-UP.east.deck --to-port NE-UP.west.deck` to check the direct Up insert span. To assess door access, use `--lift-out removed --door open`. A query between fixed approach ports can include a separate route around a main loop. The deck-port query isolates the insert span itself.

Query the nominal move from XO3 into the deeper goods siding with `--from-port XO3.start --to-port GOODS-SIDING.end`. Querying `HEADSHUNT.end` as the destination rejects a direct movement from that same approach. It requires a separate reverse move after clearing the turnout. The route search describes geometry and facing. It does not establish stock fit, physical switch detection or an interlock.
