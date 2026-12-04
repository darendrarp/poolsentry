Title:
PoolSentry — Evidence-First New-Pool Scout for Solana | Long Tail Hackathon Demo

Description:
PoolSentry is an autonomous agent that scouts brand-new Solana pools, screens them against eight measurable rules, verifies token safety directly on Solana, and reports with receipts — every number rendered from a stored evidence record (source endpoint + raw value + timestamp), never invented by a model.

In this live demo (4 Dec 2026):
0:00 Live run — 20 new Solana pools pulled from the CoinGecko onchain API
0:14 WATCH — JEW/SOL scores 62.20/100 (liquidity $17,280.52, mint + freeze authority verified revoked on Solana)
0:31 Rejected with reasons — 19 pools dropped, each naming the failed rule, threshold, and observed value
0:44 Telegram alert rendered from evidence only

How CoinGecko API is used: pool discovery and every market figure come from GET /onchain/networks/solana/new_pools (Analyst plan). Each value is stored with its endpoint and raw payload in evidence.jsonl.
How Solana is used: for every candidate token, PoolSentry reads the mint account via Solana JSON-RPC getAccountInfo and parses the SPL mint layout — hard-rejecting any token whose mint or freeze authority is still live.

Source code: https://github.com/darendrarp/poolsentry

PoolSentry does not trade and does not recommend buying or selling anything. It reports screened facts with sources; the human decides. Market data by CoinGecko API.

Built for the Long Tail Hackathon (Superteam × CoinGecko), AI Agents track.

Tags:
Solana, CoinGecko, AI agent, hackathon, Superteam, onchain, PoolSentry, DeFi

Visibility: Public (or Unlisted — either is viewable by judges; Public recommended).
