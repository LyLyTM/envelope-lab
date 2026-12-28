"""Exact census models for headless data mediation / exposure envelopes.

Formalised from the abstract of arXiv:2612.41280 only.  The lab does not
reproduce the paper's prototype, pilot numbers, latency or authorisation
error measurements; it formalises the combinatorics the abstract points at:
identity + assigned purpose binding, entity/field release per workspace,
and a per-principal budget of answers and records enforced before records
move.  Everything exact (Fraction / integer census) where possible.
"""
from fractions import Fraction
from itertools import combinations, product
from math import comb, ceil


# ---------- envelope sizes ----------
def envelope_cells(records, fields):
    """Cells (record x field) inside an envelope."""
    return records * fields


def shrink_factor(role_records, role_fields, ws_records, ws_fields):
    """Mediated envelope as a fraction of the role envelope."""
    return Fraction(ws_records * ws_fields, role_records * role_fields)


def extraction_record_budget(envelope_records, budget):
    """Records a compromised identity can extract under a record budget."""
    return min(envelope_records, budget)


def extraction_answer_budget(envelope_records, answers, per_answer):
    """Records extractable when only the number of answers is budgeted
    and each answer may carry up to ``per_answer`` records."""
    return min(envelope_records, answers * per_answer)


def windows_to_extract(records, budget_per_window):
    """Budget windows needed to drain ``records`` at a per-window budget."""
    if budget_per_window <= 0:
        return None
    return ceil(records / budget_per_window)


# ---------- purpose binding ----------
def purpose_union_census(n_fields, n_purposes):
    """All assignments of a field-subset to each of ``n_purposes`` purposes.

    Returns (distribution of union size over assignments, mean union size,
    mean size of one assigned purpose).  Without purpose binding a
    compromised identity reaches the union; with binding, one subset.
    """
    subsets = list(range(1 << n_fields))
    dist = {}
    total_union = 0
    total_one = 0
    count = 0
    for assign in product(subsets, repeat=n_purposes):
        union = 0
        for s in assign:
            union |= s
        u = bin(union).count("1")
        dist[u] = dist.get(u, 0) + 1
        total_union += u
        total_one += bin(assign[0]).count("1")
        count += 1
    return dist, Fraction(total_union, count), Fraction(total_one, count)


# ---------- field minimisation vs utility ----------
def field_release_census(n_fields, needed, released):
    """Fraction of ``released``-subsets of fields that cover the ``needed``
    specific fields a task requires (utility), over all subsets."""
    need_mask = (1 << needed) - 1
    total = 0
    useful = 0
    for s in combinations(range(n_fields), released):
        mask = 0
        for i in s:
            mask |= 1 << i
        total += 1
        if mask & need_mask == need_mask:
            useful += 1
    return Fraction(useful, total)


# ---------- inference from released data ----------
def hidden_determined_census(a_values, b_values):
    """All relations R subset of A x B with every a present at least once.

    Fraction where B is a function of A, i.e. releasing A determines the
    hidden B exactly (functional-dependency inference)."""
    cells = [(a, b) for a in range(a_values) for b in range(b_values)]
    total = 0
    determined = 0
    for mask in range(1 << len(cells)):
        rows = {}
        for i, (a, b) in enumerate(cells):
            if mask >> i & 1:
                rows.setdefault(a, set()).add(b)
        if len(rows) < a_values:
            continue
        total += 1
        if all(len(v) == 1 for v in rows.values()):
            determined += 1
    return Fraction(determined, total), total


def gf2_rank(vectors):
    basis = []
    for v in vectors:
        x = v
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
            basis.sort(reverse=True)
    return len(basis)


def parity_query_census(n_bits, n_queries):
    """All choices of ``n_queries`` distinct non-empty subset-parity queries
    over ``n_bits`` hidden bits; fraction whose answers determine all bits
    (rank n over GF(2))."""
    queries = list(range(1, 1 << n_bits))
    total = 0
    full = 0
    for choice in combinations(queries, n_queries):
        total += 1
        if gf2_rank(choice) == n_bits:
            full += 1
    return Fraction(full, total), total


