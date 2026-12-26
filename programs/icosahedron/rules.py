"""Writes the formula "the icosahedron has a drawing in the plane on L lines" (Section 2 of the complete proof).
usage: rules.py L OUT.cnf          The formula has no solution for L = 14, so there is no drawing on 14 or fewer lines.
       rules.py L in CORE.cnf      checks that every clause of CORE.cnf is one of this formula.

Corners of the icosahedron: 0 top, 1..5 upper ring, 6..10 lower ring, 11 bottom. The outer face is 0, 1, 2.
Switches: left[abc], right[abc] for corners a < b < c (both off: the three lie on a line); on[e, l]: edge e lies on line number l."""
import itertools as I, sys
N = 12
FACES = ([(0, 1 + i, 1 + (i + 1) % 5) for i in range(5)] + [(1 + i, 6 + i, 1 + (i + 1) % 5) for i in range(5)]
         + [(1 + (i + 1) % 5, 6 + i, 6 + (i + 1) % 5) for i in range(5)] + [(11, 6 + (i + 1) % 5, 6 + i) for i in range(5)])
OUTER = FACES[0]
EDGES = sorted({tuple(sorted(p)) for f in FACES for p in I.combinations(f, 2)})
TRIPLES = list(I.combinations(range(N), 3))
LEFT = {t: 2 * i + 1 for i, t in enumerate(TRIPLES)}
RIGHT = {t: 2 * i + 2 for i, t in enumerate(TRIPLES)}
def sign(t): return (-1) ** sum(t[i] > t[j] for i, j in ((0, 1), (0, 2), (1, 2)))
def switch(t, v):
    "the switch that says: the corners t, in this order, turn left (v = 1) or right (v = -1)"
    return (LEFT if v * sign(t) > 0 else RIGHT)[tuple(sorted(t))]
def isnot(t, v):
    "a list of literals; one of them holds exactly if the turn of t is not v"
    return [LEFT[tuple(sorted(t))], RIGHT[tuple(sorted(t))]] if v == 0 else [-switch(t, v)]
def on(e, l): return 2 * len(TRIPLES) + 1 + EDGES.index(tuple(sorted(e))) * MAXL + l
MAXL = 20
def corner_edges():
    "the 12 edges at the outer corners"
    return [e for e in EDGES if set(e) & set(OUTER)]
def formula(L):
    C = [[-LEFT[t], -RIGHT[t]] for t in TRIPLES]                                          # rule 1
    C += [[switch(f, -1 if f == OUTER else 1)] for f in FACES]                            # rule 2
    for i in range(3):                                                                    # rule 3
        for x in range(N):
            if x not in OUTER: C.append([switch((OUTER[i], OUTER[(i + 1) % 3], x), -1)])
    for a in range(N):                                                                    # rule 4
        for b, c, d, e in I.combinations([x for x in range(N) if x != a], 4):
            T = [(a, b, c), (a, d, e), (a, b, d), (a, c, e), (a, b, e), (a, c, d)]
            for v in I.product((-1, 0, 1), repeat=6):
                s = [v[0] * v[1], -v[2] * v[3], v[4] * v[5]]
                if any(s) and not (1 in s and -1 in s): C.append([x for t, w in zip(T, v) for x in isnot(t, w)])
    C += [[on(e, l) for l in range(L)] for e in EDGES]                                    # rule 5
    for e, f in I.combinations(EDGES, 2):
        for t in I.combinations(sorted(set(e) | set(f)), 3):
            for l in range(L): C += [[-on(e, l), -on(f, l), -LEFT[t]], [-on(e, l), -on(f, l), -RIGHT[t]]]
    C += [[on(e, l)] for l, e in enumerate(corner_edges())]                               # rule 6
    return C
if __name__ == '__main__':
    L = int(sys.argv[1]); assert len(EDGES) == 30 and len(FACES) == 20 and 12 <= L <= MAXL
    d = {}
    for f in FACES:                                         # each edge once in each direction: the walks around the faces fit together
        for i in range(3): d[f[i], f[(i + 1) % 3]] = d.get((f[i], f[(i + 1) % 3]), 0) + 1
    assert len(d) == 60 and all(v == 1 and (b, a) in d for (a, b), v in d.items())
    C = formula(L)
    if sys.argv[2] == 'in':
        A = {frozenset(c) for c in C}; K = [frozenset(map(int, l.split()[:-1])) for l in open(sys.argv[3]) if l[0] not in 'cp']
        ok = all(c in A for c in K); print(len(K), 'clauses of the core, all in the formula' if ok else 'clauses, NOT ALL IN THE FORMULA'); sys.exit(not ok)
    with open(sys.argv[2], 'w') as f: f.write('p cnf %d %d\n' % (on(EDGES[-1], MAXL - 1), len(C))); f.writelines(' '.join(map(str, c)) + ' 0\n' for c in C)
    print('lines', L, 'clauses', len(C))
