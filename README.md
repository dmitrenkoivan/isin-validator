# ISIN Validator (ISO 6166)

A lightweight, zero-dependency Python library and CLI tool for validating **International Securities Identification Numbers (ISIN)** according to **ISO 6166**.

## Business & Market Context

In capital markets, accurate security identification is critical across the entire trade lifecycle:
- **Pre-trade & Trading:** Order routing and instrument reference data (FIX Protocol `SecurityID` / `IDSource=4`).
- **Post-trade & Custody:** Clearing (CCP) and settlement (CSD) instructions, corporate actions, and portfolio reconciliation.
- **Regulatory Reporting:** MiFID II, EMIR, SFTR, and local regulator reporting (e.g., government bonds / OVDP).

An invalid ISIN causes settlement fails, rejected regulatory reports, and manual back-office exceptions.

## ISIN Format (ISO 6166)

An ISIN is a 12-character alphanumeric code:

```text
U S   0 3 7 8 3 3 1 0 0   5
└─┬─┘ └────────┬────────┘ └┬┘
  │            │           └─ Check digit (1 digit, Luhn mod-10)
  │            └───────────── NSIN: National Securities Identifying Number (9 alphanumeric chars)
  └────────────────────────── Country / Issuer prefix (2 uppercase letters, ISO 3166-1 alpha-2 or XS)
```

## Quickstart

### Run CLI directly (no external dependencies required)

```bash
PYTHONPATH=src python3 -m isin_validator US0378331005 NL0000009165 US0378331000
```

Validate a list of ISINs from a file with JSON output:

```bash
PYTHONPATH=src python3 -m isin_validator --file sample_isins.txt --json
```

### Use as a Python library

```python
from isin_validator import is_valid_isin, validate_isin

assert is_valid_isin("US0378331005") is True

result = validate_isin("US0378331000")
print(result.is_valid)              # False
print(result.expected_check_digit)  # 5
print(result.errors)                # ('Invalid check digit: expected 5, got 0',)
```

### Run tests

```bash
python3 -m unittest discover -s tests -v
# or with pytest:
pytest
```
