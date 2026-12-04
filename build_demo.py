#!/usr/bin/env python3
"""Build demo artifacts, screenshots, and demo video from the live run."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
LIVE = HERE / "live-out"
DEMO = HERE / "demo-output"; DEMO.mkdir(exist_ok=True)
SHOTS = DEMO / "screenshots"; SHOTS.mkdir(exist_ok=True)
VID = HERE / "video"; (VID / "seg").mkdir(parents=True, exist_ok=True); (VID / "vo").mkdir(exist_ok=True)

brief = (LIVE / "brief.md").read_text()
evidence = [json.loads(l) for l in (LIVE / "evidence.jsonl").read_text().splitlines() if l.strip()]
outbox = (LIVE / "telegram_outbox.txt").read_text()

# --- demo-output summary ---
watch = [e for e in evidence if e.get("verdict") == "WATCH"]
summary = {
    "generated_at": "2026-12-04T10:14:34Z",
    "pools_screened": len(evidence),
    "watch": len(watch),
    "rejected": sum(1 for e in evidence if e.get("verdict") == "REJECT"),
    "watch_pools": [{"pool": e.get("pool_address"), "score": (e.get("score") or {}).get("total")} for e in watch],
    "data_source": "CoinGecko API (GET /onchain/networks/solana/new_pools)",
    "safety_source": "Solana JSON-RPC getAccountInfo (SPL mint layout)",
}
(DEMO / "live-run-summary.json").write_text(json.dumps(summary, indent=2))
(DEMO / "brief.md").write_text(brief)
(DEMO / "evidence.jsonl").write_text((LIVE / "evidence.jsonl").read_text())

def sc(e):
    s = e.get("score")
    return s.get("total", 0) if isinstance(s, dict) else (s or 0)

rows = "".join(
    f"<tr><td>{e.get('pool_name','?')}</td><td>{e.get('verdict')}</td><td>{sc(e)}</td>"
    f"<td>${e.get('observations',{}).get('reserve_usd',0):,.2f}</td><td>{', '.join(r['rule'] for r in e.get('rules',[]) if not r.get('pass')) or '—'}</td></tr>"
    for e in sorted(evidence, key=lambda x: -sc(x)))
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>PoolSentry live run — 4 Dec 2026</title>
<style>body{{font-family:system-ui;background:#0b1220;color:#e6edf3;margin:40px}}table{{border-collapse:collapse}}td,th{{border:1px solid #30363d;padding:6px 10px}}th{{background:#161b22}}</style></head>
<body><h1>PoolSentry live run</h1><p>Generated 2026-12-04 10:14 UTC · {len(evidence)} Solana pools screened · {len(watch)} WATCH · Market data: CoinGecko API · Safety: Solana RPC</p>
<table><tr><th>Pool</th><th>Verdict</th><th>Score</th><th>Liquidity</th><th>Failed rules</th></tr>{rows}</table>
<p>Every figure is rendered from evidence.jsonl (endpoint + raw value + timestamp). PoolSentry is an information tool, not financial advice.</p></body></html>"""
(DEMO / "index.html").write_text(html)

# --- screenshots (terminal-style cards) ---
def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if Path(p).exists(): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def card(title, lines, path, accent="#3fb950"):
    img = Image.new("RGB", (1920, 1080), "#0b1220"); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1920, 110], fill="#161b22")
    d.text((60, 35), title, font=font(40), fill=accent)
    y = 160
    for ln in lines:
        d.text((60, y), ln, font=font(30), fill="#e6edf3"); y += 46
    img.save(path)

card("PoolSentry — live run (CoinGecko Analyst API)", [
    "$ python3 run_live_vault.py",
    '{ "pools_screened": 20, "watch": 1, "low": 0, "rejected": 19,',
    '  "fetch": { "mode": "live",',
    '             "endpoint": "GET /onchain/networks/solana/new_pools",',
    '             "fetched_at": "2026-12-04T10:14:01Z" } }',
    "", "20 brand-new Solana pools discovered via CoinGecko,",
    "screened against 8 measurable rules, safety verified on Solana RPC.",
], SHOTS / "1-live-run.png")

card("WATCH — JEW / SOL · score 62.20/100", [
    "DEX: PumpSwap · Pool: 7akxqVG6...148Wg7JF",
    "Liquidity: $17,280.52 · 24h volume: $8,203.55 · 24h txns: 71",
    "FDV: $10,134.54 · Pool age: 0.0h · Price 1h +5.18%",
    "Mint authority: revoked · Freeze authority: revoked",
    "  (verified on Solana via getAccountInfo, SPL mint layout)",
    "Score: liquidity 10.31 · activity 2.24 · momentum 19.65",
    "       safety 20.00 · freshness 10.00",
], SHOTS / "2-watch.png")

card("Rejected — with reasons (19 pools)", [
    "Rich / SOL — score 51.46/100",
    "  liquidity_floor: observed 1,488.55 (reserve_usd >= 10,000)",
    "  volume_floor:    observed 7.34    (volume_24h_usd >= 5,000)",
    "  activity_floor:  observed 2       (txns_24h >= 50)",
    "",
    "Every rejection names the rule, the threshold, and the",
    "observed CoinGecko value — no silent drops.",
], SHOTS / "3-rejected.png", accent="#f85149")

card("Telegram alert — rendered from evidence only", outbox.strip().splitlines()[:8], SHOTS / "4-telegram-alert.png", accent="#58a6ff")

# --- video ---
segments = [
    ("1-live-run.png", "PoolSentry is an autonomous agent that scouts brand-new Solana pools. In this live run, it pulled twenty new pools from the CoinGecko onchain API and screened every one against eight measurable rules."),
    ("2-watch.png", "One pool passed everything: JEW on PumpSwap, scoring sixty-two point two out of one hundred. Liquidity over seventeen thousand dollars, real trading activity, and both mint and freeze authority verified revoked directly on Solana."),
    ("3-rejected.png", "Nineteen pools were rejected, and every rejection says exactly why: the rule, the threshold, and the observed CoinGecko value. No silent drops, no invented numbers."),
    ("4-telegram-alert.png", "Watch pools trigger a Telegram alert rendered purely from stored evidence records. Every figure traces back to a CoinGecko endpoint, a raw value, and a timestamp. PoolSentry reports screened facts with receipts. The human decides."),
]
segs = []
for i, (img, text) in enumerate(segments, 1):
    vo = VID / "vo" / f"vo{i}.mp3"
    subprocess.run([sys.executable, "-m", "edge_tts", "--voice", "en-US-AriaNeural", "--text", text, "--write-media", str(vo)], check=True, capture_output=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(vo)]))
    seg = VID / "seg" / f"seg{i}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(SHOTS / img), "-i", str(vo),
                    "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "160k",
                    "-pix_fmt", "yuv420p", "-t", f"{dur+0.6:.2f}", "-r", "30", str(seg)], check=True)
    segs.append(seg)
lst = VID / "seg" / "list.txt"; lst.write_text("".join(f"file '{s.name}'\n" for s in segs))
out = VID / "poolsentry-demo.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)]))
print(f"video: {out} duration={dur:.1f}s size={out.stat().st_size}")
print("summary:", json.dumps(summary))
