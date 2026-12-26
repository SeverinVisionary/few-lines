#!/usr/bin/env python3
"""eight_points.py    Test of the hand proof that eight points need seven planes (Section 4 of the complete proof).
Lists all ways to give each of 8 points three of 6 planes such that every plane gets 4 points, two planes share at most 2 points and every two points
share a plane.  In each of them there must be three planes, any two of which share 2 points, without a point on all three.  Exit 0 only then."""
import itertools as I, sys
T = list(I.combinations(range(6), 3)); found = []; bad = 0
def go(k, first, ch, cnt, pair):
    if k == 8: found.append(tuple(ch)); return
    for i in range(first, 20):
        t = T[i]
        if any(cnt[a] == 4 for a in t) or any(pair[p] == 2 for p in I.combinations(t, 2)) or any(not set(t) & set(u) for u in ch): continue
        for a in t: cnt[a] += 1
        for p in I.combinations(t, 2): pair[p] += 1
        go(k + 1, i, ch + [t], cnt, pair)
        for a in t: cnt[a] -= 1
        for p in I.combinations(t, 2): pair[p] -= 1
go(0, 0, [], [0] * 6, {p: 0 for p in I.combinations(range(6), 2)})
for f in found:
    m = {p: sum(set(p) <= set(t) for t in f) for p in I.combinations(range(6), 2)}
    bad += not any(t not in f and all(m[p] == 2 for p in I.combinations(t, 2)) for t in T)
types = {min(tuple(sorted(tuple(sorted(q[a] for a in t)) for t in f)) for q in I.permutations(range(6))) for f in found}
print(len(found), "ways,", len(types), "up to the names of the planes; without three such planes:", bad); sys.exit(bool(bad) or not found)
