<p align="center">
  <img src="assets/scubavm-logo.png" width="180" alt="ScubaVM Logo">
</p>

# ScubaVM

Dual-screen **ScummVM 2026.4.0** port for the **Anbernic RG DS** running **BananaOS** (RK3568, Cortex-A55, Mali-G52 Panfrost GLES 3.1).

Game video runs at full `640x480` on one panel while the companion touch deck (`PAD`, `KEYS`, `ACT`, `NOTE`, `SWAP`) runs on the other panel via BananaOS zero-copy SDL2 (`1280x480`).

## Features

- **35 Built-in ScummVM Engines:** `scumm`, `agi`, `agos`, `ags`, `bladerunner`, `cine`, `cruise`, `director`, `drascula`, `glk`, `gob`, `grim`, `groovie`, `kyra`, `lure`, `made`, `mads`, `mohawk`, `parallaction`, `queen`, `saga`, `sci`, `sherlock`, `sky`, `supernova`, `sword1`, `sword2`, `teenagent`, `tinsel`, `toltecs`, `toon`, `touche`, `tsage`, `tucker`, `wintermute`.
- **Media & Font Libraries:** PNG, JPEG, FreeType2, Theora, Ogg Vorbis, MP3 (`libmad`), ALSA, TiMidity, MT-32 emulation, TinyGL / OpenGL ES 2.
- **Engine Data Bundled:** Required `.dat` files (`kyra.dat`, `lure.dat`, `drascula.dat`, `toon.dat`, `supernova.dat`, `teenagent.dat`, `fonts.dat`, `encoding.dat`, etc.), GUI themes, and `vkeybd` packs.
- **Dual-Screen Companion Deck (5 tabs):**
  - `PAD`: Relative trackpad (tap = left click, 2-finger tap = right click), huge L/R buttons, clock, battery, session timer, low-battery warning (≤15%).
  - `KEYS`: Full touch QWERTY with `SHIFT`, `CTRL`, `F1`/`F5`, `BKSP`, `ESC`, `ENTER`, and quick parser words (`LOOK`, `TAKE`, `OPEN`, `USE`, `TALK`).
  - `ACT`: Game Menu (`EVENT_MAINMENU`), Quick Save, Skip Line, Skip Cutscene, Pause, Inventory, **Fast Forward (`1x` / `2x` / `3x`)**, **Screenshot** (saved as 24-bit BMP), Quit.
  - `NOTE`: Finger-drawing scratchpad (`CLEAR PAD`) + walkthrough `.txt` reader (`userdata/notes/<game>.txt` or `notes.txt`).
  - `SWAP`: Instantly swap top and bottom panels (both panels have direct evdev touch).
- **Idle Deck Dim:** Companion screen dims after 60 s without touch; the wake tap is safely swallowed.
- **Dual-Screen Library (`Inter` TTF, rounded UI, Light/Dark themes):**
  - Top `4x2` cover grid with both top & bottom touch support (`All` / `Recent` / `Favorites`).
  - On-screen `SEARCH` keyboard, `Sort Order` (`Name` / `Playtime`), automatic ScummVM cover art download (`libretro-thumbnails`).
  - `CONTINUE (SXX)` button & **`SAVES (N)`** thumbnail grid (parses ScummVM `SCVM` `THMB` RGB565 previews).
  - Settings: Layout, Theme, Graphics Mode, Music Driver, Music/SFX/Speech volumes, Autosave Period, Backup/Restore Saves (ZIP), Subtitles, Subtitle Speed, Aspect Ratio, Filter (Sharp/Smooth), Controller Test, Screenshot Gallery, First-Run Guide, Export Diagnostics (ZIP), GitHub Updater, System Info.
  - Automatic **Safe Mode** fallback (`surfaces`, no filtering) after a crash exit.

## Controls

- **D-pad / Left Stick:** Move cursor (L1/R1 slow modifier)
- **A / B:** Left / Right click
- **X / Y:** Inventory (`I`) / Skip line (`.`)
- **Start / F (Home):** In-game Save / Options menu (`EVENT_MAINMENU`)
- **L2 / R2:** Esc / Pause (`Space`)
- **Select + Up / Down:** Screen brightness
- **Select + Start / F:** Quit game

## Install & Update

1. Copy `Install-ScubaVM.sh` from the latest GitHub Release to `/data/store/tiles/`.
2. Launch **Install-ScubaVM** from **Apps** on BananaOS. It downloads the release archive, verifies SHA-256, installs under `/data/banana/scubavm/`, and removes itself.
3. Put game directories under `/data/roms/scummvm/`.
4. Optional MT-32 ROMs (`MT32_CONTROL.ROM`, `MT32_PCM.ROM`) go in `/data/bios/` or the game directory.
5. In-app updater checks GitHub Releases (`Settings -> Check for Updates`). User saves and settings live in `/data/banana/scubavm/userdata/` and are preserved across updates.

## Build (aarch64 cross-compile)

```bash
RECONFIGURE=1 ./scripts/build.sh
```

Requires Bootlin `aarch64--glibc--stable-2025.08-1`, target sysroot, and `AUDIO_SYSROOT` containing `libmad.a`, `libogg`, `libvorbis`, `libpng`, `libjpeg`, `libfreetype`, and `libtheoradec`.

## License & Credits

ScubaVM is built on **ScummVM** (`v2026.4.0`, **GPL-3.0-or-later**). Helper components (`scuba_font.h`, `scuba_touch.h`, `run.py`, `boxart.py`, `scubavm_update.py`) are **GPL-2.0-or-later** (compatible with GPL-3.0-or-later). No code from EasyCast (`GPL-2.0-only`) is used. No games, BIOS/ROMs, or copyrighted cover art are included in this repository.

Unofficial app for BananaOS. Not made, endorsed, or supported by the BananaOS developers or the ScummVM team.
