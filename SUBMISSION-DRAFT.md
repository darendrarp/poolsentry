# SUBMISSION DRAFT — Long Tail Hackathon, AI Agents track (Superteam Earn)

Submit at: https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/
Deadline: **Wed 16 Dec 2026, 06:59 WIB** (15 Dec 23:59 UTC). Submit target: 15 Dec WIB.

## Form fields (copy-paste ready)

**Project name**
```
PoolSentry
```

**One-liner / short description**
```
An evidence-first agent that scouts new Solana pools with CoinGecko data, verifies token safety on-chain, and posts briefs where every number traces back to a stored source.
```

**Link to live app / demo** (agent with no UI → link the repo, per the listing)
```
<GitHub repo URL — fill after push>
```

**Public GitHub repo**
```
<GitHub repo URL — fill after push>
```

**Demo video (≤3 minutes, public link)**
```
<YouTube/Loom/X URL — fill after upload>
```

**Role of the CoinGecko API** (how CoinGecko data is core)
```
CoinGecko is the agent's eyes. Pool discovery and every market figure come from the CoinGecko onchain API (GET /onchain/networks/solana/new_pools): reserve USD, 24h volume, 24h buy/sell transaction counts, FDV, 1h/24h price change, pool creation time, and base-token identity. Each fetched value is stored with its endpoint and raw payload value in an evidence record, so any figure in an alert or brief can be traced back to the exact CoinGecko response it came from. Without CoinGecko data the agent has nothing to screen.
```

**How the project uses Solana**
```
For every candidate token, PoolSentry reads the token's mint account directly from Solana via JSON-RPC getAccountInfo and parses the SPL mint layout (mintAuthority, freezeAuthority, supply, decimals) from the account bytes. Any token whose mint authority or freeze authority is still live is hard-rejected. CoinGecko drives discovery; Solana chain state settles the safety verdict. Every alert carries the Solana pool and token addresses, verifiable in any Solana explorer.
```

**Team X handle(s)**
```
@adtadt__
```

**Longer description (if the form asks)**
```
Solana launches hundreds of new pools a day, and most new-pool bots post hype with numbers nobody can audit. PoolSentry is built on the opposite discipline: no number without a source.

The agent pulls new Solana pools from the CoinGecko onchain API, screens them against eight measurable rules (liquidity, volume, activity, freshness, FDV sanity, price sanity, mint authority revoked, freeze authority revoked), and verifies mint/freeze authority directly on Solana by parsing SPL mint accounts via RPC. Survivors get a deterministic 0–100 score from a published formula. Every decision — including every rejection, with the exact rule it failed — is stored as an evidence JSON record carrying the source endpoint, raw values, thresholds, and observed values.

Alerts and the daily brief are rendered only from those evidence records, so a judge (or any user) can re-derive every claim in the output. The agent runs end to end offline from the README with recorded fixtures, and live with a CoinGecko Analyst key + Telegram bot token. It does not trade and does not recommend trades; it reports screened facts with receipts.
```

## Demo video script (< 3 minutes)

Format: screen recording, terminal + brief + Telegram side by side. English voiceover or captions.

- **0:00–0:20 — The problem.** "Solana launches hundreds of new pools a day. Most scout bots post numbers nobody can check. PoolSentry is a scout where every number comes with a receipt."
- **0:20–0:50 — Run it.** Terminal: `./run_demo.sh`. Show the summary: 8 pools screened, 2 watch, 1 low, 5 rejected. "One command, no keys needed for the demo — recorded CoinGecko-shaped data, same pipeline as live."
- **0:50–1:30 — The brief.** Open `examples/brief.md`. Show a WATCH pool: liquidity, volume, score components. Then scroll to Rejected: "GAMMA looked strong — $120k liquidity — but its mint authority is still live on Solana. Rejected, with the reason and the observed value."
- **1:30–2:10 — The evidence.** Open `examples/evidence.jsonl`, pick the GAMMA record: show sources (endpoint + raw value), the rule list with pass/fail, and the Solana mint check. "Every figure in the brief traces to a record like this. Nothing is invented."
- **2:10–2:40 — Live mode.** Show `.env.example` (no real keys): "With a CoinGecko Analyst key the same pipeline reads live pools; with a Telegram token, WATCH alerts land in Telegram." Show `telegram_outbox.txt` as the exact alert text.
- **2:40–3:00 — Close.** "PoolSentry: CoinGecko for discovery, Solana for the safety verdict, evidence for every claim. Repo link below — run it from the README in one command."

Recording checklist: 1080p, terminal font large, no real API keys on screen, captions on, public/unlisted link viewable without login.

## Pre-submit checks

- [ ] Repo is public; README renders; `./run_demo.sh` works from a fresh clone.
- [ ] `.env` is NOT in the repo (check `git ls-files | grep env` shows only `.env.example`).
- [ ] No real API keys anywhere in history (`git log -p | grep -i "CG-"` style check).
- [ ] Video ≤ 3:00, public link, no keys visible.
- [ ] CoinGecko attribution present in README, brief, and alerts ("Data by CoinGecko API").
- [ ] X handle field = @adtadt__; optional build-in-public post tagging @coingecko_api and @superteam.

## Live run results (4 Dec 2026)

Live run with the Analyst key, 4 Dec 2026 10:14 UTC: 20 new Solana pools screened,
1 WATCH (JEW/SOL, PumpSwap, score 62.20/100, liquidity $17,280.52, 71 txns/24h,
mint + freeze authority verified revoked on Solana), 0 LOW, 19 REJECT with reasons.
Evidence: `demo-output/` in the repo (brief, evidence.jsonl, summary, screenshots).
Video: poolsentry-demo.mp4 (upload pending — paste YouTube link here after upload).
