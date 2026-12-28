"""Benchmark tables for envelope-lab (exact census, stdlib only)."""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from envelope.core import *  # noqa: E402,F403


def main():
    print("== 1. Role envelope vs mediated workspace ==")
    for ws_r, ws_f in [(500, 6), (5000, 6), (500, 20), (50000, 40)]:
        s = shrink_factor(100000, 40, ws_r, ws_f)
        print(f"  workspace {ws_r} records x {ws_f} fields: "
              f"{envelope_cells(ws_r, ws_f)} cells, shrink {s} = {float(s):.5f}")

    print("== 2. Record budget vs answer-only budget (envelope 100000) ==")
    for answers, per in [(10, 1000), (100, 1000), (100, 100), (1000, 100)]:
        print(f"  {answers} answers x {per}/answer -> "
              f"{extraction_answer_budget(100000, answers, per)} records; "
              f"record budget 1000 -> {extraction_record_budget(100000, 1000)}")

    print("== 3. Windows to drain under a per-window record budget ==")
    for budget in [10, 100, 1000, 10000]:
        print(f"  budget {budget}/window: {windows_to_extract(100000, budget)} windows")

    print("== 4. Purpose binding: union vs one assigned purpose ==")
    for n_fields, n_purposes in [(4, 2), (5, 3), (6, 3)]:
        dist, mean_union, mean_one = purpose_union_census(n_fields, n_purposes)
        full = Fraction(dist.get(n_fields, 0), sum(dist.values()))
        print(f"  F={n_fields} P={n_purposes}: mean union {mean_union} "
              f"({float(mean_union):.3f}), mean one {mean_one}, P(union=all) {full} "
              f"({float(full):.3f})")

    print("== 5. Field release: utility of random subsets (F=10, need 3) ==")
    for s in range(3, 11):
        u = field_release_census(10, 3, s)
        print(f"  release {s} fields: utility {u} = {float(u):.3f}")

    print("== 6. Inference: hidden B determined by released A ==")
    for a, b in [(2, 2), (3, 2), (3, 3), (4, 2)]:
        frac, total = hidden_determined_census(a, b)
        print(f"  A={a} B={b}: determined {frac} of {total} relations, "
              f"mean candidates {mean_hidden_candidates(a, b)}")

    print("== 7. Parity/aggregate queries determine hidden bits ==")
    for n, q in [(4, 3), (4, 4), (4, 5), (5, 5), (5, 6)]:
        frac, total = parity_query_census(n, q)
        print(f"  n={n} bits, Q={q} queries: full rank {frac} = {float(frac):.3f} "
              f"of {total} choices")
    for n in [4, 5, 6, 8]:
        frac, total, diff1 = differencing_census(n)
        print(f"  differencing n={n}: {diff1} isolating pairs "
              f"(formula {isolating_pairs(n)}), fraction {frac} of {total}")

    print("== 8. Collusion: union of k compromised envelopes ==")
    for args in [(8, 3, 2), (8, 3, 3), (10, 4, 2)]:
        dist, mean = collusion_union_census(*args)
        print(f"  N={args[0]} size={args[1]} k={args[2]}: mean union {mean} "
              f"= {float(mean):.3f}, max {max(dist)}")

    print("== 9. Semantic radius: ball sizes in entity graphs (n=12) ==")
    for kind in ["path", "cycle", "star", "complete"]:
        row = []
        for r in [1, 2, 3]:
            sizes = ball_sizes(12, graph_edges(kind, 12), r)
            row.append(f"r={r} mean {Fraction(sum(sizes), 12)} max {max(sizes)}")
        print(f"  {kind}: " + "; ".join(row))

    print("== 10. Authorisation errors, purpose guessing, captured value ==")
    for eps, q in [(Fraction(1, 1000), 100), (Fraction(1, 1000), 1000),
                   (Fraction(1, 100), 100)]:
        p = false_accept_probability(eps, q)
        print(f"  eps={eps}, {q} requests: P(>=1 false accept) = {float(p):.3f}")
    print(f"  guess purpose among 20: 1 try {purpose_guess_success(20, 1)}, "
          f"5 tries {purpose_guess_success(20, 5)}")
    print("  captured value, half-life 5y: " +
          ", ".join(f"{y}y {captured_value_fraction(y, 5)}" for y in (5, 10, 15, 20)))


if __name__ == "__main__":
    main()
