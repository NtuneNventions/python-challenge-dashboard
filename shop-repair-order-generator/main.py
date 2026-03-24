#!/usr/bin/env python3
"""
Shop Repair Order Generator — CLI MVP.

Tomorrow: wire argparse subcommands or prompts for customer/vehicle/line items,
then render a repair order (print + optional write to file).
"""

from __future__ import annotations

import argparse
import sys
from datetime import date


def cmd_preview(_args: argparse.Namespace) -> int:
    """Placeholder until RO builder exists."""
    print("Shop Repair Order Generator")
    print(f"Date: {date.today().isoformat()}")
    print()
    print("Next: collect RO header + labor/parts lines, compute totals, export.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Generate shop repair orders from the terminal.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("preview", help="Smoke test / placeholder output").set_defaults(
        func=cmd_preview
    )

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
