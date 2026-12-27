#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# ScubaVM one-file installer for BananaOS (Anbernic RG DS).
# Copy this file to /data/store/tiles/ and run it from Apps.
set -euo pipefail

REPO="Sidewinderr/ScubaVM"
ROOT="/data/banana/scubavm"
TILES="/data/store/tiles"
LOG="$ROOT/userdata/logs/install.log"
TMP="$(mktemp -d /data/banana/.scubavm-install-XXXXXX)"
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT

mkdir -p "$ROOT/userdata/logs" "$ROOT/userdata/config" "$ROOT/userdata/saves" \
         "$ROOT/userdata/boxart" "$ROOT/userdata/notes" "$ROOT/userdata/screenshots" \
         "$ROOT/userdata/backups" "$ROOT/userdata/diagnostics"
exec > >(tee -a "$LOG") 2>&1

echo "=== ScubaVM Installer ==="
echo "Fetching latest release metadata from GitHub ($REPO)..."
API_JSON="$(curl -fsSL -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$REPO/releases/latest")"
TAR_URL="$(printf '%s' "$API_JSON" | python3 -c 'import sys,json; r=json.load(sys.stdin); print(next((a["browser_download_url"] for a in r.get("assets",[]) if a["name"].endswith(".tar.gz")), ""))')"
SHA_URL="$(printf '%s' "$API_JSON" | python3 -c 'import sys,json; r=json.load(sys.stdin); print(next((a["browser_download_url"] for a in r.get("assets",[]) if a["name"].endswith(".sha256")), ""))')"

if [[ -z "$TAR_URL" ]]; then
  echo "ERROR: No .tar.gz release asset found for $REPO."
  exit 1
fi

echo "Downloading archive..."
curl -fL "$TAR_URL" -o "$TMP/scubavm.tar.gz"
if [[ -n "$SHA_URL" ]]; then
  echo "Verifying SHA-256 checksum..."
  curl -fL "$SHA_URL" -o "$TMP/scubavm.sha256"
  EXP="$(awk '{print tolower($1)}' "$TMP/scubavm.sha256")"
  ACT="$(sha256sum "$TMP/scubavm.tar.gz" | awk '{print tolower($1)}')"
  if [[ "$EXP" != "$ACT" ]]; then
    echo "ERROR: SHA-256 mismatch! expected=$EXP actual=$ACT"
    exit 1
  fi
  echo "SHA-256 OK."
fi

echo "Extracting..."
mkdir -p "$TMP/pkg"
tar -xzf "$TMP/scubavm.tar.gz" -C "$TMP/pkg"
PKG_ROOT="$(find "$TMP/pkg" -maxdepth 2 -type d -name runtime -exec dirname {} \; | head -n 1)"
if [[ -z "$PKG_ROOT" ]]; then
  echo "ERROR: Invalid package layout (missing runtime/<version>)."
  exit 1
fi

UPD="$(find "$PKG_ROOT/runtime" -name scubavm_update.py | head -n 1)"
python3 "$UPD" --setup "$PKG_ROOT"

if [[ -f "$PKG_ROOT/assets/scubavm-icon.png" && -d "$TILES/images" ]]; then
  cp -f "$PKG_ROOT/assets/scubavm-icon.png" "$TILES/images/scubavm-icon.png"
fi

echo "Installation complete! Removing installer..."
rm -f "$0"
