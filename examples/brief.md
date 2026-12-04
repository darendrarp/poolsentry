# PoolSentry daily brief

Generated 2026-12-04T10:00:00Z · 8 pools screened · 2 watch · 1 low · 5 rejected

Every figure below is rendered from the stored evidence records (`evidence.jsonl`), which keep the source endpoint and raw value for each number. Market data: CoinGecko API. Mint/freeze authority: verified on Solana via RPC.

## Watch

### ALPHA / SOL — score 93.31/100

- DEX: Raydium · Pool: `ALPHAPool1111111111111111111111111111111111111`
- Token: `ALPHAMint111111111111111111111111111111111111` (ALPHA)
- Liquidity: $250,000.00 · 24h volume: $180,000.00 · 24h txns: 900
- FDV: $900,000.00 · Pool age: 6.0h · Price 1h +12.40% / 24h +45.00%
- Mint authority: revoked · Freeze authority: revoked
- Score components: liquidity 19.97, activity 25.00, momentum 19.17, safety 20.00, freshness 9.17

### BETA / SOL — score 66.06/100

- DEX: Raydium · Pool: `BETAPool1111111111111111111111111111111111111`
- Token: `BETAMint111111111111111111111111111111111111` (BETA)
- Liquidity: $45,000.00 · 24h volume: $30,000.00 · 24h txns: 220
- FDV: $400,000.00 · Pool age: 20.0h · Price 1h -5.00% / 24h +20.00%
- Mint authority: revoked · Freeze authority: revoked
- Score components: liquidity 13.77, activity 7.40, momentum 19.67, safety 18.00, freshness 7.22

## Low (passed rules, below watch score)

### THETA / SOL — score 41.96/100

- DEX: Raydium · Pool: `THETAPool1111111111111111111111111111111111111`
- Token: `THETAMint111111111111111111111111111111111111` (THETA)
- Liquidity: $12,000.00 · 24h volume: $6,000.00 · 24h txns: 60
- FDV: $180,000.00 · Pool age: 60.0h · Price 1h +90.00% / 24h +150.00%
- Mint authority: revoked · Freeze authority: revoked
- Score components: liquidity 8.99, activity 1.80, momentum 11.50, safety 18.00, freshness 1.67

## Rejected (with reasons)

### GAMMA / SOL — score 77.30/100

- DEX: Raydium · Pool: `GAMMAPool1111111111111111111111111111111111111`
- Token: `GAMMAMint111111111111111111111111111111111111` (GAMMA)
- Liquidity: $120,000.00 · 24h volume: $90,000.00 · 24h txns: 510
- FDV: $600,000.00 · Pool age: 3.5h · Price 1h +8.00% / 24h +30.00%
- Mint authority: US517G5965aydkZ46HS38QLi7UQiSojurfbQfKCELFx · Freeze authority: revoked
- Score components: liquidity 17.32, activity 19.00, momentum 19.47, safety 12.00, freshness 9.51
- Failed rules:
  - mint_authority_revoked: observed US517G5965aydkZ46HS38QLi7UQiSojurfbQfKCELFx (threshold: mintAuthority == null (on-chain))

### DELTA / SOL — score 48.82/100

- DEX: Raydium · Pool: `DELTAPool1111111111111111111111111111111111111`
- Token: `DELTAMint111111111111111111111111111111111111` (DELTA)
- Liquidity: $2,000.00 · 24h volume: $1,500.00 · 24h txns: 32
- FDV: $50,000.00 · Pool age: 2.0h · Price 1h +3.00% / 24h +9.00%
- Mint authority: revoked · Freeze authority: revoked
- Score components: liquidity 2.51, activity 0.79, momentum 19.80, safety 16.00, freshness 9.72
- Failed rules:
  - liquidity_floor: observed 2,000.00 (threshold: reserve_usd >= 10,000)
  - volume_floor: observed 1,500.00 (threshold: volume_24h_usd >= 5,000)
  - activity_floor: observed 32 (threshold: txns_24h >= 50)
  - fdv_sanity: observed 25.00 (threshold: fdv/reserve <= 20)

### EPSI / SOL — score 63.89/100

- DEX: Raydium · Pool: `EPSIPool1111111111111111111111111111111111111`
- Token: `EPSIMint111111111111111111111111111111111111` (EPSI)
- Liquidity: $30,000.00 · 24h volume: $25,000.00 · 24h txns: 260
- FDV: $2,400,000.00 · Pool age: 8.0h · Price 1h +15.00% / 24h +60.00%
- Mint authority: revoked · Freeze authority: revoked
- Score components: liquidity 12.30, activity 7.70, momentum 19.00, safety 16.00, freshness 8.89
- Failed rules:
  - fdv_sanity: observed 80.00 (threshold: fdv/reserve <= 20)

### ZETA / SOL — score 69.43/100

- DEX: Raydium · Pool: `ZETAPool1111111111111111111111111111111111111`
- Token: `ZETAMint111111111111111111111111111111111111` (ZETA)
- Liquidity: $80,000.00 · 24h volume: $60,000.00 · 24h txns: 420
- FDV: $500,000.00 · Pool age: 5.0h · Price 1h -2.00% / 24h +12.00%
- Mint authority: revoked · Freeze authority: cGfHiC6Kgg3FpFZvgwGcswsCRtp4aBP2fzuXRQPizuN
- Score components: liquidity 15.85, activity 14.40, momentum 19.87, safety 10.00, freshness 9.31
- Failed rules:
  - freeze_authority_revoked: observed cGfHiC6Kgg3FpFZvgwGcswsCRtp4aBP2fzuXRQPizuN (threshold: freezeAuthority == null (on-chain))

### ETA / SOL — score 79.06/100

- DEX: Raydium · Pool: `ETAPool1111111111111111111111111111111111111`
- Token: `ETAMint111111111111111111111111111111111111` (ETA)
- Liquidity: $150,000.00 · 24h volume: $110,000.00 · 24h txns: 700
- FDV: $700,000.00 · Pool age: 200.0h · Price 1h +1.00% / 24h +5.00%
- Mint authority: revoked · Freeze authority: revoked
- Score components: liquidity 18.13, activity 21.00, momentum 19.93, safety 20.00, freshness 0.00
- Failed rules:
  - freshness_window: observed 200.00 (threshold: pool_age_hours <= 72)

---
PoolSentry reports screened facts with sources. It does not trade and does not recommend buying or selling anything. Data by CoinGecko API.
