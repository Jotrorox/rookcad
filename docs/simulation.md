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

## Edit a setup

- **Analysis** sets the directive, probes, optional component sweep, ground,
  temperature in degrees Celsius and report title. Presets populate editable
  values. **Use sheet** returns to the operating point using schematic fields.
- **Devices** changes a package's model, pin order, value, initial condition
  or population for this simulation. Empty fields inherit schematic values.
  Use **Clear override** to return a component to its schematic defaults.
- **Sources** adds independent stimulus between two nets. Choose **New
  source**, give it a name beginning with `V` or `I`, and use **Pick on
  sheet** or enter labels or physical pins. The negative terminal defaults
  to simulation ground.
- **Models** defines semiconductor models. Enter parameters as
  `IS=1e-20 N=2 RS=8`, then use the model name in **Devices**.
- **Apply** keeps edits in the current setup. **Revert** discards the
  pending edits to that entry. Switching tabs, saving or running also
  applies pending edits. `Tab` and `Shift+Tab` move between fields.
  `Enter` applies a focused field. `Cmd/Ctrl+R` runs, `Cmd/Ctrl+S` saves
  a copy and `Cmd/Ctrl+O` opens a setup.
- **Save as** writes a new JSON file. **Template** creates a fresh list
  of the sheet's packages, including explicit placeholders where models
  or device assignments are needed. **SPICE deck** exports one runnable
  deck, using the first value of a sweep.
- To use an assembly variant, load the publishing recipe in **Publish
  drawings and variants**. In the simulation panel, click **Base assembly**
  to cycle its variants. This choice affects the generated model and
  stays independent of the publishing selection. Keep the recipe and
  variant name with the setup if you want to reproduce a run.

The panel retains a setup for the current document. Save it before changing
documents or quitting. Editing a simulation setup leaves schematic history
and part values unchanged. A component marked DNP is omitted unless a
setup explicitly includes it. Check probes after changing population.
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
rookcad --simulate --demo examples/simulation/supply-op.json op-results
rookcad --simulate --demo examples/simulation/led-dc.json dc-results
rookcad --simulate --demo examples/simulation/supply-op.json alternate-results examples/publishing/supply.json "Alternate indicator"
```

Both `--spice` and `--simulate` accept a publishing settings path and a
variant name after the destination. The input is one native sheet or
`--demo`. For a hierarchical project, export a flattened sheet first and
use its resolved references and net labels.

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
  value. Set `enabled` to `true` or `false` to override DNP. Set `device`
  to `skip` to omit a component.
- Names beginning with a letter may contain letters, numbers and
  underscores, up to 48 characters. Match setup `parts` keys to the
  schematic references. Net selectors match labels first, then
  `reference.pin`. Ground defaults to the label `GND`, falling back to
  the label `0`. Use `ground` to select any other label or physical pin.
  The token `0` in a probe or source refers to the selected ground.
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
time-domain waveform. Supported waveforms are `PULSE` with seven values,
`SIN` with three to six, `EXP` with six, and `PWL` with increasing time
and value pairs. A source may be attached to a component, as in the
example, or added under `sources` in the setup.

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

## Device and model assignment

Use physical pin numbers in model order. A `pins` string such as `"2 1"`
and the array `["2", "1"]` are equivalent. A single-unit device defaults
to symbol pin order. The built-in LED defaults to `2 1` for anode and
cathode. Multi-unit packages require an explicit map, which can use
terminals across their placed units. A package contributes one device.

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

Subcircuit definitions are edited in JSON. Each element is a primitive
reference, nodes, and one numeric argument or declared model. Nested
subcircuits, vendor libraries, arbitrary expressions, file directives
and simulator control scripts are unsupported. The deck generator accepts
structured data, validates identifiers and quantities, and reconstructs
each instruction. Sheet labels are mapped to generated node IDs.

## Limits and troubleshooting

- Each setup accepts up to 2 MiB, 96 probes, 32 sweep values, 256 added
  sources, 1024 models and 256 subcircuits. Inline fields hold 2048 bytes.
  Use JSON for longer entries. Large unedited entries are preserved.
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
