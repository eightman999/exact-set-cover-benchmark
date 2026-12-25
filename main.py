# Minimum set cover solver.
#
# Each subset is kept as an integer bitmask over the universe. Empty,
# duplicated and dominated masks are filtered out, then an iterative
# deepening DFS searches for the smallest cover. The search always
# branches on the uncovered element contained in the fewest candidate
# masks (a static ranking, computed once) and is pruned by two lower
# bounds: ceil(uncovered / largest mask) and a packing bound built from
# the union of masks reachable through each element.
import os
import sys


def minimum_cover(universe_size, subsets):
    full = (1 << universe_size) - 1

    # Unique non-empty masks, largest first, skipping any mask already
    # covered by a kept one.
    kept = []
    for mask in sorted(
        {m for m in subsets if m}, key=lambda m: -m.bit_count()
    ):
        if not any(mask | prev == prev for prev in kept):
            kept.append(mask)

    reachable = 0
    for mask in kept:
        reachable |= mask
    if reachable != full:
        return -1

    # holders[e]: indices of masks containing element e.
    holders = [[] for _ in range(universe_size)]
    for index, mask in enumerate(kept):
        bits = mask
        while bits:
            low = bits & -bits
            holders[low.bit_length() - 1].append(index)
            bits ^= low

    # shadow[e]: everything coverable together with element e. While
    # counting a packing, taking one element rules out every element
    # that could share a mask with it.
    shadow = [0] * universe_size
    for element in range(universe_size):
        spread = 0
        for index in holders[element]:
            spread |= kept[index]
        shadow[element] = spread

    widest = max(mask.bit_count() for mask in kept)
    # The holder lists never shrink, so the branch order is fixed:
    # rarest elements first.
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
        if (uncovered.bit_count() + widest - 1) // widest > budget:
            return False
        if packing_bound(uncovered, budget) > budget:
            return False
        for element in branch_order:
            if uncovered >> element & 1:
                break
        choices = holders[element]
        if len(choices) == 1:
            return covers_within(uncovered & ~kept[choices[0]], budget - 1)
        choices = sorted(
            choices, key=lambda i: -(kept[i] & uncovered).bit_count()
        )
        for index in choices:
            if covers_within(uncovered & ~kept[index], budget - 1):
                return True
        return False

    sys.setrecursionlimit(10000)
    depth = max(
        (full.bit_count() + widest - 1) // widest,
        packing_bound(full, universe_size),
    )
    while not covers_within(full, depth):
        depth += 1
    return depth


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    source = os.listdir(input_dir)[0]
    with open(os.path.join(input_dir, source), "rb") as handle:
        tokens = list(map(int, handle.read().split()))

    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        universe_size, subset_count = tokens[cursor:cursor + 2]
        cursor += 2
        masks = []
        for _ in range(subset_count):
            length = tokens[cursor]
            cursor += 1
            mask = 0
            for element in tokens[cursor:cursor + length]:
                mask |= 1 << element
            cursor += length
            masks.append(mask)
        answers.append(str(minimum_cover(universe_size, masks)))

    if source.endswith(".in"):
        target = source[:-3] + ".out"
    else:
        target = source + ".out"
    with open(os.path.join(output_dir, target), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