def differencing_census(n_records):
    """Pairs of distinct aggregate-count queries (subsets) whose answers
    differ by exactly one record's contribution: symmetric difference 1.
    Fraction over all unordered pairs of non-empty subsets."""
    subsets = list(range(1, 1 << n_records))
    total = 0
    diff1 = 0
    for a, b in combinations(subsets, 2):
        total += 1
        if bin(a ^ b).count("1") == 1:
            diff1 += 1
    return Fraction(diff1, total), total, diff1


# ---------- collusion / multiple compromised identities ----------
def collusion_union_census(n_records, subset_size, n_principals):
    """All tuples of ``n_principals`` record-subsets of size ``subset_size``;
    distribution and mean of the union size (what colluding or separately
    compromised identities reach together)."""
    subsets = []
    for s in combinations(range(n_records), subset_size):
        mask = 0
        for i in s:
            mask |= 1 << i
        subsets.append(mask)
    dist = {}
    total_union = 0
    count = 0
    for assign in product(subsets, repeat=n_principals):
        union = 0
        for m in assign:
            union |= m
        u = bin(union).count("1")
        dist[u] = dist.get(u, 0) + 1
        total_union += u
        count += 1
    return dist, Fraction(total_union, count)


# ---------- semantic exposure radius ----------
def ball_sizes(n_nodes, edges, radius):
    """For each node, size of its radius-``radius`` ball in the entity graph."""
    adj = {i: set() for i in range(n_nodes)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    sizes = []
    for src in range(n_nodes):
        seen = {src}
        frontier = {src}
        for _ in range(radius):
            nxt = set()
            for u in frontier:
                nxt |= adj[u]
            frontier = nxt - seen
            seen |= frontier
        sizes.append(len(seen))
    return sizes


def graph_edges(kind, n):
    if kind == "path":
        return [(i, i + 1) for i in range(n - 1)]
    if kind == "cycle":
        return [(i, (i + 1) % n) for i in range(n)]
    if kind == "star":
        return [(0, i) for i in range(1, n)]
    if kind == "complete":
        return list(combinations(range(n), 2))
    raise ValueError(kind)


# ---------- authorisation errors & capture-now value ----------
def false_accept_probability(eps, requests):
    """P(at least one false accept in ``requests``) at per-request rate eps."""
    return 1 - (1 - eps) ** requests


def captured_value_fraction(years, half_life_years):
    """Fraction of value left in captured data after ``years`` if its
    sensitivity halves every ``half_life_years`` (exact for integer ratio)."""
    ratio = Fraction(years, half_life_years)
    if ratio.denominator != 1:
        raise ValueError("exact only for integer half-life ratio")
    return Fraction(1, 2) ** int(ratio)


def isolating_pairs(n_records):
    """Unordered pairs of non-empty aggregate subsets differing in exactly
    one record (differencing isolates that record).  Per record there are
    2^(n-1) subset pairs with symmetric difference {record}, minus the
    pair involving the empty set."""
    return n_records * (2 ** (n_records - 1) - 1)


def mean_hidden_candidates(a_values, b_values):
    """Mean, over all relations with every a present, of the average number
    of hidden B candidates per released A value."""
    cells = [(a, b) for a in range(a_values) for b in range(b_values)]
    total = Fraction(0)
    count = 0
    for mask in range(1 << len(cells)):
        rows = {}
        for i, (a, b) in enumerate(cells):
            if mask >> i & 1:
                rows.setdefault(a, set()).add(b)
        if len(rows) < a_values:
            continue
        total += Fraction(sum(len(v) for v in rows.values()), a_values)
        count += 1
    return total / count


def purpose_guess_success(n_purposes, attempts):
    """Attacker must name the assigned purpose; distinct guesses."""
    return Fraction(min(attempts, n_purposes), n_purposes)
