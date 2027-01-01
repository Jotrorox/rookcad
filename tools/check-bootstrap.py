#!/usr/bin/env python3
"""Exercise the actual release bootstrap in an isolated checkout with spaces."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def check(root):
    (root / "tools").mkdir()
    for name in ("gyr", "build.sh", "build-gyr.sh", "gyr-desktop.patch"):
        shutil.copy2(ROOT / "tools" / name, root / "tools" / name)
    shutil.copytree(ROOT / "tools/svg-renderer", root / "tools/svg-renderer",
                    ignore=shutil.ignore_patterns("target"))
    (root / "src").mkdir()
    (root / "src/main.gyr").write_text('use fmt\nfn main() { fmt.println("Hello from Gyr") }\n')
    (root / "gyr.toml").write_text('[project]\nname = "hello"\ngyr = "0.1"\n[target]\nhost = "native"\n')
    (root / "gyr.lock").write_text("version = 1\n")

    env = os.environ.copy()
    for repo in (ROOT / ".gyr/source", ROOT.parent / "gyr"):
        if repo.is_dir():
            env.setdefault("GYR_SOURCE", str(repo))

    def run(*cmd):
        return subprocess.check_output(cmd, cwd=root, env=env, text=True, timeout=180).strip()

    def verify(output):
        assert run(str(output)) == "Hello from Gyr"
        helper = output.with_name("rookcad-svg")
        assert os.access(helper, os.X_OK)
        assert helper.read_bytes() == (root / ".gyr/svg-renderer/release/rookcad-svg").read_bytes()
        assert output.with_name("rookcad-svg.NOTICES.txt").read_bytes() == (
            root / "tools/svg-renderer/NOTICES.txt").read_bytes()

    run("tools/build.sh")
    verify(root / "rookcad")
    compiler = Path(run("tools/build-gyr.sh"))
    stamp = compiler.stat().st_mtime_ns
    env.pop("GYR_SOURCE", None)
    env["ROOKCAD_OFFLINE"] = "1"
    run("tools/build.sh", "-o", "custom output/second build")
    verify(root / "custom output/second build")
    assert compiler == Path(run("tools/build-gyr.sh")) and compiler.stat().st_mtime_ns == stamp

    # A failed lockfile check must leave the existing release usable.
    (root / "tools/svg-renderer/Cargo.lock").unlink()
    failed = subprocess.run(["tools/build.sh"], cwd=root, env=env, capture_output=True, timeout=60)
    assert failed.returncode != 0
    verify(root / "rookcad")

    patch = root / "tools/gyr-desktop.patch"
    with patch.open("a") as stream:
        stream.write("\n")
    replacement = Path(run("tools/build-gyr.sh"))
    assert compiler != replacement and compiler.stat().st_mtime_ns == stamp
    run("tools/gyr", "check", "--locked")
    assert not (root / ".gyr/compiler").exists()


if __name__ == "__main__":
    (ROOT / ".gyr").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bootstrap check ", dir=ROOT / ".gyr") as checkout:
        check(Path(checkout))
    print("Verified main and SVG executables, offline reuse and patch invalidation.")
