"""Evidence records: the audit trail behind every claim.

One JSON record per pool decision. Each record carries:
- the raw source values with the endpoint each came from,
- every rule evaluation {rule, threshold, observed, pass},
- the score components and the verdict,
- the on-chain mint verification result with its provenance.

Alerts and briefs are rendered from these records and nothing else, so
every number a reader sees can be traced back to a stored source value.
"""

from __future__ import annotations

import json
from pathlib import Path

from .screen import Decision


def build_record(decision: Decision, fetch_meta: dict) -> dict:
    pool = decision.pool
    mint = decision.mint
    return {
        "pool_address": pool.address,
        "pool_name": pool.name,
        "base_token": {"address": pool.base_token_address, "symbol": pool.base_token_symbol},
        "dex": pool.dex,
        "evaluated_at": decision.evaluated_at,
        "fetch": fetch_meta,
        "observations": {
            "reserve_usd": pool.reserve_usd,
            "volume_24h_usd": pool.volume_24h_usd,
            "txns_24h": pool.txns_24h,
            "fdv_usd": pool.fdv_usd,
            "price_change_1h_pct": pool.price_change_1h_pct,
            "price_change_24h_pct": pool.price_change_24h_pct,
            "pool_created_at": pool.pool_created_at,
            "pool_age_hours": decision.pool_age_hours,
        },
        "sources": {
            field_name: {"endpoint": endpoint, "raw_value": raw}
            for field_name, (endpoint, raw) in pool.sources.items()
        },
        "solana_mint_check": None
        if mint is None
        else {
            "mint_address": mint.address,
            "mint_authority": mint.mint_authority,
            "freeze_authority": mint.freeze_authority,
            "supply": mint.supply,
            "decimals": mint.decimals,
            "source": mint.source,
        },
        "rules": [
            {"rule": r.rule, "threshold": r.threshold, "observed": r.observed, "pass": r.passed}
            for r in decision.rules
        ],
        "score": {"total": decision.score, "components": decision.score_components},
        "verdict": decision.verdict,
    }


def append_records(records: list[dict], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return path


def load_records(path: str | Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
