# exact-set-cover-benchmark

[![make.fun u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/eightman999/exact-set-cover-benchmark/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/eightman999/exact-set-cover-benchmark/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

An entry for [make.fun's u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918).

`main.py` reads the batch in the single file in `/input` (MAKEFUN_INPUT_DIR): a count T, then per instance a line `U M` and M subset lines. For every instance it prints the minimum number of subsets covering the universe, or -1 when some element is in no subset. Subsets are integer bitmasks; the solver drops dominated subsets and runs an iterative-deepening depth-first search branched on the uncovered element held by the fewest subsets, pruned by a size bound and a packing bound, and writes the answers to the matching `.out` file in `/output` (MAKEFUN_OUTPUT_DIR).
