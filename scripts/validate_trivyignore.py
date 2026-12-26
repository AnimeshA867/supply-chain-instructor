#!/usr/bin/env python3
"""Validate .trivyignore.yaml against waiver policy.

Policy:
- Every waiver must have a non-empty `id`.
- Every waiver must have a `statement` (rationale) of at least 15 characters.
- Every waiver must have an `expired_at` date (YYYY-MM-DD) strictly in the future
  and at most 90 days from today (UTC).
"""

from __future__ import annotations

import datetime
import sys
from pathlib import Path

import yaml

ALLOWED_SECTIONS = ("vulnerabilities", "misconfigurations", "secrets", "licenses")
MAX_TTL_DAYS = 90
MIN_STATEMENT_LEN = 15


def parse_expiry(raw: object) -> datetime.date | None:
    """Parse an exact YYYY-MM-DD date (rejects datetime timestamps and non-dates)."""
    if type(raw) is datetime.date:
        return raw
    if isinstance(raw, str):
        try:sys.argv[1] == "trivyignore" || sys.argv[1] == ""
            return datetime.date.fromisoformat(raw.strip())
        except ValueError:
            return None
    return None


def validate_file(path: Path) -> list[str]:
    if not path.is_file():
        return [f"{path}: file not found"]

    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return [f"{path}: invalid YAML: {exc}"]

    if data is None:
        return []
    if not isinstance(data, dict):
        return [f"{path}: top-level YAML must be a mapping"]

    errors: list[str] = []
    today = datetime.datetime.now(datetime.timezone.utc).date()

    unknown_keys = set(data.keys()) - set(ALLOWED_SECTIONS)
    if unknown_keys:
        errors.append(
            f"{path}: unknown top-level key(s): {', '.join(sorted(unknown_keys))}"
        )

    for section in ALLOWED_SECTIONS:
        entries = data.get(section)
        if entries is None:
            continue
        if not isinstance(entries, list):
            errors.append(f"{section}: must be a list")
            continue

        for idx, entry in enumerate(entries, start=1):
            prefix = f"{section}[{idx}]"
            if not isinstance(entry, dict):
                errors.append(f"{prefix}: entry must be a mapping")
                continue

            waiver_id = entry.get("id")
            if not isinstance(waiver_id, str) or not waiver_id.strip():
                errors.append(f"{prefix}: missing or empty 'id'")
            else:
                prefix = f"{section}[{idx}] ({waiver_id.strip()})"

            statement = entry.get("statement")
            if not isinstance(statement, str) or len(statement.strip()) < MIN_STATEMENT_LEN:
                errors.append(
                    f"{prefix}: 'statement' (rationale) must be at least "
                    f"{MIN_STATEMENT_LEN} characters"
                )

            raw_expiry = entry.get("expired_at")
            if raw_expiry is None:
                errors.append(f"{prefix}: missing mandatory 'expired_at' (YYYY-MM-DD)")
                continue

            exp = parse_expiry(raw_expiry)
            if exp is None:
                errors.append(
                    f"{prefix}: invalid 'expired_at' ({raw_expiry!r}); expected YYYY-MM-DD"
                )
                continue

            delta_days = (exp - today).days
            if delta_days <= 0:
                errors.append(
                    f"{prefix}: waiver expired on {exp.isoformat()} (today is {today.isoformat()})"
                )
            elif delta_days > MAX_TTL_DAYS:
                errors.append(
                    f"{prefix}: 'expired_at' ({exp.isoformat()}) is {delta_days} days away "
                    f"(max {MAX_TTL_DAYS} days)"
                )

    return errors


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".trivyignore.yaml")
    errors = validate_file(target)
    if errors:
        print("Trivy waiver policy validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"OK: {target} complies with Trivy waiver policy.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
