"""PoolSentry test suite (stdlib unittest, no network).

Run:  PYTHONPATH=src python3 -m unittest discover -s tests -v
"""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from poolsentry import alert, brief, cli, coingecko, evidence, screen, solana_rpc

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"
NOW = datetime(2026, 12, 4, 10, 0, 0, tzinfo=timezone.utc)


def load_decisions():
    pools, meta = coingecko.fetch_new_pools_fixture(FIXTURES / "pools.json")
    decisions = {}
    for pool in pools:
        mint = solana_rpc.fetch_mint_fixture(pool.base_token_address, FIXTURES / "mints.json")
        decisions[pool.base_token_symbol] = (screen.evaluate(pool, mint, screen.Rules(), now=NOW), meta)
    return decisions


def mint_for(symbol: str):
    pools, _ = coingecko.fetch_new_pools_fixture(FIXTURES / "pools.json")
    pool = next(p for p in pools if p.base_token_symbol == symbol)
    return solana_rpc.fetch_mint_fixture(pool.base_token_address, FIXTURES / "mints.json")


class TestMintParsing(unittest.TestCase):
    def test_revoked_authorities_parse_as_none(self):
        mint = mint_for("ALPHA")
        self.assertIsNone(mint.mint_authority)
        self.assertIsNone(mint.freeze_authority)
        self.assertEqual(mint.decimals, 6)

    def test_live_mint_authority_detected(self):
        mint = mint_for("GAMMA")
        self.assertIsNotNone(mint.mint_authority)

    def test_live_freeze_authority_detected(self):
        mint = mint_for("ZETA")
        self.assertIsNotNone(mint.freeze_authority)
        self.assertIsNone(mint.mint_authority)


class TestScreening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decisions = load_decisions()

    def verdict(self, symbol):
        return self.decisions[symbol][0].verdict

    def test_strong_pool_watches(self):
        self.assertEqual(self.verdict("ALPHA"), "WATCH")

    def test_live_mint_authority_rejects(self):
        decision = self.decisions["GAMMA"][0]
        self.assertEqual(decision.verdict, "REJECT")
        failed = {r.rule for r in decision.rules if not r.passed}
        self.assertIn("mint_authority_revoked", failed)

    def test_live_freeze_authority_rejects(self):
        decision = self.decisions["ZETA"][0]
        self.assertEqual(decision.verdict, "REJECT")
        failed = {r.rule for r in decision.rules if not r.passed}
        self.assertIn("freeze_authority_revoked", failed)

    def test_thin_liquidity_rejects(self):
        self.assertEqual(self.verdict("DELTA"), "REJECT")

    def test_fdv_trap_rejects(self):
        decision = self.decisions["EPSI"][0]
        self.assertEqual(decision.verdict, "REJECT")
        failed = {r.rule for r in decision.rules if not r.passed}
        self.assertIn("fdv_sanity", failed)

    def test_old_pool_rejects(self):
        self.assertEqual(self.verdict("ETA"), "REJECT")

    def test_score_is_deterministic(self):
        pools, _ = coingecko.fetch_new_pools_fixture(FIXTURES / "pools.json")
        pool = pools[0]
        mint = solana_rpc.fetch_mint_fixture(pool.base_token_address, FIXTURES / "mints.json")
        first = screen.evaluate(pool, mint, screen.Rules(), now=NOW)
        second = screen.evaluate(pool, mint, screen.Rules(), now=NOW)
        self.assertEqual(first.score, second.score)
        self.assertEqual(first.score_components, second.score_components)


class TestEvidenceAndOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decisions = load_decisions()
        cls.records = [evidence.build_record(d, meta) for d, meta in cls.decisions.values()]

    def test_every_record_has_sources_for_every_observation(self):
        for record in self.records:
            for field_name in ("reserve_usd", "volume_24h_usd", "fdv_usd", "pool_created_at"):
                self.assertIn(field_name, record["sources"])
                self.assertTrue(record["sources"][field_name]["endpoint"])

    def test_alert_numbers_come_from_evidence(self):
        record = next(r for r in self.records if r["verdict"] == "WATCH")
        text = alert.render_alert(record)
        obs = record["observations"]
        self.assertIn(f"${obs['reserve_usd']:,.2f}", text)
        self.assertIn(f"{record['score']['total']:.2f}/100", text)
        self.assertIn(record["pool_address"], text)

    def test_brief_contains_rejects_with_reasons(self):
        text = brief.render_brief(self.records, "2026-12-04T10:00:00Z")
        self.assertIn("## Rejected (with reasons)", text)
        self.assertIn("mint_authority_revoked", text)
        self.assertIn("Data by CoinGecko API", text)

    def test_full_run_writes_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary = cli.run(FIXTURES, Path(tmp), now=NOW)
            self.assertEqual(summary["pools_screened"], 8)
            self.assertGreaterEqual(summary["watch"], 1)
            self.assertGreaterEqual(summary["rejected"], 4)
            records = evidence.load_records(Path(tmp) / "evidence.jsonl")
            self.assertEqual(len(records), 8)
            brief_text = (Path(tmp) / "brief.md").read_text(encoding="utf-8")
            self.assertIn("PoolSentry daily brief", brief_text)
            outbox = (Path(tmp) / "telegram_outbox.txt").read_text(encoding="utf-8")
            self.assertIn("PoolSentry WATCH", outbox)
            json.dumps(summary)  # summary must stay JSON-serializable


if __name__ == "__main__":
    unittest.main()
