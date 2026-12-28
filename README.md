# Erdős Problem 570: how large is "sufficiently large"?

Problem 570 (Erdős, Faudree, Rousseau, Schelp 1993) asks whether R(C_k,H) ≤ 2m + ⌊(k-1)/2⌋ for every graph H with m edges and no isolated vertex, if m is sufficiently large in terms of k. This was answered with yes; the last cases (odd k ≥ 7) are due to Cambie, Freschi, Morawski, Petrova and Pokrovskiy (arXiv 2601.10238). This repository does not answer the question again. It determines the size of m that is needed: m ≥ (1/2+o(1))k², and this is sharp as k → ∞; nothing is proved for small k.

- `PROOF.md`: statement and proof, complete up to three cited results and textbook facts.
- `body.md`: short summary.
- `check_steps.py`, `run_all.sh`: finite checks of single steps (about 10 seconds, Python 3 standard library only). Run `sh run_all.sh`; it exits with a non-zero status if a check fails. Four controls run a check on a false statement and require that it fails.
- `logs/`: output of the checks.
- `NOTES.md`: sources, searches, doubts.

The programs test elementary lemmas and case analyses on small instances. They do not prove the theorem, and the regularity step (Lemma 13) is not tested by any program.

## Use of AI

The proof, the programs and the text were written by Claude Opus 5.6 in Claude Code at the request of Daniel Seijo. No human mathematician has checked them.
