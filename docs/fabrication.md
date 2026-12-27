# PCB fabrication files

Open a saved KiCad board in the [PCB editor](pcb.md). Choose **Fabricate**
or press **E** and pick a new folder. If the board has edits, save a copy
when prompted. You can continue editing while the export runs. Changes
made after starting the job belong to the next export.

Install KiCad 10 and put `kicad-cli` on your search path. The macOS app
also looks in the usual KiCad application bundle. To run the same export
from a terminal, choose a directory name that does not exist yet.

```sh
./rookcad --fabricate examples/layout/signal-link-routed.kicad_pcb signal-fab
```

## Contents

The folder contains the files below and a **fabrication.zip** with the
same production files. The DRC report stays outside the ZIP.

| File | Contents |
| --- | --- |
| `*.gbr` | Gerber X2 plots for every copper layer, front and back solder mask, paste and silkscreen, and the board profile |
| `*-job.gbrjob` | KiCad's Gerber job with layer names and board specifications |
| `*.drl` | Metric Excellon drill files with separate plated and non-plated holes |
| `placement.csv` | Component reference, value, package, X, Y, rotation and side for both sides, excluding DNP and placement-excluded footprints |
| `drc.json` | KiCad's design rule report, including warnings |

The plots, drill files and placements use KiCad's absolute origin. Placement
coordinates are millimetres, with positive Y upwards and no X inversion for
bottom components. Rotations use KiCad's convention in degrees. Confirm
these settings against your assembler's requirements. The ZIP includes the
placement table and Gerber net attributes. Review its contents before sharing.

## Checks

RookCAD copies the board and any same-name `.kicad_pro` and `.kicad_dru`
files to a private folder. KiCad refills zones on that copy before running
DRC. Errors and unconnected items stop the export. Warnings remain available
in `drc.json`. The Signal link example has warnings about its embedded
footprints because there is no installed Example library. Project-specific
external files are outside this snapshot. Inspect any graphics or fields
that rely on external paths.

RookCAD checks the Gerber job against the plotted layers, looks for a
drawn board profile, and checks drill format and placement rows before
creating the destination. It writes the ZIP last. Existing files and
folders are never replaced. KiCad subprocesses share a two-minute limit.
The command exits with 0 for success, 1 for an export failure and 2 for
invalid arguments.

Before ordering, inspect the plots and drills in a Gerber viewer. Check
the profile, copper pours, registration, cutouts, plated slots, masking
and the placement orientation of pin 1. Review the warnings and compare
the project's rule limits with the chosen manufacturer's capabilities.
