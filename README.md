# futoshiki-blitz-20261218

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Liamabukcubung22/futoshiki-blitz-20261218/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Liamabukcubung22/futoshiki-blitz-20261218/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fastest-Python Futoshiki solver: for each puzzle in the input batch, the
solved N×N Latin grid (1..N once per row and column, givens kept, every
inequality honoured).

Bitmask candidate domains per cell with queue-driven propagation — a solved
cell leaves its row and column, each inequality pushes the other cell's
bound through empty cells, hidden singles collapse the rows and columns
that changed, and the longest inequality chains bound every cell before
search starts. Branching picks the cell with the fewest candidates and
probes every value through propagation first: a contradicting value is
eliminated without a subtree, a lone survivor is forced, and survivors
are tried in order of the total candidates they leave behind.

## Run it

```sh
python3 -P -s main.py
```

The program reads the single file in `/input` (`<id>.in`) and writes the
solved grids to `/output/<id>.out`.
