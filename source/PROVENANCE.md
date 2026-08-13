# Upstream provenance — source/

Non-git-host upstreams are pinned by source URL + fetch date + SHA-256 of
the shipped copy (git-blob SHAs exist only for git-hosted files).

| shipped file | upstream | fetched | sha256 (shipped copy) |
|---|---|---|---|
| `lamptypeshi-graffiticonjecture6FALSE.pdf` | https://raw.githubusercontent.com/Lamptypeshi/graffiti-conjecture-6-counterexample/main/graffiticonjecture6FALSE.pdf (the claim under verification) | 2026-08-12T01:46Z | `01034e0ff86f80a7fe81bc70984b1336f49ab34009e3a5af5dfdf3fd22cbc615` |
| `delavina-fajtlowicz-waller-griggsngraffiti.pdf` | http://web.archive.org/web/20051113161028id_/http://cms.dt.uh.edu/faculty/delavinae/GPC/griggsngraffiti.pdf — "On Some Conjectures of Griggs and Graffiti" (DeLaViña–Fajtlowicz–Waller, DIMACS Ser. Discrete Math. Theoret. Comput. Sci. vol. 69, 2005); Wayback snapshot dated 2005-11-13, i.e. contemporaneous with publication | 2026-08-12T03:21Z | `ce984299780b708f114a1d63c3a369b141b987a4219dcd5858bdfd4ca513bc42` |

Notes:

- The claim repository contained no README at fetch time (the 2026-08-12
  fetch of its README URL returned a 404 page); the PDF above is the
  claim's complete statement as published.
- Conjecture 6, and the Figure 1 tree on p. 4, are in the DIMACS paper —
  the conjecture's source of record. Figure 1's identification with T_0
  is a claim of this verification (see README, "What is NOT verified").

## Superseded gist

This repo supersedes (and preserves) the original evidence gist that the
posted comment links:

- https://gist.github.com/ZestyWombat854/59a424d198b461fdb41fe6f5a6902600
  at git revision `202d1db7e76a65758a08d8ddd60dfe253e5d3627`
  (2026-08-12 17:23:45 -0700) — the artifact the second reviewer's
  byte-identical re-run and the posted comment anchor to. The gist stays
  live; `code/verify_graffiti6.py` and
  `results/verify_graffiti6_result.json` here are byte-identical to that
  revision's copies (re-verified at repo staging: a fresh run reproduced
  the JSON byte-for-byte).
