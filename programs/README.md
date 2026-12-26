# Nine lines for the dodecahedron, fifteen for the icosahedron: programs and data

In this folder "the paper" means the complete proof, `../proof/lines-proof.pdf`. Numbers of lemmas and propositions are those of that text.

This folder belongs to the paper "Nine Lines Are Enough for the Dodecahedron, but the Icosahedron Needs Fifteen" by Hanyu Yang. The definitions and the arguments are there.

**One command repeats every check:** `bash verify.sh`. It needs g++ and Python 3 (standard library only) and takes one to two minutes. It also compares the numbers of lines and planes with those of the theorems. If the program `cake_lpr` is installed, it checks the 3,271 steps for the icosahedron a second time; otherwise the last line says that this was left out. The output of one run is in `results/verify.txt`.

No person has checked this work. The programs and the paper were written with large language models.

| folder | what it holds |
|---|---|
| `lines/` | `dodecahedron_9.txt`, `icosahedron_15.txt`: lines `a x + b y = c`, points as fractions, edges. `check_a.py` compares the edges in pairs with fractions and compares the graph with that of the solid. `check_b.cpp` computes crossing points in whole numbers and walks around the regions of the picture |
| `icosahedron/` | The proof that 14 lines are not enough in the plane. `core.cnf`: 1,476 conditions. `core.lrat`: the proof that they contradict each other. `check_core.py`: decides for each condition which lemma of the paper gives it, and repeats the proof. `rules.py`: writes down all conditions and checks that the 1,476 are among them |
| `planes/` | Points and planes for 8 to 13 points. `check_a.py`: whole numbers and Lemma 6 of the complete proof. `check_b.py`: fractions, intervals and the test of Krawczyk |
| `tests/` | `real_drawing.py`: a real drawing obeys the conditions for 15 lines. `eight_points.py`: lists all cases of the hand proof for eight points. `damaged.py`: errors planted on purpose, all must be refused |

In the files for 11, 12 and 13 points a coordinate with `~` is rounded. The other coordinates are whole numbers. The programs prove that true values exist near the rounded ones.

## Numbers in `core.cnf`
The corners of the icosahedron are 0 (top), 1 to 5 (upper ring), 6 to 10 (lower ring; 6 is below 1 and 2) and 11 (bottom). The outer face is 0, 1, 2, and the lines are numbered from 0 to 13.
Let the triples a < b < c be in alphabetical order and numbered from 0. Then `2q+1` says that triple q turns left, and `2q+2` says that it turns right. If both are false, the three corners are on a line.
Let the 30 edges be in alphabetical order and numbered from 0. Then `441 + 20e + l` says that edge e is on line l.

`icosahedron/core.cnf` was made from the full list with CaDiCaL and drat-trim, by leaving out conditions as long as the rest stayed contradictory. How it was found is not needed for the proof.

License: MIT, see `LICENSE`.
