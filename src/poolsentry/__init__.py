"""PoolSentry — evidence-first new-pool scout for Solana.

Pipeline: CoinGecko onchain discovery -> measurable screening rules ->
on-chain SPL mint verification via Solana RPC -> deterministic score ->
evidence record -> Telegram alert / Markdown brief rendered only from
evidence. No number is ever produced by a language model.
"""

__version__ = "0.1.0"
