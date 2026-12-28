# Notes on Problem 570 (28 December 2026)

STATUS: READY-FINAL. Complete proof, reread line by line once and rederived by a second instance of the same model (see "Review before publication"); no human mathematician has checked it.

## Result
R(C_k,H) ≤ max{2m+⌊(k-1)/2⌋, ⌈(1+ε)k√(2m)⌉} for k ≥ k_0(ε), m ≥ m_0(ε). So the threshold of Problem 570 is m_0(k) = (1/2+o(1))k². The lower bound (K_{k-2} and disjoint red cliques) is standard.

## Best bound that follows quickly from known arguments
- Even k: greedy embedding plus the Bondy–Simonovits density bound gives m_0(k) = O(k²) in about a page (Regime 1). The 1993 proof has the same scheme according to the plasma-ai index, so this may be implicit there.
- Odd k: the proof of arXiv 2601.10238 needs m ≥ 2^384·k^108 with its constants (not optimised by its authors).
- Odd k, quick improvement: the base case of that proof compares H with K_{2m_0}. With R(C_k,H) ≤ (k-1)m+1 (arXiv 2606.11174) or the cycle–clique bound of arXiv 1807.06376 in its place, B of order k·m_0 is enough and the bound holds for m ≥ c·k^38.
- Lean proof in plby/lean-proofs: threshold B², B = max(⌊k/2⌋, R(C_k,K_{2M})+⌊√M⌋), M an explicit polynomial of degree 28; about k^58 with the cycle–clique bound.
- k = 4: m_0(4) = 2 (Lean proof of A. Uyar for m ≥ 2, lower bound from Corollary 2).
- Claimed as new: the constant 1/2 as k → ∞, any quadratic bound for odd k, and the asymptotic formula of Corollary 3.

## Sources opened
- arXiv 2601.10238 (Cambie, Freschi, Morawski, Petrova, Pokrovskiy): Theorem 10, its constants and the use of B in its proof, Proposition 9, Corollary 7 (paths).
- arXiv 2606.11174 (Cambie, Freschi): R(C_k,H) ≤ (k-1)m+1, Lemma 4 with the values for k = 5, 6.
- arXiv 2603.25453v2 (Hng, Ji, Lamaison): quotes the 1993 theorem on even cycles and restates the question without a condition on m.
- Abstracts only: arXiv 1807.06376 (Keevash, Long, Skokan, cycles against complete graphs), 2604.02086, 2612.02430, 2607.17831.
- arXiv 2607.26956v2 (Kuang, Wang) and 2112.03893v2 (Haslegrave, Hyde, Kim, Liu): abstract, introduction and main theorems; exact value for k ≥ C|H|, respectively k ≥ C|H|log⁴χ(H). Their proofs were not checked.
- github.com/plasma-ai/erdos: page E0570 and the cards of the 1993 paper (Corollary 4, description of the proof of Theorem 6). It formulates the problem with a threshold m_0(k) and gives no size for it.
- github.com/aliuyar1234/lean4-landmark-formalizations, folder 23 (Lean proof, 3 December 2026): the final theorem is "for all sufficiently large m". Inside the file: `square_forces_of_two_le` (k = 4, all m ≥ 2) and `dense_target` (k ≥ 5, m ≥ (2(4k+4))^10, only for |H|^5 ≤ m^3). Read, not compiled.
- github.com/plby/lean-proofs, src/latest/ErdosProblems/Erdos570.lean and the folder Erdos570: `oddProofThreshold`, `evenProofThreshold`, `oddBaseConstant`, `evenBaseConstant` and the definitions they use. Read, not compiled.
- Not opened: the 1993 paper of Erdős, Faudree, Rousseau and Schelp; Jayawardene's thesis.

## Searches
DataCite: "Ramsey number cycle versus graph of given size threshold number of edges quadratic", "Ramsey numbers of cycles versus general graphs", "Ramsey number cycle versus graph with m edges no isolated vertices 2m + floor((k-1)/2)", "Erdos problem 570 cycle Ramsey sufficiently large m k^2", "size of a graph versus cycle Ramsey quadratic threshold", "Ramsey size linear cycles sharp threshold", "cycle versus graph Ramsey number sqrt(2m) k"; titles with 570 on Zenodo (80 records, only the Lean deposit is relevant). Web search: three queries on the size of the threshold and on the formula max{2m, k√(2m)}; nothing. GitHub: Lean files for 570 in lefttosolve2/open-math-agents and plby/lean-proofs (the latter with explicit thresholds inside the proof, see above; the first version of these notes said the contrary); AccelerateHumanity/open-math-swarm has no file with 570 in its name on the default branch (names of its 69 branches also without 570). The tree of lefttosolve2/open-math-agents is returned truncated by GitHub, so that listing is not complete. OpenAlex answered 429.

## Doubts, weakest points
1. Lemma 13 (regularity step): the assembling of a cycle of prescribed length from a closed walk and long paths in the matched pairs. Standard method, written out in full, not tested by a program.
2. Section 7, step 1: random matching and auxiliary graph on the pieces. Section 6, bound for Z_4.
3. The order of the constants (list in section 5). check_steps.py tests 26 inequalities between the explicit ones, not the ones that involve β, κ, r_0, C, ε_4, C_2, ε_5.
4. For odd k and m ≥ 2^384·k^108 the theorem relies on a preprint (arXiv 2601.10238, Theorem 10).
5. The exact value of m_0(k) is open. It is 2 for k = 4. The guess m_0(k) = lower bound is consistent with the few values in arXiv 2606.11174, but this is no evidence for large k.

## Errors found while writing
- Lemma 13(b): the first and last position of the walk could coincide with a designated step; one step to a neighbour and back is inserted now.
- 8.2: the case where one side already uses a part of S needed a remark (H_j would fit if the other side needs nothing from S).
- check_steps.py: the first version counted the pieces on an arc of a ring wrongly when one end is an inner vertex of a connecting path; the test was wrong, not the lemma.

## Review before publication
A separate review (another instance of the same model, 28 December 2026) rederived every step of PROOF.md, including Lemma 13, section 7 and the order of the constants, and found no gap. It took Theorem 10 of arXiv 2601.10238 as cited. It wrote its own programs for the assembly in Lemma 13 on small blow-ups and for the routes of Lemma 12(b), and found no contradiction with known values. It asked for these corrections, all applied:
- PROOF.md: the overview said that the exact term 2m+(k-1)/2 matters in case 8.5; the packing needs only N ≥ 2m+1. The term comes from the components K_2. Remarks 2, 3 and 4 corrected; paragraph "Other known results" added.
- body.md: the statement that no public repository says anything on the size of m_0(k) was false; replaced by the Lean thresholds and m_0(4) = 2. Kuang–Wang, Haslegrave–Hyde–Kim–Liu and Corollary 7 of arXiv 2601.10238 added. The title no longer suggests that the bound fails for every smaller m.
- README.md: the result is for k → ∞, the proof uses three cited results.
- check_steps.py: four controls (Lemma 3 without its exception, Lemma 4 with 3s+3, rings always the same way round, 8.5 with N = 2m) and a run of 8.5 with N = 2m+1. The former "sharpness" loop was trivial and is removed.
