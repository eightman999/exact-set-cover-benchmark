"""Exact minimum set cover solver.

The universe is encoded as bit positions of a Python integer, so every
subset is a single int. After filtering out empty, duplicate and
dominated masks, an iterative-deepening DFS finds the smallest cover.
The DFS branches on the still-uncovered element that appears in the
fewest masks (ranked once, up front) and is pruned by two lower bounds:
ceil(uncovered / widest mask) and a packing bound derived from the
union of masks reachable through each element.
"""
import os
import sys


def parse_cases(path):
    """Yield (universe_size, mask_list) per instance from one file."""
    with open(path, "rb") as handle:
        tokens = list(map(int, handle.read().split()))

    pos = 0
    case_count = tokens[pos]
    pos += 1
    for _ in range(case_count):
        universe_size, subset_count = tokens[pos:pos + 2]
        pos += 2
        masks = []
        for _ in range(subset_count):
            length = tokens[pos]
            pos += 1
            mask = 0
            for element in tokens[pos:pos + length]:
                mask |= 1 << element
            pos += length
            masks.append(mask)
        yield universe_size, masks


def minimum_cover(universe_size, subsets):
    """Smallest number of subsets covering the universe, or -1."""
    full = (1 << universe_size) - 1

    # Distinct non-empty masks, widest first. A mask is useless while a
    # previously kept (and therefore at least as wide) mask contains it.
    kept = []
    for mask in sorted(
        {m for m in subsets if m}, key=lambda m: -m.bit_count()
    ):
        if all(mask & ~prev for prev in kept):
            kept.append(mask)

    union = 0
    for mask in kept:
        union |= mask
    if union != full:
        return -1

    # holders[e]: indices of the kept masks that contain element e.
    holders = [[] for _ in range(universe_size)]
    for index, mask in enumerate(kept):
        bits = mask
        while bits:
            low = bits & -bits
            holders[low.bit_length() - 1].append(index)
            bits ^= low

    # shadow[e]: union of every mask that could cover element e. In a
    # packing, covering e rules out all of shadow[e] at once.
    shadow = [0] * universe_size
    for element in range(universe_size):
        for index in holders[element]:
            shadow[element] |= kept[index]

    widest = max(mask.bit_count() for mask in kept)
    # Static branch order: elements held by few masks first.
    branch_order = sorted(range(universe_size), key=lambda e: len(holders[e]))

    def packing_bound(uncovered, cap):
        needed = 0
        rest = uncovered
        while rest:
            low = rest & -rest
            needed += 1
            if needed > cap:
                return needed
            rest &= ~shadow[low.bit_length() - 1]
        return needed

    def covers_within(uncovered, budget):
        if uncovered == 0:
            return True
        if budget == 0:
            return False
        if -(-uncovered.bit_count() // widest) > budget:
            return False
        if packing_bound(uncovered, budget) > budget:
            return False
        element = next(
            e for e in branch_order if uncovered >> e & 1
        )
        choices = holders[element]
        if len(choices) == 1:
            return covers_within(uncovered & ~kept[choices[0]], budget - 1)
        ranked = sorted(
            choices, key=lambda i: -(kept[i] & uncovered).bit_count()
        )
        return any(
            covers_within(uncovered & ~kept[i], budget - 1)
            for i in ranked
        )

    sys.setrecursionlimit(10000)
    depth = max(
        -(-full.bit_count() // widest),
        packing_bound(full, universe_size),
    )
    while not covers_within(full, depth):
        depth += 1
    return depth


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    source = os.listdir(input_dir)[0]
    answers = [
        str(minimum_cover(universe_size, masks))
        for universe_size, masks in parse_cases(
            os.path.join(input_dir, source)
        )
    ]

    if source.endswith(".in"):
        target = source[:-3] + ".out"
    else:
        target = source + ".out"
    with open(os.path.join(output_dir, target), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
