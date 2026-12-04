"""Measurable screening rules + deterministic scoring.

Every rule evaluation is recorded as {rule, threshold, observed, pass}
so a verdict can be re-derived from the evidence record alone. The
score is a published formula with named components — same input always
produces the same score. There is no model in this loop.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .coingecko import Pool
from .solana_rpc import MintInfo


@dataclass
class Rules:
    min_reserve_usd: float = 10_000.0
    min_volume_24h_usd: float = 5_000.0
    min_txns_24h: int = 50
    max_pool_age_hours: float = 72.0
    max_fdv_to_liquidity: float = 20.0
    max_abs_price_change_1h_pct: float = 300.0
    watch_score_threshold: float = 60.0


@dataclass
class RuleResult:
    rule: str
    threshold: str
    observed: str
    passed: bool


@dataclass
class Decision:
    pool: Pool
    mint: MintInfo | None
    rules: list[RuleResult]
    score_components: dict
    score: float
    verdict: str  # WATCH | LOW | REJECT
    pool_age_hours: float
    evaluated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))


def pool_age_hours(pool: Pool, now: datetime | None = None) -> float:
    now = now or datetime.now(timezone.utc)
    created = datetime.strptime(pool.pool_created_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return max(0.0, (now - created).total_seconds() / 3600.0)


def evaluate(pool: Pool, mint: MintInfo | None, rules: Rules, now: datetime | None = None) -> Decision:
    age_h = pool_age_hours(pool, now)
    fdv_ratio = (pool.fdv_usd / pool.reserve_usd) if pool.reserve_usd > 0 else float("inf")

    results = [
        RuleResult("liquidity_floor", f"reserve_usd >= {rules.min_reserve_usd:,.0f}",
                   f"{pool.reserve_usd:,.2f}", pool.reserve_usd >= rules.min_reserve_usd),
        RuleResult("volume_floor", f"volume_24h_usd >= {rules.min_volume_24h_usd:,.0f}",
                   f"{pool.volume_24h_usd:,.2f}", pool.volume_24h_usd >= rules.min_volume_24h_usd),
        RuleResult("activity_floor", f"txns_24h >= {rules.min_txns_24h}",
                   str(pool.txns_24h), pool.txns_24h >= rules.min_txns_24h),
        RuleResult("freshness_window", f"pool_age_hours <= {rules.max_pool_age_hours:g}",
                   f"{age_h:.2f}", age_h <= rules.max_pool_age_hours),
        RuleResult("fdv_sanity", f"fdv/reserve <= {rules.max_fdv_to_liquidity:g}",
                   f"{fdv_ratio:.2f}", fdv_ratio <= rules.max_fdv_to_liquidity),
        RuleResult("price_sanity_1h", f"|price_change_1h| <= {rules.max_abs_price_change_1h_pct:g}%",
                   f"{pool.price_change_1h_pct:+.2f}%", abs(pool.price_change_1h_pct) <= rules.max_abs_price_change_1h_pct),
        RuleResult("mint_authority_revoked", "mintAuthority == null (on-chain)",
                   "revoked" if (mint and mint.mint_authority is None) else (mint.mint_authority if mint else "unknown"),
                   bool(mint and mint.mint_authority is None)),
        RuleResult("freeze_authority_revoked", "freezeAuthority == null (on-chain)",
                   "revoked" if (mint and mint.freeze_authority is None) else (mint.freeze_authority if mint else "unknown"),
                   bool(mint and mint.freeze_authority is None)),
    ]

    components = {
        # 25 pts: log-scaled liquidity, $10k -> ~8, $100k -> ~17, $1M -> 25
        "liquidity_depth": round(min(25.0, max(0.0, (math.log10(max(pool.reserve_usd, 1.0)) - 3.0) * 8.33)), 2),
        # 25 pts: volume (15) + transactions (10)
        "trading_activity": round(
            min(15.0, pool.volume_24h_usd / 10_000.0) + min(10.0, pool.txns_24h / 50.0), 2
        ),
        # 20 pts: full marks inside sane bands, decays outside
        "momentum_sanity": round(
            max(0.0, 20.0 - abs(pool.price_change_1h_pct) / 15.0 - max(0.0, abs(pool.price_change_24h_pct) - 100.0) / 20.0), 2
        ),
        # 20 pts: authorities revoked (8+8) + FDV headroom (4)
        "safety": round(
            (8.0 if (mint and mint.mint_authority is None) else 0.0)
            + (8.0 if (mint and mint.freeze_authority is None) else 0.0)
            + (4.0 if fdv_ratio <= 5 else (2.0 if fdv_ratio <= 20 else 0.0)),
            2,
        ),
        # 10 pts: freshest inside the scout window scores highest
        "freshness": round(max(0.0, 10.0 * (1.0 - age_h / rules.max_pool_age_hours)), 2),
    }
    score = round(sum(components.values()), 2)

    hard_fail = any(not r.passed for r in results)
    if hard_fail:
        verdict = "REJECT"
    elif score >= rules.watch_score_threshold:
        verdict = "WATCH"
    else:
        verdict = "LOW"

    return Decision(pool=pool, mint=mint, rules=results, score_components=components,
                    score=score, verdict=verdict, pool_age_hours=round(age_h, 2))
