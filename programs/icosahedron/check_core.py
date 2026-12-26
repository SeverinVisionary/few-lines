#!/usr/bin/env python3
"""check_core.py CORE.cnf CORE.lrat      The whole computer part of "the icosahedron has no drawing in the plane on 14 lines".
1. Every clause of CORE.cnf is read by its meaning, and it is checked that one of the rules of the paper gives it. This program does not
   import rules.py; it takes from the paper only the meaning of the numbers:
     corners 0 (top), 1..5 (upper ring), 6..10 (lower ring, i + 5 and i + 4 (or 10) below i), 11 (bottom); outer face 0, 1, 2;
     2 q + 1 and 2 q + 2: the q-th triple a < b < c (in alphabetical order, from 0) turns left, turns right;
     440 + 20 e + l + 1: the e-th edge (in alphabetical order, from 0) lies on line number l (from 0 to 13).
2. CORE.lrat is read step by step: each new clause follows from the clauses named with it by unit propagation; the last one is empty.
Exit 0 and `CORE OK` only if both hold."""
import itertools, sys
if not __debug__: sys.exit("run without -O: the checks are assertions")
LINES = 14
E = [(0, i) for i in range(1, 6)] + [(i, i % 5 + 1) for i in range(1, 6)] + [(i, i + 5) for i in range(1, 6)] + [(i, (i + 3) % 5 + 6) for i in range(1, 6)] \
    + [(i + 5, i % 5 + 6) for i in range(1, 6)] + [(i + 5, 11) for i in range(1, 6)]
E = sorted(tuple(sorted(e)) for e in E); EDGE = set(E); T = list(itertools.combinations(range(12), 3)); OUT = (0, 1, 2)
def turn(x, y, z): return 1 if (x < y) + (y < z) + (z < x) == 2 else -1              # +1 if the order x, y, z is an even rearrangement of the increasing one
def face_signs():
    "the 20 triangles of the graph, walked around in fitting directions: the outer one turns right, all others left. Returns the turn of a < b < c"
    tri = [t for t in T if all(p in EDGE for p in itertools.combinations(t, 2))]; assert len(E) == 30 and len(tri) == 20
    assert all(sum(set(e) <= set(t) for t in tri) == 2 for e in E)                    # each edge is on two triangles
    walk = {OUT: OUT}; todo = [OUT]
    while todo:
        x, y, z = walk[todo.pop()]
        for a, b in ((x, y), (y, z), (z, x)):
            for t in tri:
                if {a, b} < set(t) and set(t) != {x, y, z}:
                    c = (set(t) - {a, b}).pop(); w = (b, a, c)                        # the neighbour walks the edge the other way
                    if t not in walk: walk[t] = w; todo.append(t)
                    assert turn(*walk[t]) == turn(*w)
    return {t: (-1 if t == OUT else 1) * turn(*walk[t]) for t in tri}
