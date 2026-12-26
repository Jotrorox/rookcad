#!/bin/sh
# Build the stock Gyr sources with the local analysis patch for desktop apps.
# All changes live under .gyr/. The source checkout is only read.
set -eu
cd "$(dirname "$0")/.."
src=${1:-${GYR_SOURCE:-../gyr}}
if [ ! -f "$src/src/stacks.c" ] || [ ! -f "$src/meson.build" ]; then
    echo "Usage: tools/build-gyr.sh /path/to/gyr-source" >&2
    exit 2
fi
src=$(cd "$src" && pwd)
dst=$PWD/.gyr/compiler
mkdir -p "$dst"
for name in std lib vendor tools test meson.build meson.options LICENSE; do
    if [ -L "$dst/$name" ]; then unlink "$dst/$name"; fi
    ln -s "$src/$name" "$dst/$name"
done
cp -R "$src/src" "$dst/"
patch -s -d "$dst" -p1 < tools/gyr-desktop.patch
if [ -e "$dst/build/build.ninja" ]; then
    meson setup --reconfigure "$dst/build" "$dst" --buildtype=release -Ddecoder=c
else
    meson setup "$dst/build" "$dst" --buildtype=release -Ddecoder=c
fi
meson compile -C "$dst/build" gyr
echo "Ready. Run .gyr/compiler/build/gyr build --locked --release -o rookcad"
