#!/usr/bin/env python3
"""check_a.py FILE...   Exact check of a drawing on few lines (fractions).
1. The graph in the file is the graph of the solid.  2. The points are different; the two ends of each edge lie on a common line of the list.
3. Two edges have no point in common except a common end, and no point lies inside an edge."""
import itertools, sys
from fractions import Fraction as F
def solid(name):
    "edges of the solid, in integers: (p, q) stands for p + q*sqrt(5); twice the usual coordinates; two corners are joined if their squared distance is that of an edge"
    one, f, g, o = (2, 0), (1, 1), (-1, 1), (0, 0); neg = lambda a: (-a[0], -a[1])                   # 2, 2*phi, 2/phi, 0
    ring = lambda a, b: [p for s in (a, neg(a)) for t in (b, neg(b)) for p in ((o, s, t), (s, t, o), (t, o, s))]
    if name == "icosahedron": C, edge, deg = ring(one, f), (16, 0), 5
    elif name == "dodecahedron": C, edge, deg = list(itertools.product((one, neg(one)), repeat=3)) + ring(g, f), (24, -8), 3
    else: raise SystemExit("unknown solid")
    def d(p, q): z = [(x[0] - y[0], x[1] - y[1]) for x, y in zip(p, q)]; return sum(a * a + 5 * b * b for a, b in z), sum(2 * a * b for a, b in z)
    G = {frozenset(e) for e in itertools.combinations(range(len(C)), 2) if d(C[e[0]], C[e[1]]) == edge}
    assert all(sum(v in e for e in G) == deg for v in range(len(C)))
    return len(C), G
def same_graph(n, E, G):
    "a renaming of the corners that takes E to G, by trying"
    if len(E) != len(G): return False
    nb = [[w for w in range(n) if frozenset((v, w)) in E] for v in range(n)]; o = [0]
    while len(o) < n: o.append(next(w for v in o for w in nb[v] if w not in o))
    def go(m):
        if len(m) == n: return True
        v = o[len(m)]
        for w in range(n):
            if w not in m.values() and all((frozenset((v, u)) in E) == (frozenset((w, m[u])) in G) for u in m):
                m[v] = w
                if go(m): return True
                del m[v]
        return False
    return go({})
def read(name):
    L, P, E, s = [], [], [], None
    for l in open(name):
        t = l.split()
        if t[0] == "line": L.append(tuple(map(int, t[2:])))
        if t[0] == "point": P.append((F(t[2]), F(t[3])))
        if t[0] == "edge": E.append((int(t[1]) - 1, int(t[2]) - 1))
        if t[0] == "solid": s = t[1]
    return s, L, P, E
def side(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
def inside(p, a, b): return side(a, b, p) == 0 and min(a, b) < p < max(a, b)
def check(s, L, P, E):
    n, G = solid(s)
    if len({frozenset(e) for e in E}) != len(E): return "an edge is listed twice"
    if len(P) != n or not same_graph(n, {frozenset(e) for e in E}, G): return "wrong graph"
    if len(set(P)) != n: return "two points are equal"
    if any(l[:2] == (0, 0) for l in L): return "not a line"
    for a, b in E:
        if not any(l[0] * P[a][0] + l[1] * P[a][1] == l[2] and l[0] * P[b][0] + l[1] * P[b][1] == l[2] for l in L): return f"edge {a + 1} {b + 1} is on no line"
        if any(inside(p, P[a], P[b]) for p in P): return f"a point inside edge {a + 1} {b + 1}"
    for (a, b), (c, d) in itertools.combinations(E, 2):
        if len({a, b, c, d}) == 4 and side(P[a], P[b], P[c]) * side(P[a], P[b], P[d]) < 0 and side(P[c], P[d], P[a]) * side(P[c], P[d], P[b]) < 0: return f"edges {a + 1} {b + 1} and {c + 1} {d + 1} cross"
    return "OK"
if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:]: D = read(f); r = check(*D); bad += r != "OK"; print(f"{f}: {D[0]}, {len(D[2])} points, {len(D[3])} edges, {len(D[1])} lines: {r}")
    sys.exit(bool(bad))
