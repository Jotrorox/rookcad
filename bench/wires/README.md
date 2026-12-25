# Wire rendering experiment

How much of a frame does it cost to pan and zoom over 50,000 already visible
orthogonal segments? [The Gyr program](src/main.gyr) draws the same geometry
three ways, each in one GPU draw. It runs independently of the RookCAD window.

| Path | CPU work per frame | Stroke data written per frame |
| --- | --- | ---: |
| `gfx.line` | Expand each segment to a general-purpose `gfx.Quad` | 5,600,000 B |
| Compact, rewritten | Copy precomputed 16-byte strokes into mapped storage | 800,000 B |
| Compact, retained | Reuse the same storage and update the camera | 0 B |

These are logical record sizes, excluding constants, driver traffic and render targets.
Both compact paths use the same Lane Gyr shader. Each instance expands to
a four-vertex triangle strip with antialiased round ends. The compact record
assumes a fixed width and color. The experiment excludes document traversal,
geometry generation, grid, symbols, text, editing, culling, UI and presentation.

## Reproduce

From the RookCAD root, with the compiler and bundled `gfx` in the sibling Gyr checkout, run

```sh
../gyr/build/gyr gpu info
../gyr/build/gyr run --locked --shader-engine msl bench/wires
../gyr/build/gyr run --locked --shader-engine spirv bench/wires
```

Use `msl` on macOS and `spirv` with a working Vulkan installation. Run each
command five times for the summary below. Add `--gpu-debug` for validation
in a separate run. A GPU is required even though no window opens.

## Local measurements

Apple M5, macOS 27.4 arm64, Gyr compiler `991bc51b8988-dirty`, sibling
library checkout `f3d216c0`. Vulkan ran through MoltenVK on this same Mac.
The lockfile resolves the bundled library, so record the compiler and library
revisions when comparing another machine.

| Backend | Path | CPU encode p50 / p95 (µs) | Start through completion p50 / p95 (µs) |
| --- | --- | ---: | ---: |
| Metal | `gfx.line` | 792 / 877 | 1,489 / 2,015 |
| Metal | Compact, rewritten | 27 / 56 | 458 / 865 |
| Metal | Compact, retained | 5 / 19 | 457 / 919 |
| Vulkan | `gfx.line` | 783 / 814 | 1,977 / 2,587 |
| Vulkan | Compact, rewritten | 45 / 53 | 708 / 1,169 |
| Vulkan | Compact, retained | 2 / 3 | 681 / 1,204 |

Each cell gives the median of five runs for each percentile. Each run uses
a fresh 2560 × 1440 RGBA8 target per path, 30 warmup frames and 300 timed
frames in the order shown. Percentiles use nearest rank. `os.clock.monotonic_ns`
measures CPU encoding through draw recording, then total elapsed time from
the same start through `gpu.finish`. This serializes frames and includes
submission and waiting. It cannot measure GPU time alone or screen latency.

After timing, both compact paths compare their final red channel to the
white-on-black `gfx` reference. All runs had 793,319 bright reference pixels
and 9,675 total absolute intensity steps of difference over 3,686,400 pixels.
The test rejects a blank or flooded reference, dropped quads, extra `gfx`
draws and total error at or above one step per bright reference pixel.
This smoke test permits small edge differences. It covers only the final pose.

**Decision.** Use compact GPU records for the canvas. Most of the observed gain
came from changing the record format and shader together. Retaining those
records reduced CPU encoding further, while rewriting was competitive on
total time and had a lower p95 here. Reuse unchanged records during camera
motion and allow contiguous rewrites for large edits. Measure mixed scenes
and text before investing in more complex GPU scheduling.

[Return to the editor specification](../../docs/schematic-editor.md)
