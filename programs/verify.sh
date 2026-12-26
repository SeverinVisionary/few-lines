#!/bin/bash
# verify.sh [WORKDIR]    Repeats every check of the paper in one to two minutes.  Needs g++ and Python 3 (standard library only).
# If cake_lpr is on the path, the proof for the icosahedron is also given to it.
cd "$(dirname "$0")" || exit 1; W=${1:-$(mktemp -d)}; mkdir -p "$W"; W=$(cd "$W" && pwd); export LC_ALL=C PYTHONDONTWRITEBYTECODE=1; stop() { echo "STOP: $1"; exit 1; }; set -o pipefail
# numbers FILE TEXT...    every TEXT, a count from the theorems of the paper, must be in the output
numbers() { f=$1; shift; for t; do grep -qF "$t" "$f" || stop "not the number of the paper: $t"; done; }
g++ -O2 -o "$W/check_b" lines/check_b.cpp || stop compile
echo "-- the two drawings on few lines"; python3 lines/check_a.py lines/*.txt | tee "$W/la" || stop "lines, first program"; "$W/check_b" lines/*.txt | tee "$W/lb" || stop "lines, second program"
for f in "$W/la" "$W/lb"; do numbers "$f" " 9 lines: OK" " 15 lines: OK"; done; numbers "$W/la" "dodecahedron, 20 points, 30 edges, 9 lines" "icosahedron, 12 points, 30 edges, 15 lines"; numbers "$W/lb" "dodecahedron, 9 lines" "icosahedron, 15 lines"
echo "-- the drawings on few planes"; python3 planes/check_a.py planes/*.txt | tee "$W/pa" || stop "planes, first program"; python3 planes/check_b.py planes/*.txt | tee "$W/pb" || stop "planes, second program"
for f in "$W/pa" "$W/pb"; do numbers "$f" " 8 points, 7 planes" " 9 points, 8 planes" "10 points, 9 planes" "11 points, 11 planes" "12 points, 12 planes" "13 points, 13 planes"; done; echo "all counts are those of the paper"
echo "-- no drawing of the icosahedron in the plane on 14 lines"; python3 icosahedron/check_core.py icosahedron/core.cnf icosahedron/core.lrat || stop core
python3 icosahedron/rules.py 14 in icosahedron/core.cnf || stop "rules, second program"
if command -v cake_lpr > /dev/null; then cake_lpr icosahedron/core.cnf icosahedron/core.lrat | tee "$W/cake"; grep -q "^s VERIFIED UNSAT" "$W/cake" || stop cake_lpr; else echo "cake_lpr is not installed: skipped"; LEFT=" (without cake_lpr, which is not installed: the 3,271 steps were checked by one program only)"; fi
echo "-- tests"; python3 tests/real_drawing.py || stop "real drawings"; python3 tests/eight_points.py || stop "eight points"; python3 tests/damaged.py "$W/check_b" || stop "a damaged file was accepted"
echo "ALL OK$LEFT"
