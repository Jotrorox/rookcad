#!/usr/bin/env python3
"""Exercise the data-stack and async state limits used by the desktop window."""

from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
GYR = ROOT / "tools/gyr"


def arrays():
    # Keep both batches live while growing through a parameter. A truncated
    # stack ID starts reusing another array's storage after the first 256.
    count = 130
    yield "fn mark(v: &mut [u32; >..], i: u32) { v.push(i) }"
    yield "struct Batch {"
    for i in range(count):
        yield f"    a{i}: [u32; >..],"
    yield "}"
    yield "fn exercise(first: &mut Batch) {"
    for i in range(count):
        yield f"    var a{i}: [u32; >..] = []"
    for base in (0, 1000):
        for i in range(count):
            yield f"    mark(&mut a{i}, {count + i + base})"
            yield f"    mark(&mut first.a{i}, {i + base})"
    for i in range(count):
        yield f"    assert(a{i}.len() == 2 && a{i}[0] == {count + i} && a{i}[1] == {count + i + 1000})"
    yield "}"
    yield "fn main() -> u8 {"
    yield "    var first = Batch {"
    for i in range(count):
        yield f"        a{i}: [],"
    yield "    }"
    yield "    exercise(&mut first)"
    for i in range(count):
        yield f"    assert(first.a{i}.len() == 2 && first.a{i}[0] == {i} && first.a{i}[1] == {i + 1000})"
    yield "    0"
    yield "}"


def suspension():
    # Exercise field offsets beyond the ordinary struct layout buffer.
    # The window keeps this much state alive across a GPU presentation.
    yield "use os.env"
    yield "use hal.timer"
    yield "async fn main() -> u8 {"
    for i in range(270):
        yield f"    let x{i} = env.count() + {i}"
    yield "    await timer.after(2.ms())"
    yield "    let n = env.count()"
    for i in range(270):
        yield f"    assert(x{i} == n + {i})"
    yield "    0"
    yield "}"


if __name__ == "__main__":
    (ROOT / ".gyr").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / ".gyr") as directory:
        for generate in (arrays, suspension):
            output = Path(directory) / generate.__name__
            source = output.with_suffix(".gyr")
            source.write_text("\n".join(generate()) + "\n")
            subprocess.run([GYR, "build", source, "--host", "native", "--locked", "--release",
                            "-o", output], cwd=ROOT, timeout=90, check=True)
            subprocess.run([output], cwd=ROOT, timeout=15, check=True)
    print("Verified 260 growing arrays and 270 values across an async suspension.")
