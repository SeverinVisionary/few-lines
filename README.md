# Nine Lines for the Dodecahedron, Fifteen for the Icosahedron: complete proof and programs

Supplement to the paper "Nine Lines Are Enough for the Dodecahedron, but the Icosahedron Needs Fifteen" by Hanyu Yang.

**Result.** The dodecahedron has a crossing-free straight-line drawing on nine lines, and the icosahedron needs fifteen. The complete graph on n points has crossing-free straight-line drawings in space on 7, 8, 9, 11, 12 and 13 planes for n = 8 to 13, and on no fewer.

The paper explains the result and the idea of the proof. This repository has the rest.

## Files

- `proof/lines-proof.pdf`: the complete proof. The LaTeX source is next to it.
- `programs/`: the programs, the data and their description, `programs/README.md`.
- `SHA256SUMS`: checksums of all files. `./check_files.sh` compares them.

## Check the computer part

Run `cd programs && bash verify.sh`. Time: one to two minutes. What each step needs is in `programs/README.md`.

## How this was made

The arguments, the programs and the text were produced by large language models (Claude, by Anthropic), directed by the author, and reviewed by such models. No person has checked the proof. It has not been peer reviewed.

## Licence

Everything in `programs/`: MIT. Everything else: CC BY 4.0. See `LICENSE`.
