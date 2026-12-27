# Inspect an assembled PCB

Install KiCad 10 and its 3D model libraries. Put `kicad-cli` on your search
path or install the standard macOS app. The [Signal link board](../examples/layout/signal-link-routed.kicad_pcb)
references the stock three-pin vertical header and 0805 resistor STEP files.

Open the PCB in RookCAD and press **3** or choose **3D view**. Save a copy
first if prompted. Choose a new HTML file. RookCAD prepares the assembly
in the background and opens it in your default browser. The view captures
the saved board at export time. Generate a new file to inspect later edits.

The command line writes the same file without opening a browser.

```sh
./rookcad --board-3d examples/layout/signal-link-routed.kicad_pcb Assembly.html
```

Open the file locally with JavaScript and WebGL 2 enabled. The file embeds
the model geometry, materials, component references and values. It loads
without a network connection or a local server. Treat it as design data
when sharing it.

## Inspect a component

Drag to orbit, Shift-drag to pan and scroll to zoom at the pointer.
Use **Top**, **Bottom** or **Edge** to check placement from a fixed angle.
Select a component in **Assembly** to focus it, then use **Fit board**
to clear the selection. With the canvas focused, use the arrow keys to
rotate, **+** and **−** to zoom and **Home** to fit.

Toggle the board body, copper, solder mask, silkscreen and components
independently. The viewer uses KiCad's STEP transforms, triangulation and
material colors with directional lighting, metallic reflections and a
translucent solder mask. For models without surface parameters the viewer
estimates roughness and metallic appearance from the material color.
The export uses the board's saved zone fills. Refill zones in KiCad
before inspecting final copper.

## Check the gap between components

The first check uses **0.50 mm**. Change **Min. gap** and press **Enter**
or **Check**. On Signal link, try **1.50 mm**. The two resistor bodies
are about **1.34 mm** apart. Select the result to highlight both parts.
Enter **0** to look only for contact or intersecting surfaces.

The check uses transformed model triangles in three dimensions. Bounding
boxes eliminate distant pairs, then the viewer checks face intersections
and point-to-face and edge-to-edge distances. The closest 100 conflicts
are listed. Visibility toggles do not exclude components from the check.

- Review coverage in **Assembly**. RookCAD omits do-not-populate footprints
  and flags missing models, footprints without a visible model and ambiguous
  references. Only geometry present and matched to a unique reference can
  be checked. Install missing libraries or fix STEP links and re-export.
- The check compares surfaces of different components. It does not check
  courtyards, the PCB body, enclosures, solder joints, electrical clearance,
  or a solid completely enclosed in another without intersecting surfaces.
  Tessellation and coordinate rounding affect small gaps. Verify critical
  fits in a mechanical CAD tool.
- KiCad resolves project-relative paths and `${KIPRJMOD}` from the saved
  board's directory. Keep local models accessible if moving a board copy.
  KiCad can substitute a matching STEP file for a VRML link. A closed
  board outline is required. The translator has a two-minute deadline
  and a 128 MiB binary glTF limit. Large assemblies can also exhaust the
  browser's GPU memory.

## Reproduce the checks

With the stock model libraries installed and Node.js 22 or newer, run
`node tools/check-assembly.mjs ./rookcad`. The probe exports temporary
copies, runs the embedded geometry code and verifies alignment, measured
separation, a rotated collision, opposite-side placement, missing models,
do-not-populate handling, escaped text and output protection.
