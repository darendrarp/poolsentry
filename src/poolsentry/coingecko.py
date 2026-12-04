"""CoinGecko onchain data access.

Live mode uses the CoinGecko Pro API onchain endpoints (Analyst plan key
from the Long Tail hackathon access form). Offline mode reads a recorded
fixture with the exact same response shape, so the full pipeline runs
with zero credentials.

Every fetched value keeps its provenance: the endpoint it came from and
the fetch timestamp. Provenance is what later becomes the evidence trail.
"""

from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

PRO_BASE = "https://pro-api.coingecko.com/api/v3"
NETWORK = "solana"  # CoinGecko onchain network id for Solana


@dataclass
class Pool:
    address: str
    name: str
    base_token_address: str
    base_token_symbol: str
    dex: str
    reserve_usd: float
    volume_24h_usd: float
    txns_24h: int
    fdv_usd: float
    price_change_1h_pct: float
    price_change_24h_pct: float
    pool_created_at: str  # ISO 8601
    # provenance: field name -> (endpoint, raw value)
    sources: dict = field(default_factory=dict)


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _to_float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _normalize(payload: dict, endpoint: str) -> list[Pool]:
    included = {}
    for item in payload.get("included", []):
        included[(item.get("type"), item.get("id"))] = item.get("attributes", {})

    pools: list[Pool] = []
    for entry in payload.get("data", []):
        attr = entry.get("attributes", {})
        rel = entry.get("relationships", {})

        def rel_attr(kind: str) -> dict:
            ref = (rel.get(kind, {}) or {}).get("data") or {}
            return included.get((ref.get("type"), ref.get("id")), {})

        base = rel_attr("base_token")
        dex = rel_attr("dex")
        txns = ((attr.get("transactions") or {}).get("h24") or {})
        price_change = attr.get("price_change_percentage") or {}
        volume = attr.get("volume_usd") or {}

        pool = Pool(
            address=attr.get("address", ""),
            name=attr.get("name", ""),
            base_token_address=base.get("address", ""),
            base_token_symbol=base.get("symbol", ""),
            dex=dex.get("name", ""),
            reserve_usd=_to_float(attr.get("reserve_in_usd")),
            volume_24h_usd=_to_float(volume.get("h24")),
            txns_24h=int(txns.get("buys", 0)) + int(txns.get("sells", 0)),
            fdv_usd=_to_float(attr.get("fdv_usd")),
            price_change_1h_pct=_to_float(price_change.get("h1")),
            price_change_24h_pct=_to_float(price_change.get("h24")),
            pool_created_at=attr.get("pool_created_at", ""),
        )
        pool.sources = {
            "reserve_usd": (endpoint, attr.get("reserve_in_usd")),
            "volume_24h_usd": (endpoint, volume.get("h24")),
            "txns_24h": (endpoint, txns),
            "fdv_usd": (endpoint, attr.get("fdv_usd")),
            "price_change_1h_pct": (endpoint, price_change.get("h1")),
            "price_change_24h_pct": (endpoint, price_change.get("h24")),
            "pool_created_at": (endpoint, attr.get("pool_created_at")),
            "base_token_address": (endpoint, base.get("address")),
        }
        pools.append(pool)
    return pools


def fetch_new_pools_fixture(fixture_path: str | Path) -> tuple[list[Pool], dict]:
    """Offline mode: recorded CoinGecko-shaped payload."""
    payload = json.loads(Path(fixture_path).read_text(encoding="utf-8"))
    endpoint = f"fixture:{Path(fixture_path).name} (shape: GET /onchain/networks/{NETWORK}/new_pools)"
    meta = {"mode": "fixture", "endpoint": endpoint, "fetched_at": _now_iso()}
    return _normalize(payload, endpoint), meta


def fetch_new_pools_live(api_key: str, page: int = 1) -> tuple[list[Pool], dict]:
    """Live mode: CoinGecko Pro API onchain new-pools endpoint."""
    endpoint = f"GET /onchain/networks/{NETWORK}/new_pools"
    url = (
        f"{PRO_BASE}/onchain/networks/{NETWORK}/new_pools"
        f"?include=base_token,quote_token,dex&page={page}"
    )
    request = urllib.request.Request(
        url,
        headers={
            "x-cg-pro-api-key": api_key,
            "accept": "application/json",
            "User-Agent": "PoolSentry/0.1.0 (Long Tail hackathon)",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    meta = {"mode": "live", "endpoint": endpoint, "fetched_at": _now_iso()}
    return _normalize(payload, endpoint), meta


def fetch_new_pools(fixture_path: str | Path) -> tuple[list[Pool], dict]:
    """Live when COINGECKO_API_KEY is set, fixture otherwise."""
    api_key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if api_key:
        return fetch_new_pools_live(api_key)
    return fetch_new_pools_fixture(fixture_path)
