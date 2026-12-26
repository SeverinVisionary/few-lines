#!/usr/bin/env python3
"""damaged.py CHECK_B      CHECK_B: the compiled lines/check_b.cpp.
Errors are planted on purpose; both checkers of the lines and of the planes must refuse every damaged file, for the icosahedron check_core.py.
  lines: a corner moved by 1/1000, a line missing, the ends of two edges exchanged.     planes: a point moved, a plane missing, two points exchanged,
  a rounded value changed in its 20th decimal, a listed plane with a wrong point.
  icosahedron: a turn reversed, a line number changed in a clause of the core, a name given twice, a step or a hint of the proof missing."""
import os, random, subprocess, sys, tempfile
from fractions import Fraction as F
H = os.path.dirname(os.path.abspath(__file__)); random.seed(5); tmp = tempfile.mkdtemp(); bad = 0
sys.path[:0] = [H + "/../icosahedron"]; import check_core as K
def refused(cmd, text):
    f = tmp + "/x.txt"; open(f, "w").write("\n".join(text) + "\n"); return subprocess.run(cmd + [f], capture_output=True).returncode != 0
def report(what, r):
    global bad; print(f"{what}: refused {sum(r)} of {len(r)}", flush=True); bad += not all(r)
A = lambda d: ["python3", f"{H}/../{d}/check_a.py"]
for n in ("dodecahedron_9", "icosahedron_15"):
    L = open(f"{H}/../lines/{n}.txt").read().split("\n")[:-1]; p = [i for i, l in enumerate(L) if l.startswith("point")]; e = [i for i, l in enumerate(L) if l.startswith("edge")]
    c = A("lines"), [sys.argv[1]]; r = {"corner moved": [], "line missing": [], "edges exchanged": []}
    assert not any(refused(x, L) for x in c)
    for i in p: M = list(L); t = M[i].split(); t[2] = str(F(t[2]) + F(1, 1000)); M[i] = " ".join(t); r["corner moved"] += [refused(x, M) for x in c]
    for i, l in enumerate(L):
        if l.startswith("line"): r["line missing"] += [refused(x, L[:i] + L[i + 1:]) for x in c]
    for _ in range(10):
        i, j = random.sample(e, 2); a, b = L[i].split(), L[j].split(); a[2], b[2] = b[2], a[2]
        if len({*a[1:], *b[1:]}) == 4: M = list(L); M[i] = " ".join(a); M[j] = " ".join(b); r["edges exchanged"] += [refused(x, M) for x in c]
    for k in r: report(f"{n}, {k}", r[k])
for n in ("k8_7", "k9_8", "k10_9", "k11_11", "k12_12", "k13_13"):
    L = open(f"{H}/../planes/{n}.txt").read().split("\n")[:-1]; p = [i for i, l in enumerate(L) if l.startswith("point")]; q = [i for i, l in enumerate(L) if l.startswith("plane")]
    c = A("planes"), ["python3", H + "/../planes/check_b.py"]; r = {"point moved": [], "plane missing": [], "points exchanged": [], "20th decimal": [], "wrong plane": []}
    assert not any(refused(x, L) for x in c)
    B = [set(L[i].split()[1:]) for i in q]; V = [L[i].split()[1] for i in p]; pairs = lambda B: {frozenset((a, b)) for s in B for a in s for b in s if a < b}
    for i in q:
        if pairs(B) != pairs([b for k, b in zip(q, B) if k != i]): r["plane missing"] += [refused(x, L[:i] + L[i + 1:]) for x in c]
    for _ in range(3):
        i = random.choice([k for k in q if len(L[k].split()) == 5]); s = L[i].split(); s[random.randrange(1, 5)] = random.choice([v for v in V if v not in s]); M = list(L); M[i] = " ".join(s); r["wrong plane"] += [refused(x, M) for x in c]
        while True:                                                                   # not an exchange that keeps the list of planes
            i, j = random.sample(p, 2); u, v = L[i].split()[1], L[j].split()[1]; X = {u: v, v: u}
            if {frozenset(X.get(a, a) for a in b) for b in B} != {frozenset(b) for b in B}: break
        M = list(L); M[i], M[j] = "point " + L[i].split()[1] + " " + " ".join(L[j].split()[2:]), "point " + L[j].split()[1] + " " + " ".join(L[i].split()[2:])
        if n not in ("k11_11", "k12_12", "k13_13"): r["points exchanged"] += [refused(x, M) for x in c]
        w = [k for k in p if "~" in L[k]]
        if w:
            i = random.choice(w); t = L[i].split(); k = next(k for k in range(2, 5) if t[k][0] == "~"); d = t[k].index(".") + 20; t[k] = t[k][:d] + str((int(t[k][d]) + 5) % 10) + t[k][d + 1:]
            M = list(L); M[i] = " ".join(t); r["20th decimal"] += [refused(x, M) for x in c]
    if n in ("k8_7", "k9_8", "k10_9"):
        for i in p: M = list(L); t = M[i].split(); t[2] = str(int(t[2]) + 1); M[i] = " ".join(t); r["point moved"] += [refused(x, M) for x in c]
    for k in r:
        if r[k]: report(f"{n}, {k}", r[k])
C = K.read(H + "/../icosahedron/core.cnf"); T = open(H + "/../icosahedron/core.lrat").read().split("\n"); r = []
for i, c in enumerate(C):
    if len(c) == 1 and abs(c[0]) <= 440: D = list(C); D[i] = [c[0] + (1 if c[0] % 2 else -1)]; r.append(isinstance(K.meanings(D), str))
report("core, turn of a face or an inner corner reversed", r); r = []
for i, c in enumerate(C):
    if len(c) == 3 and sum(abs(x) > 440 for x in c) == 2: D = list(c); k = next(k for k, x in enumerate(c) if x < -440); D[k] += 1 if (-c[k] - 441) % 20 else -1; r.append(K.rule(D, {}) is None)
report("core, line number changed in a clause", r); u = [c for c in C if len(c) == 1 and c[0] > 440]; r = []
for i in range(1, len(u)):
    D = [list(c) for c in u]; D[i] = [441 + (u[i][0] - 441) // 20 * 20 + (u[0][0] - 441) % 20]; r.append(isinstance(K.meanings(D), str))
report("core, a line number given to two edges", r); r = []; steps = [i for i, l in enumerate(T) if l]
for i in random.sample(steps[:-1], 40) + steps[-1:]:
    used = any(T[i].split()[0] in l.split("0", 1)[-1].split() for l in T[i + 1:])
    if used or i == steps[-1]: open(tmp + "/p", "w").write("\n".join(T[:i] + T[i + 1:])); r.append(isinstance(K.proof(C, tmp + "/p"), str))
report("proof, a step missing", r); r = []
for i in random.sample(steps, 40): t = T[i].split(); del t[-2]; open(tmp + "/p", "w").write("\n".join(T[:i] + [" ".join(t)] + T[i + 1:])); r.append(isinstance(K.proof(C, tmp + "/p"), str))
report("proof, a hint missing", r)
print("DAMAGED FILES ALL REFUSED" if not bad else "A DAMAGED FILE WAS ACCEPTED"); sys.exit(bool(bad))
