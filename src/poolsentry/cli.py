"""PoolSentry CLI: one screening run.

    python -m poolsentry run [--fixtures DIR] [--out DIR] [--now ISO]

Default run is fully offline (recorded fixtures, mock Telegram sink).
Set COINGECKO_API_KEY for live CoinGecko data, POOLSENTRY_LIVE_SOLANA=1
for live Solana RPC mint checks, and TELEGRAM_BOT_TOKEN +
TELEGRAM_CHAT_ID for real Telegram delivery.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import alert as alert_mod
from . import brief as brief_mod
from . import coingecko, evidence, screen, solana_rpc


def run(fixtures_dir: Path, out_dir: Path, now: datetime | None = None) -> dict:
    pools, fetch_meta = coingecko.fetch_new_pools(fixtures_dir / "pools.json")
    rules = screen.Rules()
    records: list[dict] = []
    deliveries: dict[str, str] = {}

    for pool in pools:
        try:
            mint = solana_rpc.fetch_mint(pool.base_token_address, fixtures_dir / "mints.json")
        except Exception:
            mint = None  # unknown authority => safety rules fail closed
        decision = screen.evaluate(pool, mint, rules, now=now)
        record = evidence.build_record(decision, fetch_meta)
        records.append(record)
        if decision.verdict == "WATCH":
            deliveries[pool.address] = alert_mod.deliver_alert(record, out_dir / "telegram_outbox.txt")

    out_dir.mkdir(parents=True, exist_ok=True)
    evidence.append_records(records, out_dir / "evidence.jsonl")
    generated_at = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    brief_text = brief_mod.render_brief(records, generated_at)
    (out_dir / "brief.md").write_text(brief_text, encoding="utf-8")

    summary = {
        "pools_screened": len(records),
        "watch": sum(1 for r in records if r["verdict"] == "WATCH"),
        "low": sum(1 for r in records if r["verdict"] == "LOW"),
        "rejected": sum(1 for r in records if r["verdict"] == "REJECT"),
        "alert_deliveries": deliveries,
        "fetch": fetch_meta,
        "outputs": {
            "evidence": str(out_dir / "evidence.jsonl"),
            "brief": str(out_dir / "brief.md"),
        },
    }
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="poolsentry", description="Evidence-first new-pool scout for Solana")
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run", help="run one screening pass")
    run_parser.add_argument("--fixtures", default="fixtures", help="directory with pools.json + mints.json")
    run_parser.add_argument("--out", default="out", help="output directory")
    run_parser.add_argument("--now", default=None, help="override evaluation time (ISO 8601 UTC, for reproducible demos)")
    args = parser.parse_args(argv)

    if args.command == "run":
        now = None
        if args.now:
            now = datetime.strptime(args.now, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        summary = run(Path(args.fixtures), Path(args.out), now=now)
        print(json.dumps(summary, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
