# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/isin-validator)
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for the ISO 6166 ISIN validator."""

from __future__ import annotations

import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

# Allow running via `python3 -m unittest` without editable install.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from isin_validator import build_isin, compute_check_digit, is_valid_isin, validate_isin
from isin_validator.cli import main


class TestIsinValidator(unittest.TestCase):
    def test_valid_real_world_isins(self) -> None:
        valid_isins = [
            "US0378331005",  # Apple Inc.
            "NL0000009165",  # Heineken N.V.
            "DE000BASF111",  # BASF SE
            "GB0002634946",  # BAE Systems
            "UA4000204150",  # Ukraine Government Bond (OVDP)
            "XS0000000009",  # Euroclear / XS prefix example
        ]
        for code in valid_isins:
            with self.subTest(isin=code):
                res = validate_isin(code)
                self.assertTrue(res.is_valid, msg=res.errors)
                self.assertTrue(is_valid_isin(code))

    def test_normalizes_whitespace_and_case(self) -> None:
        res = validate_isin("  us0378331005 \n")
        self.assertTrue(res.is_valid)
        self.assertEqual(res.isin, "US0378331005")
        self.assertEqual(res.country_code, "US")
        self.assertEqual(res.nsin, "037833100")
        self.assertEqual(res.check_digit, 5)

    def test_invalid_check_digit_reports_expected(self) -> None:
        res = validate_isin("US0378331000")
        self.assertFalse(res.is_valid)
        self.assertEqual(res.check_digit, 0)
        self.assertEqual(res.expected_check_digit, 5)
        self.assertIn("expected 5, got 0", res.errors[0])

    def test_invalid_length(self) -> None:
        for bad in ("", "US037833100", "US03783310050"):
            with self.subTest(isin=bad):
                res = validate_isin(bad)
                self.assertFalse(res.is_valid)
                self.assertIn("Invalid length", res.errors[0])

    def test_invalid_country_and_nsin_characters(self) -> None:
        res = validate_isin("120378331005")
        self.assertFalse(res.is_valid)
        self.assertTrue(any("Invalid country prefix" in e for e in res.errors))

        res_cyrillic = validate_isin("UА4000204150")  # Cyrillic 'А' in prefix
        self.assertFalse(res_cyrillic.is_valid)
        self.assertTrue(any("Invalid country prefix" in e for e in res_cyrillic.errors))

        res_nsin = validate_isin("US0378-31005")
        self.assertFalse(res_nsin.is_valid)
        self.assertTrue(any("Invalid NSIN" in e for e in res_nsin.errors))

    def test_compute_check_digit_validation(self) -> None:
        self.assertEqual(compute_check_digit("US037833100"), 5)
        self.assertEqual(build_isin("us", "037833100"), "US0378331005")
        self.assertEqual(build_isin("NL", "000000916"), "NL0000009165")
        with self.assertRaises(ValueError):
            compute_check_digit("SHORT")


class TestIsinCli(unittest.TestCase):
    def test_cli_json_and_exit_codes(self) -> None:
        stdout = io.StringIO()
        with patch("sys.stdout", stdout):
            code = main(["US0378331005", "US0378331000", "--json"])
        self.assertEqual(code, 1)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(len(payload), 2)
        self.assertTrue(payload[0]["is_valid"])
        self.assertFalse(payload[1]["is_valid"])

    def test_cli_file_input(self) -> None:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tmp:
            tmp.write("# Sample ISINs\nUS0378331005\nNL0000009165\n")
            tmp_path = tmp.name

        try:
            stdout = io.StringIO()
            with patch("sys.stdout", stdout):
                code = main(["--file", tmp_path])
            self.assertEqual(code, 0)
            self.assertIn("US0378331005   VALID", stdout.getvalue())
            self.assertIn("NL0000009165   VALID", stdout.getvalue())
        finally:
            Path(tmp_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
