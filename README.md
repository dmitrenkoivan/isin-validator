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

## How the ISIN Check Works (Step-by-Step)

When validating a candidate ISIN (for example, `US0378331005`), the validator performs six steps:

1. **Normalize the input:** Remove leading/trailing whitespace and convert letters to uppercase (e.g., `" us0378331005 "` becomes `"US0378331005"`).
2. **Verify length:** Confirm the normalized string is exactly 12 characters long.
3. **Validate character classes (ASCII-only):**
   - **Country/issuer prefix (positions 1–2):** Must be 2 uppercase ASCII letters (`A–Z`). Using strict ASCII checks prevents homoglyph bugs such as Cyrillic letters that look identical to Latin ones.
   - **NSIN (positions 3–11):** Must be 9 uppercase ASCII alphanumeric characters (`A–Z`, `0–9`).
   - **Check digit (position 12):** Must be a single ASCII digit (`0–9`).
4. **Convert letters to numbers (first 11 characters):** Keep digits `0–9` as-is and replace each letter `A–Z` with `10–35` (`A = 10`, `B = 11`, ..., `S = 28`, `U = 30`, ..., `Z = 35`).
   - For `US037833100`, `U` becomes `30` and `S` becomes `28`, producing the digit stream `3028037833100`.
5. **Apply the Luhn mod-10 weighting (right-to-left):**
   - Moving from right to left across the converted digit stream, double every alternating digit starting with the rightmost digit (positions 1, 3, 5, ... from the right).
   - If a doubled value is `10` or greater, add its two digits together (for example, `7 × 2 = 14` becomes `1 + 4 = 5`).
   - Sum all resulting digits: for `3028037833100`, the total is `45`.
6. **Compute and compare the check digit:**
   - Calculate `(10 - (total % 10)) % 10`. For `45`, `(10 - 5) % 10 = 5`.
   - Compare the expected check digit (`5`) with the 12th character of the input (`5`). If they match and all format checks passed, the ISIN is **VALID**; otherwise it is **INVALID** with an explicit error message.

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

## Related Projects

- [isin-enricher](https://github.com/dmitrenkoivan/isin-enricher) — Live ISIN enrichment via OpenFIGI & GLEIF APIs (no local database)
- [iban-validator](https://github.com/dmitrenkoivan/iban-validator) — Python library & CLI for ISO 13616 IBAN validation (91 countries)
- [iban-bank-lookup](https://github.com/dmitrenkoivan/iban-bank-lookup) — Live IBAN bank/BIC/EDRPOU lookup via OpenIBAN & NBU (`bank.gov.ua`)
- [ua-bank-lookup](https://github.com/dmitrenkoivan/ua-bank-lookup) — Live Ukrainian bank lookup via NBU (`bank.gov.ua`)
- [nbu-fx-rates](https://github.com/dmitrenkoivan/nbu-fx-rates) — Live NBU (`bank.gov.ua`) official exchange rates importer (EN/UA)
- [isin-validation-scripts](https://github.com/dmitrenkoivan/isin-validation-scripts) — Single-file ISIN validators in 9 languages (Python, JS, HTML, PHP, C#, C++, Java, Go, VBA)
- [iban-validation-scripts](https://github.com/dmitrenkoivan/iban-validation-scripts) — Minimal IBAN validators in 9 languages (all countries + per-country)

## License & Legal Notice

Released under the [Apache-2.0 License](./LICENSE) (see [NOTICE](./NOTICE) for required attribution to Ivan Dmytrenko and this repository). Implements the public ISO 6166 check-digit algorithm without redistributing any proprietary ANNA or ISO databases. Provided as-is for engineering and reference use.
