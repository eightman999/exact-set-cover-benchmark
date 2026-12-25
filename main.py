# Store every subset as an integer bitmask, then discard empty,
# duplicate and dominated subsets. Search with iterative deepening:
# branch on the uncovered element contained in the fewest subsets and
# prune with the larger of a ceil-by-largest-subset bound and a packing
# bound of pairwise incompatible elements.
# The branching element order is static because the subsets holding an element never change, so it is sorted once before the search.
import os
import sys


def solve_instance(universe_size, subsets):
    full = (1 << universe_size) - 1
    unique = sorted(set(subsets) - {0}, key=lambda m: -m.bit_count())
    masks = []
    for m in unique:
        if any(m & kept == m for kept in masks):
            continue
        masks.append(m)
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    containing = [[] for _ in range(universe_size)]
    for index, m in enumerate(masks):
        rest = m
        while rest:
            low = rest & -rest
            containing[low.bit_length() - 1].append(index)
            rest ^= low
    conflict = [0] * universe_size
    for element in range(universe_size):
        spread = 0
        for index in containing[element]:
            spread |= masks[index]
        conflict[element] = spread
    largest = max(m.bit_count() for m in masks)
    # Elements held by the fewest subsets make the best branch points;
    # that order never changes, so sort once.
    element_order = sorted(range(universe_size), key=lambda e: len(containing[e]))

    def packing_bound(uncovered, cap):
        count = 0
        rest = uncovered
        while rest:
            low = rest & -rest
            count += 1
            if count > cap:
                return count
            rest &= ~conflict[low.bit_length() - 1]
        return count

    def search(uncovered, depth):
        if uncovered == 0:
            return True
        if depth == 0:
            return False
        if -(-uncovered.bit_count() // largest) > depth:
            return False
        if packing_bound(uncovered, depth) > depth:
            return False
        for element in element_order:
            if uncovered >> element & 1:
                break
        options = containing[element]
        if len(options) == 1:
            return search(uncovered & ~masks[options[0]], depth - 1)
        options = sorted(
            options, key=lambda i: -(masks[i] & uncovered).bit_count()
        )
        for index in options:
            if search(uncovered & ~masks[index], depth - 1):
                return True
        return False

    sys.setrecursionlimit(10000)
    depth = max(
        -(-full.bit_count() // largest), packing_bound(full, universe_size)
    )
    while not search(full, depth):
        depth += 1
    return depth


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    data = list(map(int, open(os.path.join(input_dir, name), "rb").read().split()))
    pos = 0
    total = data[pos]
    pos += 1
    answers = []
    for _ in range(total):
        universe_size, count = data[pos], data[pos + 1]
        pos += 2
        subsets = []
        for _ in range(count):
            size = data[pos]
            pos += 1
            mask = 0
            for element in data[pos:pos + size]:
                mask |= 1 << element
            pos += size
            subsets.append(mask)
        answers.append(str(solve_instance(universe_size, subsets)))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
