# Copper layers and via spans

Open the [four-layer example](../examples/layout/four-layer.rookpcb) to follow a signal through the board. The 1.8 mm stack is ordered **F.Cu**, **In1.Cu**, **In2.Cu**, **B.Cu**. The ground pour on **In2.Cu** clears the signal trace and vias that reach that layer.

Follow `A_IN` from J1 pad 1 to R1 pad 1. At X 105 mm a blind via carries the signal from the front to **In1.Cu**. At X 107 mm a buried via joins the two inner layers. The through via at X 109 mm brings the signal back to the front. All three are on Y 76 mm. The example has no open connections.

## Change the stack

Use **Layers** to choose 2, 4, 6 or 8 copper layers and a board thickness. The stack button in the board inspector cycles through even counts up to 32. **Undo** restores the previous stack. Remove tracks, pours and via endpoints from any layers you intend to remove first.

New stacks use 35 µm copper, 10 µm solder mask on each surface and evenly spaced FR4 dielectric layers. Changing only board thickness scales the existing dielectric spacings and keeps the foil and mask gauges. Changing the layer count redistributes the dielectric evenly. Existing copper layer names and aliases remain attached to their conductors. Locked, compound or inconsistent imported stackups are preserved and cannot be resized.

## Route between layers

| Action | Control |
| --- | --- |
| Cycle through enabled layers in stack order | **L** or **Page Down** |
| Go back one layer | **Page Up** |
| Cycle the destination, skipping the active layer | **Shift+L** or the **To** button |
| Toggle through and layer-pair vias | **Shift+B** on a multilayer board |
| Insert a via at the pointer while routing | **B** |
| Retract the last leg and via | **Backspace** |
| End the route on the last via | **Enter** |

Start a [route](pcb-routing.md) with **X**. Choose the active layer before starting a trace. Once a trace is in progress, change the destination, then place a via. Through vias reach every enabled layer. Layer-pair vias span the active and destination layers, including each intervening conductor. A pair with exactly one surface is blind. A pair with two inner endpoints is buried. The two outer endpoints always make a through via.

Copper on separate layers can cross without connecting. The local checker uses the actual span when checking via clearance, trace crossings, pour connections and the ratsnest. Existing microvias and unsupported via constructions remain read-only and can result in a partial check.

Both native saves and KiCad exports preserve the stack, via spans, track layers and supported pours. Before fabrication, verify the physical construction and permitted via spans with the manufacturer. Recheck copper after any refill in another layout editor.
