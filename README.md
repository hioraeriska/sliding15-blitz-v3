# Sliding 15-Puzzle Blitz: Fastest Solver

Exact solver for the 4x4 sliding 15-puzzle. For each board in the input
file it writes the minimum number of single-tile slides needed to reach
the solved board, one answer per line.

Method: bucketed A* search, deepest node first within each f value,
guided by the maximum of two additive pattern-database readings. The
tile partition is {1,2,5,6,9} / {3,4,7,8,12} / {10,11,13,14,15}; each
table in `tables.txt` was built beforehand by 0-1 BFS over the abstract
space of the blank plus one group's five tiles, counting only slides of
that group's tiles, and stores the surplus over Manhattan distance with
the blank column pooled away. The second reading is the transpose
mirror of the first, reusing the same tables. Both readings are
admissible, so the first time the solved board is opened the answer is
proven optimal. Near-solved boards are answered by a Manhattan-only A*
without loading the tables.

[![competition](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/hioraeriska/sliding15-blitz-v3/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/hioraeriska/sliding15-blitz-v3/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Bounty: https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012
SPDX-License-Identifier: MIT
