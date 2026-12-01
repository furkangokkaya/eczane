#!/usr/bin/env python3
"""Remote cache nöbet günü hazırsa GitHub Actions scrape adımını atla."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bitlis_services.pharmacy import (  # noqa: E402
    is_pharmacy_cache_complete,
    pharmacy_duty_moment,
)


def _acceptable_source(source: str) -> bool:
    s = (source or "").lower()
    return (
        "bitlisecza" in s
        or "eczaneleri.org" in s
        or "hurriyet" in s
        or "eczaneler.gen.tr" in s
        or "merged" in s
    )


def main() -> int:
    today = pharmacy_duty_moment().strftime("%Y-%m-%d")
    r = subprocess.run(
        ["git", "show", "origin/main:bitlis_pharmacy_cache.json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    ready = False
    if r.returncode == 0 and (r.stdout or "").strip():
        try:
            data = json.loads(r.stdout)
            ready = (
                str(data.get("date") or "") == today
                and _acceptable_source(str(data.get("source") or ""))
                and is_pharmacy_cache_complete(data)
            )
        except Exception:
            ready = False

    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(f"ready={'true' if ready else 'false'}\n")

    if ready:
        print(f"Remote cache hazir (nobet gunu {today}) — scrape atlanacak.")
        return 0
    print(f"Remote cache guncellenmeli (nobet gunu: {today}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
