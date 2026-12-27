#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""ScubaVM GitHub updater (exFAT-friendly, no symlinks).

Layout:
  <ROOT>/runtime/<version>/   scubavm, run.py, boxart.py, scubavm_update.py, VERSION, share/
  <ROOT>/current              active version text file
  <ROOT>/previous             previous version text file (rollback kept)
  <ROOT>/userdata/            settings, saves, boxart, notes, screenshots, logs (never wiped)
"""
import hashlib
import json
import os
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

REPO = "Sidewinderr/ScubaVM"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
ROOT = Path(os.environ.get("SCUBAVM_ROOT", "/data/banana/scubavm"))
TILES = Path("/data/store/tiles")
TILE = "ScubaVM.sh"
UA = {"User-Agent": "ScubaVM-updater/0.1", "Accept": "application/vnd.github+json"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def current_version() -> str:
    cur = ROOT / "current"
    if cur.is_file():
        return cur.read_text(encoding="utf-8", errors="replace").strip()
    ver = Path(__file__).resolve().parent / "VERSION"
    if ver.is_file():
        return ver.read_text(encoding="utf-8", errors="replace").strip()
    return "0.1.0"


def fetch_latest_release() -> dict:
    req = urllib.request.Request(API, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))


def download_file(url: str, dst: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": UA["User-Agent"]})
    with urllib.request.urlopen(req, timeout=60) as resp, dst.open("wb") as out:
        shutil.copyfileobj(resp, out)


def place(release_dir: Path) -> str:
    vdirs = [p for p in (release_dir / "runtime").iterdir() if p.is_dir()]
    if len(vdirs) != 1:
        raise RuntimeError("Release package must contain exactly one runtime/<version> directory")
    src = vdirs[0]
    ver = src.name
    (ROOT / "runtime").mkdir(parents=True, exist_ok=True)
    dst = ROOT / "runtime" / ver
    with tempfile.TemporaryDirectory(prefix=".install-", dir=ROOT) as tmp:
        staged = Path(tmp) / "runtime"
        shutil.copytree(src, staged)
        if dst.exists():
            shutil.rmtree(dst)
        staged.rename(dst)
    for fn in ("scubavm", "run.py", "boxart.py", "scubavm_update.py"):
        fp = dst / fn
        if fp.is_file():
            os.chmod(fp, 0o755)
    cur_file = ROOT / "current"
    prev_file = ROOT / "previous"
    old = cur_file.read_text().strip() if cur_file.is_file() else ""
    if old and old != ver:
        prev_file.write_text(old + "\n")
    cur_file.write_text(ver + "\n")
    if TILES.is_dir() and (release_dir / "tiles" / TILE).is_file():
        shutil.copyfile(release_dir / "tiles" / TILE, TILES / TILE)
        os.chmod(TILES / TILE, 0o755)
    print(f"RESULT installed {ver} ScubaVM {ver} installed", flush=True)
    return ver


def do_update() -> None:
    rel = fetch_latest_release()
    latest = rel.get("tag_name", "").lstrip("v")
    cur = current_version()
    if not latest:
        raise RuntimeError("No release tag found on GitHub")
    if latest == cur:
        print(f"RESULT uptodate {cur} Up to date (v{cur})", flush=True)
        return
    assets = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}
    tar_name = next((n for n in assets if n.endswith(".tar.gz")), None)
    sha_name = next((n for n in assets if n.endswith(".sha256")), None)
    if not tar_name:
        raise RuntimeError("No .tar.gz release asset found")
    with tempfile.TemporaryDirectory(prefix=".dl-", dir=ROOT) as tmp:
        td = Path(tmp)
        tar_path = td / tar_name
        download_file(assets[tar_name], tar_path)
        if sha_name:
            sha_path = td / sha_name
            download_file(assets[sha_name], sha_path)
            expected = sha_path.read_text(encoding="utf-8", errors="replace").split()[0].lower()
            actual = sha256(tar_path).lower()
            if expected != actual:
                raise RuntimeError(f"SHA-256 mismatch (expected {expected[:12]}, got {actual[:12]})")
        ex = td / "extract"
        ex.mkdir()
        with tarfile.open(tar_path, "r:gz") as tf:
            tf.extractall(ex)
        roots = [p for p in ex.iterdir() if p.is_dir() and (p / "runtime").is_dir()]
        place(roots[0] if roots else ex)


def do_rollback() -> None:
    cur_file = ROOT / "current"
    prev_file = ROOT / "previous"
    if not prev_file.is_file():
        raise RuntimeError("No previous version recorded")
    prev = prev_file.read_text(encoding="utf-8", errors="replace").strip()
    cur = current_version()
    if not prev or not (ROOT / "runtime" / prev).is_dir():
        raise RuntimeError(f"Previous runtime '{prev}' is missing")
    prev_file.write_text(cur + "\n")
    cur_file.write_text(prev + "\n")
    print(f"RESULT rolledback {prev} Rolled back to v{prev}", flush=True)


def main() -> int:
    try:
        if "--setup" in sys.argv:
            place(Path(sys.argv[sys.argv.index("--setup") + 1]))
            return 0
        if "--update" in sys.argv:
            do_update()
            return 0
        if "--rollback" in sys.argv:
            do_rollback()
            return 0
        if "--check" in sys.argv:
            rel = fetch_latest_release()
            latest = rel.get("tag_name", "").lstrip("v")
            cur = current_version()
            if latest and latest != cur:
                print(f"RESULT update {latest} Update available: v{cur} -> v{latest}", flush=True)
            else:
                print(f"RESULT uptodate {cur} Up to date (v{cur})", flush=True)
            return 0
    except Exception as exc:
        print(f"RESULT error 0 {exc}", flush=True)
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
