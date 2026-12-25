# RookCAD

A small native 2D sketching app written in [Gyr](https://github.com/Jotrorox/gyr) using its bundled GUI and graphics libraries. Tested on Apple Silicon macOS.

## Run

With the Gyr compiler built in a sibling checkout, run this from the repository root.

```sh
../gyr/build/gyr run
```

If Gyr is on your PATH, use `gyr run`. The compiler needs its matching standard library and bundled packages. The project resolves `gui` through the compiler's library directory.

## Sketch

Choose Line, Rectangle, or Circle and drag on the canvas. For circles, start at the centre. The status bar shows measurements in millimetres. Turn off Snap to draw between the 5 mm grid lines.

- Escape cancels a drag.
- Command-Z undoes the last shape. Shift-Command-Z redoes it. Control works in place of Command.
- Export SVG writes the current geometry at its physical dimensions with a 1 mm margin.

Sketches stay in memory and hold up to 1,024 shapes. Export before closing to keep your drawing. This version cannot reopen SVGs for editing.

## Build and test

```sh
GYR="${GYR:-../gyr/build/gyr}"
mkdir -p build
"$GYR" check --locked
"$GYR" test --locked
"$GYR" build --locked -o build/rookcad
./build/rookcad --smoke
```

The smoke test needs a desktop session. It opens a window, renders one frame, checks for dropped widgets and graphics, and exits.

## Repository

Git uses SHA-256 object IDs. Run `git rev-parse --show-object-format` to verify the format. Use a Git client and remote that support SHA-256 repositories.

Released under the [MIT License](LICENSE).
