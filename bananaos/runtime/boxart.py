#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""ScubaVM background cover art fetcher & cache (libretro-thumbnails/ScummVM).

Fetches Named_Boxarts from raw.githubusercontent.com/libretro-thumbnails/ScummVM
using a cached recursive tree index (userdata/boxart/_index.json).
Never stalls the UI or overwrites user-chosen *.custom.png covers.
"""
import json
import re
import threading
import urllib.parse
import urllib.request
from pathlib import Path

RAW_BASE = "https://raw.githubusercontent.com/libretro-thumbnails/ScummVM/master/Named_Boxarts/"
TREE_URL = "https://api.github.com/repos/libretro-thumbnails/ScummVM/git/trees/master?recursive=1"
CACHE_DIR = Path("/data/banana/scubavm/userdata/boxart")
CACHE_IDX = CACHE_DIR / "_index.json"
UA = {"User-Agent": "ScubaVM/0.1", "Accept": "application/vnd.github+json"}


def norm_key(name: str) -> str:
    n = re.sub(r"[\(\[].*?[\)\]]", "", name)
    return re.sub(r"[^a-z0-9]", "", n.lower())


def cover_path(game_name: str) -> Path:
    custom = CACHE_DIR / f"{game_name}.custom.png"
    if custom.is_file():
        return custom
    return CACHE_DIR / f"{game_name}.png"


def fetch_index(force: bool = False) -> list:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    if CACHE_IDX.is_file() and not force:
        try:
            data = json.loads(CACHE_IDX.read_text(encoding="utf-8"))
            if isinstance(data, list) and data:
                return data
        except Exception:
            pass
    try:
        req = urllib.request.Request(TREE_URL, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            obj = json.loads(r.read().decode("utf-8"))
        prefix = "Named_Boxarts/"
        names = [
            it["path"][len(prefix):]
            for it in obj.get("tree", [])
            if isinstance(it, dict)
            and it.get("path", "").startswith(prefix)
            and it.get("path", "").lower().endswith(".png")
        ]
        if names:
            CACHE_IDX.write_text(json.dumps(names), encoding="utf-8")
        return names
    except Exception:
        return []


def download_cover(game_name: str, index: list) -> bool:
    dest = CACHE_DIR / f"{game_name}.png"
    if dest.is_file() or (CACHE_DIR / f"{game_name}.custom.png").is_file():
        return False
    gk = norm_key(game_name)
    if not gk:
        return False
    exact = [n for n in index if norm_key(Path(n).stem) == gk]
    matches = exact if exact else [n for n in index if gk in norm_key(Path(n).stem) or norm_key(Path(n).stem) in gk]
    if not matches:
        return False
    # Try exact matches, preferring the clean base title (no symlink stubs).
    matches.sort(key=lambda n: (("(" in n or "[" in n), len(n)))
    def fetch_one(fname: str, depth: int = 0) -> bytes:
        if depth > 2:
            return b""
        url = RAW_BASE + urllib.parse.quote(fname)
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=12) as r:
            data = r.read()
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return data
        # Follow libretro-thumbnails git symlink text stubs (e.g. "Indiana Jones...png")
        if 4 <= len(data) < 256:
            target = data.decode("utf-8", errors="ignore").strip()
            if target.lower().endswith(".png") and "/" not in target:
                return fetch_one(target, depth + 1)
        return b""

    for chosen in matches[:5]:
        try:
            data = fetch_one(chosen)
            if data:
                tmp = dest.with_suffix(".tmp")
                tmp.write_bytes(data)
                tmp.replace(dest)
                return True
        except Exception:
            continue
    return False


def download_all_missing_async(games: list, on_done=None) -> None:
    def worker():
        idx = fetch_index()
        count = 0
        if idx:
            for g in games:
                if download_cover(g["name"], idx):
                    count += 1
        if on_done:
            on_done(count)

    threading.Thread(target=worker, daemon=True).start()
