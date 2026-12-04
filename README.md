# PoolSentry — evidence-first new-pool scout for Solana

PoolSentry is an autonomous agent that scouts new Solana pools, screens them against
explicit measurable rules, verifies token safety directly on Solana, and posts a short brief
to Telegram — where **every number is rendered from a stored evidence record** (source
endpoint + raw value + timestamp), never invented by a model.

Built for the **Long Tail Hackathon** (Superteam × CoinGecko API), AI Agents track.
Everything in this repo was built from 1 Dec 2026 onwards, during the hackathon window.

## What it does

1. **Discover** — pulls new Solana pools from the CoinGecko onchain API
   (`GET /onchain/networks/solana/new_pools`).
2. **Screen** — applies eight measurable rules (liquidity floor, volume floor, activity
   floor, freshness window, FDV/liquidity sanity, 1h price sanity, mint authority revoked,
   freeze authority revoked). Every rule evaluation is recorded as
   `{rule, threshold, observed, pass}`.
3. **Verify on Solana** — reads each token's mint account via Solana JSON-RPC
   `getAccountInfo` and parses the SPL mint layout to check mint/freeze authority on-chain.
4. **Score** — a deterministic 0–100 formula with five named components (liquidity depth,
   trading activity, momentum sanity, safety, freshness). Same input → same score.
5. **Report with receipts** — writes one evidence JSON record per decision to
   `evidence.jsonl`, sends a Telegram alert for `WATCH` pools, and renders a Markdown daily
   brief (Watch / Low / Rejected-with-reasons) purely from the evidence records.

PoolSentry does not trade and does not recommend buying or selling anything. It reports
screened facts with sources; the human decides.

## Quick start (offline demo, no keys needed)

Requires Python 3.10+. No third-party dependencies.

```bash
git clone <this-repo>
cd poolsentry
./run_demo.sh
```

This runs the full pipeline against recorded fixtures and writes:

- `examples/brief.md` — the daily brief (Watch / Low / Rejected with reasons)
- `examples/evidence.jsonl` — one evidence record per pool decision
- `examples/telegram_outbox.txt` — alerts exactly as they would be sent to Telegram

Run the tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Live mode

Copy `.env.example` to `.env` and fill in your own values (never commit `.env`):

| Variable | Purpose |
|---|---|
| `COINGECKO_API_KEY` | CoinGecko API key (Analyst plan). Enables live pool discovery. |
| `POOLSENTRY_LIVE_SOLANA=1` | Verify mint accounts against a live Solana RPC instead of fixtures. |
| `SOLANA_RPC_URL` | Solana RPC endpoint (default: `https://api.mainnet-beta.solana.com`). |
| `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` | Deliver WATCH alerts to Telegram. Without them, alerts go to the local outbox file. |

Then run on a schedule (cron/systemd timer), e.g. every 15 minutes:

```bash
set -a; source .env; set +a
PYTHONPATH=src python3 -m poolsentry run --fixtures fixtures --out out
```

## How CoinGecko API is used

CoinGecko is the agent's eyes. Pool discovery and every market figure come from the
CoinGecko onchain API:

- `GET /onchain/networks/solana/new_pools` (with `include=base_token,quote_token,dex`) —
  new pools with reserve USD, 24h volume, 24h buy/sell transaction counts, FDV, 1h/24h
  price change, pool creation time, and base-token identity.
- With the Analyst plan, the same pipeline can use the onchain megafilter endpoint for
  richer server-side filtering; the screening rules stay client-side so every decision
  remains explainable from stored evidence.

Each fetched value is stored with its endpoint and raw payload value in the evidence
record, so any figure in an alert or brief can be traced back to the exact CoinGecko
response it came from. Market data shown by PoolSentry is attributed to CoinGecko API.

## How Solana is used

CoinGecko tells us a pool exists; Solana itself settles the safety question. For every
candidate token, PoolSentry:

- calls Solana JSON-RPC `getAccountInfo` on the token's mint account,
- parses the SPL mint layout (mintAuthorityOption, mintAuthority, supply, decimals,
  freezeAuthorityOption, freezeAuthority) directly from the account bytes,
- hard-rejects any token whose mint authority or freeze authority is still live.

This is on-chain verification, not API trust: a token can look clean in market data while
its mint authority is still able to inflate supply — PoolSentry catches that from chain
state. The pool and token addresses in every alert are Solana addresses a user can open in
any Solana explorer.

## Screening rules (defaults)

| Rule | Threshold |
|---|---|
| Liquidity | reserve ≥ $10,000 |
| Volume | 24h volume ≥ $5,000 |
| Activity | 24h transactions ≥ 50 |
| Freshness | pool age ≤ 72 h |
| FDV sanity | FDV / reserve ≤ 20× |
| Price sanity | \|1h price change\| ≤ 300% |
| Mint authority | revoked (verified on-chain) |
| Freeze authority | revoked (verified on-chain) |

Verdicts: `WATCH` (all rules pass, score ≥ 60), `LOW` (rules pass, score < 60),
`REJECT` (any rule fails — always listed with the failing rule, threshold, and observed
value).

## Live run evidence (4 Dec 2026)

A real live run with the CoinGecko Analyst API key (4 Dec 2026, 10:14 UTC) screened
**20 brand-new Solana pools**: **1 WATCH** (JEW/SOL on PumpSwap, score 62.20/100 —
liquidity $17,280.52, 71 txns/24h, mint + freeze authority verified revoked on Solana),
0 LOW, **19 REJECT** (each with the failing rule, threshold, and observed value).
Artifacts in `demo-output/`: `live-run-summary.json`, `brief.md`, `evidence.jsonl`,
`index.html`, and `screenshots/` (live run, WATCH pool, rejections, Telegram alert).

## Screenshots

- Live run summary: `demo-output/screenshots/1-live-run.png`
- WATCH pool with score components: `demo-output/screenshots/2-watch.png`
- Rejections with reasons: `demo-output/screenshots/3-rejected.png`
- Telegram alert as delivered: `demo-output/screenshots/4-telegram-alert.png`
- Daily brief (offline demo): `examples/brief.md`; evidence: `examples/evidence.jsonl`.

## Project layout

```
src/poolsentry/
  coingecko.py   CoinGecko onchain client (live + recorded fixtures, with provenance)
  solana_rpc.py  Solana RPC mint-account fetch + SPL mint layout parser
  screen.py      measurable rules + deterministic 0-100 scoring
  evidence.py    evidence records (JSONL audit trail)
  alert.py       Telegram alert rendering (from evidence only) + delivery/mock sink
  brief.py       Markdown daily brief generation
  cli.py         `python -m poolsentry run`
fixtures/        recorded CoinGecko-shaped pools + mint accounts (offline demo/tests)
tests/           14 stdlib unittest cases, no network
examples/        output of the offline demo run
```

## License

MIT. Market data by CoinGecko API. PoolSentry is an information tool, not financial advice.
