# KONSEP — PoolSentry: evidence-first new-pool scout for Solana

## One line

PoolSentry is an autonomous agent that scouts new Solana pools with CoinGecko onchain data,
screens them against explicit, measurable rules, cross-checks token safety directly on
Solana, and posts a short brief to Telegram — where **every number in the brief is generated
from a stored evidence record** (source endpoint + raw value + timestamp), never from a
language model's memory.

## Why this wins the AI Agents track

The track's own lens is: *"does it act reliably on its own, and are its answers grounded in
data?"* Most new-pool bots fail exactly there — they post hype with numbers nobody can audit.
PoolSentry is built around the opposite discipline:

1. **No number without a source.** The alert/brief text is rendered by templates whose slots
   are filled only from an evidence JSON. Each evidence record stores the endpoint, the raw
   field value, and the fetch timestamp for every figure used. A judge can open the evidence
   file and re-derive every claim in the brief.
2. **Deterministic decisions.** Screening is a fixed rule set (liquidity floor, volume floor,
   pool-age window, FDV/liquidity cap, mint/freeze authority must be revoked). Scoring is a
   transparent 0–100 formula with named components. Same input → same verdict, every run.
   Reliability is testable, and the test suite proves it.
3. **Rejection transparency.** The brief also lists what was dropped and why (rule, threshold,
   observed value). A scout that shows its rejects is auditable; one that only shows picks is
   marketing.
4. **Real Solana cross-check, not just API data.** CoinGecko tells us a pool exists; PoolSentry
   then reads the token's mint account directly from a Solana RPC and parses the SPL mint
   layout to verify mint authority and freeze authority on-chain. CoinGecko data drives
   discovery; Solana state drives the safety verdict. That is meaningful Solana integration,
   not a logo.

This maps to the official idea #4 ("New-pool scout") but goes materially beyond the Builder
Kit recipe: evidence trail, on-chain mint verification, deterministic scoring with a published
formula, and a rejection log. It is a working agent, not a reskin.

## How it works (pipeline)

```
CoinGecko onchain API (new pools / megafilter, network=solana)
        │  fetch (live with Analyst key, or recorded fixtures offline)
        ▼
Screen ── measurable rules, each recorded as {rule, threshold, observed, pass}
        │
        ▼
Solana RPC ── getAccountInfo on the mint → parse SPL mint layout
        │      (mintAuthority, freezeAuthority, decimals, supply)
        ▼
Score ── 0–100, five named components (liquidity, volume, activity, safety, sanity)
        │
        ▼
Evidence ── one JSON record per pool decision, appended to evidence.jsonl
        │
        ▼
Alert / brief ── Telegram message + Markdown daily brief, rendered ONLY from evidence
```

Modes:
- **Offline/demo (default, no key):** recorded CoinGecko-shaped fixtures + recorded mint
  accounts. A judge can run the full pipeline from the README with zero credentials.
- **Live:** set `COINGECKO_API_KEY` (Analyst key from the hackathon access form) and the same
  pipeline calls the real CoinGecko onchain endpoints and a public Solana RPC. Set
  `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` to deliver alerts for real; without them, alerts
  go to a local outbox file (mock sink) so nothing is silently lost.

## Screening rules (defaults, all configurable)

| Rule | Threshold | Why |
|---|---|---|
| Liquidity (USD) | ≥ $10,000 | Below this, exit is unrealistic and manipulation is cheap |
| 24h volume (USD) | ≥ $5,000 | Dead pools are not opportunities |
| Pool age | ≤ 72 h | This is a *new*-pool scout |
| 24h transactions | ≥ 50 | Organic activity signal |
| FDV / liquidity | ≤ 20× | Fully-diluted value wildly above real liquidity = trap |
| Mint authority | must be revoked (null) | Live mint authority = supply can be inflated |
| Freeze authority | must be revoked (null) | Live freeze authority = holders can be frozen |
| 1h price change | \|Δ\| ≤ 300% | Extreme first-hour moves are usually wash/manipulation |

## Score (0–100, deterministic)

| Component | Max | Basis |
|---|---|---|
| Liquidity depth | 25 | log-scaled reserve USD |
| Trading activity | 25 | 24h volume + transaction count |
| Momentum sanity | 20 | 1h/24h price change inside sane bands |
| Safety | 20 | mint/freeze revoked, FDV/liquidity headroom |
| Freshness | 10 | pool age inside the scout window |

Verdicts: `WATCH` (passes all rules, score ≥ 60), `REJECT` (any hard rule fails),
`LOW` (passes rules, score < 60 — listed in the brief, no alert).

## Mapping to judging criteria

| Criterion | PoolSentry |
|---|---|
| Usefulness | Solana traders/degens drown in new-pool noise; a scout that filters with receipts is usable next week, not a demo toy. |
| CoinGecko data at work | Discovery, liquidity, volume, price, FDV all come from CoinGecko onchain endpoints (new pools/megafilter, network `solana`); remove CoinGecko and the agent has no eyes. |
| Execution | Stdlib-only Python, one command demo, full test suite, runs offline from fixtures and live with a key. A judge can run it from the README. |
| Solana integration | Direct Solana RPC reads: SPL mint layout parsing for mint/freeze authority — on-chain safety verification CoinGecko alone doesn't settle. |
| Design & demo | 3-minute story: noise in → rules → on-chain check → evidence-backed brief out, with the rejects shown. |

## What it deliberately does not do

- No trading, no fund movement, no buy/sell recommendations. It reports screened facts with
  sources; the human decides. (The FAQ explicitly welcomes monitoring/reporting agents.)
- No LLM-generated numbers. An LLM may optionally rephrase a brief in a future version, but
  figures would still be injected from evidence, never produced by the model.
