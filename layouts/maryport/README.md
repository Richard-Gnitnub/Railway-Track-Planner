# Maryport source and planning status

## Accepted R13

On 13 December 2026 the owner designated the closer XO3 alignment in the supplied site-update ZIP as the current Maryport R13 baseline. The exact archive member is `Maryport_R12_XO3_Closer_Alignment.json`, with embedded revision `R12-XO3-CLOSER-ALIGNMENT` and SHA-256 `0ed68f0a7b67b9c3ce41b051d12b2e7370d41ba569e63efe3b6b4451189b5840`. The archive retains those original bytes and labels. The owner decision binds them to the R13 planner record. [Accepted state](state.json) · [Owner decision](decisions/r13-owner-baseline.json)

```sh
.venv/bin/railway-plan recover layouts/maryport/state.json
.venv/bin/python -m railway_track_planner.maryport \
  layouts/maryport/historical-xo3/Maryport_R12_XO3_Site_Update.zip --r13 --layout
```

The R13 projection retains the sampled centreline, room and fixed interfaces. The archive is authoritative for the full source, including the XO3 cubic coefficients. R13 accepts nominal alignment. The hash-pinned operating model describes eight nominal turnout connections and the two lift-out states. Detailed XO3 switch and crossing geometry, swept stock clearance and the track joint at the retained seam remain open. [Operating model](operations.md) The general validator reports seven junction intersections, two static door-sweep conflicts and nine sampled-curvature advisories. Eight of the nine mandatory findings also appear in the R12 projection. The new finding marks the moved XO3 yard junction. [R13 validation findings](validation-r13.json) · [Junction and door-sweep review](../../docs/evidence/maryport-r13/README.md)

## Historical R12 source

`source/` contains the unchanged track geometry and release verification report from `Documents/ChatGPT/Model Railway Baseboards/maryport-r12/`. The geometry SHA-256 is `7db794c362545901b1f979b10460d85e18f66aba1d809f22c9527d43a0403f71`. The report SHA-256 is `4e7d26016866aaf08691b1c1d3475d28c929ad64f1d30eaa4cedc1579665dac0`. The geometry also matches the member `Maryport_R12_Baseboards/Maryport_R12_Geometry.json` in the separate `Maryport_R12_Baseboards_and_Lift_Out.zip`. The archive SHA-256 is `88c6f5991e4c2308d1367c656e2fc835f2b156514a7066fbf0fe013a699ce70e`.

The original `build_maryport_r12.py` was replayed in a temporary Python 3.12 environment with NumPy 2.2.6. It reproduced both included hashes using the R11 input (`0ff026acfcaa64e3dc2ba2d1913ff6926bd2e89c272d78061eb03d8c68b27c86`) and the approved lift-out input (`6631ca0abdc346bc5d9e8f59314ee3f6df8ecabeeec54550e3987a00dfa6f45f`). The earlier R07 display and R11 track records contain the same original XO3 and headshunt paths. The released Maryport Baseboards structural trials through B13 and B14 reference track layout R12. The structural trial labels identify board revisions.

Model geometry uses millimetres, with the south-west room corner as the origin, positive X east and positive Y north. The room measures 2,750 × 3,340 mm. The OO profile uses 1:76.2 and 16.5 mm gauge. The original samples establish 52.5 mm between the main lines on the south straight. The source uses a 600 mm overall curvature threshold, a 615 mm goods-siding design radius and a 650 mm headshunt design radius. It records a local 50 mm headshunt centre spacing and a local 95 mm fascia-follow target. The sampled minimum fascia margins are listed under `metrics.fascia_margins_mm` in the original source. The usable platform berth is 1,250 mm and the design train length is 1,173.644 mm. The original usable headshunt subsection is 280 mm. Apply these values only when working with this historical source. Recover the corresponding constraints separately for R13.

## Reproduction

Run these commands from the planner repository root.

```sh
.venv/bin/python -m railway_track_planner.maryport layouts/maryport/source
.venv/bin/python -m railway_track_planner.maryport layouts/maryport/source --layout > /tmp/maryport-r12.json
```

The first command verifies both source hashes, measures the source geometry and checks the historical XO3 for reverse curvature. The second maps source vertices to a fixed planning model for drawing and semantic comparison. Its endpoint tangent is the adjacent source chord. The raw R12 projection connects the two closed main lines individually and the direct yard and headshunt joins. The separate R13 operating model supplies the intended turnout routes and removable track sections. The raw file preserves all detailed records. The planner's default 0.01 mm endpoint, 0.002 rad heading and 0.00001 mm⁻¹ curvature diagnostic tolerances apply to this import only. The source samples cannot certify continuous curvature or detailed pointwork.

## Historical XO3 replay

The supplied [site-update ZIP](historical-xo3/Maryport_R12_XO3_Site_Update.zip) contains the exact original R12, the handedness-only trial, and the closer alignment now designated R13. The original R12 member has the same SHA-256 as the preserved R12 source. The handedness trial reversed the main turnout hand and left reverse curvature in the crossover. The archived generator rebuilt the closer line from the original R12 and handedness trial at the prescribed toe positions. Both resulting JSON files matched byte-for-byte.

The independent audit checked complete records across both steps. All 17 declared fixed records remained exact. The revised headshunt path adds a local feed while retaining all 2,565 original headshunt samples and the 280 mm usable subsection. The main and yard toes moved 273.309 and 269.000 mm longitudinally from the handedness trial. The nominal heel-to-XO1 gap is 31.632 mm. The XO3 minimum sampled analytical radius is 652.239 mm and the conservative continuous lower bound is 605.007 mm. The cubic coefficients confirm no reverse curvature on nominal XO3. The sampled approach and headshunt checks passed at a 6 mm chord span.

See [verification results](historical-xo3/verification.json) and the [replay procedure](historical-xo3/README.md).
