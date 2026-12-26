# Circuit simulation

Use **Simulation and waveforms** in the command palette (`Cmd+K` or `Ctrl+K`).
You can edit a setup, assign devices and export a SPICE netlist without
installing a simulator. **Run simulation** uses the
[ngspice command-line program](https://ngspice.sourceforge.io/download.html).
RookCAD looks on `PATH` and in common Homebrew, MacPorts and Unix binary
directories. Set `ROOKCAD_NGSPICE` to the executable path to choose a
specific installation. A shared library alone is insufficient.

## Run the examples

1. Open [rc.rooksch](../examples/simulation/rc.rooksch) and choose
   **Simulation and waveforms**. The J1 connector has a voltage source
   assigned through its `Spice.Device` and `Spice.Value` fields.
2. Click **Open setup** and choose
   [rc-tran.json](../examples/simulation/rc-tran.json). Click **Run
   simulation** and name a new folder. The worker runs a frozen copy of
   the electrical model. Close the panel to continue editing, or use
   **Stop simulation** to cancel.
3. On **Waveforms**, compare the square-wave input with the rounded
   output. The 1 kΩ resistor and 100 nF capacitor give a time constant of
   100 µs. Around 101.5 µs after the start of this example, the expected
   output is about 2.09 V.
4. Open [rc-ac.json](../examples/simulation/rc-ac.json), run again and
   step through the 470 Ω, 1 kΩ and 2.2 kΩ cases. The 1 kΩ case has a
   cutoff near 1.59 kHz. At cutoff the output is about −3 dBV and the
   phase is about −45° with a 1 V AC input.

On the built-in regulator demo, select **Example supply** to load an
illustrative operating point. The same setup is in
[supply-op.json](../examples/simulation/supply-op.json). The example
models J1 and U1 as independent ideal voltage sources. It omits regulator
dropout, quiescent current and transient behavior. The LED model is an
example. [led-dc.json](../examples/simulation/led-dc.json) sweeps U1's
output and compares three series resistors.

## Simulate a project

Open [filters.rookpro](../examples/hierarchy/filters.rookpro) and select the
second filter in the project navigator. Open **Simulation and waveforms**,
click **Sheet** to change the scope to **Project**, and open
[filters-ac.json](../examples/hierarchy/filters-ac.json). **Devices** shows
both channels and their resolved values. Picking the second drawing's R1 on
the canvas now yields `I(R201)`. Its OUTPUT label yields `V(headers:OUT2)`.
Run the sweep and compare the two channels on **Waveforms**.

**Sheet** uses the current drawing's references and values. **Project**
requires a saved, unchanged drawing. It combines all saved instances and
uses the same project graph as the command line. Switching scope keeps
the setup. Check that its probes and overrides apply to the selected scope.
If another drawing changes, switch to **Sheet** and back to **Project**
to refresh before exporting a deck or starting a job. If the active drawing
changed on disk, reopen it first.

## Edit a setup

- **Analysis** sets the directive, probes, optional component sweep, ground,
  temperature in degrees Celsius and report title. Presets populate editable
  values. **Use fields** reloads schematic defaults and a recognized analysis note.
  Without a single usable note the default is an operating point.
- **Devices** changes a package's model, pin order, value, initial condition
  or population for this simulation. Empty fields inherit schematic values.
  **Choose model** lists the setup's semiconductor models and subcircuits.
  Use **Map pins** to review each model terminal against the package.
  **Clear override** returns a component to its schematic defaults.
- **Sources** adds independent stimulus between two nets. Choose **New
  source**, give it a name beginning with `V` or `I`, and use **Pick on
  sheet** or enter labels or physical pins. The negative terminal defaults
  to simulation ground.
- **Models** defines semiconductor models. Enter parameters as
  `IS=1e-20 N=2 RS=8` or use **Import library** to read a local SPICE file.
  You can assign the resulting models in **Devices**.
- **Apply** keeps edits in the current setup. **Revert** discards the
  pending edits to that entry. Switching tabs, saving or running also
  applies pending edits. `Tab` and `Shift+Tab` move between fields.
  `Enter` applies a focused field. `Cmd/Ctrl+R` runs, `Cmd/Ctrl+S` saves
  a copy and `Cmd/Ctrl+O` opens a setup.
- **Save as** writes a new JSON file. **Template** creates a fresh list
  of the selected scope's packages, including explicit placeholders where models
  or device assignments are needed. **SPICE deck** exports one runnable
  deck, using the first value of a sweep.
- To use an assembly variant, load the publishing recipe in **Publish
  drawings and variants**. In the simulation panel, click **Base assembly**
  to cycle its variants. This choice affects the generated model and
  stays independent of the publishing selection. Keep the recipe and
  variant name with the setup if you want to reproduce a run.

The panel retains a setup for the current document. Save it before changing
documents or quitting. Editing a simulation setup leaves schematic history
and part values unchanged. A component marked **DNP** or **No sim** is
omitted unless a setup explicitly enables it. To keep a mounting hole,
connector or test point in the BOM and on the PCB, select **No sim** in the
inspector or the component table. The choice applies to every gate in the
package. It round-trips through KiCad's `exclude_from_sim` attribute.
[Rule areas](drawing.md#set-assembly-rules-for-an-area) can apply either
exclusion to every overlapping package. An explicit `enabled` setting on
the device takes priority over both exclusions.
Check probes after changing population.
A probe referring to a removed device reports an error.

## Probe and measure

In **Analysis**, click **+ Voltage** and pick a wire, pin or label. Click
**+ Current** and pick a component. An empty list selects the active
non-ground voltages and voltage-source currents. Enter explicit probes
separated by spaces to limit the list. `V(OUT)` measures a label, `V(R1.2)`
the physical pin numbered 2, `V(OUT,IN)` the difference OUT minus IN, and
`I(R1)` the branch current. Positive current flows into the first mapped
pin. Non-voltage-source current measurements insert a zero-volt sensor
in the simulation model.

In **Waveforms**, click a probe to show or hide it. The editor displays up
to eight traces at once, keeping voltage and current on separate scales.
For AC, choose dB, linear magnitude, phase in degrees, real or imaginary
components. dBV and dBA here use 1 V and 1 A references.

| Control | Effect |
| --- | --- |
| A or B, or click a cursor card | Choose the measurement cursor |
| Click or drag on the plot | Move to the nearest actual sample |
| Shift-click | Place cursor B |
| Left or Right, with optional Shift | Step by one or ten samples |
| Scroll over plot, `+` or `−` | Zoom the horizontal axis |
| `Z` or **Zoom A–B** | Fit the interval between cursors |
| Home, double-click or **Fit** | Restore the whole trace |
| `[` or `]`, or the case arrows | Select another sweep value |

The two readouts below each enabled probe correspond to cursors A and B.
The editor retains all measured samples and draws a per-pixel envelope
for dense traces. The separate HTML report also overlays sweep cases,
shows each probe's B − A difference, and offers transient frequency or
AC ratio measurements. It runs locally with embedded data and no network
dependencies.

## Command line

Run from the repository root with `rookcad` on your path. All destinations
must be new. A setup can be a version 1 JSON file or `--auto` for the
operating point defined by schematic fields.

```sh
rookcad --sim-template filter.json examples/simulation/rc.rooksch
rookcad --sim-template blank.json
rookcad --spice examples/simulation/rc.rooksch --auto filter.cir
rookcad --simulate examples/simulation/rc.rooksch examples/simulation/rc-tran.json transient-results
rookcad --simulate examples/simulation/rc.rooksch examples/simulation/rc-ac.json ac-results
rookcad --simulate examples/hierarchy/filters.rookpro examples/hierarchy/filters-ac.json channel-results
rookcad --simulate --demo examples/simulation/supply-op.json op-results
rookcad --simulate --demo examples/simulation/led-dc.json dc-results
rookcad --simulate --demo examples/simulation/supply-op.json alternate-results examples/publishing/supply.json "Alternate indicator"
```

Both `--spice` and `--simulate` accept a publishing settings path and a
variant name after the destination. These commands and `--sim-template`
take a native sheet, a saved project or `--demo`. Project input resolves
each instance in memory, checks its connectivity against the project graph
and uses the resolved package references, property overrides and net names.
No intermediate drawing is required. The combined design must fit the
single-sheet limits. A missing footprint can be appropriate for a simulation
source. It still blocks production export under the default electrical rules.
Resolve duplicate references, broken port bindings and other ambiguous
connections before simulation.

The two-channel example applies a 1 V AC source to each input. Both instances
use the same 100 nF capacitor. The manifest assigns 1 kΩ to `R101` and 2 kΩ to
`R201`. At 1 kHz the probe magnitudes at `headers:OUT1` and `headers:OUT2`
should be about 0.847 V and 0.623 V, respectively.

Each successful run writes `index.html`, the input `setup.json` and
`run-N.cir`, `run-N.log` and `run-N.csv` for every case. Open `index.html` in a
local browser or use the CSV files directly. The AC CSV stores real and
imaginary components, magnitude and phase in degrees for each probe.
Transient samples may be unevenly spaced and may differ between cases.
If the solver fails, inspect the numbered log and deck left in the folder.
An analysis can complete with a solver warning. The status line and the
HTML report flag these runs. A singular matrix often means a floating node.
Check for a DC return path and review the log before using those values.

## Setup format

A minimal setup is `{"version":1}`. All fields below are optional except
`version`. Unknown and duplicate setting names are rejected.

```json
{
  "version": 1,
  "title": "Low-pass filter",
  "ground": "GND",
  "analysis": "ac dec 60 10 1Meg",
  "temperature": 25,
  "parts": {
    "J1": { "device": "V", "pins": ["1", "2"], "value": "DC 3.3 AC 1" },
    "R1": { "value": "1k" },
    "C1": { "initial": "0" }
  },
  "probes": ["V(IN)", "V(OUT)", "I(R1)"],
  "sweep": { "component": "R1", "values": ["470", "1k", "2k2"] }
}
```

- A setup field on a part takes precedence over that part's schematic
  `Spice.Device`, `Spice.Pins`, `Spice.Value`, `Spice.Model` or `Spice.IC`
  field. A passive or source with no simulation value uses its displayed
  value. Set `enabled` to `true` or `false` to override DNP or No sim. Set `device`
  to `skip` to omit a component.
- Source names begin with a letter and may contain letters, numbers and
  underscores, up to 48 characters. Match setup `parts` keys to the
  schematic references. Net selectors match labels first, then
  `reference.pin`. Ground defaults to the label `GND`, falling back to
  the label `0`. Use `ground` to select any other label or physical pin.
  The token `0` in a probe or source refers to the selected ground.
  Named hidden power inputs also provide net names for sources, ground
  and probes. Check the generated node map in the exported deck.
- Use numeric values or engineering strings such as `4k7`, `2M2`, `100nF`,
  `10µF` and `1e-12`. RookCAD treats uppercase `M` as mega and lowercase
  `m` as milli. It emits unambiguous scientific notation in the deck.
- The optional sweep varies one resistor, capacitor or inductor over a
  list of positive values. To sweep a source use a DC analysis. RookCAD
  supports the following forms of the
  [ngspice analysis directives](https://ngspice.sourceforge.io/docs/ngspice-manual.pdf).

| Analysis | Syntax | Example |
| --- | --- | --- |
| Operating point | `op` | `op` |
| Transient | `tran STEP STOP [START [MAX_STEP]] [uic]` | `tran 1u 2m` |
| AC small signal | `ac dec\|oct\|lin POINTS START STOP` | `ac dec 60 10 1Meg` |
| DC source sweep | `dc REFERENCE START STOP STEP` | `dc U1 5 0 -0.02` |

For transient runs `MAX_STEP` defaults to `STEP`. AC needs an independent
source with an AC amplitude. Source values accept a DC number or `DC 5`,
then optional `AC 1` with an optional phase in degrees, then an optional
time-domain waveform. Attach a source to a component or add it under
`sources` in the setup. Use numeric arguments in
[ngspice source order](https://ngspice.sourceforge.io/docs/ngspice-46-manual.pdf#page=93).

- `PULSE` takes seven values, `SIN` takes three to six, `EXP` takes six
  and `PWL` takes time and value pairs with strictly increasing times.
  The spelling `SINE` is accepted. A seventh sine argument must be zero.
- `AM` and `SFFM` take five to eight values. Specify the frequencies in
  the order used by your installed ngspice version.
- Top-level sources support white noise with `TRNOISE(100m 500n)` and
  uniform or Gaussian samples with `TRRANDOM(1 1u 0 1 0)` or
  `TRRANDOM(2 1u 0 0.1 0)`. Random samples can change between runs.
  Their time intervals count against the transient point limit.

```json
{
  "version": 1,
  "analysis": "tran 1u 2m",
  "parts": { "J1": { "device": "skip" } },
  "sources": [
    { "name": "Vtest", "positive": "IN", "negative": "GND",
      "value": "PULSE(0 3.3 1u 1u 1u 500u 1m)" }
  ],
  "probes": ["V(IN)", "V(OUT)", "I(Vtest)"]
}
```

## Simulation fields on imported KiCad schematics

The simulator reads the saved `Sim.Device`, `Sim.Pins`, `Sim.Type`,
`Sim.Params` and `Sim.Name` fields without rewriting the original symbols.
For instance `1=K 2=A` on a diode puts physical pin 2 before pin 1 in the
SPICE deck. A subcircuit maps each terminal by its declared port name,
including numeric names. Load the subcircuit before reviewing **Map pins**.

- A setup override has priority. The native `Spice.Device` field selects
  an explicit native mapping. Individual `Spice.Pins`, `Spice.Value` and
  `Spice.Model` overrides can also replace specific imported defaults.
- Supported imported values include numeric R, L and C parameters,
  C and L initial conditions, DC and AC amplitudes, sine, pulse,
  exponential, piecewise linear, white noise and uniform random sources.
  A raw `SPICE` source or passive value uses SPICE suffixes. The simulator
  rejects unrecognized parameters or requests a replacement assignment.
- A single standalone `.op`, `.dc`, `.ac` or `.tran` directive in a note,
  formatted text or a text box can populate **Use fields** or a new
  **Template** after validation. A note marked **Exclude from simulation**
  is skipped. Multiple analyses and control blocks disable the suggestion.
  The explicit CLI `--auto` setting always requests an operating point.
  An annotation cannot inject a control script.
- A library path in a symbol stays descriptive. Choose **Import library**
  or supply the file explicitly with `--sim-import`. Check the import
  report for unsupported models before running a design.

For example, after importing the [KiCad 10 rectifier](https://gitlab.com/kicad/code/kicad/-/tree/10.0.0/demos/simulation/rectifier)
into a new folder named `native`, its model can be assigned from the
included `diode.mod` file. Run the full sequence from the example directory.

```sh
rookcad --import-kicad-project rectifier.kicad_pro native
rookcad --sim-template rectifier.json native/project.rookpro
rookcad --sim-import diode.mod ready.json rectifier.json
rookcad --simulate native/project.rookpro ready.json rectifier-results
```

## Device and model assignment

Use physical pin numbers in model order. A `pins` string such as `"2 1"`
and the array `["2", "1"]` are equivalent. A single-unit device defaults
to symbol pin order. The built-in LED defaults to `2 1` for anode and
cathode. Multi-unit packages require an explicit map, which can use
terminals across their placed units. A package contributes one device.

In **Devices**, select the package and click **Choose model**. Type part
of the name, type or terminal list to narrow the results. Click a row or
use the arrow keys and press Enter. RookCAD sets the device type and
model name together. Confirm the pin order against the datasheet.

In **Map pins**, select a model terminal on the left, then a physical pin
on the right. The next terminal becomes active. Type a package pin number
to filter the list. You can reuse a physical pin, for example to tie a
MOSFET's bulk to its source. For a BJT, **Add substrate** makes the fourth
terminal visible. **Use pin order** copies the mapping into the pending
device settings. Click **Apply** to keep it. Escape returns without using
the mapping.

| Device | Mapped terminals | Model or value |
| --- | --- | --- |
| `R`, `C`, `L` | Two pins | Positive resistance, capacitance or inductance |
| `V`, `I` | Positive, negative | Source specification |
| `D` | Anode, cathode | Named `D` model |
| `Q` | Collector, base, emitter, optional substrate | `NPN` or `PNP` |
| `J` | Drain, gate, source | `NJF` or `PJF` |
| `M` | Drain, gate, source, bulk | `NMOS` or `PMOS` |
| `E`, `G` | Output +, output −, sense +, sense − | Voltage gain or transconductance |
| `X` | Declared port order | Named subcircuit |

Single-letter references R, C, L, V, I and D infer their device type.
Connectors with prefix J and test points with prefix TP default to
`skip`. Assign other devices explicitly. Capacitors and inductors accept
an `initial` voltage or current. Use `uic` when the transient run should
start with specified initial conditions instead of a solved DC bias.

The following setup demonstrates a model and a simple buffer subcircuit
on the built-in demo. The buffer is an ideal dependent source.

```json
{
  "version": 1,
  "parts": {
    "J1": { "device": "V", "value": "3.3" },
    "U1": { "device": "X", "model": "Buffer", "pins": "3 1 2" },
    "D1": { "model": "Indicator" }
  },
  "models": {
    "Indicator": { "type": "D", "parameters": { "IS": "1e-20", "N": 2, "RS": 8 } }
  },
  "subcircuits": {
    "Buffer": { "ports": ["in", "ref", "out"], "elements": ["E1 out ref in ref 1"] }
  },
  "probes": ["V(+3V3)", "I(D1)"]
}
```

## Import a local SPICE library

On the built-in demo, open [library-setup.json](../examples/simulation/library-setup.json).
In **Models**, click **Import library** and select
[example-models.lib](../examples/simulation/example-models.lib). The
library supplies the named definitions for U1 and D1. The setup maps
U1's model terminals 1, 2 and 3 to the package pins 3, 1 and 2. Run the
DC sweep and compare the input and output voltages. This educational
unity-gain buffer has a 1 mΩ output resistance and a reverse clamp.
It illustrates nested subcircuits and a local diode model. It does
not represent the regulator's actual behavior.

The command line can merge a library into a copy of an existing setup.
Omit the last argument to start with a blank operating point.

```sh
rookcad --sim-import examples/simulation/example-models.lib buffer.json examples/simulation/library-setup.json
rookcad --simulate --demo buffer.json buffer-results
```

The importer converts the library into structured setup data. The merged
JSON contains the definitions and can travel with the design. Later edits
to the source library do not change the setup. Use **Save as** to keep
interactively imported definitions. A failed import leaves the existing
library intact.

- Supported definitions are `.MODEL` for D, NPN, PNP, NMOS, PMOS, NJF and
  PJF with numeric parameters, and `.SUBCKT` with named or numbered ports
  closed by `.ENDS`. Models declared inside a subcircuit are local to it.
  Nested calls to other definitions use `X`, including forward references.
  Definitions may end with a final `.END`. Lines beginning with `+`
  continue the preceding statement. A line beginning with `*` is a comment.
- Primitive instances inside subcircuits may use R, C, L, D, Q, J, M, V, I,
  E, G, F, H and K. Numeric arguments include DC and AC source values,
  initial conditions on capacitors and inductors, and common instance
  parameters such as `AREA`, `L` and `W`. Model names are case-insensitive,
  up to 48 characters and begin with a letter or digit. Letters, digits,
  underscores, periods and hyphens are accepted.
- Library numbers follow SPICE conventions. Both `M` and `m` mean milli,
  `Meg` means mega, `F` means femto and `mil` means 25.4 µm. Imported
  numbers are stored in scientific notation. Engineering strings entered
  directly in the editor or JSON use the schematic conventions above.
- Subcircuit definitions can also be edited in JSON. Each entry has
  `ports`, `elements` and an optional `models` object for local definitions.
  The deck generator validates each element and reconstructs its tokens.
  It maps sheet labels to generated node IDs.
- The importer rejects duplicate definitions, recursive calls, expressions,
  behavioral or parameterized devices outside this subset, file directives
  such as `.include` and `.lib`, and simulator control scripts. A vendor file
  containing these features needs a compatible simplified model. No library
  text is run as a simulator script.

## Limits and troubleshooting

- Each setup accepts up to 2 MiB, 96 probes, 32 sweep values, 256 added
  sources, 1024 models and 256 subcircuits. Inline fields hold 2048 bytes.
  Use JSON for longer entries. Large unedited entries are preserved.
- Library files and converted setups each have a 2 MiB limit. One logical
  library line can occupy 16 KiB. Subcircuits support up to 256 ports and
  200,000 expanded primitives across the instantiated subcircuits.
- Runs are bounded to 200,000 points per case and 2,000,000 measured
  values total. Each ngspice process gets 30 seconds, with a 120-second
  budget across the sweep, a 128 MiB raw file and a 2 MiB log.
- The worker uses batch mode and a private working directory per case.
  It requests ASCII raw data with `SPICE_ASCIIRAWFILE=1`. The tested
  command-line version is ngspice 47. For older builds without ASCII
  raw-file support, export the deck or install a compatible release.
- Check polarity, grounding, source amplitudes and the numbered log for
  unexpected results. An exported netlist can be inspected without
  launching an external program. Simulation checks connectivity and
  assignments, while the editor's electrical checks remain available for
  design diagnostics.
