#!/bin/sh
# Sign privately with the requested Developer ID, or ad hoc for development.
set -eu
cd "$(dirname "$0")/.."
if [ "$(uname -s)" != Darwin ]; then
    echo "Run this script on macOS." >&2
    exit 1
fi

mkdir -p build
stage=$(mktemp -d "$PWD/build/.rookcad-app.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
app=$stage/RookCAD.app
icons=$stage/RookCAD.iconset
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources" "$icons"

tools/build.sh -o "$app/Contents/MacOS/RookCAD"
mv "$app/Contents/MacOS/rookcad-svg.NOTICES.txt" "$app/Contents/Resources/"
for size in 16 32 128 256 512; do
    for scale in 1 2; do
        pixels=$((size * scale))
        suffix=
        if [ "$scale" = 2 ]; then suffix=@2x; fi
        sips -s format png -z "$pixels" "$pixels" assets/rookcad.svg \
            --out "$icons/icon_${size}x${size}${suffix}.png" >/dev/null
    done
done
iconutil -c icns "$icons" -o "$app/Contents/Resources/RookCAD.icns"

build=$(git rev-list --count HEAD)
cat > "$app/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key><string>RookCAD</string>
    <key>CFBundleIdentifier</key><string>io.github.jotrorox.rookcad</string>
    <key>CFBundleName</key><string>RookCAD</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleIconFile</key><string>RookCAD.icns</string>
    <key>CFBundleShortVersionString</key><string>0.0.$build</string>
    <key>CFBundleVersion</key><string>$build</string>
    <key>LSMinimumSystemVersion</key><string>14.0</string>
    <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
PLIST
plutil -lint "$app/Contents/Info.plist"
sign_apple_code() {
    if [ -n "${ROOKCAD_SIGN_IDENTITY:-}" ]; then
        timestamp=--timestamp=none
        if [ "${ROOKCAD_TIMESTAMP:-0}" = 1 ]; then timestamp=--timestamp; fi
        codesign --force --options runtime "$timestamp" --sign "$ROOKCAD_SIGN_IDENTITY" "$1"
        codesign --display --verbose=2 "$1" 2>&1 | grep '^Authority=Developer ID Application:' || {
            echo "Expected a Developer ID Application certificate." >&2
            exit 1
        }
    else
        codesign --force --sign - "$1"
    fi
}
verify_rookcad_bundle() {
    test -x "$1/Contents/MacOS/RookCAD"
    test -x "$1/Contents/MacOS/rookcad-svg"
    cmp tools/svg-renderer/NOTICES.txt "$1/Contents/Resources/rookcad-svg.NOTICES.txt"
    codesign --verify --strict --verbose "$1/Contents/MacOS/rookcad-svg"
    codesign --verify --strict --verbose "$1"
}
sign_apple_code "$app/Contents/MacOS/rookcad-svg"
sign_apple_code "$app"
verify_rookcad_bundle "$app"
ditto -c -k --keepParent "$app" "$stage/RookCAD.zip"
ditto -x -k "$stage/RookCAD.zip" "$stage/verify"
verify_rookcad_bundle "$stage/verify/RookCAD.app"

# Replace the previous build only after the new bundle and archive are ready.
if [ -e build/RookCAD.app ]; then mv build/RookCAD.app "$stage/previous.app"; fi
mv "$app" build/RookCAD.app
mv "$stage/RookCAD.zip" build/RookCAD.zip
echo "Built build/RookCAD.app and build/RookCAD.zip"
