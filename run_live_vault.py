#!/usr/bin/env python3
"""Run PoolSentry live with the vault-held CoinGecko key.

Fetches the hsurr: surrogate for custom.coingecko and passes it as
COINGECKO_API_KEY. Muse swaps in the real key only on the approved
outbound request to pro-api.coingecko.com. The real key never touches
disk, the repo, or this process's output.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import dynamic_credential_entry

HERE = Path(__file__).resolve().parent


def main() -> int:
    surrogate = dynamic_credential_entry("custom.coingecko")["surrogate"]
    env = dict(os.environ)
    env["COINGECKO_API_KEY"] = surrogate
    env["POOLSENTRY_LIVE_SOLANA"] = "1"
    env["PYTHONPATH"] = str(HERE / "src")
    out_dir = HERE / "live-out"
    result = subprocess.run(
        [sys.executable, "-m", "poolsentry", "run", "--fixtures", str(HERE / "fixtures"), "--out", str(out_dir)],
        env=env,
        cwd=HERE,
        capture_output=True,
        text=True,
        timeout=300,
    )
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr[-3000:], file=sys.stderr)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
