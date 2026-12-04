"""Daily brief generation from evidence records.

The brief has three sections — Watch, Low, Rejected — and every figure
in it comes from the evidence records passed in. The Rejected section
is deliberate: a scout that shows its rejects with reasons is auditable.
"""

from __future__ import annotations


def _pool_block(record: dict) -> list[str]:
    obs = record["observations"]
    mint = record["solana_mint_check"] or {}
    comp = record["score"]["components"]
    lines = [
        f"### {record['pool_name']} — score {record['score']['total']:.2f}/100",
        "",
        f"- DEX: {record['dex']} · Pool: `{record['pool_address']}`",
        f"- Token: `{record['base_token']['address']}` ({record['base_token']['symbol']})",
        f"- Liquidity: ${obs['reserve_usd']:,.2f} · 24h volume: ${obs['volume_24h_usd']:,.2f} · "
        f"24h txns: {obs['txns_24h']}",
        f"- FDV: ${obs['fdv_usd']:,.2f} · Pool age: {obs['pool_age_hours']:.1f}h · "
        f"Price 1h {obs['price_change_1h_pct']:+.2f}% / 24h {obs['price_change_24h_pct']:+.2f}%",
        f"- Mint authority: {mint.get('mint_authority') or 'revoked'} · "
        f"Freeze authority: {mint.get('freeze_authority') or 'revoked'}",
        f"- Score components: liquidity {comp['liquidity_depth']:.2f}, activity "
        f"{comp['trading_activity']:.2f}, momentum {comp['momentum_sanity']:.2f}, "
        f"safety {comp['safety']:.2f}, freshness {comp['freshness']:.2f}",
    ]
    failed = [r for r in record["rules"] if not r["pass"]]
    if failed:
        lines.append("- Failed rules:")
        for rule in failed:
            lines.append(f"  - {rule['rule']}: observed {rule['observed']} (threshold: {rule['threshold']})")
    return lines


def render_brief(records: list[dict], generated_at: str) -> str:
    watch = sorted([r for r in records if r["verdict"] == "WATCH"], key=lambda r: -r["score"]["total"])
    low = sorted([r for r in records if r["verdict"] == "LOW"], key=lambda r: -r["score"]["total"])
    rejected = [r for r in records if r["verdict"] == "REJECT"]

    lines = [
        "# PoolSentry daily brief",
        "",
        f"Generated {generated_at} · {len(records)} pools screened · "
        f"{len(watch)} watch · {len(low)} low · {len(rejected)} rejected",
        "",
        "Every figure below is rendered from the stored evidence records "
        "(`evidence.jsonl`), which keep the source endpoint and raw value for each number. "
        "Market data: CoinGecko API. Mint/freeze authority: verified on Solana via RPC.",
        "",
        "## Watch",
        "",
    ]
    if watch:
        for record in watch:
            lines += _pool_block(record) + [""]
    else:
        lines += ["No pool passed every rule with a watch-level score in this run.", ""]

    lines += ["## Low (passed rules, below watch score)", ""]
    if low:
        for record in low:
            lines += _pool_block(record) + [""]
    else:
        lines += ["None.", ""]

    lines += ["## Rejected (with reasons)", ""]
    if rejected:
        for record in rejected:
            lines += _pool_block(record) + [""]
    else:
        lines += ["None.", ""]

    lines += [
        "---",
        "PoolSentry reports screened facts with sources. It does not trade and does not "
        "recommend buying or selling anything. Data by CoinGecko API.",
        "",
    ]
    return "\n".join(lines)
