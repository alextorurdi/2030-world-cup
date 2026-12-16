#!/usr/bin/env python3
"""
Download the directly recoverable Brunei source media.

The canonical Brunei DOCX includes 27 direct X-media URLs. It also explicitly
cites Wikimedia Commons for goalkeeper Wardun Yussof; that freely licensed
portrait is included as image 28.

Run from repository root:

    pip install requests
    python download-brunei-images.py
"""
from pathlib import Path
import json, sys, time, requests

ROOT = Path(__file__).resolve().parent
manifest = json.loads((ROOT / "brunei-image-manifest.json").read_text(encoding="utf-8"))

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0 (compatible; The211Files/1.0)"})

failed = []
for index, item in enumerate(manifest, 1):
    target = ROOT / item["local"]
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.stat().st_size > 0:
        print(f"[{index:02d}/{len(manifest)}] exists  {target}")
        continue
    try:
        response = session.get(item["source"], timeout=45, allow_redirects=True)
        response.raise_for_status()
        target.write_bytes(response.content)
        print(f"[{index:02d}/{len(manifest)}] saved   {target}")
        time.sleep(0.05)
    except Exception as exc:
        failed.append((item["source"], str(exc)))
        print(f"[{index:02d}/{len(manifest)}] FAILED  {exc}", file=sys.stderr)

if failed:
    for url, error in failed:
        print(f"- {url}: {error}", file=sys.stderr)
    raise SystemExit(1)

print(f"Done. {len(manifest)} Brunei source images downloaded.")
