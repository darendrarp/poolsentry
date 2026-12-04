"""Solana on-chain verification of SPL mint accounts.

CoinGecko tells us a pool exists; the safety verdict comes from Solana
itself. We read the mint account with JSON-RPC `getAccountInfo` and
parse the SPL mint layout directly:

    bytes  0- 3  mintAuthorityOption   (u32 LE; 0 = None, 1 = Some)
    bytes  4-35  mintAuthority         (32-byte pubkey, if Some)
    bytes 36-43  supply                (u64 LE)
    byte  44     decimals              (u8)
    byte  45     isInitialized         (u8)
    bytes 46-49  freezeAuthorityOption (u32 LE; 0 = None, 1 = Some)
    bytes 50-81  freezeAuthority       (32-byte pubkey, if Some)

A live mint authority means supply can still be inflated; a live freeze
authority means holder accounts can be frozen. Both are hard rejects.

Offline mode reads recorded mint accounts (same base64 payload shape)
from a fixture file.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path

DEFAULT_RPC = "https://api.mainnet-beta.solana.com"

_B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def base58_encode(raw: bytes) -> str:
    if not raw:
        return ""
    zeros = len(raw) - len(raw.lstrip(b"\x00"))
    value = int.from_bytes(raw, "big")
    encoded = ""
    while value > 0:
        value, rem = divmod(value, 58)
        encoded = _B58_ALPHABET[rem] + encoded
    return "1" * zeros + encoded


@dataclass
class MintInfo:
    address: str
    mint_authority: str | None  # None = revoked
    freeze_authority: str | None  # None = revoked
    supply: int
    decimals: int
    source: str  # provenance: RPC endpoint or fixture


def parse_mint_account(address: str, data_b64: str, source: str) -> MintInfo:
    raw = base64.b64decode(data_b64)
    if len(raw) < 82:
        raise ValueError(f"mint account data too short: {len(raw)} bytes")

    def authority(option_offset: int, key_offset: int) -> str | None:
        option = int.from_bytes(raw[option_offset : option_offset + 4], "little")
        if option == 0:
            return None
        return base58_encode(raw[key_offset : key_offset + 32])

    return MintInfo(
        address=address,
        mint_authority=authority(0, 4),
        freeze_authority=authority(46, 50),
        supply=int.from_bytes(raw[36:44], "little"),
        decimals=raw[44],
        source=source,
    )


def fetch_mint_live(address: str, rpc_url: str | None = None) -> MintInfo:
    rpc_url = rpc_url or os.environ.get("SOLANA_RPC_URL", DEFAULT_RPC)
    body = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getAccountInfo",
            "params": [address, {"encoding": "base64"}],
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        rpc_url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "PoolSentry/0.1.0"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    value = ((payload.get("result") or {}).get("value") or {})
    data = value.get("data") or []
    if not data:
        raise ValueError(f"mint account not found on-chain: {address}")
    return parse_mint_account(address, data[0], f"solana-rpc getAccountInfo @ {rpc_url}")


def fetch_mint_fixture(address: str, fixture_path: str | Path) -> MintInfo:
    records = json.loads(Path(fixture_path).read_text(encoding="utf-8"))
    if address not in records:
        raise KeyError(f"no recorded mint account for {address}")
    return parse_mint_account(
        address, records[address], f"fixture:{Path(fixture_path).name} (shape: solana-rpc getAccountInfo)"
    )


def fetch_mint(address: str, fixture_path: str | Path) -> MintInfo:
    """Live RPC when POOLSENTRY_LIVE_SOLANA=1, recorded fixture otherwise."""
    if os.environ.get("POOLSENTRY_LIVE_SOLANA") == "1":
        return fetch_mint_live(address)
    return fetch_mint_fixture(address, fixture_path)
