# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/isin-validator)
# SPDX-License-Identifier: Apache-2.0
"""Command-line interface for validating ISINs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Sequence

from .validator import validate_isin


def _collect_candidates(isins: list[str], file_path: str | None) -> list[str]:
    candidates = list(isins)
    if file_path is not None:
        lines = Path(file_path).read_text(encoding="utf-8").splitlines()
        candidates.extend(
            line.strip()
            for line in lines
            if line.strip() and not line.strip().startswith("#")
        )
    return candidates


def main(argv: Sequence[str] | None = None) -> int:
    """Run the ISIN validator CLI and return 0 if all inputs are valid."""
    parser = argparse.ArgumentParser(
        prog="isin-check",
        description="Validate one or more ISIN codes (ISO 6166).",
    )
    parser.add_argument("isins", nargs="*", help="ISIN codes to validate")
    parser.add_argument(
        "-f",
        "--file",
        help="Path to a text file with one ISIN per line (# comments ignored)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output validation results as JSON",
    )
    args = parser.parse_args(argv)

    candidates = _collect_candidates(args.isins, args.file)
    if not candidates:
        parser.print_help(sys.stderr)
        return 2

    results = [validate_isin(item) for item in candidates]
    all_valid = all(r.is_valid for r in results)

    if args.as_json:
        print(json.dumps([r.to_dict() for r in results], indent=2))
    else:
        for res in results:
            status = "VALID" if res.is_valid else "INVALID"
            detail = "" if res.is_valid else f" -> {'; '.join(res.errors)}"
            print(f"{res.isin:<14} {status}{detail}")

    return 0 if all_valid else 1
