#!/usr/bin/env python3
"""Referee checker for the claimed counterexample family to Graffiti Conjecture 6.

Conjecture 6 (Graffiti; DeLaVina-Fajtlowicz-Waller, "On some conjectures of
Griggs and Graffiti", DIMACS vol. 69 (2005) 119-125, dated March 2002 /
revised May 2003, Section 3, p. 7 — mirrored at
artifacts/web/wgraffiti6-griggsngraffiti.pdf):

    alpha(G) >= r(G) + ln(rho(G))

for simple finite (implicitly connected) graphs G, where alpha = independence
number, r = radius, rho = path covering number (minimum number of
vertex-disjoint paths covering V(G)).

Claim under review (artifacts/web/cheapverif-graffiti6-counterexample.txt):
for every integer s >= 0 the tree T_s — path v_0..v_{4s+7} plus pendant
vertices x at v_{2s+2} and y at v_{2s+5} — satisfies alpha = 2s+5, r = 2s+4,
rho = 3, hence alpha < r + ln(3) since ln 3 > 1.

All invariants here are computed FROM DEFINITIONS, independently of the
claim's formulas:
  - alpha: brute force over all vertex subsets (small n), cross-checked by a
    standard tree DP (both directly encode "independent set").
  - r: BFS from every vertex; r = min over v of max over u of dist(v,u).
  - rho: a cover of V by k vertex-disjoint paths is exactly a spanning
    subgraph with max degree <= 2 and no cycles (a linear forest; isolated
    vertices are 1-vertex paths) having n-k edges. Hence
    rho = n - (max edges of a subgraph with max degree <= 2 and no cycle).
    Brute force over edge subsets (small graphs), cross-checked by a
    degree-constrained tree DP (in a tree every subgraph is acyclic, so the
    constraint is just max degree <= 2).

Violation test (exact, no float boundary risk): alpha < r + ln(rho)
  <=>  exp(alpha - r) < rho, decided with sympy exact arithmetic.

Outputs: data/graffiti6/verify_graffiti6_result.json (+ stdout log).
"""

import itertools
import json
import math
import os
import sys

import sympy


# ---------------------------------------------------------------- graphs

def build_Ts(s):
    """Claimed family: path v_0..v_{4s+7}; pendant x at v_{2s+2}, y at v_{2s+5}.

    Vertices 0..4s+7 are the path; 4s+8 is x; 4s+9 is y. n = 4s+10.
    """
    N = 4 * s + 7
    x, y = N + 1, N + 2
    edges = [(i, i + 1) for i in range(N)]
    edges.append((2 * s + 2, x))
    edges.append((2 * s + 5, y))
    return edges, N + 3


def build_figure1():
    """Figure 1 of the source paper, transcribed from the page-4 image
    (artifacts/web/wgraffiti6-griggsngraffiti.pdf, crop verified 2026-08-11):
    8-vertex path, pendants above the 3rd and 6th spine vertices."""
    edges = [(i, i + 1) for i in range(7)]
    edges.append((2, 8))
    edges.append((5, 9))
    return edges, 10


def build_DW_Tk(k):
    """DeLaVina-Waller family from Section 2 of the same paper (their
    counterexamples to Conjecture 3): path P_{3k} v_0..v_{3k-1} with a pendant
    edge at each v_j, j = 1 (mod 3). n = 4k. Used here only to calibrate the
    invariant code against their published identity
    r(T_2k) + rho(T_2k) - alpha(T_2k) = k."""
    edges = [(i, i + 1) for i in range(3 * k - 1)]
    nxt = 3 * k
    for j in range(1, 3 * k, 3):
        edges.append((j, nxt))
        nxt += 1
    return edges, nxt


def build_path(n):
    return [(i, i + 1) for i in range(n - 1)], n


def build_star(leaves):
    return [(0, i) for i in range(1, leaves + 1)], leaves + 1


def build_mutant(s):
    """Negative-control mutation of T_s: y attached at v_{2s+6} (even spot)
    instead of v_{2s+5}. Should NOT violate the conjecture."""
    N = 4 * s + 7
    x, y = N + 1, N + 2
    edges = [(i, i + 1) for i in range(N)]
    edges.append((2 * s + 2, x))
    edges.append((2 * s + 6, y))
    return edges, N + 3


def adjacency(edges, n):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


# ------------------------------------------------------------- invariants

def radius_and_diameter(adj):
    n = len(adj)
    ecc = []
    for src in range(n):
        dist = [-1] * n
        dist[src] = 0
        frontier = [src]
        while frontier:
            nxt = []
            for u in frontier:
                for w in adj[u]:
                    if dist[w] < 0:
                        dist[w] = dist[u] + 1
                        nxt.append(w)
            frontier = nxt
        assert all(d >= 0 for d in dist), "graph must be connected"
        ecc.append(max(dist))
    return min(ecc), max(ecc)


