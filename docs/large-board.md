# Large-board regression check

From the repository root, use Python 3 and a [built RookCAD executable](../README.md#build-and-run).
The [generator](../tools/check-large-board.py) uses the [routed four-layer example](../examples/layout/four-layer.rookpcb).
It repeats the signal channels under one board outline. Each channel has
independent nets, component references and identifiers. One channel per row
uses an inner-layer ground pour as the only connection between its ground pads.

```sh
python3 tools/check-large-board.py --rookcad ./rookcad --size 2
python3 tools/check-large-board.py --rookcad ./rookcad
python3 tools/check-large-board.py --rookcad ./rookcad --size 32 --keep build/large-board
./rookcad build/large-board/large.rookpcb
```

| Cells per side | Footprints | Pads | Nets | Track segments | Vias | Pours |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 16 | 40 | 20 | 30 | 12 | 2 |
| 12 (default) | 576 | 1,440 | 720 | 1,140 | 432 | 12 |
| 32 | 4,096 | 10,240 | 5,120 | 8,160 | 3,072 | 32 |

The check opens the generated board, runs layout checks, saves a copy with
`--save-board` and reopens it. Geometry, design rules and routing preferences
must survive the round trip, and both files must have zero layout issues and
zero missing connections. Removing the last buried via must produce exactly
one missing connection. A partial layout check fails the test.

Use `--keep` with a new directory to retain `source.rookpcb`, `large.rookpcb`
and `missing-via.rookpcb`. Otherwise the fixtures are temporary. This is a
synthetic correctness test. See the [performance guide](performance.md)
for frame timing.
