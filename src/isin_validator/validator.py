# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/isin-validator)
# SPDX-License-Identifier: Apache-2.0
"""Core ISO 6166 ISIN validation and check-digit calculation."""

from __future__ import annotations

from dataclasses import dataclass
import re

_ISIN_LENGTH = 12
_BASE_PATTERN = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}$")


@dataclass(frozen=True)
class ValidationResult:
    """Structured result of an ISIN validation check."""

    isin: str
    is_valid: bool
    country_code: str | None
    nsin: str | None
    check_digit: int | None
    expected_check_digit: int | None
    errors: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation of the result."""
        return {
            "isin": self.isin,
            "is_valid": self.is_valid,
            "country_code": self.country_code,
            "nsin": self.nsin,
            "check_digit": self.check_digit,
            "expected_check_digit": self.expected_check_digit,
            "errors": list(self.errors),
        }


def normalize_isin(raw: str) -> str:
    """Trim surrounding whitespace and uppercase the candidate ISIN."""
    if not isinstance(raw, str):
        raise TypeError("ISIN must be a string")
    return raw.strip().upper()


def compute_check_digit(base11: str) -> int:
    """Compute the ISO 6166 Luhn mod-10 check digit for an 11-char prefix."""
    normalized = normalize_isin(base11)
    if not _BASE_PATTERN.match(normalized):
        raise ValueError(
            "Base prefix must be 2 ASCII letters followed by 9 ASCII alphanumeric characters"
        )

    # ISO 6166 converts letters A-Z to 10-35 before applying Luhn mod-10.
    digit_stream = "".join(
        str(ord(ch) - 55) if ch.isalpha() else ch for ch in normalized
    )

    total = 0
    for idx, ch in enumerate(reversed(digit_stream)):
        digit = int(ch)
        if idx % 2 == 0:
            doubled = digit * 2
            total += doubled // 10 + doubled % 10
        else:
            total += digit

    return (10 - (total % 10)) % 10


def validate_isin(raw: str) -> ValidationResult:
    """Validate a candidate ISIN against ISO 6166 format and check digit."""
    normalized = normalize_isin(raw)
    errors: list[str] = []

    if len(normalized) != _ISIN_LENGTH:
        errors.append(
            f"Invalid length: expected {_ISIN_LENGTH} characters, got {len(normalized)}"
        )
        return ValidationResult(
            isin=normalized,
            is_valid=False,
            country_code=None,
            nsin=None,
            check_digit=None,
            expected_check_digit=None,
            errors=tuple(errors),
        )

    country_code = normalized[:2]
    nsin = normalized[2:11]
    check_char = normalized[11]

    if not (country_code.isascii() and country_code.isalpha()):
        errors.append(f"Invalid country prefix '{country_code}': must be 2 ASCII letters")

    if not (nsin.isascii() and nsin.isalnum()):
        errors.append(f"Invalid NSIN '{nsin}': must be 9 ASCII alphanumeric characters")

    check_digit: int | None = None
    if not (check_char.isascii() and check_char.isdigit()):
        errors.append(f"Invalid check digit '{check_char}': must be a single digit 0-9")
    else:
        check_digit = int(check_char)

    expected_check_digit: int | None = None
    if _BASE_PATTERN.match(normalized[:11]):
        expected_check_digit = compute_check_digit(normalized[:11])
        if check_digit is not None and check_digit != expected_check_digit:
            errors.append(
                f"Invalid check digit: expected {expected_check_digit}, got {check_digit}"
            )

    return ValidationResult(
        isin=normalized,
        is_valid=len(errors) == 0,
        country_code=country_code,
        nsin=nsin,
        check_digit=check_digit,
        expected_check_digit=expected_check_digit,
        errors=tuple(errors),
    )


def is_valid_isin(raw: str) -> bool:
    """Return True if the candidate ISIN is valid according to ISO 6166."""
    return validate_isin(raw).is_valid


def build_isin(country_code: str, nsin: str) -> str:
    """Build a valid 12-character ISIN from a 2-letter country code and 9-char NSIN."""
    base11 = f"{normalize_isin(country_code)}{normalize_isin(nsin)}"
    return f"{base11}{compute_check_digit(base11)}"