def alpha_brute(adj):
    """Maximum independent set by subset enumeration (definitionally exact)."""
    n = len(adj)
    assert n <= 20, "brute force capped at n=20"
    nbr = [0] * n
    for u in range(n):
        for w in adj[u]:
            nbr[u] |= 1 << w
    best = 0
    for mask in range(1 << n):
        if mask.bit_count() <= best:
            continue
        ok = True
        m = mask
        while m:
            u = (m & -m).bit_length() - 1
            if nbr[u] & mask:
                ok = False
                break
            m &= m - 1
        if ok:
            best = mask.bit_count()
    return best


def alpha_tree_dp(adj, root=0):
    """Max independent set on a tree: dp[v][taken]."""
    n = len(adj)
    parent = [-1] * n
    order = [root]
    seen = [False] * n
    seen[root] = True
    for u in order:
        for w in adj[u]:
            if not seen[w]:
                seen[w] = True
                parent[w] = u
                order.append(w)
    take = [1] * n
    skip = [0] * n
    for u in reversed(order):
        for w in adj[u]:
            if w == parent[u]:
                continue
            take[u] += skip[w]
            skip[u] += max(take[w], skip[w])
    return max(take[root], skip[root])


def max_linear_forest_brute(edges, n):
    """Max #edges of a subgraph with max degree <=2 and no cycle, by edge-subset
    enumeration with union-find (definitionally exact)."""
    m = len(edges)
    assert m <= 17, "brute force capped at m=17"
    best = 0
    for mask in range(1 << m):
        cnt = mask.bit_count()
        if cnt <= best:
            continue
        deg = [0] * n
        uf = list(range(n))

        def find(a):
            while uf[a] != a:
                uf[a] = uf[uf[a]]
                a = uf[a]
            return a

        ok = True
        for i in range(m):
            if mask >> i & 1:
                u, v = edges[i]
                deg[u] += 1
                deg[v] += 1
                if deg[u] > 2 or deg[v] > 2:
                    ok = False
                    break
                ru, rv = find(u), find(v)
                if ru == rv:
                    ok = False
                    break
                uf[ru] = rv
        if ok:
            best = cnt
    return best


def max_linear_forest_tree_dp(adj, root=0):
    """On a tree: max #edges of a subgraph with max degree <= 2 (acyclicity is
    automatic). g[v][j] = best in v's subtree with v using j slots toward its
    children, j in {0,1,2}; the parent edge, if taken, consumes one slot."""
    n = len(adj)
    parent = [-1] * n
    order = [root]
    seen = [False] * n
    seen[root] = True
    for u in order:
        for w in adj[u]:
            if not seen[w]:
                seen[w] = True
                parent[w] = u
                order.append(w)
    g = [[0, 0, 0] for _ in range(n)]
    for u in reversed(order):
        children = [w for w in adj[u] if w != parent[u]]
        base = 0
        gains = []
        for c in children:
            a = max(g[c])            # edge (u,c) not taken
            b = 1 + max(g[c][0], g[c][1])  # edge taken: c spends one slot up
            base += a
            gains.append(b - a)
        gains.sort(reverse=True)
        for j in (0, 1, 2):
            g[u][j] = base + sum(x for x in gains[:j] if x > 0)
    return max(g[root])


def rho_from_linear_forest(n, max_lf_edges):
    return n - max_lf_edges


# ------------------------------------------------------------- verdicts

def violates_c6(alpha, r, rho):
    """Exact test of alpha < r + ln(rho) via exp(alpha - r) < rho (sympy)."""
    lhs = sympy.exp(sympy.Integer(alpha - r))
    verdict = bool(sympy.StrictLessThan(lhs, sympy.Integer(rho)))
    # guard: confirm float evaluation is nowhere near the boundary
    gap = abs((alpha - r) - math.log(rho))
    assert rho == 1 or gap > 1e-6, f"boundary-ambiguous instance: gap={gap}"
    return verdict


