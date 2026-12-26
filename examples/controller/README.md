# STM32F405 schematic exercise

Open [f405.rookpro](f405.rookpro) to inspect net classes, the Flash bus
alias and the USB differential pair. [f405.rooksch](f405.rooksch) opens
on its own with embedded symbols and annotations. The example uses a
64-pin controller, a USB-C connector with stacked contacts, a regulator,
a crystal, reset and boot networks, serial flash, an indicator and two
headers. J2 exposes SWD and J3 exposes UART and I²C.

This is a software test design. It has no hardware validation, board
outline, placement or routing. The class widths, clearances and pair
settings are example data for exercising project metadata. Check the
circuit, component selections and stackup independently before using
any part of it in hardware.

## Try it

Run from the repository root with the [built editor](../../README.md).
Choose unused output names when repeating the commands.

```sh
./rookcad examples/controller/f405.rookpro
./rookcad --project-check examples/controller/f405.rookpro
./rookcad --project-probe examples/controller/f405.rookpro USB_D+
./rookcad --project-bundle examples/controller/f405.rookpro f405-kicad
./rookcad --release examples/controller/f405.rooksch f405-full examples/controller/assembly.json
./rookcad --release examples/controller/f405.rooksch f405-lite examples/controller/assembly.json "No external flash"
```

Open `f405-kicad/RookCAD.kicad_pro` in KiCad. The other folders contain a
PDF, an SVG, a parts list, a pin list, a JSON netlist and a release manifest.
[Assembly settings](assembly.json) provide a 35-part base design, a 33-part
**No indicator** variant and a 30-part **No external flash** variant.
Unpopulated parts remain on the schematic and are omitted from these BOMs.

With [KiCad 10 footprint libraries](../../docs/footprints.md) installed,
create an unrouted placement draft and compare it to the exported project.

```sh
./rookcad --create-pcb examples/controller/f405.rookpro f405-kicad/RookCAD.kicad_pcb
./rookcad --eco examples/controller/f405.rookpro f405-kicad/RookCAD.kicad_pcb
./rookcad --cross-probe examples/controller/f405.rookpro f405-kicad/RookCAD.kicad_pcb U1.44
kicad-cli pcb drc --schematic-parity -o f405-parity.rpt f405-kicad/RookCAD.kicad_pcb
```

The initial comparison should match 35 footprints with no changes or
conflicts. U1.44 is on `USB_D-`. An unrouted draft still requires an outline
and all electrical connections on the PCB.

## Connectivity test

[connections.txt](connections.txt) lists the expected pin groups. A dash
marks a separate unnamed net. Each pad on the `NC` line is intentionally
unconnected. The [regression test](../../src/handoff/tests/controller.gyr)
checks 125 connected pins on 30 nets and 37 individual no-connects. It
repeats the check after KiCad export and reimport. If `kicad-cli` is on
the search path, it runs KiCad ERC and checks the XML netlist as well.

## Library attribution

The embedded symbol definitions are converted from the
[KiCad symbol libraries](https://gitlab.com/kicad/libraries/kicad-symbols)
distributed with KiCad 10. Credit belongs to the KiCad library contributors.
The definitions retain the [KiCad library license and exception](https://www.kicad.org/libraries/license/),
based on [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Footprints are referenced by library identifier.
