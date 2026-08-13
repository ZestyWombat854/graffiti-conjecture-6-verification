# Graffiti Conjecture 6 — independent verification evidence

Evidence repo for the verification comment posted on the vibemathed entry
[graffiti-conjecture-6](https://vibemathed.com/problem/graffiti-conjecture-6):
independent computational confirmation of Lamptypeshi's counterexample
family T_s to Conjecture 6 of DeLaViña–Fajtlowicz–Waller (DIMACS vol. 69,
2005). This repo supersedes — and preserves — the original evidence gist
the comment links (`source/PROVENANCE.md` § Superseded gist pins its exact
revision). CLAIMS.md maps every sentence of the posted comment to a file
here.

## Verify the result in under a second

```
pip install -r requirements.txt        # sympy, pinned
python3 code/verify_graffiti6.py
```

Runtime: **0.27 s wall**, measured from this repo's layout before this
section was written (Python 3.14, sympy 1.14.0). The checker prints one
row per graph and writes `data/graffiti6/verify_graffiti6_result.json`
**relative to the current directory** (the original gist README said
"next to the script" — that was wrong; run from the repo root). Expected:
the JSON's `summary` reads

```
family_all_match_and_violate(s=0..30): true, figure1_is_T0: true,
delavina_waller_calibration: true, negative_controls_clean: true,
comparator_mutation_test: true, symbolic_general_s: true,
VERDICT: CONFIRMED
```

and the file is **byte-identical** to the shipped
`results/verify_graffiti6_result.json` (deterministic output — `cmp`
them; a fresh staging run reproduced the reviewed gist copy
byte-for-byte). CI does exactly this on every push.

To trust nothing of ours: the checker computes α (independence number),
r (radius), and ρ (path covering number) **from the mathematical
definitions** — α two independent ways (subset enumeration vs tree DP),
ρ two ways (edge-subset brute force vs degree-constrained DP), r by
all-source BFS — and never uses the claim's own formulas; the decisive
comparison (e < 3) is exact SymPy, no floating point. The conjecture and
its Figure 1 are in `source/delavina-fajtlowicz-waller-griggsngraffiti.pdf`
(p. 4); the claim under test is
`source/lamptypeshi-graffiticonjecture6FALSE.pdf`. Writing your own
checker from those two PDFs is an afternoon's work.

## Layout

```
README.md            this file
CLAIMS.md            every sentence of the posted comment -> backing file
LICENSE              MIT (ZestyWombat854)
requirements.txt     sympy==1.14.0 (the measured staging version)
hygiene.sh           escape-hatch / offline-only / path scan (documented
                     exclusions in its header)
source/              the claim PDF + the 2005 conjecture-source PDF +
                     PROVENANCE.md (URL / fetch-date / sha256 pins, plus
                     the superseded gist's revision pin)
code/                verify_graffiti6.py — the checker, byte-identical to
                     the reviewed gist revision
results/             verify_graffiti6_result.json — the full output the
                     comment cites (31 family rows, calibration, controls,
                     comparator test, symbolic checks, VERDICT: CONFIRMED)
.github/workflows/   CI: pinned install, full run, verdict + byte-identity
                     asserts
```

## What was NOT changed

Every shipped artifact is byte-identical to its source of record:
`code/verify_graffiti6.py` and `results/verify_graffiti6_result.json`
match gist revision `202d1db7` exactly (hashes in
`source/PROVENANCE.md`); the two PDFs match their fetched upstreams. The
only text not carried over is the gist's 12-line README, superseded by
this file — with one correction to it noted above (the output path
statement was wrong).

## What is NOT verified in this package

- **The Figure 1 identification is code-checked against our encoding,
  eye-checked against the PDF.** `figure1_is_T0` verifies that the tree
  we transcribed from Figure 1 is isomorphic to T_0; the transcription
  itself (reading the drawing on p. 4 of the 2005 PDF) was done by eye,
  twice, by independent reviewers — but no OCR/graph-extraction tool
  certifies it.
- **No exhaustive search for counterexamples outside the T_s family**
  was run; the claim verified is "T_s violates Conjecture 6 for
  s = 0..30 and symbolically for general s", not a census.
- **The paper's own results** (Conjectures 4 and 5 as equality examples,
  the calibration identities) are cited and used, not reproved — the
  calibration rows check our computations against published values, which
  is corroboration, not independent proof of those values.
- **Not a formal proof** (no Lean/Coq/Isabelle) and **not human peer
  review** — as the posted comment itself states.

## Status, authorship, and identity

- **What this is:** third-party verification of another party's
  counterexample claim (Lamptypeshi's) — not our result. Our
  contributions are the independent check and the Figure 1 observation.
- **AI assistance:** the checker was written and run by Claude
  (Anthropic) agents; a second reviewer agent independently re-ran it
  (byte-identical output) and re-derived the argument from the source
  before the comment was posted. Disclosed here and in the comment.
- **Pseudonymity:** published under the vibemathed-assigned pseudonym
  ZestyWombat854, alongside this handle's other evidence repos.
- **No human peer review** of this verification has occurred.
