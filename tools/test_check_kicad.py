"""Run with python3 -B tools/test_check_kicad.py. No external binaries required."""

from argparse import Namespace
import importlib.util
from pathlib import Path
import tempfile
import unittest


spec = importlib.util.spec_from_file_location("check_kicad", Path(__file__).with_name("check-kicad.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
flags = Namespace(names=True, classes=True, attributes=True)


class TestNetlists(unittest.TestCase):
    def setUp(self):
        self.pads = [("J1", "A1"), ("R1", "2")]
        self.network = check.partition([(self.pads, "/Port/EN", "Power,Default")])

    def test_source_update_checks_linked_files_and_settings_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            out = root / "updated"
            names = [Path("root.kicad_sch"), Path("sub/x.kicad_sch"), Path("root.kicad_pro")]
            source = root / names[0]
            for base in (out, root):
                (base / "sub").mkdir(parents=True)
                for name in names:
                    (base / name).write_bytes(b"before\\r\\n")
            (root / "unused.kicad_sch").write_bytes(b"ignored")
            self.assertEqual(check.exact_source_files(source, out, 2), names[:2])
            with self.assertRaisesRegex(ValueError, "Expected 3"):
                check.exact_source_files(source, out, 3)
            for name in names:
                (out / name).write_bytes(b"after!\\r\\n")
                with self.assertRaisesRegex(ValueError, "differs"):
                    check.exact_source_files(source, out, 2)
                (out / name).write_bytes(b"before\\r\\n")

    def test_stack_order_and_default_class(self):
        with tempfile.TemporaryDirectory() as folder:
            xml = Path(folder) / "nets.xml"
            xml.write_text('<export><nets><net name="/IN"><node ref="J1" pin="A1"/>'
                           '<node ref="R1" pin="2"/><node ref="J1" pin="A1"/></net>'
                           '<net name="/unused"/></nets></export>', encoding="utf-8")
            original = check.kicad_nodes(xml)
        native = check.native_nodes({"report": "project-check", "nets": [{
            "labels": [{}], "kicad_name": "/IN",
            "pins": [{"reference": ref, "pin": pad} for ref, pad in reversed(self.pads)],
        }]})
        self.assertEqual(check.compare(original, native, "import", flags, native=True), 1)

    def test_renames_and_class_priority_are_independent(self):
        renamed = check.partition([(self.pads, "/EN", "Power,Default")])
        reordered = check.partition([(self.pads, "/Port/EN", "Default,Power")])
        with self.assertRaisesRegex(ValueError, "net name"):
            check.compare(self.network, renamed, "import", flags)
        with self.assertRaisesRegex(ValueError, "classes"):
            check.compare(self.network, reordered, "export", flags)
        loose = Namespace(names=False, classes=False, attributes=False)
        self.assertEqual(check.compare(self.network, renamed, "import", loose), 1)
        self.assertEqual(check.compare(self.network, reordered, "export", loose), 1)

    def test_missing_extra_split_join_and_duplicate(self):
        split = check.partition([([pin], "/Port/EN", "Power,Default") for pin in self.pads])
        missing = check.partition([(self.pads[:1], "/Port/EN", "Power,Default")])
        for network in [split, missing]:
            for a, b in [(self.network, network), (network, self.network)]:
                with self.assertRaisesRegex(ValueError, "differs at"):
                    check.compare(a, b, "export", flags)
        with self.assertRaisesRegex(ValueError, "more than one"):
            check.partition([(self.pads, "A", ""), (self.pads, "B", "")])

    def test_component_classes_match_per_package_even_for_pinless_components(self):
        with tempfile.TemporaryDirectory() as folder:
            xml = Path(folder) / "nets.xml"
            xml.write_text('<export><components><comp ref="J1"><component_classes>'
                           '<class>Power</class><class>Stage 2</class></component_classes></comp>'
                           '</components><nets/></export>', encoding="utf-8")
            source = check.kicad_nodes(xml)
        gate = {"reference": "J1", "component_classes": ["Stage 2", "Power"]}
        data = {"report": "project-check", "nets": [], "components": [gate, gate]}
        self.assertEqual(check.compare(source, check.native_nodes(data), "import", flags), 0)
        for incomplete in ([], [{"reference": "J1"}, gate], [gate, dict(gate, reference="U5")]):
            got = check.native_nodes(dict(data, components=incomplete))
            with self.assertRaisesRegex(ValueError, "component classes differ"):
                check.compare(source, got, "import", flags)
            self.assertEqual(check.compare(source, got, "import", Namespace(names=False, classes=False, attributes=False)), 0)

    def test_assembly_flags_include_unconnected_parts_and_all_gates(self):
        with tempfile.TemporaryDirectory() as folder:
            xml = Path(folder) / "nets.xml"
            xml.write_text('<export><components><comp ref="J1"><property name="dnp"/>'
                           '<property name="exclude_from_board"/><property name="exclude_from_bom"/>'
                           '</comp><comp ref="R1"><property name="dnp" value="custom"/>'
                           '</comp></components><nets/></export>', encoding="utf-8")
            source = check.kicad_nodes(xml)
        gate = {"reference": "J1", "dnp": True, "exclude_bom": True, "exclude_board": True}
        part = {"reference": "R1"}
        logo = {"reference": "#SYM1", "exclude_bom": True, "exclude_board": True}

        def verify(parts):
            report = {"report": "project-check", "nets": [], "components": parts}
            return check.compare(source, check.native_nodes(report), "import", flags, native=True)

        self.assertEqual(verify([part, gate, gate, logo]), 0)
        for incomplete in ([gate], [gate, part, dict(logo, exclude_board=False)],
                           [gate, part, dict(gate, dnp=False)], [part, dict(gate, exclude_bom=False)],
                           [gate, part, {"reference": "X1"}]):
            with self.assertRaisesRegex(ValueError, "assembly attributes differ"):
                verify(incomplete)

    def test_reimport_checks_specific_gates_simulation_and_area_origin(self):
        a = {"reference": "U1", "unit": 1, "exclude_sim": True, "area_rules": 8}
        b = dict(a, unit=2)
        report = {"components": [a, b]}
        check.compare_units(report, {"components": [b, a]})
        for altered in ([a], [b, b], [a, dict(b, area_rules=0)], [b, dict(a, exclude_sim=False)]):
            with self.assertRaisesRegex(ValueError, "units or attributes differ"):
                check.compare_units(report, {"components": altered})

    def test_anonymous_names_are_checked_after_export(self):
        native = check.partition([(self.pads, None, "Default")])
        source = check.partition([(self.pads, "Net-(J1-PadA1)", "Default")])
        self.assertEqual(check.compare(source, native, "import", flags, native=True), 1)
        with self.assertRaisesRegex(ValueError, "net name"):
            check.compare(source, native, "export", flags)
        with self.assertRaisesRegex(ValueError, "net name"):
            check.compare(self.network, native, "import", flags, native=True)


if __name__ == "__main__":
    unittest.main()
