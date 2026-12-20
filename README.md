# futoshiki-blitz-20261218

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fastest-Python Futoshiki solver: for each puzzle in the input batch, the
solved N×N Latin grid (1..N once per row and column, givens kept, every
inequality honoured).

Bitmask candidate domains per cell with queue-driven propagation — a solved
cell leaves its row and column, each inequality pushes the other cell's
bound through empty cells, hidden singles collapse rows and columns — then
branching on the cell with the fewest remaining candidates.

## Run it

```sh
python3 -P -s main.py
```

The program reads the single file in `/input` (`<id>.in`) and writes the
solved grids to `/output/<id>.out`.
