#!/usr/bin/env bash
# PoolSentry offline demo: full pipeline on recorded fixtures, no keys needed.
set -euo pipefail
cd "$(dirname "$0")"
PYTHONPATH=src python3 -m poolsentry run --fixtures fixtures --out examples --now 2026-12-04T10:00:00Z
echo
echo "Outputs:"
echo "  examples/brief.md             — daily brief (Watch / Low / Rejected with reasons)"
echo "  examples/evidence.jsonl       — one evidence record per pool decision"
echo "  examples/telegram_outbox.txt  — alerts exactly as they would be sent to Telegram"
