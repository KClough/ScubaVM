#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# ScubaVM reproducible cross-compile script for Anbernic RG DS (BananaOS, aarch64, Panfrost GLES 3.1).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SATURN_ROOT="${SATURN_ROOT:-/home/taha/İndirilenler/ScubaSaturn}"
TC="${TC:-$SATURN_ROOT/toolchain/aarch64--glibc--stable-2025.08-1}"
SYSROOT="${SYSROOT:-$SATURN_ROOT/sysroot}"
BUILD_DIR="${BUILD_DIR:-$ROOT/build-rgds}"
ENGINE_FLAGS="${ENGINE_FLAGS:---disable-all-engines --enable-engine=scumm,sky,queen,lure,drascula,sci,kyra,sword1,sword2,saga,touche,gob,agos,cine,cruise,parallaction,teenagent,tinsel,toon,tucker,tsage,groovie,made,mads,sherlock,supernova,toltecs,agi,ags,glk,mohawk,director,wintermute,bladerunner,grim}"

export PATH="$TC/bin:$PATH"
export SYSROOT
export CC="$TC/bin/aarch64-buildroot-linux-gnu-gcc"
export CXX="$TC/bin/aarch64-buildroot-linux-gnu-g++"
export AR="$TC/bin/aarch64-buildroot-linux-gnu-gcc-ar"
export RANLIB="$TC/bin/aarch64-buildroot-linux-gnu-gcc-ranlib"
export STRIP="$TC/bin/aarch64-buildroot-linux-gnu-strip"
export PKG_CONFIG_LIBDIR="$SYSROOT/usr/lib/pkgconfig:$SYSROOT/usr/share/pkgconfig"
export PKG_CONFIG_SYSROOT_DIR="$SYSROOT"

AUDIO_SYSROOT="${AUDIO_SYSROOT:-/home/taha/İndirilenler/ScubaVM/deps/audio-sysroot}"
if [[ ! -f "$AUDIO_SYSROOT/lib/libmad.a" ]]; then
  echo "ERROR: $AUDIO_SYSROOT/lib/libmad.a not found. Populate AUDIO_SYSROOT (libmad, libogg, libvorbis, libpng, libjpeg, libfreetype, libtheoradec) before building." >&2
  exit 1
fi
CPU_FLAGS="-O3 -mcpu=cortex-a55 -fno-strict-aliasing -DSDL2COMPAT_DISABLE_X11 -I$AUDIO_SYSROOT/include -I$AUDIO_SYSROOT/include/freetype2 -I$SYSROOT/usr/include -I$SYSROOT/usr/include/SDL2"
LINK_FLAGS="-L$AUDIO_SYSROOT/lib -L$SYSROOT/usr/lib -L$SYSROOT/lib -Wl,-rpath-link,$AUDIO_SYSROOT/lib:$SYSROOT/usr/lib:$SYSROOT/lib -Wl,--allow-shlib-undefined"

chmod +x "$ROOT/scripts/sdl2-config-rgds" "$ROOT/scripts/freetype-config-rgds"
mkdir -p "$BUILD_DIR/bin"
ln -sf "$ROOT/scripts/sdl2-config-rgds" "$BUILD_DIR/bin/sdl2-config"
ln -sf "$ROOT/scripts/freetype-config-rgds" "$BUILD_DIR/bin/freetype-config"
export PATH="$BUILD_DIR/bin:$TC/bin:$PATH"
cd "$BUILD_DIR"

if [[ ! -f config.mk || "${RECONFIGURE:-0}" == "1" ]]; then
  CFLAGS="$CPU_FLAGS" \
  CXXFLAGS="$CPU_FLAGS" \
  LDFLAGS="$LINK_FLAGS" \
  "$ROOT/configure" \
    --host=aarch64-buildroot-linux-gnu \
    --with-sdl-prefix="$BUILD_DIR" \
    --backend=sdl \
    --opengl-mode=gles2 \
    --enable-vkeybd \
    --enable-release \
    --disable-debug \
    --disable-fluidsynth \
    --with-mad-prefix="$AUDIO_SYSROOT" \
    --with-vorbis-prefix="$AUDIO_SYSROOT" \
    --with-ogg-prefix="$AUDIO_SYSROOT" \
    --with-png-prefix="$AUDIO_SYSROOT" \
    --with-jpeg-prefix="$AUDIO_SYSROOT" \
    --with-theoradec-prefix="$AUDIO_SYSROOT" \
    --with-freetype2-prefix="$BUILD_DIR" \
    --disable-flac \
    --disable-sdlnet \
    --disable-faad \
    --disable-mpeg2 \
    --disable-a52 \
    --disable-fribidi \
    --disable-taskbar \
    --disable-cloud \
    --disable-discord \
    --disable-tts \
    --with-zlib-prefix="$SYSROOT/usr" \
    $ENGINE_FLAGS
fi

make -j"$(nproc)"
"$STRIP" -o "$BUILD_DIR/scubavm" "$BUILD_DIR/scummvm"
echo "Built: $BUILD_DIR/scubavm"
ls -lh "$BUILD_DIR/scubavm"
