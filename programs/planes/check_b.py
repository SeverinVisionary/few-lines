#!/usr/bin/env python3
"""check_b.py FILE...    Second check of the drawings on few planes; shares no code with check_a.py and argues differently.
All numbers are intervals with exact fractions as ends.  Whole numbers are intervals of length 0; for a coordinate with `~` the interval is the
rounded value plus or minus 10^-30.  That true values exist in these intervals is proved by the interval test of Krawczyk.
Two connections p q and r s with four different ends meet exactly if r and s are not on one side of p q and p and q not on one side of r s, seen in the
projection to a coordinate plane; this is tested for all pairs of connections whose ends may lie in one plane."""
import itertools as I, sys
from fractions import Fraction as F
class V:
    __slots__ = "l", "h"
    def __init__(s, l, h=None): s.l = l; s.h = l if h is None else h
    def __add__(s, o): return V(s.l + o.l, s.h + o.h)
    def __sub__(s, o): return V(s.l - o.h, s.h - o.l)
    def __mul__(s, o): p = (s.l * o.l, s.l * o.h, s.h * o.l, s.h * o.h); return V(min(p), max(p))
    def sg(s): return 1 if s.l > 0 else -1 if s.h < 0 else 0
def minor(a, b, c): return a[0]*b[1]*c[2] + a[1]*b[2]*c[0] + a[2]*b[0]*c[1] - a[2]*b[1]*c[0] - a[1]*b[0]*c[2] - a[0]*b[2]*c[1]
def flatness(p, q, r, s): return minor(q, r, s) - minor(p, r, s) + minor(p, q, s) - minor(p, q, r)
def slope(P, i, k):
    "derivative of flatness by coordinate k of point i: the 2 x 2 minors that belong to it"
    a, b, c = [P[j] for j in range(4) if j != i]; x, y = [j for j in range(3) if j != k]
    m = lambda u, v: u[x] * v[y] - u[y] * v[x]
    d = m(b, c) - m(a, c) + m(a, b); return d if (i + k) % 2 else V(F(0)) - d
def solve(A):
    "inverse of a matrix of fractions, rounded on the way; only used as a guess"
    n = len(A); r = lambda x: F(round(x * 2 ** 80), 2 ** 80); M = [[r(x) for x in row] + [F(int(i == j)) for j in range(n)] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c])); M[c], M[p] = M[p], M[c]; q = M[c][c]; M[c] = [r(x / q) for x in M[c]]
        for i in range(n):
            if i != c and M[i][c]: g = M[i][c]; M[i] = [r(x - g * y) for x, y in zip(M[i], M[c])]
    return [[F(round(x * 2 ** 50), 2 ** 50) for x in row[n:]] for row in M]
def main(name):
    r = F(1, 10 ** 30); c, box, B, S = [], [], [], []
    for l in open(name):
        t = l.split()
        if t and t[0] == "plane": B.append([int(x) - 1 for x in t[1:]])
        if t and t[0] == "point":
            assert int(t[1]) == len(c) + 1 and len(t) == 5; c.append([V(F(x.lstrip("~"))) for x in t[2:]])
            box.append([V(z.l - r, z.h + r) if x[0] == "~" else z for x, z in zip(t[2:], c[-1])]); S += [(len(c) - 1, k) for k in range(3) if t[2 + k][0] == "~"]
    n = len(c); four = [b for b in B if len(b) == 4]; info = f"{n} points, {len(B)} planes"
    if any(len(set(b)) not in (3, 4) or len(set(b)) != len(b) for b in B): return info, "bad plane"
    if any(not any(set(e) <= set(b) for b in B) for e in I.combinations(range(n), 2)): return info, "pair not covered"
    if S:
        if len(S) != len(four): return info, "not as many unknowns as planes"
        J = lambda P: [[slope([P[v] for v in b], b.index(v), k) if v in b else V(F(0)) for v, k in S] for b in four]
        m = len(S); f = [flatness(*[c[v] for v in b]).l for b in four]; C = solve([[x.l for x in row] for row in J(c)]); JJ = J(box)
        for i in range(m):
            t = F(0)
            for j in range(m):
                e = V(F(int(i == j)))
                for k in range(m): e = e - V(C[i][k]) * JJ[k][j]
                t += max(abs(e.l), abs(e.h))
            if not abs(sum(C[i][k] * f[k] for k in range(m))) + t * r < r: return info, "no solution proved"
    listed = {frozenset(b) for b in four}
    side = lambda p, q, x, i, j: ((box[q][i] - box[p][i]) * (box[x][j] - box[p][j]) - (box[q][j] - box[p][j]) * (box[x][i] - box[p][i])).sg()
    for t in I.combinations(range(n), 3):
        if not any(side(*t, i, j) for i, j in ((0, 1), (0, 2), (1, 2))): return info, f"three points on a line? {t}"
    flat = 0
    for q in I.combinations(range(n), 4):
        z = flatness(*[box[v] for v in q])
        if frozenset(q) in listed:
            if not S and (z.l or z.h): return info, "a listed plane is not a plane"
        elif z.sg(): continue
        elif S: return info, f"unclear {q}"
        flat += 1; i, j = next((i, j) for i, j in ((0, 1), (0, 2), (1, 2)) if side(*q[:3], i, j))          # the plane is seen without distortion to a line
        for x in (1, 2, 3):
            p, a = q[0], q[x]; b, d = [v for v in q[1:] if v != a]
            s = [side(p, a, b, i, j), side(p, a, d, i, j), side(b, d, p, i, j), side(b, d, a, i, j)]
            if 0 in s: return info, "unclear"
            if s[0] != s[1] and s[2] != s[3]: return info, f"connections {p + 1} {a + 1} and {b + 1} {d + 1} meet"
    return info + f", {flat} sets of four points in one plane", "OK"
if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:]: i, r = main(f); bad += r != "OK"; print(f"{f}: {i}: {r}", flush=True)
    sys.exit(bool(bad))
