# BRIEF — Long Tail Hackathon (Superteam × CoinGecko API)

Verified 4 Dec 2026 from the official listing:
https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/

## The hackathon

- **Name:** Long Tail — a CoinGecko API hackathon on Solana, run by Superteam + CoinGecko API.
- **Build window:** 1–15 Dec 2026. Results announced 22 Dec 2026.
- **Prize pool:** $25,000 USDC + one-year CoinGecko API plans valued at $84,240 (headline "100,000+").
- **Tracks (4):** AI Agents · Trading & Financial Markets · Analytics, Data & Media · Consumer Apps.
- **Winners:** 5 places per track = **20 winners** total. One project, one track; a team may enter several tracks with different projects and win once per track.

## Our track: AI Agents with CoinGecko Data

"Build agents that do real work with live market and onchain data: research, monitoring,
decisions and actions on Solana. The best agents are grounded, with every number traceable
to data rather than invented."

Prizes in this track:

| Place | Prize |
|---|---|
| 1st | $3,000 USDC + 1-year CoinGecko API Lite plan (worth $5,988) |
| 2nd | $2,000 USDC + 1-year Lite plan |
| 3rd | $1,250 USDC + 1-year Lite plan |
| 4th | 1-year Analyst plan (worth $1,548) — not cash |
| 5th | 1-year Analyst plan (worth $1,548) — not cash |

USDC is paid by Superteam through Earn. Plan prizes are subscriptions applied to the
winner's own CoinGecko account (claim within 14 days of the 22 Dec announcement; applied by
15 Jan 2027). Places can go unawarded if the judging bar is not met.

## Deadlines (WIB, Asia/Bangkok)

| Item | Deadline |
|---|---|
| Claim complimentary Analyst API key (access form) | **Sun 13 Dec 2026, 06:59 WIB** (12 Dec 23:59 UTC) |
| Project submission on Superteam Earn | **Wed 16 Dec 2026, 06:59 WIB** (15 Dec 23:59 UTC) |
| Results | Tue 22 Dec 2026, 19:00 WIB |

The Analyst key (500k calls, 500 RPM, REST + WebSocket) is free until 31 Dec 2026 and is
emailed after the access form. Webhooks are not included.

## Judging criteria (official)

1. **Usefulness** — a real problem for a specific user. Would someone use it next week?
2. **CoinGecko data at work** — the data drives the product, and it's used well.
3. **Execution** — it works end to end, and a judge can run it from the README.
4. **Solana integration** — meaningful use of Solana: onchain data, wallets, payments, programs, Actions or Blinks.
5. **Design and demo** — clear UX and a clear 3-minute story.

Track lens: *does it act reliably on its own, and are its answers grounded in data?*

## Eligibility & rules (official)

- Open to individuals and teams worldwide (Superteam Earn terms + CoinGecko regional eligibility apply).
- Projects must be built during the hackathon. An existing project may enter only with a new,
  clearly separate feature built from 1 Dec, described in the README.
- CoinGecko API data must be a core part of the product. Other APIs/infra are welcome.
- The project must use Solana (onchain data, wallet connect/sign/pay, or a Solana program).
- **Never commit API keys. Leaked keys or fabricated results take an entry out of the running.**

## What to submit

- Link to live app/demo — for an agent/bot with no UI, link the repo.
- Public GitHub repo.
- Demo video up to 3 minutes (YouTube, Loom or X), viewable by anyone with the link.
- README with: setup steps, `.env.example` (no real keys), a "How CoinGecko API is used"
  section, a "How Solana is used" section, 2–4 screenshots/GIFs.
- CoinGecko data attributed wherever shown (per CoinGecko attribution guide).
- Submission form fields include: project name, role of the CoinGecko API, how the project
  uses Solana, and the team's X handle(s).

## Not considered for prizes

- Slides/mock-ups/concept video without a working build.
- Projects that mention CoinGecko but don't use the API meaningfully.
- A template/starter/Builder Kit recipe with a new skin and little else.
- Leaked API keys, fabricated results, or one project entered in several tracks.

## Developer resources (official)

- Long Tail Builder Kit (reference builds per track): linked from the listing.
- CoinGecko MCP server: `https://mcp.pro-api.coingecko.com/mcp` (Claude Code: `claude mcp add --transport http coingecko https://mcp.pro-api.coingecko.com/mcp`).
- Solana network ID on CoinGecko onchain endpoints: `solana`.
- Key endpoints for our concept: onchain new pools / megafilter (Analyst), token info, pools, top holders.
