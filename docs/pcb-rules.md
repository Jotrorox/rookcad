# PCB design rules

Open a [PCB layout](pcb.md) and press **R**. Choose **Routing**, **Drilling** or **Electrical** with the tabs or **Alt+Left** and **Alt+Right**. **Tab** moves between fields, **Enter** applies the current page as one undo step and **Escape** cancels. **Defaults** stages the built-in values.

On **Routing** and **Electrical**, use **Page Up**, **Page Down** or the arrow buttons to select a named net. On a large board, select a pad, via, track or pour before opening rules. **Shift+Page Down** jumps directly to its net and **Shift+Page Up** returns to the project. Apply or cancel pending changes before switching pages. Editing a net stores the five values for that tab together. Choose **Inherit**, then **Apply**, to restore the project's settings for that tab.

## Routing

| Setting | Effect |
| --- | --- |
| Copper clearance | Different nets use the larger of their two clearances. Routing, via placement, pours and local checks use that distance. |
| Board edge clearance | Copper must stay this far from the centreline of the cut. |
| Minimum track width | Narrower new tracks are rejected. Existing narrow tracks appear in the issue list. |
| Via diameter and drill | These dimensions apply to new [through, blind and buried vias](pcb-layers.md). Existing holes retain their dimensions. |

A net can tighten the three project minima. Raising a project minimum also raises the effective limit of a net whose override was lower. The via drill must be smaller than the diameter.

## Drilling

These are board-wide minima in millimetres. Enter the capabilities of the intended fabricator. **0** disables a limit. RookCAD still checks for overlapping drills and malformed vias.

| Setting | What the checker measures |
| --- | --- |
| Minimum drill diameter | Diameter of a circular hole or the narrow dimension of a slot, including non-plated holes. |
| Minimum via diameter | Outer diameter of via copper. |
| Minimum annular ring | Narrowest copper around a plated hole or slot, including offsets and the smallest ring across layer overrides. Non-plated holes are exempt. |
| Hole to hole clearance | Distance between drill boundaries, including holes on the same net. Disjoint blind and buried spans do not interfere. |
| Hole to copper clearance | Distance from a drill boundary to other-net copper on the drilled layers. Pours also clear the hole. |

For custom polygon pads, the ring measurement uses the pad's anchor shape. Additional polygon copper may extend beyond the measured ring. Review those pads against the intended drill position.

## Electrical

Choose the default limits for the board or override a named net. **0** disables an individual limit, including the via count. Use a [keepout](pcb-keepouts.md) to exclude all vias from a region.

| Setting | What the checker measures |
| --- | --- |
| Maximum track width | Width of each segment. The router checks both width limits. |
| Minimum and maximum net length | Sum of track centreline lengths on all enabled layers in mm, including branches. A net with two or more pads and no tracks measures zero. |
| Maximum pair skew | Absolute length difference in mm between [paired nets](pcb-routing.md). The smaller enabled limit applies. The marker appears on the longer lane. |
| Maximum vias per net | Count of through, blind and buried vias. Plated component pads do not count as vias. |

Length and skew exclude travel through pads, vias and pours. They measure routed distance, without estimating propagation delay. These checks and the via count run as you edit, so an unfinished route can have temporary issues.

For example, open the [routed Signal link](../examples/layout/signal-link-routed.rookpcb), press **R** and choose **Electrical**. Set **Maximum track width** to 0.20 mm and press **Enter**. Press **D** to visit the offending tracks. The footer shows the measured value, limit and net. Undo once to restore the original limits.

The same checks run in `./rookcad --board-check Layout.rookpcb`. The command prints each affected location and the measured values where available. Resolve reported issues, missing connections and incomplete checks before fabrication.

## Component spacing

The layout checker reports overlapping component bodies and overlapping
placement courtyards separately. A courtyard reserves assembly space
around a footprint. Two courtyards on the same board face may touch at
their edges. The checker follows each footprint through moves, rotations
and flips.

The courtyard check requires a single closed, convex four-sided outline on
the mounting face of each footprint. A rectangle, polygon or four joined
lines can describe it. Complex, missing and incomplete courtyards need
manual review. The [3D viewer](pcb-3d.md) checks model surfaces and
enclosure clearance separately.

## Saving rules

Save the layout as a `.rookpcb` to keep board minima, net classes, custom rules and impedance preferences together. The native file can be moved without project sidecars. Use **PCB → Design Rules…** to inspect the effective limits. Save As and synchronization preserve the supported settings.

## Optional KiCad exchange

Keep files with the same base name in one directory.

- `Layout.kicad_pcb` contains the geometry. Older boards may carry a `RookCAD:Rules` property or the clearance of a RookCAD pour. These provide fallback values when project rules are unavailable.
- `Layout.kicad_pro` contains the board minima and KiCad net classes. RookCAD reads direct assignments, legacy class member lists and net-name patterns. Lower priority numbers take precedence. Each unspecified dimension inherits from the next matching class, then from `Default`. The router treats a class's track width as a preferred width. Differential pair widths and gaps are read separately.
- The drilling limits use the project's minimum drill, via diameter, via annular width, hole spacing and hole clearance fields. Electrical limits use a RookCAD extension under `net_settings.rookcad_electrical`. KiCad may discard this extension when resaving the project. Keep the native board for electrical rule checks.
- `Layout.kicad_dru` enforces per-net minimum widths and edge clearances. RookCAD creates a named class and an anchored pattern for each override in the project file. The custom rule refers to the class, so KiCad can reorder numeric net IDs without changing the assignment.

**KiCad → Export Board…** uses a fresh base name for the board and its associated project files. Existing files are never replaced. A standalone board with the built-in defaults needs only the board file. Keep the matching project and custom rules with the copy when opening it in KiCad or transferring it. KiCad can discard the older board property on save.

RookCAD preserves unrelated project settings and custom rules. Other KiCad rule expressions are not evaluated locally and result in a partial check. If project settings are malformed or cannot be read safely, the geometry remains available for inspection and saving a potentially incomplete project is blocked. Correct the source settings and reopen the board.

Always refill copper and run KiCad's full DRC before fabrication. From the repository root, `python3 tools/check-layout.py` exercises both applications. It saves project and per-net settings, asks KiCad to refill and resave the board, then checks the reopened rules, copper and connectivity.
