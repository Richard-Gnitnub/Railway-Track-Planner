#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
report_dir="$(mktemp -d)"
trap 'rm -rf -- "$report_dir"' EXIT
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/python playbook/futers_studies.py --check
.venv/bin/python playbook/minories_worked.py --check
.venv/bin/python playbook/minories_permutations.py --check
.venv/bin/python playbook/moor_street_worked.py --check
.venv/bin/python playbook/moor_street_passenger.py --check
.venv/bin/python playbook/moor_street_goods.py --check
.venv/bin/python playbook/moor_street_undercroft.py --check
.venv/bin/python playbook/helix_comparison.py --check
.venv/bin/python playbook/maryport_se_helix.py --check
.venv/bin/python playbook/room_incline_study.py --check
.venv/bin/python playbook/maryport_train_elevator.py --check
.venv/bin/python playbook/maryport_wall_routes.py --check
.venv/bin/python playbook/maryport_r13_plan.py --check
.venv/bin/python -m pytest --junitxml="$report_dir/results.xml"
.venv/bin/python scripts/check_test_evidence.py "$report_dir/results.xml"
.venv/bin/python -m railway_track_planner recover layouts/demo/state.json
.venv/bin/python -m railway_track_planner recover layouts/maryport/state.json
.venv/bin/python -m railway_track_planner demo --output "$report_dir/demo"
.venv/bin/python -m railway_track_planner propose layouts/demo/state.json layouts/demo/move-xo3.json \
  --output "$report_dir/reopened"
cmp "$report_dir/demo/candidate.json" "$report_dir/reopened/candidate.json"
cmp "$report_dir/demo/report.json" "$report_dir/reopened/report.json"
.venv/bin/python -m railway_track_planner route "$report_dir/reopened/candidate.json" ARRIVAL
.venv/bin/python -m railway_track_planner path "$report_dir/reopened/candidate.json" MAIN.a PLATFORM-TRACK.b
cmp docs/evidence/demo/report.json "$report_dir/reopened/report.json"
