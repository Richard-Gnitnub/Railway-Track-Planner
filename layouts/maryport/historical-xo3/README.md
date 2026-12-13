# Maryport XO3 historical replay

The original archive is preserved byte-for-byte, including the file name and internal revision that use R12. The owner selected the closer alignment inside this archive as [Maryport R13](../state.json). The [owner decision](../decisions/r13-owner-baseline.json) binds the exact archived source to the canonical planner hash.

That link is the reason to use a repository. A future session can recover the accepted R13 geometry without inferring its identity from an old ZIP name. A change to a fixed element or an attempt to substitute the historical R12 projection fails the regression checks.

## Check the exact source and historical result

From the planner repository root, run the audit with the normal planner environment.

```sh
archive=layouts/maryport/historical-xo3/Maryport_R12_XO3_Site_Update.zip
.venv/bin/python -m railway_track_planner.maryport_xo3 "$archive"
```

The audit verifies the outer manifest and inner fingerprints, the three revision records, exact scope preservation, all nominal XO3 cubic intervals, and the sampled curvature. [Verification record](verification.json)

To rerun the archive's generator, use an isolated Python 3.12 environment with the recorded dependencies.

```sh
python3.12 -m venv build/maryport-xo3-replay
build/maryport-xo3-replay/bin/python -m pip install \
  -r layouts/maryport/historical-xo3/requirements-replay.txt
.venv/bin/python -m railway_track_planner.maryport_xo3 "$archive" \
  --replay-python build/maryport-xo3-replay/bin/python
```

Replay writes to a temporary directory, then checks both JSON result hashes. It reproduces the closer alignment from the original R12 source and the supplied handedness trial at the archived toe positions. The earlier placement search and construction of the intermediate trial are outside the supplied generator. The broader approach and headshunt curvature checks are sampled. The continuous radius bound applies to nominal XO3 itself.
