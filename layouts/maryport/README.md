# Maryport source and planning status

The owner identified **R13** as the current Maryport layout on 13 December 2026. The planner has no accepted Maryport pointer until the exact R13 geometry and its approval record are available. Keep R12 as a historical fixture for import and regression.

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

The first command verifies both source hashes, measures the source geometry and checks the historical XO3 for reverse curvature. The second maps source vertices to a fixed planning model for drawing and semantic comparison. Its endpoint tangent is the adjacent source chord. The projection connects the two closed main lines individually and the direct yard and headshunt joins. It excludes the legacy crossovers and station turnout junctions from the route graph until explicit port and facing data can be verified. The raw file preserves all detailed records. The planner's default 0.01 mm endpoint, 0.002 rad heading and 0.00001 mm⁻¹ curvature diagnostic tolerances apply to this import only. The source samples cannot certify continuous curvature or detailed pointwork.

## Candidate evidence

The original XO3 development conversation references three generated archives. `Maryport_R12_XO3_Handedness_Candidate.zip` contains the initial handedness trial. `Maryport_R12_XO3_Closer_Alignment_Pack.zip` contains the closer trial. `Maryport_R12_XO3_Site_Update.zip` contains the publication pack. The conversation describes the closer geometry as an approved planning candidate and says the Site remained at its previous track plan. The file links are scoped to that conversation. Their contents and relationship to current R13 remain unverified in the planner checkout. [Original XO3 development conversation](https://chatgpt.com/c/6b1f0083-64bc-83ed-85d8-385bf0499aa5)

The connected Sites records and local source checkout agree on live version 17, commit `14e627c4b97a21a42dd5d0d948168ab1c5791580`, published on 6 December 2026. That source labels its geometry R12 closed perimeters. [Maryport Site](https://br-baseboards.smokyburr8.chatgpt.site/#model)

The published reference results to verify against those exact inputs are 273.3 mm and 269 mm turnout moves, 31.6 mm nominal heel separation, 652.2 mm sampled radius, 605.0 mm conservative continuous radius lower bound, no crossover reversal and a retained 280 mm headshunt subsection. The imported R12 fixture keeps the original crossover reverse curvature. Full route checks, rolling-stock clearances, detailed TrackTemplate pointwork and the board-seam interface remain open.
