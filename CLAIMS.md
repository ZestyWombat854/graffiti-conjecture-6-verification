# CLAIMS.md — claim-by-claim audit

Every factual sentence of the posted verification comment (on the
vibemathed entry `graffiti-conjecture-6`; verbatim text preserved in the
producing task's submission record, not shipped here), mapped to the
file(s) in this repo that back it. Built per the producing run's
trust-checklist gate 1: "No file → add the file or cut the sentence."

| # | Claim in the comment | Backed by | Note |
|---|---|---|---|
| 1 | "a checker that computes α, r, and ρ from scratch — from the mathematical definitions, not from the claim's formulas" | `code/verify_graffiti6.py` (builders + invariant functions; its docstring states the from-definitions rule) | Anti-circularity: the checker never imports or encodes the claim's closed forms as inputs |
| 2 | "tested every tree T_s from s = 0 to s = 30" | `results/verify_graffiti6_result.json` `family` — 31 rows, s=0..30 | |
| 3 | "Each one has α = 2s+5, r = 2s+4, ρ = 3, and violates the conjecture: α < r + ln ρ" | same rows: computed α/r/ρ per s + `violates: true` on all 31; `summary.family_all_match_and_violate(s=0..30)` | The formulas are the CLAIM's; rows show our computed values matching them |
| 4 | "The critical comparison (e < 3) is decided exactly by SymPy — no floating-point arithmetic" | `code/verify_graffiti6.py` (sympy exact comparison); `results/...json` `symbolic` | |
| 5 | "α and ρ were each computed two independent ways… r by all-source BFS" | `code/verify_graffiti6.py` (subset-enum vs tree-DP for α; edge-subset brute force vs degree-constrained DP for ρ; BFS radius); cross-check equality asserted per graph in the JSON rows | |
| 6 | "Four control graphs that should satisfy the conjecture were correctly not flagged" | `results/...json` `controls` — 4 rows, `violates: false`; `summary.negative_controls_clean` | |
| 7 | "The s = 0 counterexample turns out to be the tree in Figure 1 of the paper… (DIMACS vol. 69, 2005, p. 4)" | `results/...json` `figure1_identity` (isomorphism check vs our transcription); `source/delavina-fajtlowicz-waller-griggsngraffiti.pdf` p. 4 (the drawing itself) | Transcription eye-verified, not OCR-certified — README "What is NOT verified" |
| 8 | "The authors drew it as an equality example for Conjectures 4 and 5 — and didn't notice it breaks Conjecture 6" | `source/delavina-fajtlowicz-waller-griggsngraffiti.pdf` (Conjectures 4–6 and Figure 1, same document); calibration rows confirm the equality claims for 4/5 on T_0 | The "didn't notice" reading is inference from the document's own contents |
| 9 | "No prior resolution was found in an arXiv sweep, OpenAlex citation search (one citing work, off-topic), or the authors' later papers" | Not fully reproducible from this repo: the sweep mirrors live in the producing task's artifacts (arXiv XML, OpenAlex JSON, Wayback captures). This repo ships the conclusion, not the sweep corpus | Honest scoping row — sweep artifacts available on request; a reviewer can re-run the named searches directly |
| 10 | "A second reviewer independently re-ran the checker (byte-identical output), re-derived the proof from the source, and agreed" | Process claim; corroborated here by determinism: CI reproduces `results/verify_graffiti6_result.json` byte-identically on every push, so any reviewer joins the byte-identical set | No static artifact can prove the second reviewer's independence — flagged per playbook |
| 11 | Evidence link (gist) | `source/PROVENANCE.md` § Superseded gist — revision `202d1db7` pinned; `code/` + `results/` byte-identical to it | The gist remains live as the reviewed artifact of record |
