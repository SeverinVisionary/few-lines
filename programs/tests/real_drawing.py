#!/usr/bin/env python3
"""real_drawing.py    Tests of the rules on real objects (they prove nothing about all drawings; the proofs are in the paper).
1. The drawing of the icosahedron on 15 lines, with its corners renamed so that the outer face is 0, 1, 2, makes every clause of the formula for
   15 lines true. This is done for all 6 renamings that keep the outer face; three of them need the reflected picture. With one corner moved, clauses fail.
2. The five-point test of check_core.py never refuses the turns of five real points (random points of a small grid, many on common lines)."""
import itertools, os, random, sys
from fractions import Fraction as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/../icosahedron", H + "/../lines"]
import check_a, check_core as K, rules as R
s, L, P, E = check_a.read(H + "/../lines/icosahedron_15.txt"); G = {frozenset(e) for e in E}; bad = 0
sg = lambda P, t: (lambda d: (d > 0) - (d < 0))(check_a.side(*[P[x] for x in t]))
hull = [t for t in itertools.combinations(range(12), 3) if all(frozenset(p) in G for p in itertools.combinations(t, 2)) and all(not check_a.side(P[a], P[b], p) * check_a.side(P[a], P[b], P[c]) < 0 for a, b, c in (t, t[1:] + t[:1], t[2:] + t[:2]) for p in P)]
assert len(hull) == 1
def renamings():
    "all ways to give the corners the names 0..11 of the rules such that 0, 1, 2 is the outer face"
    def go(m):
        if len(m) == 12: yield tuple(m); return
        for w in range(12):
            if w not in m and all((tuple(sorted((v, len(m)))) in K.EDGE) == (frozenset((m[v], w)) in G) for v in range(len(m))): yield from go(m + [w])
    for o in itertools.permutations(hull[0]): yield from go(list(o))
C = R.formula(15); W = list(renamings())
def failing(P):
    n = 0
    for m in W:
        for mirror in (1, -1):
            Q = [(P[v][0], mirror * P[v][1]) for v in m]
            if sg(Q, (0, 1, 2)) != -1: continue
            at = {}; rest = [l for l in range(15)]
            LL = [(a, mirror * b, c) for a, b, c in L]; on = lambda e, l: all(LL[l][0] * Q[v][0] + LL[l][1] * Q[v][1] == LL[l][2] for v in e)
            for i, e in enumerate(R.corner_edges()): at[i] = next((l for l in range(15) if on(e, l)), None)
            free = [l for l in range(15) if l not in at.values()]; at.update(zip(range(12, 15), free))
            true = {(R.LEFT if sg(Q, t) > 0 else R.RIGHT)[t] for t in R.TRIPLES if sg(Q, t)}
            true |= {R.on(e, k) for e in R.EDGES for k, l in at.items() if l is not None and on(e, l)}
            n += sum(not any((x > 0) == (abs(x) in true) for x in c) for c in C)
    return n
a = failing(P); print("15 lines, true drawing:", len(W), "renamings, failing clauses:", a); bad += a != 0 or len(W) != 6
Q = list(P); Q[8] = (Q[8][0] + F(1, 1000), Q[8][1]); a = failing(Q); print("one corner moved: failing clauses:", a); bad += a == 0
random.seed(1); n = 0
for _ in range(20000):
    X = {v: (random.randrange(5), random.randrange(5)) for v in random.sample(range(12), 5)}
    v = [(t, sg(X, t)) for t in itertools.combinations(sorted(X), 3)]; random.shuffle(v); v = v[:random.randrange(4, 11)]
    n += K.five_points([(t, w, False) if w else (t, 1, True) for t, w in v] + [(t, -1, True) for t, w in v if w == 0])
print("five real points refused:", n, "of 20000"); bad += n != 0
print("REAL DRAWINGS OK" if not bad else "PROBLEM"); sys.exit(bool(bad))
