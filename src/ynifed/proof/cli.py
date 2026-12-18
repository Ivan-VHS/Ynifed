"""Command-line entry point for the Ynifed-Core proof prototype."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .parser import parse_source
from .proof import ProofEngine


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ynifedc", description="Ynifed-Core contract verifier")
    subparsers = parser.add_subparsers(dest="command", required=True)
    prove = subparsers.add_parser("prove", help="parse a pure function module and prove its contracts")
    prove.add_argument("source", type=Path)
    prove.add_argument("--timeout-ms", type=int, default=5_000)
    prove.add_argument("--target-bits", type=int, choices=(32, 64), default=64)
    prove.add_argument("--json", action="store_true", dest="json_output")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "prove":
        try:
            source = args.source.read_text(encoding="utf-8")
            module = parse_source(source, str(args.source))
            engine = ProofEngine(args.timeout_ms, args.target_bits)
            reports = [
                engine.prove_function(function, source, str(args.source))
                for function in module.functions
            ]
        except (OSError, ValueError) as exc:
            print(f"ynifedc: {exc}", file=sys.stderr)
            return 2

        accepted = bool(reports) and all(report.status == "PROVEN" for report in reports)
        if args.json_output:
            print(json.dumps({
                "module": module.name,
                "status": "PROVEN" if accepted else "REJECTED",
                "target_bits": args.target_bits,
                "functions": [report.to_dict() for report in reports],
            }, indent=2, sort_keys=True))
        else:
            for report in reports:
                print(f"{report.status}: {report.function} — {report.message}")
                for obligation in report.obligations:
                    print(f"  {obligation.status}: {obligation.name}")
                    if obligation.counterexample:
                        values = ", ".join(
                            f"{key}={value}" for key, value in sorted(obligation.counterexample.items())
                        )
                        print(f"    counterexample: {values}")

        return 0 if accepted else 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
