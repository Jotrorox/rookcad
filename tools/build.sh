#!/bin/sh
# Build the native release and its private SVG renderer.
set -eu
case "$#:${1-}" in
    0:) output=rookcad ;;
    2:-o) case "$2" in /*) output=$2 ;; *) output=$PWD/$2 ;; esac ;;
    *) echo "Usage: tools/build.sh [-o OUTPUT]" >&2; exit 2 ;;
esac
cd "$(dirname "$0")/.."
dir=$(dirname "$output")
case "$(basename "$output" | tr '[:upper:]' '[:lower:]')" in
    rookcad-svg|rookcad-svg.notices.txt)
        echo "Choose a main executable name distinct from the SVG companion." >&2
        exit 2 ;;
esac
mkdir -p "$dir"
for path in "$output" "$dir/rookcad-svg" "$dir/rookcad-svg.NOTICES.txt"; do
    if [ -d "$path" ]; then echo "Output path is a directory: $path" >&2; exit 2; fi
done
stage=$(mktemp -d "$dir/.rookcad-build.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT

target=$PWD/.gyr/svg-renderer
set -- build --manifest-path tools/svg-renderer/Cargo.toml --locked --release --target-dir "$target"
if [ "${ROOKCAD_OFFLINE:-0}" = 1 ]; then set -- "$@" --offline; fi
cargo "$@"
cp "$target/release/rookcad-svg" "$stage/rookcad-svg"
cp tools/svg-renderer/NOTICES.txt "$stage/rookcad-svg.NOTICES.txt"
tools/gyr build --locked --release -o "$stage/rookcad"

# Stage both programs before replacing either one. Renaming also allows a
# running editor to finish its work while a new version is being installed.
mv -f "$stage/rookcad-svg.NOTICES.txt" "$dir/rookcad-svg.NOTICES.txt"
mv -f "$stage/rookcad-svg" "$dir/rookcad-svg"
mv -f "$stage/rookcad" "$output"
