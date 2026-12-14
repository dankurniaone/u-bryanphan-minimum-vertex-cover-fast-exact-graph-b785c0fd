"""Exact minimum vertex cover sizes for a batch of small graphs.

The cover size is n minus the size of a maximum independent set, so the
search below looks for that set. Vertices are bits in a Python integer,
which makes neighbourhood operations single big-int instructions.

Two exact searches share the work, picked by how dense the remaining
graph is:

* Sparse parts go through branch-and-reduce. A vertex of degree at most
  one can always be taken. A degree-two vertex whose neighbours are not
  joined splits the search into taking it, or taking both neighbours;
  some optimum always has one of those two shapes. Anything denser
  branches on a highest-degree vertex, in or out.
* Dense parts switch to a maximum-clique search on the complement
  graph, bounded by a greedy colouring of the candidates. Colour
  classes in the complement are cliques in the original graph, so the
  colour count caps how many more independent vertices can still fit.

Disconnected graphs are split first and each piece is solved on its
own. A cheap greedy independent set seeds the lower bound.
"""

import os


def greedy_independent(mask, adj):
    """Take vertices in increasing degree order while they stay free."""
    order = []
    rest = mask
    while rest:
        v = rest.bit_length() - 1
        rest ^= 1 << v
        order.append(((adj[v] & mask).bit_count(), v))
    order.sort()
    blocked = 0
    taken = 0
    for _, v in order:
        bit = 1 << v
        if not blocked & bit:
            taken += 1
            blocked |= adj[v] | bit
    return taken


def clique_search(mask, adj, lower):
    """Maximum independent set in mask, via cliques in the complement.

    Returns the exact size when it beats ``lower``; otherwise returns
    some value at most ``lower``, which is all the caller needs to know
    the branch cannot improve its best.
    """
    # Complement adjacency, restricted to mask.
    comp = [0] * len(adj)
    rest = mask
    while rest:
        v = rest.bit_length() - 1
        bit = 1 << v
        rest ^= bit
        comp[v] = mask & ~(adj[v] | bit)

    best = [lower]

    def expand(size, candidates):
        # Greedy colouring of the complement: vertices sharing a colour
        # form a clique in the original graph, so at most one of them
        # can join the independent set. The colour number recorded for
        # each vertex bounds what taking it could still reach.
        order = []
        bounds = []
        bits = []
        add_vertex = order.append
        add_bound = bounds.append
        add_bit = bits.append
        uncoloured = candidates
        colour = 0
        while uncoloured:
            colour += 1
            avail = uncoloured
            while avail:
                v = avail.bit_length() - 1
                bit = 1 << v
                add_vertex(v)
                add_bound(colour)
                add_bit(bit)
                uncoloured ^= bit
                avail &= ~comp[v]
                avail ^= bit
        for i in range(len(order) - 1, -1, -1):
            if size + bounds[i] <= best[0]:
                return
            v = order[i]
            narrowed = candidates & comp[v]
            if narrowed:
                expand(size + 1, narrowed)
            elif size + 1 > best[0]:
                best[0] = size + 1
            candidates &= ~bits[i]

    expand(0, mask)
    return best[0]


def component_alpha(mask, adj, closed):
    """Size of a maximum independent set in one connected piece."""
    best = [greedy_independent(mask, adj)]

    def search(mask, taken):
        while True:
            if not mask:
                if taken > best[0]:
                    best[0] = taken
                return
            count = mask.bit_count()
            if taken + count <= best[0]:
                return
            low_v = -1
            low_d = 999
            high_v = -1
            high_d = -1
            degree_sum = 0
            rest = mask
            while rest:
                v = rest.bit_length() - 1
                rest ^= 1 << v
                d = (adj[v] & mask).bit_count()
                degree_sum += d
                if d < low_d:
                    low_d = d
                    low_v = v
                if d > high_d:
                    high_d = d
                    high_v = v
            if low_d <= 1:
                # A leaf (or isolated vertex) is in some optimum.
                taken += 1
                mask &= ~closed[low_v]
                continue
            if low_d == 2:
                neighbours = adj[low_v] & mask
                first = neighbours & -neighbours
                a = first.bit_length() - 1
                b = (neighbours ^ first).bit_length() - 1
                if adj[a] >> b & 1:
                    # Triangle corner: taking low_v loses nothing.
                    taken += 1
                    mask &= ~(neighbours | (1 << low_v))
                    continue
                # Some optimum takes low_v, or both of its neighbours.
                both = mask & ~(closed[a] | closed[b])
                if taken + 2 + both.bit_count() > best[0]:
                    search(both, taken + 2)
                alone = mask & ~(neighbours | (1 << low_v))
                if taken + 1 + alone.bit_count() > best[0]:
                    search(alone, taken + 1)
                return
            break

        if degree_sum >= 4 * count:
            # Dense enough that colouring bounds beat branching.
            found = clique_search(mask, adj, best[0] - taken)
            if taken + found > best[0]:
                best[0] = taken + found
            return

        search(mask & ~closed[high_v], taken + 1)
        if taken + count - 1 > best[0]:
            search(mask & ~(1 << high_v), taken)

    search(mask, 0)
    return best[0]


def cover_size(n, adj):
    if n == 0:
        return 0
    closed = [adj[v] | (1 << v) for v in range(n)]
    remaining = (1 << n) - 1
    independent = 0
    while remaining:
        seed = remaining & -remaining
        piece = seed
        frontier = seed
        while frontier:
            neighbours = 0
            rest = frontier
            while rest:
                v = rest.bit_length() - 1
                rest ^= 1 << v
                neighbours |= adj[v]
            frontier = neighbours & remaining & ~piece
            piece |= frontier
        remaining &= ~piece
        if piece & (piece - 1):
            independent += component_alpha(piece, adj, closed)
        else:
            independent += 1
    return n - independent


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    name = sorted(names)[0] if names else sorted(os.listdir(input_dir))[0]

    with open(os.path.join(input_dir, name), "rb") as handle:
        numbers = list(map(int, handle.read().split()))

    answers = []
    pos = 1
    for _ in range(numbers[0]):
        n = numbers[pos]
        m = numbers[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = numbers[pos]
            v = numbers[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(cover_size(n, adj)))

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
