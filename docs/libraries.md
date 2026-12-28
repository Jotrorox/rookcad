# Built-in parts

RookCAD includes 14 schematic symbols and 18 footprints. You can draw a
schematic, check assignments and create a board from the controller or
filter example with just the RookCAD executable and the project files.
The library is compiled into the app. It requires no download or setup.

## Find and place a part

1. Press **A** to search the sidebar. Open **More…** or press **Shift+A**
   to see the full library browser. Try `stm405` and choose
   `RookCAD:STM32F405RGTx`.
2. Switch between **Symbol** and **Footprint** to check the drawing, pin
   count and 0.5 mm pitch package. Press **Enter** to start placement.
3. Select a placed part and click **Browse…** beside **Footprint** to
   change its package. Try `0805 resistor_smd` for a resistor. Use
   **Check footprint assignments** before creating the board.

| Parts | Included footprints |
| --- | --- |
| Resistor, capacitor and LED | 0603 and 0805 for each |
| Push button, crystal and 3.3 V regulator | B3U-1000P, vertical HC49-U, SOT-223 with tab on pin 2 |
| STM32F405RGTx and W25Q32JVSS | LQFP-64, 10 × 10 mm and SOIC-8, 5.3 × 5.3 mm |
| USB-C receptacle | HRO TYPE-C-31-M-12 with shield slots and locating holes |
| Single-row headers | 2 to 6 contacts at 2.54 mm pitch |
| Other 8-pin devices | DIP-8 with 7.62 mm row spacing |

The controller drawing exposes both digital ground pins. The USB-C symbol
groups the VBUS pins at one connection and the ground pins at another.
Each numbered contact still appears in the footprint. The board uses the
same geometry you see in the package preview.

## Try the controller example

From the repository root, choose unused output paths and run

```sh
./rookcad --symbols "RookCAD"
./rookcad --footprint Package_QFP:LQFP-64_10x10mm_P0.5mm controller-package.svg
./rookcad --create-pcb examples/controller/f405.rookpro f405.rookpcb
./rookcad --eco examples/controller/f405.rookpro f405.rookpcb
```

The comparison should find 35 matched footprints with no changes or
conflicts. This is a placement draft. Review the outline, position the
components and route the connections before fabrication.

## Use your own libraries

Project-local footprints and explicitly configured footprint directories
take precedence over the built-ins. Built-ins take precedence over
automatically detected installations. See [footprint search paths](footprints.md#library-search-paths)
and [symbol discovery](symbols.md#find-a-library-symbol) for the controls.
Editing a built-in symbol opens a copy that you can save in your own library.

For a reproducible check, prefix a command with `ROOKCAD_BUILTINS_ONLY=1`.
This turns off automatic discovery of project, user and system libraries
for that process. Omit it when a design uses custom footprints.

## Geometry and references

RookCAD generates the drawings and pad layouts on demand. The package IDs
are compatible with existing projects. The [KiCad 10 footprint libraries](https://gitlab.com/kicad/libraries/kicad-footprints)
by the KiCad library contributors served as a reference for pad positions,
numbers, shapes and drill dimensions. Upstream library data retains its
[CC BY-SA 4.0 license](https://creativecommons.org/licenses/by-sa/4.0/)
with the [KiCad library exception](https://www.kicad.org/libraries/license/).
See also the [controller project's symbol credits](../examples/controller/README.md#library-attribution).

The built-ins use simplified body outlines, courtyards and silkscreen.
They include no vendor 3D models. Check the exact component's datasheet,
polarity, mechanical fit, drill sizes and assembly clearances before
ordering boards.
