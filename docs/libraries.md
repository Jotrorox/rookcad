# Built-in parts

RookCAD includes 145 schematic symbols and 333 footprints. You can draw a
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

Search by part number, function or package. For example, `AVR DIP-28`
finds the ATmega328P-PU. Try `shift register`, `MOSFET`, `I2C`,
`op amp` or `2x10`. Each symbol includes a default package. A different
package with matching contact numbers still needs a pinout and fit check.

## Included parts

| Family | Examples and package choices |
| --- | --- |
| Passives and protection | Resistors, capacitors, inductors, ferrite beads, NTC thermistors, fuses, 3296W trimmers, Schottky, Zener and TVS diodes |
| Indicators and controls | SMD and through-hole LEDs, WS2812B RGB pixel, B3U-1000P push button, HC49-U crystal and round test points without paste |
| Transistors and regulators | 2N3904, BC547, BC847, 2N7002, BSS138, AO3401A, IRLZ44N, AMS1117, L7805, LM317, MCP1700 and TL431 |
| Analog and timing | LM358, TL074, MCP6001, LM393, NE555, NE556, ADS1115, MCP3008, MCP3208, DS1307 and DS3231MZ |
| Logic | 74HC gates, inverters, flip-flops, buffers, shift registers, multiplexer, decoder, latch and bus transceiver |
| Processors and memory | ATmega328P in DIP and TQFP, ATtiny85, STM32F103C8Tx, STM32F405RGTx, 24LC EEPROMs and W25Q32JVSS SPI flash |
| Sensors and interfaces | DS18B20, LM35, LM75B, GPIO expanders, CAN, RS-232, RS-485, USB to UART, optocouplers, Darlington arrays and L293D motor driver |
| Connectors | USB-C HRO TYPE-C-31-M-12 and 2.54 mm headers with one or two columns of 1–20 pins. For single rows of 2–10 pins, try the JST PH, JST XH or MaiXu MX126 terminal block footprints. |

The footprint browser also offers alternatives for other devices, including
0402 to 2512 chip resistors, axial through-hole parts, radial electrolytics,
SOT-23, TO-92, TO-220, DIP, SOIC, SSOP, TSSOP, MSOP, TQFP and LQFP packages.
Double-row header symbols put odd pins on the left and even pins on the
right. Multi-channel ICs use a single symbol with explicit supply pins.

The controller drawing exposes both digital ground pins. The USB-C symbol
groups the VBUS pins at one connection and the ground pins at another.
Each numbered contact still appears in the footprint. The board uses the
same geometry you see in the package preview.

## Try the controller example

From the repository root, choose unused output paths and run

```sh
ROOKCAD_BUILTINS_ONLY=1 ./rookcad --symbols
ROOKCAD_BUILTINS_ONLY=1 ./rookcad --footprints "JST_XH"
./rookcad --symbol RookCAD:74HC595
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

## KiCad board libraries

When you export a `.kicad_pcb` with built-in footprints, keep the
`fp-lib-table` and `RookCAD-footprints` folder beside the board.
RookCAD writes each distinct built-in definition once, using the same
generator that placed its pads. The project table maps the original
library nicknames to these local `.pretty` directories. This lets KiCad
compare the board with the correct body outlines, courtyards and silk.
Edits to individual footprints remain visible to the library checker.

Use a project folder of its own for each exported design. RookCAD
preserves unrelated library entries and reuses matching modules on later
exports. If a nickname already points elsewhere or a generated module
has been edited, choose a fresh folder. Global KiCad libraries and
settings stay unchanged. Native `.rookpcb` files carry their own
footprints and need no accompanying library table.

## Geometry and references

RookCAD generates the drawings and pad layouts on demand. The package IDs
are compatible with existing projects. Pin assignments and electrical roles were checked against the
[KiCad 10 symbol libraries](https://gitlab.com/kicad/libraries/kicad-symbols).
The [KiCad 10 footprint libraries](https://gitlab.com/kicad/libraries/kicad-footprints)
by the KiCad library contributors supplied reference pad positions,
numbers, shapes and drill dimensions. RookCAD uses its own parametric
drawings, short pin labels and single-unit layouts. Upstream library data retains its
[CC BY-SA 4.0 license](https://creativecommons.org/licenses/by-sa/4.0/)
with the [KiCad library exception](https://www.kicad.org/libraries/license/).
See also the [controller project's symbol credits](../examples/controller/README.md#library-attribution).

The built-ins use simplified body outlines, courtyards and silkscreen.
They include no vendor 3D models. Check the exact component's datasheet,
polarity, mechanical fit, drill sizes and assembly clearances before
ordering boards.

To check the generated land patterns against a local KiCad 10 installation,
pass the directory containing the `.pretty` folders to the optional checker.
It compares the number, position, shape, size, drill and corner radius of
each pad, accounting for quarter-turn rotations. It also checks unnumbered
holes and repeated contacts individually.

```sh
tools/gyr build tools/check-library.gyr --host native --locked --release -o .gyr/check-library
.gyr/check-library /Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints
```
