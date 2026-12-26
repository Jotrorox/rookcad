# RookCAD

RookCAD is a single-sheet schematic editor written in [Gyr](https://github.com/Jotrorox/gyr).
It checks electrical connections and exports a KiCad project with a bill of materials.

## Run

The editor requires a GPU. To open the [3.3 V supply example](examples/supply.rooksch), run

```sh
gyr run . -- examples/supply.rooksch
```

Click **+** for a blank sheet. Press **A** to find a symbol, **W** to draw a
wire, or **I** to see electrical checks. Open **Commands** to find other actions.

## Export to KiCad

Choose **Export KiCad project** and enter a new directory name. To check
and export the example without opening the editor, run

```sh
gyr build --locked --release -o rookcad
./rookcad --check examples/supply.rooksch
./rookcad --bundle examples/supply.rooksch supply
```

Open `supply/RookCAD.kicad_pro` in KiCad 10. Check the footprints and pin
numbers before board layout. The parts list is in `supply/BOM.csv`.

[Editor guide](docs/editor-guide.md) · [Editor specification](docs/schematic-editor.md) · [Performance tests](docs/performance.md) · [MIT license](LICENSE)
