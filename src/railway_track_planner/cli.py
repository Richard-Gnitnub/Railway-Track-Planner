"""Command-line entry points for daily planning, checks and local drawings."""

from argparse import ArgumentParser
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from . import demo, export
from .editing import FilletRequest, compare, propose
from .instructions import translate
from .lift_out import FITTED, STATES
from .maryport_operations import load_operations, state_report
from .model import Layout
from .operations import assess, conflicts, find_path
from .profiles import STANDARD_PROFILES
from .storage import (
    canonical,
    layout_hash,
    read_json,
    read_layout,
    recover,
    write_bytes,
    write_json,
)
from .validation import blocking, validate
from .viewer import document


def _parser() -> ArgumentParser:
    parser = ArgumentParser(prog="railway-plan", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("profiles")
    for name in ("validate", "export", "verify-export", "route", "view"):
        command = commands.add_parser(name)
        command.add_argument("layout", type=Path)
        if name in ("export", "verify-export", "view"):
            command.add_argument("drawing", type=Path)
            command.add_argument("--movement")
        if name == "route":
            command.add_argument("movement")
            command.add_argument("--conflicts-with")
    path = commands.add_parser("path")
    path.add_argument("layout", type=Path)
    path.add_argument("from_port")
    path.add_argument("to_port")
    demonstration = commands.add_parser("demo")
    demonstration.add_argument("--output", type=Path, required=True)
    candidate = commands.add_parser("propose")
    candidate.add_argument("state", type=Path)
    candidate.add_argument("request", type=Path)
    candidate.add_argument("--output", type=Path, required=True)
    regression = commands.add_parser("compare")
    regression.add_argument("baseline", type=Path)
    regression.add_argument("candidate", type=Path)
    regression.add_argument("--allow", action="append", default=[])
    translation = commands.add_parser("translate")
    translation.add_argument("state", type=Path)
    translation.add_argument("instruction")
    translation.add_argument("--revision", required=True)
    translation.add_argument("--min-radius", type=float, required=True)
    translation.add_argument("--max-radius", type=float, required=True)
    translation.add_argument("--step", type=float, required=True)
    translation.add_argument("--output", type=Path)
    maryport = commands.add_parser("maryport")
    maryport.add_argument("state", type=Path)
    maryport.add_argument("--lift-out", choices=STATES, default=FITTED)
    maryport.add_argument("--door", choices=("closed", "open"), default="closed")
    maryport.add_argument("--from-port")
    maryport.add_argument("--to-port")
    recovery = commands.add_parser("recover")
    recovery.add_argument("state", type=Path)
    return parser


def _print(data: dict) -> None:
    print(canonical(data).decode("utf-8"), end="")


def _proposal(
    baseline: Layout, request: FilletRequest, output: Path, *, include_request: bool = False
) -> int:
    result, report = propose(baseline, request)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("proposal output must be a new or empty directory")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".proposal-", dir=output.parent) as name:
        staged = Path(name)
        write_json(staged / "baseline.json", baseline.as_dict())
        write_json(staged / "report.json", report)
        if include_request:
            write_json(staged / "request.json", asdict(request))
        if result is not None:
            write_json(staged / "candidate.json", result.as_dict())
            reopened = read_layout(staged / "candidate.json")
            if layout_hash(reopened) != report["candidate_sha256"]:
                raise ValueError("candidate changed on save and reopen")
            export.comparison(baseline, reopened, staged, frozenset(report["changed"]))
        staged.replace(output)
    _print(report)
    return 0 if result else 1


def _data_command(args, planner) -> int:
    if args.command == "validate":
        findings = validate(planner)
        _print(
            {
                "layout": planner.id,
                "revision": planner.revision,
                "source_sha256": layout_hash(planner),
                "findings": [finding.as_dict() for finding in findings],
            }
        )
        return int(bool(blocking(findings)))
    if args.command == "export":
        export.write(planner, args.drawing, movement_id=args.movement)
        return 0
    if args.command == "verify-export":
        valid = export.verify(planner, args.drawing, movement_id=args.movement)
        _print({"drawing": str(args.drawing), "verified": valid})
        return int(not valid)
    if args.command == "view":
        markup = export.svg(planner, movement_id=args.movement)
        write_bytes(args.drawing, document([(planner.revision, markup)]).encode("utf-8"))
        return 0
    if args.command == "path":
        result = find_path(planner, args.from_port, args.to_port)
        _print({"path": result.as_dict() if result else None})
        return int(result is None)
    movements = {movement.id: movement for movement in planner.movements}
    movement = movements[args.movement]
    result = assess(planner, movement)
    report = result.as_dict()
    if args.conflicts_with:
        report["conflicts"] = list(conflicts(planner, movement, movements[args.conflicts_with]))
    _print(report)
    return int(bool(result.problems))


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "profiles":
            _print({"profiles": [profile.as_dict() for profile in STANDARD_PROFILES]})
            return 0
        if args.command == "demo":
            baseline = demo.layout()
            return _proposal(baseline, demo.request(baseline), args.output, include_request=True)
        if args.command == "propose":
            return _proposal(
                recover(args.state), FilletRequest.parse(read_json(args.request)), args.output
            )
        if args.command == "translate":
            request = translate(
                recover(args.state),
                args.instruction,
                args.revision,
                args.min_radius,
                args.max_radius,
                args.step,
            )
            if args.output:
                write_json(args.output, asdict(request))
            else:
                _print(asdict(request))
            return 0
        if args.command == "maryport":
            if (args.from_port is None) != (args.to_port is None):
                parser.error("maryport path requires both --from-port and --to-port")
            model = load_operations(args.state)
            report = state_report(model, args.lift_out, door_open=args.door == "open")
            path_requested = args.from_port is not None
            if path_requested:
                path = (
                    model.find_path(args.lift_out, args.from_port, args.to_port)
                    if report["operable"]
                    else None
                )
                report["path"] = path.as_dict() if path is not None else None
            _print(report)
            return int(not report["operable"] or (path_requested and report["path"] is None))
        if args.command == "recover":
            baseline = recover(args.state)
            _print(
                {
                    "layout": baseline.id,
                    "revision": baseline.revision,
                    "source_sha256": layout_hash(baseline),
                }
            )
            return 0
        if args.command == "compare":
            report = compare(
                read_layout(args.baseline), read_layout(args.candidate), set(args.allow)
            )
            _print(report.as_dict())
            return int(bool(report.violations))
        return _data_command(args, read_layout(args.layout))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
