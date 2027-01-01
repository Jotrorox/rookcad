# PCB keepouts

Use **H** or **PCB → Draw Keepout Area** to reserve space around a
mounting point, antenna or connector. The pink ticks mark the inside
of each boundary. Open the [advanced board](../examples/layout/advanced.rookpcb)
and click the five-sided pink border near the right header to inspect
a front-layer example.

1. Pick a copper layer with **L**. Use **Tab** to switch between that
   layer and all copper layers. Check the layer button before drawing.
2. Select the objects to exclude in the inspector. The highlighted
   switches mark restrictions. All five start enabled.
3. Click at least three corners, then press **Enter**, double-click
   or click the first corner. **Backspace** retracts a point and
   **Escape** cancels the draft.

| Key | Restriction | What the check covers |
| --- | --- | --- |
| 1 | Tracks | Track width and round end caps, including a trace crossing the area between two outside endpoints |
| 2 | Vias | Via copper on layers within the via's span |
| 3 | Parts | The footprint's courtyard or fabrication body on the placement side, with its bounding box as a fallback |
| 4 | Pours | Copper fills on the selected layers, including same-net copper |
| 5 | Pads | Pad copper on the selected layers, including custom polygons and layer overrides |

With **H** active, click the border to select an area, drag a corner to
reshape it, or press **Delete** to remove it. Switches apply immediately
to the selected area. Keep at least one restriction enabled. Each edit
can be undone. Begin the next polygon away from an existing border.

Pours refill around excluded areas. Existing tracks, vias and components
stay in place and conflicts appear in the issue list. Press **D** to
visit them. To remove material from the substrate, use an
[internal cutout or milled slot](pcb-profiles.md). For an opening in
just one pour, use a [zone cutout](pcb-zones.md).

Keepouts use simple polygons of up to 128 corners, with up to 4,096
areas per board. Native files and KiCad interchange preserve copper layer
sets and individual switches. Imported multi-layer selections show
**Multi**. **Tab** replaces that selection with the active layer.
Locked and grouped areas are read-only. Complex rule areas outside the
supported geometry can leave the layout check incomplete.