def check_graph(name, edges, n, expect=None):
    adj = adjacency(edges, n)
    r, diam = radius_and_diameter(adj)
    a_dp = alpha_tree_dp(adj)
    methods_alpha = {"tree_dp": a_dp}
    if n <= 18:
        methods_alpha["brute"] = alpha_brute(adj)
    lf_dp = max_linear_forest_tree_dp(adj)
    methods_lf = {"tree_dp": lf_dp}
    if len(edges) <= 17:
        methods_lf["brute"] = max_linear_forest_brute(edges, n)
    assert len(set(methods_alpha.values())) == 1, (name, methods_alpha)
    assert len(set(methods_lf.values())) == 1, (name, methods_lf)
    alpha = a_dp
    rho = rho_from_linear_forest(n, lf_dp)
    row = {
        "graph": name, "n": n, "alpha": alpha, "radius": r, "diameter": diam,
        "rho": rho, "alpha_methods": methods_alpha,
        "linear_forest_methods": methods_lf,
        "violates_conjecture6": violates_c6(alpha, r, rho),
    }
    if expect is not None:
        row["expected"] = expect
        row["matches_expected"] = all(row[k] == v for k, v in expect.items())
    return row


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    outdir = os.path.join(here, "..", "data", "graffiti6")
    os.makedirs(outdir, exist_ok=True)
    results = {"family": [], "calibration": [], "controls": [], "symbolic": {}}

    # 1) The claimed family, s = 0..30: expect alpha=2s+5, r=2s+4, rho=3,
    #    violation True (checking the CLAIM's formulas against DEFINITIONS).
    for s in range(31):
        edges, n = build_Ts(s)
        expect = {"alpha": 2 * s + 5, "radius": 2 * s + 4, "rho": 3,
                  "violates_conjecture6": True}
        row = check_graph(f"T_{s}", edges, n, expect)
        row["s"] = s
        results["family"].append(row)

    # 2) T_0 is the source paper's own Figure 1 (identical edge set).
    e0, n0 = build_Ts(0)
    ef, nf = build_figure1()
    results["figure1_identity"] = (sorted(map(tuple, map(sorted, e0)))
                                   == sorted(map(tuple, map(sorted, ef)))
                                   and n0 == nf)

    # 3) Calibration against the published DeLaVina-Waller identity
    #    r + rho - alpha = k for their T_{2k} (k=1,2 -> n=8,16).
    for k in (1, 2):
        edges, n = build_DW_Tk(2 * k)
        row = check_graph(f"DW_T_{2*k}", edges, n)
        row["published_identity_r+rho-alpha"] = k
        row["identity_holds"] = (row["radius"] + row["rho"] - row["alpha"] == k)
        results["calibration"].append(row)

    # 4) Negative controls: known non-counterexamples must NOT be flagged.
    for name, (edges, n) in [
        ("P_10", build_path(10)),          # rho=1, alpha=r: equality case
        ("star_K1_4", build_star(4)),
        ("mutant_T0_y_at_v6", build_mutant(0)),
        ("mutant_T3_y_at_v12", build_mutant(3)),
    ]:
        results["controls"].append(check_graph(name, edges, n))
    # comparator mutation test: one unit more independence kills the violation
    results["comparator_test"] = {
        "violates(5,4,3)": violates_c6(5, 4, 3),   # expect True
        "violates(6,4,3)": violates_c6(6, 4, 3),   # expect False
        "violates(5,4,2)": violates_c6(5, 4, 2),   # expect False (ln2<1)
    }

    # 5) Symbolic, general s (sympy): the claim's arithmetic reduced steps.
    s = sympy.Symbol("s", integer=True, nonnegative=True)
    n_s = 4 * s + 10
    matching_size = (s + 1) + 3 + (s + 1)          # the claim's matching
    results["symbolic"] = {
        # perfect matching: 2*|M| = n  =>  alpha <= |M| = 2s+5
        "matching_is_perfect": sympy.simplify(2 * matching_size - n_s) == 0,
        # diameter claim: pendant eccentric distances stay below spine length
        "d(x,vN)=2s+6<=4s+7": bool(sympy.simplify((4 * s + 7) - (2 * s + 6) >= 0)),
        # radius: ceil((4s+7)/2) = 2s+4 for integer s
        "ceil(diam/2)=2s+4": sympy.simplify(
            sympy.ceiling((4 * s + 7) / sympy.Integer(2)) - (2 * s + 4)) == 0,
        # the violation for all s: (2s+5) < (2s+4) + ln 3  <=>  1 < ln 3 <=> e < 3
        "1<ln3_exact": bool(sympy.StrictLessThan(sympy.E, sympy.Integer(3))),
        "violation_gap_ln3_minus_1": float(sympy.log(3) - 1),
    }

    ok_family = all(r["matches_expected"] for r in results["family"])
    ok_cal = all(r["identity_holds"] for r in results["calibration"])
    ok_ctrl = not any(r["violates_conjecture6"] for r in results["controls"])
    ok_cmp = (results["comparator_test"]["violates(5,4,3)"]
              and not results["comparator_test"]["violates(6,4,3)"]
              and not results["comparator_test"]["violates(5,4,2)"])
    ok_sym = all(bool(v) for k, v in results["symbolic"].items()
                 if k != "violation_gap_ln3_minus_1")
    results["summary"] = {
        "family_all_match_and_violate(s=0..30)": ok_family,
        "figure1_is_T0": results["figure1_identity"],
        "delavina_waller_calibration": ok_cal,
        "negative_controls_clean": ok_ctrl,
        "comparator_mutation_test": ok_cmp,
        "symbolic_general_s": ok_sym,
        "VERDICT": "CONFIRMED" if all(
            [ok_family, results["figure1_identity"], ok_cal, ok_ctrl, ok_cmp,
             ok_sym]) else "BUG-FOUND-OR-UNRESOLVED",
    }

    out = os.path.join(outdir, "verify_graffiti6_result.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=1)
    print(json.dumps(results["summary"], indent=1))
    print("full results ->", os.path.relpath(out, os.path.join(here, "..")))
    for r in results["family"][:3] + results["calibration"] + results["controls"]:
        print(r["graph"], "n=", r["n"], "alpha=", r["alpha"], "r=", r["radius"],
              "rho=", r["rho"], "violates=", r["violates_conjecture6"])
    return 0 if results["summary"]["VERDICT"] == "CONFIRMED" else 1


if __name__ == "__main__":
    sys.exit(main())
