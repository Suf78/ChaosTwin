"""Validate all results.json bundles in web/public/data/ against the schema.

Used by `make bundle-validate`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from pydantic import ValidationError

from pipeline.schemas.models import ResultsSchema

BUNDLE_ROOT = Path("web/public/data")


def validate_all() -> bool:
    bundles = list(BUNDLE_ROOT.glob("*/results.json"))
    if not bundles:
        print(f"No bundles found in {BUNDLE_ROOT} — nothing to validate.")
        return True

    ok = True
    for bundle_path in sorted(bundles):
        try:
            data = json.loads(bundle_path.read_text())
            ResultsSchema.model_validate(data, by_alias=True)
            print(f"  OK  {bundle_path}")
        except (ValidationError, json.JSONDecodeError) as exc:
            print(f"FAIL  {bundle_path}")
            print(f"      {exc}")
            ok = False

    return ok


if __name__ == "__main__":
    sys.exit(0 if validate_all() else 1)
