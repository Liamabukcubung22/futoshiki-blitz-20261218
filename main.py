import os

# Futoshiki solver: bitmask candidate domains per cell, queue-driven
# propagation (a solved cell leaves its row and column; each inequality
# pushes the other cell's bound through empty cells), hidden singles in
# every row and column, then branching on the cell with the fewest
# remaining candidates.  Reads the batch from /input/<id>.in and writes
# the solved grids to /output/<id>.out.

_TABLES = {}


def tables(n):
    t = _TABLES.get(n)
    if t is not None:
        return t
    full = (1 << n) - 1
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append(tuple(
                [r * n + cc for cc in range(n) if cc != c]
                + [rr * n + c for rr in range(n) if rr != r]))
    units = []
    for r in range(n):
        units.append(tuple(r * n + c for c in range(n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    # BELOW[v]: bits for values < v ; ABOVE[v]: bits for values > v
    below = [0] * (n + 2)
    above = [0] * (n + 2)
    for v in range(1, n + 1):
        below[v] = (1 << (v - 1)) - 1
        above[v] = full & ~((1 << v) - 1)
    # RANGE[lo][hi]: bits for lo..hi
    rng = [[0] * (n + 2) for _ in range(n + 2)]
    for lo in range(1, n + 1):
        m = 0
        for hi in range(lo, n + 1):
            m |= 1 << (hi - 1)
            rng[lo][hi] = m
    cell_units = [(i // n, n + i % n) for i in range(n * n)]
    # per-domain-value inequality masks, indexed by the domain itself
    above_min = [0] * (full + 1)
    below_max = [0] * (full + 1)
    for d in range(1, full + 1):
        above_min[d] = above[(d & -d).bit_length()]
        below_max[d] = below[d.bit_length()]
    # output template: digit slots separated by spaces, newline per row
    tmpl = bytearray()
    slots = []
    for r in range(n):
        for c in range(n):
            if c:
                tmpl.append(32)
            slots.append(len(tmpl))
            tmpl.append(48)
        tmpl.append(10)
    t = (full, peers, units, below_max, above_min, rng, bytes(tmpl),
         slots, cell_units)
    _TABLES[n] = t
    return t


def propagate(dom, stack, inq, peers, units, below, above, full,
              cell_units, dirty, dlist):
    # Drain the work stack; when it empties, look for hidden singles in
    # the units that changed. Returns False on contradiction.
    greater = GREATER
    smaller = SMALLER
    while True:
        while stack:
            i = stack.pop()
            inq[i] = 0
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                nd = ~d
                for p in peers[i]:
                    pd = dom[p]
                    if pd & d:
                        pd &= nd
                        if pd == 0:
                            return False
                        dom[p] = pd
                        if not inq[p]:
                            inq[p] = 1
                            stack.append(p)
                        ru, cu = cell_units[p]
                        if not dirty[ru]:
                            dirty[ru] = 1
                            dlist.append(ru)
                        if not dirty[cu]:
                            dirty[cu] = 1
                            dlist.append(cu)
            # inequality bounds: smaller neighbours stay below max(d),
            # greater neighbours stay above min(d)
            lo_mask = above[d]
            hi_mask = below[d]
            for j in greater[i]:
                jd = dom[j]
                nj = jd & lo_mask
                if nj != jd:
                    if nj == 0:
                        return False
                    dom[j] = nj
                    if not inq[j]:
                        inq[j] = 1
                        stack.append(j)
                    ru, cu = cell_units[j]
                    if not dirty[ru]:
                        dirty[ru] = 1
                        dlist.append(ru)
                    if not dirty[cu]:
                        dirty[cu] = 1
                        dlist.append(cu)
            for j in smaller[i]:
                jd = dom[j]
                nj = jd & hi_mask
                if nj != jd:
                    if nj == 0:
                        return False
                    dom[j] = nj
                    if not inq[j]:
                        inq[j] = 1
                        stack.append(j)
                    ru, cu = cell_units[j]
                    if not dirty[ru]:
                        dirty[ru] = 1
                        dlist.append(ru)
                    if not dirty[cu]:
                        dirty[cu] = 1
                        dlist.append(cu)
        if not dlist:
            return True
        # hidden singles: a value that fits in only one cell of a unit
        todo = dlist[:]
        del dlist[:]
        for u in todo:
            dirty[u] = 0
            unit = units[u]
            once = 0
            twice = 0
            for i in unit:
                d = dom[i]
                twice |= once & d
                once |= d
            if once != full:
                return False
            hidden = once & ~twice
            if hidden:
                for i in unit:
                    d = dom[i]
                    h = d & hidden
                    if h and h != d:
                        if h & (h - 1):
                            return False  # two forced values, one cell
                        dom[i] = h
                        if not inq[i]:
                            inq[i] = 1
                            stack.append(i)
                        ru, cu = cell_units[i]
                        if not dirty[ru]:
                            dirty[ru] = 1
                            dlist.append(ru)
                        if not dirty[cu]:
                            dirty[cu] = 1
                            dlist.append(cu)

GREATER = []
SMALLER = []


def search(dom, peers, units, below, above, full, degree, cell_units):
    # Branch on the cell with the fewest candidates, probing every value
    # through propagation first: a value that contradicts is eliminated
    # without a subtree, a lone survivor is forced, and survivors are
    # tried in order of the total candidates they leave behind.
    # dom is already propagated. Returns the solved dom or None.
    while True:
        best = -1
        best_pc = 99
        best_deg = -1
        for i, d in enumerate(dom):
            if d & (d - 1):
                pc = d.bit_count()
                if pc < best_pc or (pc == best_pc and degree[i] > best_deg):
                    best = i
                    best_pc = pc
                    best_deg = degree[i]
        if best < 0:
            return dom
        ru, cu = cell_units[best]
        cands = []
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            inq = bytearray(len(dom))
            inq[best] = 1
            dirty = bytearray(len(units))
            dirty[ru] = 1
            dirty[cu] = 1
            if propagate(nd, [best], inq, peers, units, below, above,
                         full, cell_units, dirty, [ru, cu]):
                score = 0
                for x in nd:
                    score += x.bit_count()
                cands.append((score, nd))
        if not cands:
            return None
        if len(cands) == 1:
            dom = cands[0][1]
            continue
        cands.sort(key=lambda t: t[0])
        for _, nd in cands:
            r = search(nd, peers, units, below, above, full, degree,
                       cell_units)
            if r is not None:
                return r
        return None

def solve_one(n, givens, cons):
    global GREATER, SMALLER
    full, peers, units, below, above, rng, tmpl, slots, cell_units = tables(n)
    nn = n * n
    GREATER = [[] for _ in range(nn)]
    SMALLER = [[] for _ in range(nn)]
    degree = [0] * nn
    lo = [1] * nn
    hi = [n] * nn
    for a, b in cons:  # a < b
        GREATER[a].append(b)
        SMALLER[b].append(a)
        degree[a] += 1
        degree[b] += 1
    # longest inequality chains bound every cell before search starts
    for _ in range(n):
        moved = False
        for a, b in cons:
            if lo[b] <= lo[a]:
                lo[b] = lo[a] + 1
                moved = True
            if hi[a] >= hi[b]:
                hi[a] = hi[b] - 1
                moved = True
        if not moved:
            break
    row_used = [0] * n
    col_used = [0] * n
    for i, v in enumerate(givens):
        if v:
            bit = 1 << (v - 1)
            row_used[i // n] |= bit
            col_used[i % n] |= bit
    dom = [0] * nn
    stack = []
    inq = bytearray(nn)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
            inq[i] = 1
            stack.append(i)
        else:
            d = (full & ~row_used[i // n] & ~col_used[i % n]
                 & rng[lo[i]][hi[i]])
            dom[i] = d
            # only cells tighter than their chain bounds can push a
            # neighbour further than the bounds already did
            if (d & (d - 1) == 0 or (d & -d).bit_length() > lo[i]
                    or d.bit_length() < hi[i]):
                inq[i] = 1
                stack.append(i)
    dirty = bytearray(b'\x01' * len(units))
    propagate(dom, stack, inq, peers, units, below, above, full,
              cell_units, dirty, list(range(len(units))))
    dom = search(dom, peers, units, below, above, full, degree, cell_units)
    out = bytearray(tmpl)
    for i, d in enumerate(dom):
        out[slots[i]] = 48 + d.bit_length()
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for f in os.listdir(in_dir):
        if f.endswith(".in"):
            name = f
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    parts = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        parts.append(solve_one(n, givens, cons))
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(b"".join(parts))


main()
