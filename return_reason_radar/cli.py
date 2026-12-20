# SPDX-License-Identifier: MIT
"""Command-line interface: `return-reason-radar analyze|classify`."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analyze import analyze, classify, parse_csv
from .report import to_dict, to_markdown, to_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="return-reason-radar",
        description="Root-cause analysis for Bangladesh COD return reasons "
                    "(Bangla / Banglish / English).")
    sub = parser.add_subparsers(dest="command", required=True)
    analyze_cmd = sub.add_parser("analyze", help="Analyze an orders CSV")
    analyze_cmd.add_argument("csv", help="Path to orders CSV (or - for stdin)")
    analyze_cmd.add_argument("--format", choices=("text", "json", "markdown"),
                             default="text")
    analyze_cmd.add_argument("--lang", choices=("en", "bn"), default="en")
    analyze_cmd.add_argument("--min-sample", type=int, default=5,
                             help="Minimum orders for product/courier/district slices")
    analyze_cmd.add_argument("--strict-return-rate", type=float, default=None,
                             metavar="RATE",
                             help="Exit 2 when return rate exceeds RATE (e.g. 0.25)")
    classify_cmd = sub.add_parser("classify", help="Classify one return remark")
    classify_cmd.add_argument("reason", help="The courier/seller remark text")
    classify_cmd.add_argument("--lang", choices=("en", "bn"), default="en")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "classify":
        category = classify(args.reason)
        label = category.label_bn if args.lang == "bn" else category.label_en
        action = category.action_bn if args.lang == "bn" else category.action_en
        print(f"{category.key}: {label} [owner={category.owner}, "
              f"preventable={str(category.preventable).lower()}]")
        print(action)
        return 0
    text = sys.stdin.read() if args.csv == "-" else Path(args.csv).read_text(
        encoding="utf-8-sig")
    report = analyze(parse_csv(text), min_sample=args.min_sample)
    if args.format == "json":
        print(json.dumps(to_dict(report), ensure_ascii=False, indent=2))
    elif args.format == "markdown":
        print(to_markdown(report, args.lang), end="")
    else:
        print(to_text(report, args.lang), end="")
    if (args.strict_return_rate is not None
            and report.return_rate > args.strict_return_rate):
        print(f"STRICT: return rate {report.return_rate:.1%} exceeds "
              f"{args.strict_return_rate:.1%}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
