#!/bin/sh
# ScubaVM: dual-screen ScummVM app for BananaOS (Anbernic RG DS).
# Starts the installed version (/data/banana/scubavm/current).
R=/data/banana/scubavm
V=$(cat "$R/current" 2>/dev/null)
[ -f "$R/runtime/$V/run.py" ] || V=$(cat "$R/previous" 2>/dev/null)
exec python3 "$R/runtime/$V/run.py" "$@"
