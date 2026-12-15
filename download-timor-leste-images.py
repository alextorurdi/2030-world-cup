#!/usr/bin/env python3
"""
Resolve and download the exact Timor-Leste source media.

TIMOR-LESTE.wps differs from the recent DOCX exports:
- 1 image is already a direct pbs.twimg.com URL.
- 108 images are stored as X /status/.../photo/N links.

This script uses gallery-dl to resolve those posts. It temporarily prefixes
downloaded files with their media order, strips only that temporary prefix,
and stores the real original X-media basename and extension.

It then rewrites data/profiles/timor-leste.json so every asset:// key becomes
a normal local ../assets/timor-leste/source/<original-name> path.

Run from repository root:

    pip install requests gallery-dl
    python download-timor-leste-images.py
"""

from pathlib import Path
from urllib.parse import urlparse, parse_qs
import json
import re
import shutil
import subprocess
import sys
import tempfile

import requests

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "timor-leste-image-manifest.json"
PROFILE = ROOT / "data" / "profiles" / "timor-leste.json"
DEST = ROOT / "assets" / "timor-leste" / "source"

manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
DEST.mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (compatible; The211Files/1.0)"
})

mapping = {}

def local_ref(name):
    return f"../assets/timor-leste/source/{name}"

# Direct hero image.
for item in manifest:
    if item["type"] != "direct":
        continue
    parsed = urlparse(item["source"])
    media_id = Path(parsed.path).name
    fmt = (parse_qs(parsed.query).get("format") or ["jpg"])[0].lower()
    if fmt == "jpeg":
        fmt = "jpg"
    final_name = f"{media_id}.{fmt}"
    target = DEST / final_name

    if not target.exists() or target.stat().st_size == 0:
        response = session.get(item["source"], timeout=30)
        response.raise_for_status()
        target.write_bytes(response.content)

    mapping[item["key"]] = local_ref(final_name)
    print(f"[direct] {item['key']} -> {final_name}")

gallery_dl = shutil.which("gallery-dl")
if not gallery_dl:
    raise SystemExit(
        "gallery-dl is not installed. Run: pip install requests gallery-dl"
    )

# Group photo references by tweet so multi-photo posts are downloaded only once.
groups = {}
for item in manifest:
    if item["type"] == "x_photo":
        groups.setdefault(item["tweetId"], []).append(item)

with tempfile.TemporaryDirectory(prefix="timor-leste-media-") as temp_root:
    temp_root = Path(temp_root)

    for tweet_id, items in groups.items():
        tweet_dir = temp_root / tweet_id
        tweet_dir.mkdir(parents=True, exist_ok=True)

        tweet_url = f"https://x.com/Rumboa2030/status/{tweet_id}"
        command = [
            gallery_dl,
            "-D", str(tweet_dir),
            "-f", "{num:02}_{filename}.{extension}",
            tweet_url,
        ]

        print(f"[tweet {tweet_id}] resolving {len(items)} photo(s)")
        run = subprocess.run(command, capture_output=True, text=True)

        if run.returncode != 0:
            print(run.stdout, file=sys.stderr)
            print(run.stderr, file=sys.stderr)
            raise SystemExit(f"gallery-dl failed for {tweet_url}")

        files = [
            p for p in tweet_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in {
                ".jpg", ".jpeg", ".png", ".webp", ".gif"
            }
        ]
        if not files:
            raise SystemExit(f"No media downloaded for {tweet_url}")

        by_num = {}
        for p in files:
            match = re.match(r"(\d+)_", p.name)
            if match:
                by_num[int(match.group(1))] = p

        # Fallback if a gallery-dl extractor version does not expose num exactly.
        ordered = sorted(files, key=lambda p: p.name)

        for item in sorted(items, key=lambda x: x["photoIndex"]):
            index = item["photoIndex"]
            chosen = by_num.get(index)

            if chosen is None:
                if index <= len(ordered):
                    chosen = ordered[index - 1]
                else:
                    raise SystemExit(
                        f"Could not map photo/{index} for tweet {tweet_id}; "
                        f"{len(files)} media files were downloaded."
                    )

            # Strip only the temporary gallery order prefix.
            final_name = re.sub(r"^\d+_", "", chosen.name, count=1)
            target = DEST / final_name

            if target.exists():
                if target.read_bytes() != chosen.read_bytes():
                    raise SystemExit(
                        f"Unexpected original-filename collision: {final_name}"
                    )
            else:
                shutil.copy2(chosen, target)

            mapping[item["key"]] = local_ref(final_name)
            print(f"  {item['key']} photo/{index} -> {final_name}")

if len(mapping) != len(manifest):
    missing = [item["key"] for item in manifest if item["key"] not in mapping]
    raise SystemExit(f"Unresolved asset keys: {missing}")

profile = json.loads(PROFILE.read_text(encoding="utf-8"))

def replace_assets(value):
    if isinstance(value, dict):
        return {key: replace_assets(item) for key, item in value.items()}
    if isinstance(value, list):
        return [replace_assets(item) for item in value]
    if isinstance(value, str) and value.startswith("asset://"):
        key = value[len("asset://"):]
        if key not in mapping:
            raise KeyError(key)
        return mapping[key]
    return value

profile = replace_assets(profile)
PROFILE.write_text(
    json.dumps(profile, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)

resolved = [
    {
        **item,
        "originalName": Path(mapping[item["key"]]).name,
        "local": mapping[item["key"]],
    }
    for item in manifest
]
(ROOT / "timor-leste-image-resolved.json").write_text(
    json.dumps(resolved, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)

print(
    f"\nDone. {len(mapping)} Timor-Leste source images resolved; "
    "original X-media basenames/extensions preserved and profile JSON finalised."
)