FACE = face_signs()
def meaning(x):
    v = abs(x) - 1
    if v < 440: return "turn", T[v // 2], 1 - 2 * (v % 2), x > 0
    e, l = divmod(v - 440, 20); assert e < 30 and l < LINES; return "on", E[e], l, x > 0
def five_points(turns):
    """turns: (triple, value, positive).  The clause fails only if each triple has one of the values left open here. Is that against the identity
    [abc][ade] - [abd][ace] + [abe][acd] = 0 for some corner a and some b, c, d, e, whatever the open values are?"""
    left = {}
    for t, s, pos in turns: left[t] = left.get(t, {-1, 0, 1}) & ({-1, 0, 1} - {s} if pos else {s})
    if any(not v for v in left.values()): return True
    U = sorted({x for t in left for x in t})
    if len(U) != 5: return False
    val = lambda *t: [turn(*t) * v for v in left.get(tuple(sorted(t)), (-1, 0, 1))]
    for a in U:
        b, c, d, e = [x for x in U if x != a]; good = False
        for x in itertools.product(val(a, b, c), val(a, d, e), val(a, b, d), val(a, c, e), val(a, b, e), val(a, c, d)):
            p = {x[0] * x[1], -x[2] * x[3], x[4] * x[5]}
            if p == {0} or {1, -1} <= p: good = True; break                           # a possible case: this corner does not forbid it
        if not good: return True
    return False
def rule(c, names):
    m = [meaning(x) for x in c]; tu = [x[1:] for x in m if x[0] == "turn"]; on = [x[1:] for x in m if x[0] == "on"]
    if not on:
        if len(c) == 1 and tu[0][2]:
            t, s, _ = tu[0]
            if t in FACE: return "Lemma 1, a face" if FACE[t] == s else None
            o = [x for x in t if x in OUT]
            if len(o) == 2:                                                           # the third corner is on the same side of the side o as the third outer corner
                x = (set(t) - set(o)).pop(); w = (set(OUT) - set(o)).pop()
                return "Lemma 2, a corner inside" if turn(*o, x) * s == turn(*o, w) * FACE[OUT] else None
            return None
        if len(c) == 2 and tu[0][0] == tu[1][0] and not tu[0][2] and not tu[1][2] and tu[0][1] != tu[1][1]: return "a turn has one value"
        return "Lemma 3, five corners" if five_points(tu) else None
    if not tu:
        if all(x[2] for x in on) and len({x[0] for x in on}) == 1 and {x[1] for x in on} == set(range(LINES)): return "Lemma 4(a), an edge is on a line"
        if len(c) == 1 and on[0][2]:                                                  # names: different edges at the outer corners get different numbers
            e, l, _ = on[0]
            if set(e) & set(OUT) and names.get(l, e) == e and all(f != e or k == l for k, f in names.items()): names[l] = e; return "Lemma 4(b), numbers of twelve lines"
        return None
    if len(on) == 2 and len(tu) == 1 and not any(x[2] for x in on + tu) and on[0][1] == on[1][1] and on[0][0] != on[1][0] \
            and set(tu[0][0]) <= set(on[0][0]) | set(on[1][0]): return "Lemma 4(a), three ends on one line"
    return None
def read(f):
    L = [l.split() for l in open(f) if l.strip() and l[0] not in "cp"]; assert all(l[-1] == "0" and l.count("0") == 1 for l in L)
    return [[int(x) for x in l[:-1]] for l in L]
def meanings(C):
    names, n = {}, {}
    for i, c in enumerate(C):
        r = rule(c, names)
        if r is None: return f"clause {i + 1} is given by no rule: {c}"
        n[r] = n.get(r, 0) + 1
    return n
def proof(C, name):
    K = {i + 1: frozenset(c) for i, c in enumerate(C)}; steps = 0
    for l in open(name):
        x = l.split()
        if len(x) < 2 or x[1] == "d": continue
        x = list(map(int, x)); k = x.index(0, 1); new, hint = x[1:k], x[k + 1:-1]; assert x[-1] == 0 and x[0] not in K
        false = set(new); done = False                                                # the new clause is supposed to be false
        for h in hint:
            if h not in K: return f"step {x[0]}: unknown clause {h}"
            rest = [y for y in K[h] if y not in false]
            if not rest: done = True; break
            if len(rest) > 1: return f"step {x[0]}: clause {h} is not a unit"
            false.add(-rest[0])
        if not done: return f"step {x[0]}: no contradiction"
        K[x[0]] = frozenset(new); steps += 1
        if not new: return steps
    return "the empty clause is missing"
if __name__ == "__main__":
    C = read(sys.argv[1]); n = meanings(C); print(len(C), "clauses:", n); s = proof(C, sys.argv[2]); print("proof:", s if isinstance(s, str) else f"{s} steps, the empty clause is reached")
    ok = isinstance(n, dict) and isinstance(s, int); print("CORE OK" if ok else "CORE REFUSED"); sys.exit(not ok)
