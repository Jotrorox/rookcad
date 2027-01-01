"""Run with python3 tools/test_check_manufacturing.py after building RookCAD."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
APP = Path(os.environ.get("ROOKCAD_TEST_BIN", ROOT / "rookcad")).resolve()
DEMO = ROOT / "examples/layout/advanced.rookpcb"
CHECK = ["uv", "run", "--python", "3.12", ROOT / "tools/check-manufacturing.py"]


class ProductionInspection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix="rookcad cam ")
        cls.addClassCleanup(tmp.cleanup)
        cls.folder = Path(tmp.name)
        cls.export = cls.folder / "production"
        subprocess.run([APP, "--fabricate", DEMO, cls.export, "--preset", "assembly"], check=True, timeout=60)
        with zipfile.ZipFile(cls.export / "fabrication.zip") as original:
            cls.files = {name: original.read(name) for name in original.namelist()}

    def mutate(self, name, old, new):
        self.assertIn(old, self.files[name])
        target = self.folder / "mutated.zip"
        with zipfile.ZipFile(target, "w") as archive:
            for k, v in self.files.items():
                archive.writestr(k, v.replace(old, new, 1) if name == k else v)
        return target

    def inspect(self, path, status, *args, source=DEMO):
        result = subprocess.run([*CHECK, path, "--source", source, *args],
                                capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_compare_plots_to_native_board(self):
        report = self.inspect(self.export, 0)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["measured"]["internal_cuts"], 3)
        self.assertEqual(report["measured"]["source_comparison"]["named_nets"], 5)
        self.assertEqual(self.inspect(self.export / "fabrication.zip", 0), report)

    def test_blind_buried_panel_and_slots(self):
        board = ROOT / "examples/layout/four-layer.rookpcb"
        panel = self.folder / "panel"
        subprocess.run([APP, "--fabricate", board, panel, "--panel", "2", "2", "2"], check=True, timeout=60)
        measured = self.inspect(panel, 0, source=board)["measured"]
        self.assertEqual(measured["drills"]["Blind-L1-L2"], 4)
        self.assertEqual(measured["drills"]["Buried-L2-L3"], 4)
        self.assertEqual(measured["source_comparison"]["named_nets"], 20)
        controller = ROOT / "examples/controller/f405.rookpcb"
        assembly = self.folder / "controller"
        subprocess.run([APP, "--fabricate", controller, assembly], check=True, timeout=60)
        report = self.inspect(assembly, 0, source=controller)
        self.assertEqual(report["measured"]["slots"], 4)
        # Simulate ink at the original C10 location over a tented ground via.
        bad_ink = self.folder / "silk-over-via.zip"
        with zipfile.ZipFile(assembly / "fabrication.zip") as original, zipfile.ZipFile(bad_ink, "w") as archive:
            for name in original.namelist():
                data = original.read(name)
                if name == "f405-F_Silkscreen.gbr":
                    data = data.replace(b"M02*", b"D11*\nX114900000Y-71450000D02*\nX115100000Y-71450000D01*\nM02*")
                archive.writestr(name, data)
        report = self.inspect(bad_ink, 1, source=controller)
        self.assertEqual(report["status"], "review")
        self.assertEqual(report["counts"], {"review.silk_over_drill": 1})
        self.assertEqual(report["findings"][0]["xy_mm"], [115.0, -71.45])

    def test_electrical_open_and_short(self):
        path = self.mutate("advanced-B_Cu.gbr", b"X107000000Y-76000000D01*", b"X106000000Y-76000000D01*")
        self.assertIn("error.open", self.inspect(path, 1)["counts"])
        path = self.mutate("advanced-B_Cu.gbr", b"M02*",
                           b"D11*\nX103000000Y-76000000D02*\nX103000000Y-78540000D01*\nM02*")
        self.assertIn("error.short", self.inspect(path, 1)["counts"])

    def test_annular_ring_and_drill_offset(self):
        path = self.mutate("advanced-PTH.drl", b"X107.0Y-76.0", b"X107.3Y-76.0")
        counts = self.inspect(path, 1)["counts"]
        self.assertIn("error.annular_ring", counts)
        self.assertIn("error.source_drill", counts)
        self.assertIn("error.extra_drill", counts)

    def test_plating_and_manifest_mismatch(self):
        path = self.mutate("advanced-PTH.drl", b"Function,Plated", b"Function,NonPlated")
        self.assertIn("plating mismatch", self.inspect(path, 2)["error"])
        path = self.mutate("advanced-F_Mask.gbr", b"FilePolarity,Negative", b"FilePolarity,Positive")
        self.assertIn("polarity mismatch", self.inspect(path, 2)["error"])

    def test_missing_bore_and_broken_perimeter(self):
        path = self.mutate("advanced-Edge_Cuts.gbr",
                           b"X102500000Y-72500000D02*\nG02*\nX102500000Y-72500000I-1000000J0D01*\nG01*\n", b"")
        self.assertIn("error.source_profile", self.inspect(path, 1)["counts"])
        path = self.mutate("advanced-Edge_Cuts.gbr", b"X102000000Y-70000000D02*", b"X103000000Y-70000000D02*")
        self.assertIn("profile", self.inspect(path, 2)["error"])

    def test_silk_and_stencil_registration(self):
        path = self.mutate("advanced-F_Silkscreen.gbr", b"M02*", b"D11*\nX103000000Y-76000000D03*\nM02*")
        self.assertIn("error.silk_to_mask", self.inspect(path, 1)["counts"])
        path = self.mutate("advanced-F_Paste.gbr", b"M02*", b"D10*\nX103000000Y-76000000D03*\nM02*")
        self.assertIn("error.paste_over_drill", self.inspect(path, 1)["counts"])
        path = self.mutate("advanced-F_Paste.gbr", b"M02*", b"D10*\nX115000000Y-78000000D03*\nM02*")
        self.assertIn("error.paste_registration", self.inspect(path, 1)["counts"])

    def test_placement_flip(self):
        path = self.mutate("placement.csv", b",top", b",bottom")
        self.assertIn("error.placement_changed", self.inspect(path, 1)["counts"])

    def test_stricter_process_and_invalid_key(self):
        profile = self.folder / "limits.json"
        profile.write_text('{"mask_web": 1.0, "drill_width": 0.5}')
        counts = self.inspect(self.export, 1, "--profile", profile)["counts"]
        self.assertIn("error.mask_web", counts)
        self.assertIn("error.drill_width", counts)
        profile.write_text('{"unknown": 0.2}')
        self.assertIn("invalid process limit", self.inspect(self.export, 2, "--profile", profile)["error"])

    def test_stale_loose_file_and_report_protection(self):
        path = self.export / "placement.csv"
        before = path.read_bytes()
        try:
            path.write_bytes(before + b"\n")
            self.assertIn("loose file", self.inspect(self.export, 2)["error"])
        finally:
            path.write_bytes(before)
        result = subprocess.run([*CHECK, self.export, "--report", path], capture_output=True, timeout=90)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
