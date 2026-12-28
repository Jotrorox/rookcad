# Editing connected copper

Open the [routed Signal link](../examples/layout/signal-link-routed.rookpcb)
and press **V** for Select. Each completed drag, fillet, or cleanup takes
one undo step. **Escape** cancels a preview. The editor keeps the original
board intact when you choose **Save copy**.

## Recover an interrupted session

The desktop editor takes a private `.rookpcb` snapshot two seconds after
the last committed change. An active drag or route delays the write.
The snapshot contains the layout, design rules and routing preferences.
It excludes unfinished gestures and undo history. An interruption before
the next snapshot can lose the latest edits.

On the next launch choose **Recover** to open the snapshot as an unsaved
board. Choose **Save copy** and a new filename to keep it. **Keep for
later** preserves the snapshot for another launch. You can also open a
recovery file directly from `~/.rookcad/recovery-pcb-N.rookpcb`.

Each running editor locks a separate slot. Saving a native copy, undoing
to the saved state or confirming discard removes that session's snapshot.
Exporting a KiCad copy leaves recovery active. If the editor reports that
recovery is unavailable, save a native copy manually.

## Move a selection

1. Click R1. Hold **Shift** and click the via at (107, 76) mm and the front
   track between the via and R1. Shift-click again to remove an item.
2. Drag any selected item. Try 0.5 mm right and 0.5 mm up. The pads, via
   and selected track move together. The two outer tracks stretch to meet
   the moved contacts.
3. Release to check the final copper. The move either completes as one
   edit or leaves the board and undo history unchanged. Undo and redo
   the move to inspect the connections.

**Shift-drag** from empty board space to add a rectangular selection.
The rectangle includes footprint origins, via centres and straight tracks
with both ends inside, across copper layers. A regular click outside the
selection starts a new selection. Press **Delete** to remove a selection
made entirely of tracks. A selection containing a footprint or via is
protected from group deletion.

## Choose a drag behaviour

| Gesture | Result |
| --- | --- |
| Drag the middle of a track | Translate the segment. Where needed, add short legs to its previous connections. |
| **Alt-drag** or **Option-drag** the middle | Stretch the neighbouring segments directly. Fixed pad and via landings get connecting legs. |
| Drag a free endpoint or shared corner | Move the endpoint and coincident same-net ends on that layer. The opposite ends stay fixed. |
| Drag a via | Keep its size and drill. Reconnect the tracks on the layers it spans. |
| Drag a footprint, or select it and press **T**, **Shift+T** or **M** | Move it, turn it clockwise or counterclockwise, or flip it to the other side. Attached legs follow the pads. |

Group and stretch drags snap the displacement to the grid, preserving
off-grid offsets. Their boundary segments can take arbitrary angles.
The inspector shows the displacement during the drag. A red track preview
indicates a conflict. For a group that includes moving pads, clearance
is checked on release using the final pad positions.

## Round a corner

Point at a bend between two unlocked, equal-width tracks on the same
layer and net. Press **C** to round the joint. The initial radius is
0.5 mm. Use **[** and **]** to adjust it by 0.1 mm. With a segment selected,
the closer end of that segment is used. When a radius does not fit, try
a smaller one. The radius must be at least half the track width.

The fillet is tangent to the two trimmed arms. RookCAD approximates the
circular centreline with straight chords of at most 7.5° each. These
same segments are checked, written to the board and remain editable.
A pad, via or third branch at the joint prevents rounding.

## Clean up a net

Select one track and press **K**. The editor removes duplicate straight
segments and joins end-to-end collinear segments of matching width on
the same layer of that net. It keeps splits at shared branch endpoints
and pad or via centres. Cleanup leaves locked conductors and unrelated
nets alone. It does not remove open stubs. To intentionally break a
connection, select the track and press **Delete**.

## Limits

Locked or grouped source items, imported arcs and unsupported via types
stay read-only. A move can fail if it would separate a tapped branch or
a via in a pad. Single-item reconnection tries horizontal, vertical and
45° legs. A side flip can switch the whole leg at a plated footprint pad
or add a through via at the midpoint when space permits. For complex
obstacles, remove the affected segment and [route it again](pcb-routing.md).
Run **PCB → Check Layout** and inspect the [fabrication plots](fabrication.md) before ordering.
