# Routing wires and buses

Press **W** to begin. The status bar shows the current tool. **Tab** cycles through the following modes. Finish an existing wire with **Enter** before switching. **Escape** exits wiring and restores single-wire mode. The angle selected with **Shift+Space** is retained for single wires.

| Mode | Gesture | Result |
| --- | --- | --- |
| Single wire | Click to start, click for waypoints, then press Enter or end on a connection | One wire run per undo step |
| Pair | Click the start and end of the orange lane | Two separate wires spaced one snap-grid step apart |
| Bus | Click two grid points | A blue trunk with any automatic bends grouped together |
| Bus entry | Click from a bus to a point at 45°, or in the opposite order | An entry in the same group as the trunk |

## Automatic turns

In 90° mode, press **Space** to change the preferred bend. If the direct elbows and simple detours are blocked, the editor searches along the edges of nearby obstacles. It considers the length and number of turns. Generated bends avoid incidental contacts with pins and wires. Two wires crossing through their interiors stay insulated.

The search handles up to twelve obstacle rectangles and ten bends per click. When a red preview appears, click a nearer waypoint to guide a single wire through a tighter passage. **Backspace** retracts a whole click, including its automatic bends. The same search runs for connected leads during a component drag. Moving the component back can remove an automatic detour when the straight route is clear.

## Parallel pair

Press **W**, then **Tab**. The orange line follows the cursor and the mint line follows the same turns. For a left-to-right run, the second lane starts one grid step below the first. **Shift+Tab** switches sides. Use **Change snap grid** before routing to adjust the pitch.

A tight bend can leave too little room for the second wire. Flip the pair, change the preferred bend with **Space**, or use shorter runs. Both lanes must clear nearby pins and objects. On completion the editor checks that the two lanes remain electrically distinct, including connections elsewhere on the sheet. Both wires can be undone together and edited separately. This tool sets schematic spacing. PCB trace length and impedance require separate checks.

## Bus and entries

Press **W**, then **Tab** twice. Click two points to place a bus. To extend it, start another run on the trunk. Press **Tab** once more and click a point on the trunk and a point one grid step across and one step down to create the first entry. Repeat for each signal.

Wire the free end of each entry and give the scalar wire a net label such as `D0` or `D1`. The bus itself carries no scalar current. A named wire terminating at a valid entry counts as connected. Entries preserve separate net names and do not short the signals together. The trunk and entry export as KiCad bus objects. Use **Place signal bus or harness** to generate a complete named breakout from a vector or group expression.
