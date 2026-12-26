#!/usr/bin/env python3
"""check_a.py FILE...    Checks drawings of all connections between n points in space on few planes, in whole numbers.
A file has lines `point v x y z` and `plane v v v` or `plane v v v v`.  In the files for 11, 12 and 13 points some coordinates have a `~`: they are
rounded values.  For these files the program proves that true values exist within 10^-30 of the rounded ones for which every listed plane is a
plane (Lemma 6 of the complete proof), and that every inequality used below holds for all values within that distance.
Then: every two points are on a common plane of the list; the only sets of four points in one plane are the listed ones, or, if all coordinates are
whole numbers, those found; in each of them one point is inside the triangle of the other three.  So no three points are on a line and no two
connections meet."""
import itertools, sys
D = 10 ** 60; R = 10 ** 30                                                            # unit 10^-60; R stands for the distance 10^-30
def det(a, b, c, d):
    u, v, w = ([q[i] - a[i] for i in range(3)] for q in (b, c, d))
    return u[0] * (v[1] * w[2] - v[2] * w[1]) - u[1] * (v[0] * w[2] - v[2] * w[0]) + u[2] * (v[0] * w[1] - v[1] * w[0])
def number(s):
    s = s.lstrip("~"); m = s.startswith("-"); a, _, b = s.lstrip("-").partition("."); assert len(b) <= 60
    return (-1 if m else 1) * int(a + b.ljust(60, "0"))
def read(name):
    P, B, S = {}, [], []
    for l in open(name):
        t = l.split()
        if not t or t[0] == "#": continue
        if t[0] == "point": P[int(t[1])] = [number(x) for x in t[2:]]; S += [(int(t[1]), k) for k in range(3) if t[2 + k][0] == "~"]; assert len(t) == 5
        if t[0] == "plane": B.append(tuple(sorted(map(int, t[1:]))))
    if any(len(set(b)) != len(b) or not set(b) <= set(P) for b in B): raise SystemExit(name + ": a plane with an unknown or repeated point")
    return P, B, S
def rounded_inverse(A):
    "floating point; that it is close enough to the inverse is checked afterwards"
    n = len(A); s = max(abs(x) for r in A for x in r); M = [[x / s for x in r] + [float(i == j) for j in range(n)] for i, r in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]; q = M[c][c]; M[c] = [x / q for x in M[c]]
        for r in range(n):
            if r != c: q = M[r][c]; M[r] = [x - q * y for x, y in zip(M[r], M[c])]
    return M, n, s
def exists(P, B, S):
    """Lemma 6.  f = the determinants of the planes, one for each unknown; J = derivatives at the rounded point; C = a matrix near the inverse of J.
    x -> x - C f(x) maps the cube of radius r into itself if, in each row, |C f| + r |1 - C J| + |C| 96 M r^2 < r, where M bounds all coordinates."""
    F4 = [b for b in B if len(b) == 4]; m = len(S)
    if m != len(F4): return "not as many unknowns as planes"
    f = [det(*[P[v] for v in b]) for b in F4]; J = []                                 # unit 10^-180
    for b, z in zip(F4, f):
        row = []
        for v, k in S:                                                                # the determinant is linear in one coordinate
            if v in b: Q = {x: list(P[x]) for x in b}; Q[v][k] += D; row.append((det(*[Q[x] for x in b]) - z) // D)   # unit 10^-120, exact
            else: row.append(0)
        J.append(row)
    K, _, s = rounded_inverse([[float(x) / 1e120 for x in r] for r in J])
    N = 10 ** 15; C = [[round(x / s * N) for x in r[m:]] for r in K]                    # C = whole numbers / N, unit of length^-2
    M = max(abs(x) for p in P.values() for x in p) + 2 * R; assert R <= M
    for i in range(m):
        a = abs(sum(C[i][k] * f[k] for k in range(m)))                                # unit 10^-180 / N
        t = sum(abs((N * D ** 2 if i == j else 0) - sum(C[i][k] * J[k][j] for k in range(m))) for j in range(m))         # unit 10^-120 / N
        q = sum(abs(x) for x in C[i])
        if not a + t * R + q * 96 * M * R ** 2 < N * D ** 2 * R: return "existence not proved"
    return ""
def check(P, B, S):
    V = sorted(P); near = bool(S)
    if near:
        e = exists(P, B, S)
        if e: return e
    for p in itertools.combinations(V, 2):
        if not any(set(p) <= set(b) for b in B): return f"points {p} are on no common plane of the list"
    M = max(abs(x) for p in P.values() for x in p) + 2 * R; slack = 168 * M ** 2 * R if near else 0
    sign = lambda a, b, c, d: (lambda z: (z > slack) - (z < -slack))(det(P[a], P[b], P[c], P[d]))
    listed = {b for b in B if len(b) == 4}; flat = {q for q in itertools.combinations(V, 4) if sign(*q) == 0}
    if any(len(b) not in (3, 4) for b in B) or not listed <= flat: return "a listed plane is not a plane"
    if near and flat != listed: return "four points not in the list may be on a plane"
    for t in itertools.combinations(V, 3):
        if all(tuple(sorted(t + (x,))) in flat for x in V if x not in t): return "three points on a line?"
    for q in flat:
        e = next((x for x in V if x not in q and all(sign(*t, x) for t in itertools.combinations(q, 3))), None)
        if e is None: return "no point outside a plane found"
        def inside(d):
            a, b, c = [x for x in q if x != d]; z = sign(a, b, c, e); return sign(d, b, c, e) == sign(a, d, c, e) == sign(a, b, d, e) == z
        if sum(map(inside, q)) != 1: return f"connections of {q} meet"
    return "OK"
if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:]:
        P, B, S = read(f); r = check(P, B, S); bad += r != "OK"
        print(f"{f}: {len(P)} points, {len(B)} planes, {'some coordinates rounded' if S else 'whole numbers'}: {r}")
    sys.exit(bool(bad))
