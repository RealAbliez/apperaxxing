"""Tests for :mod:`netprox` -- synthetic graphs only, no external data.

The suite has four layers:

1. *Exactness* -- the two published values from the reference implementation's
   toy network, hand-computed values on a path graph, and a cross-check of the
   vectorised implementation against a naive per-pair ``networkx`` oracle.
2. *Disconnected components* -- each unreachable-pair policy.
3. *Binning and sampling* -- the degree-matched reference model's machinery.
4. *Null behaviour* -- the load-bearing tests: a set planted adjacent to ``T``
   must score significantly negative ``z``, and a degree-matched random set
   must score ``z`` near zero.
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))

import netprox  # noqa: E402

METRICS = ("closest", "shortest", "kernel", "centre")

# Published values from the reference implementation's README
# (emreg00/toolbox, "Proximity calculation"): proximity from (A, C) to
# (B, D, E) on the toy network below.
REFERENCE_TOY_CLOSEST = 1.0
REFERENCE_TOY_SHORTEST = 1.3333333333333335

TOY_EDGES = [
    ("A", "B"), ("A", "C"), ("A", "D"), ("A", "E"), ("A", "F"),
    ("A", "G"), ("A", "H"), ("B", "C"), ("B", "D"), ("B", "I"),
    ("B", "J"), ("C", "K"), ("D", "E"), ("D", "I"), ("E", "F"),
]


# --------------------------------------------------------------------------- #
# Naive oracle: per-pair networkx shortest paths, straight from the formulas
# --------------------------------------------------------------------------- #


def _naive_distance_matrix(g: nx.Graph, S, T) -> np.ndarray:
    lengths = {s: nx.single_source_shortest_path_length(g, s) for s in S}
    return np.array(
        [[lengths[s].get(t, math.inf) for t in T] for s in S], dtype=float
    )


def naive_closest(g, S, T):
    return float(np.mean(_naive_distance_matrix(g, S, T).min(axis=1)))


def naive_shortest(g, S, T):
    return float(np.mean(_naive_distance_matrix(g, S, T).mean(axis=1)))


def naive_kernel(g, S, T):
    D = _naive_distance_matrix(g, S, T)
    return float(
        np.mean(
            [
                -math.log(sum(math.exp(-(d + 1)) for d in row) / len(row))
                for row in D
            ]
        )
    )


def naive_centre(g, S, T):
    within = _naive_distance_matrix(g, T, T)
    totals = within.sum(axis=1)
    centres = [t for t, total in zip(T, totals) if total == totals.min()]
    D = _naive_distance_matrix(g, S, centres)
    return float(np.mean(D.mean(axis=1)))


NAIVE = {
    "closest": naive_closest,
    "shortest": naive_shortest,
    "kernel": naive_kernel,
    "centre": naive_centre,
}


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="module")
def toy_graph() -> nx.Graph:
    g = nx.Graph()
    g.add_edges_from(TOY_EDGES)
    return g


@pytest.fixture(scope="module")
def er_graph() -> netprox.ProximityGraph:
    """Erdos-Renyi, deliberately sparse enough to be disconnected."""
    g = nx.erdos_renyi_graph(1200, 0.006, seed=3)
    assert nx.number_connected_components(g) > 1, "fixture should be fragmented"
    return netprox.ProximityGraph.from_networkx(g).largest_component()


@pytest.fixture(scope="module")
def ba_graph() -> netprox.ProximityGraph:
    g = nx.barabasi_albert_graph(1200, 3, seed=3)
    return netprox.ProximityGraph.from_networkx(g)


def _build_planted(
    seed: int = 0,
    n_background: int = 2000,
    m: int = 2,
    n_module: int = 40,
    k_internal: int = 6,
    n_target: int = 12,
    n_source: int = 6,
    links_per_source: int = 3,
):
    """Scale-free background + a planted dense module + a planted ``S``->``T``.

    ``T`` is a scattered set of low-degree background nodes, and each node of
    ``S`` is wired to ``links_per_source`` distinct members of ``T`` while
    staying low-degree itself -- so ``S`` is proximal by construction but
    *not* by virtue of being hubs, which is exactly what the degree-preserving
    null model is supposed to control for.

    ``T`` is kept scattered on purpose.  A ``T`` that is itself a tight
    community makes even a random ``S`` score a positive ``z``, because the
    null model preserves degrees but not the cohesion of ``T``: a scattered
    ``T'`` of the same degrees covers more of the graph, so it sits closer to
    everything.  See ``test_planted_dense_module_is_detected``.
    """
    g = nx.barabasi_albert_graph(n_background, m, seed=seed)
    rng = random.Random(seed)

    module = [f"M{i}" for i in range(n_module)]
    g.add_nodes_from(module)
    for u in module:
        for v in rng.sample([x for x in module if x != u], k_internal):
            g.add_edge(u, v)
    for u in rng.sample(module, 3):
        g.add_edge(u, rng.randrange(n_background))

    low_degree = [n for n in range(n_background) if 2 <= g.degree(n) <= 4]
    targets = rng.sample(low_degree, n_target)

    sources = [f"S{i}" for i in range(n_source)]
    for u in sources:
        for t in rng.sample(targets, links_per_source):
            g.add_edge(u, t)

    return g, module, targets, sources


@pytest.fixture(scope="module")
def planted():
    g, module, targets, sources = _build_planted()
    pg = netprox.ProximityGraph.from_networkx(g)
    assert nx.number_connected_components(g) == 1
    bins = netprox.degree_bins(pg, n_bins=20, min_bin_size=100)
    return pg, module, targets, sources, bins


def _random_matched_z(pg, bins, S, T, metric, *, reps, n_samples, rng_seed):
    """z-scores of ``reps`` degree-matched random stand-ins for ``S``."""
    rng = np.random.default_rng(rng_seed)
    s_idx = pg.index_of(S)
    out = []
    for rep in range(reps):
        replacement = [
            pg.nodes[i] for i in netprox.sample_degree_matched(bins, s_idx, rng)
        ]
        out.append(
            netprox.proximity(
                pg,
                replacement,
                T,
                metric=metric,
                n_samples=n_samples,
                seed=9_000 + rep,
                bins=bins,
            ).z
        )
    return np.array(out)


# --------------------------------------------------------------------------- #
# 1. Exactness
# --------------------------------------------------------------------------- #


def test_toy_closest_matches_reference_implementation(toy_graph):
    assert netprox.closest(toy_graph, ["A", "C"], ["B", "D", "E"]) == pytest.approx(
        REFERENCE_TOY_CLOSEST
    )


def test_toy_shortest_matches_reference_implementation(toy_graph):
    assert netprox.shortest(toy_graph, ["A", "C"], ["B", "D", "E"]) == pytest.approx(
        REFERENCE_TOY_SHORTEST
    )


def test_toy_centre_and_kernel_are_hand_computable(toy_graph):
    # Within T = {B, D, E}: d(B,D)=1, d(B,E)=2, d(D,E)=1, so the summed
    # distances are B:3, D:2, E:3 and the unique centre is D.
    assert netprox.topological_centre(toy_graph, ["B", "D", "E"]) == ("D",)
    # d(A,D) = 1 and d(C,D) = 2.
    assert netprox.centre(toy_graph, ["A", "C"], ["B", "D", "E"]) == pytest.approx(1.5)
    # A is one step from each of B, D, E; C is 1, 2, 2 away.
    expected = 0.5 * (
        -math.log(math.exp(-2) * 3 / 3)
        + -math.log((math.exp(-2) + 2 * math.exp(-3)) / 3)
    )
    assert netprox.kernel(toy_graph, ["A", "C"], ["B", "D", "E"]) == pytest.approx(
        expected
    )


def test_path_graph_values_are_hand_computable():
    g = nx.path_graph(6)  # 0 - 1 - 2 - 3 - 4 - 5
    S, T = [0, 1], [4, 5]
    # rows of d(s,t): (4,5) and (3,4)
    assert netprox.closest(g, S, T) == pytest.approx((4 + 3) / 2)
    assert netprox.shortest(g, S, T) == pytest.approx((4.5 + 3.5) / 2)
    # Both members of T tie for the centre, so distances to both are averaged.
    assert set(netprox.topological_centre(g, T)) == {4, 5}
    assert netprox.centre(g, S, T) == pytest.approx((4.5 + 3.5) / 2)


@pytest.mark.parametrize("metric", METRICS)
def test_matches_naive_oracle_on_random_graphs(metric):
    """The vectorised implementation must equal a per-pair networkx oracle."""
    rng = random.Random(17)
    for graph in (
        nx.erdos_renyi_graph(200, 0.03, seed=5),
        nx.barabasi_albert_graph(200, 2, seed=5),
        _build_planted(seed=1, n_background=200, n_module=12, n_target=6)[0],
    ):
        graph = graph.subgraph(
            max(nx.connected_components(graph), key=len)
        ).copy()
        nodes = list(graph.nodes())
        S = rng.sample(nodes, 7)
        T = rng.sample(nodes, 11)
        assert netprox.distance(graph, S, T, metric=metric) == pytest.approx(
            NAIVE[metric](graph, sorted(set(S), key=str), sorted(set(T), key=str)),
            rel=1e-9,
            abs=1e-9,
        )


def test_closest_is_zero_when_S_is_contained_in_T(ba_graph):
    S = list(ba_graph.nodes[:5])
    T = list(ba_graph.nodes[:40])
    assert netprox.closest(ba_graph, S, T) == 0.0
    # The kernel's +1 offset keeps a coincident set strictly positive.
    assert netprox.kernel(ba_graph, S, T) > 0.0


def test_measures_are_not_symmetric(toy_graph):
    # min over {B, K} from A is 1; averaging d(B,A)=1 and d(K,A)=2 gives 1.5.
    assert netprox.closest(toy_graph, ["A"], ["B", "K"]) == pytest.approx(1.0)
    assert netprox.closest(toy_graph, ["B", "K"], ["A"]) == pytest.approx(1.5)


def test_duplicate_nodes_are_collapsed(toy_graph):
    assert netprox.closest(toy_graph, ["A", "A", "C"], ["B", "B", "D", "E"]) == (
        pytest.approx(netprox.closest(toy_graph, ["A", "C"], ["B", "D", "E"]))
    )


# --------------------------------------------------------------------------- #
# 1b. Shortest-path plumbing: caching, traversal direction, input formats
# --------------------------------------------------------------------------- #


def test_pair_distances_match_networkx(er_graph):
    S = list(er_graph.nodes[:6])
    T = list(er_graph.nodes[50:70])
    got = er_graph.pair_distances(S, T)
    g = nx.Graph()
    g.add_nodes_from(er_graph.nodes)
    adj = er_graph.adjacency.tocoo()
    g.add_edges_from(zip(adj.row.tolist(), adj.col.tolist()))
    expected = _naive_distance_matrix(g, sorted(S), sorted(T))
    np.testing.assert_allclose(got, expected)


def test_traversal_from_either_side_agrees(ba_graph):
    """BFS runs from the smaller set; the result must not depend on which."""
    S = list(ba_graph.nodes[:4])
    T = list(ba_graph.nodes[100:140])
    np.testing.assert_allclose(
        ba_graph.pair_distances(S, T), ba_graph.pair_distances(T, S).T
    )


def test_multi_source_fast_path_equals_pairwise_minimum(ba_graph):
    """``closest`` uses one multi-source traversal; it must match the matrix."""
    S = list(ba_graph.nodes[:25])
    T = list(ba_graph.nodes[300:320])
    s_idx, t_idx = ba_graph.index_of(S), ba_graph.index_of(T)
    np.testing.assert_allclose(
        ba_graph.multi_source_distances(t_idx)[s_idx],
        ba_graph.pair_distances_by_index(s_idx, t_idx).min(axis=1),
    )


@pytest.mark.parametrize("max_cached_sources", [0, 1, 3, 4096])
def test_cache_size_does_not_change_results(max_cached_sources):
    """Cache eviction must never corrupt a result (regression test)."""
    g = nx.barabasi_albert_graph(300, 2, seed=8)
    pg = netprox.ProximityGraph.from_networkx(g, max_cached_sources=max_cached_sources)
    S, T = list(range(5)), list(range(100, 130))
    for metric in METRICS:
        assert netprox.distance(pg, S, T, metric=metric) == pytest.approx(
            NAIVE[metric](g, sorted(S), sorted(T))
        )


def test_adjacency_matrix_input_matches_graph_input():
    g = nx.barabasi_albert_graph(120, 2, seed=2)
    nodes = list(g.nodes())
    matrix = nx.to_scipy_sparse_array(g, nodelist=nodes)
    from_graph = netprox.ProximityGraph.from_networkx(g)
    from_matrix = netprox.ProximityGraph(matrix, nodes=nodes)
    assert from_matrix.n_edges == from_graph.n_edges == g.number_of_edges()
    np.testing.assert_array_equal(from_matrix.degrees, from_graph.degrees)
    assert netprox.closest(from_matrix, nodes[:4], nodes[20:40]) == pytest.approx(
        netprox.closest(from_graph, nodes[:4], nodes[20:40])
    )


def test_self_loops_are_ignored():
    g = nx.path_graph(5)
    g.add_edge(2, 2)
    pg = netprox.ProximityGraph.from_networkx(g)
    assert pg.n_edges == 4
    assert netprox.closest(pg, [0], [4]) == pytest.approx(4.0)


# --------------------------------------------------------------------------- #
# 2. Disconnected components
# --------------------------------------------------------------------------- #


@pytest.fixture
def split_graph() -> nx.Graph:
    """Two components: a path 0-1-2-3 and an isolated edge 10-11."""
    g = nx.path_graph(4)
    g.add_edge(10, 11)
    return g


def test_lcc_policy_drops_nodes_outside_the_component(split_graph):
    # T = {3, 11}: node 11 is unreachable and is dropped, leaving T = {3}.
    assert netprox.closest(split_graph, [0], [3, 11], unreachable="lcc") == (
        pytest.approx(3.0)
    )


def test_lcc_policy_raises_when_a_set_is_emptied(split_graph):
    with pytest.raises(ValueError, match="largest connected component"):
        netprox.closest(split_graph, [10, 11], [0, 1], unreachable="lcc")


def test_skip_policy_ignores_unreachable_pairs(split_graph):
    # S = {0, 10}: node 10 reaches nothing in T and is dropped from the mean;
    # node 0 is 3 steps from node 3.
    assert netprox.closest(split_graph, [0, 10], [3], unreachable="skip") == (
        pytest.approx(3.0)
    )
    # Within a source, unreachable targets are skipped rather than the source.
    assert netprox.shortest(split_graph, [0], [1, 11], unreachable="skip") == (
        pytest.approx(1.0)
    )


def test_skip_policy_raises_when_nothing_is_reachable(split_graph):
    with pytest.raises(ValueError, match="no node of S"):
        netprox.closest(split_graph, [0], [10, 11], unreachable="skip")


def test_penalty_policy_substitutes_a_finite_constant(split_graph):
    got = netprox.closest(split_graph, [0, 10], [3], unreachable="penalty", penalty=50)
    assert got == pytest.approx((3.0 + 50.0) / 2)
    # The default penalty is the node count, not an arbitrary 999999.
    default = netprox.closest(split_graph, [0, 10], [3], unreachable="penalty")
    assert default == pytest.approx((3.0 + 6.0) / 2)


def test_penalty_policy_rejects_nonsense_values(split_graph):
    with pytest.raises(ValueError, match="finite"):
        netprox.closest(
            split_graph, [0], [3], unreachable="penalty", penalty=float("inf")
        )


def test_raise_policy_rejects_split_sets(split_graph):
    with pytest.raises(ValueError, match="connected components"):
        netprox.closest(split_graph, [0], [3, 11], unreachable="raise")
    # ... but accepts sets inside one component.
    assert netprox.closest(split_graph, [0], [3], unreachable="raise") == (
        pytest.approx(3.0)
    )


def test_kernel_treats_an_unreachable_target_as_a_zero_contribution(split_graph):
    """exp(-inf) = 0 is the natural limit, so an unreachable target just
    dilutes the inner average rather than poisoning it."""
    got = netprox.kernel(split_graph, [0], [1, 11], unreachable="skip")
    expected = -math.log(math.exp(-2) / 2)
    assert got == pytest.approx(expected)


def test_centre_under_skip_prefers_a_well_connected_candidate(split_graph):
    """Without the reachability tie-break, node 10 or 11 would win the centre
    of T with a summed finite distance of 1 against the path's 3."""
    # Nodes 1 and 2 tie on the path (summed distance 4 each) and both are
    # returned; nodes 10 and 11 reach only each other and are ranked last.
    assert set(
        netprox.topological_centre(
            split_graph, [0, 1, 2, 3, 10, 11], unreachable="skip"
        )
    ) == {1, 2}


def test_unknown_policy_is_rejected(toy_graph):
    with pytest.raises(ValueError, match="unreachable must be one of"):
        netprox.closest(toy_graph, ["A"], ["B"], unreachable="nearest")


# --------------------------------------------------------------------------- #
# 3. Degree binning and matched sampling
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("strategy", ["log", "min_size"])
def test_degree_bins_partition_the_nodes(ba_graph, strategy):
    bins = netprox.degree_bins(ba_graph, strategy=strategy, min_bin_size=100)
    covered = np.concatenate(bins.members)
    assert covered.size == ba_graph.n_nodes
    np.testing.assert_array_equal(np.sort(covered), np.arange(ba_graph.n_nodes))
    for b, members in enumerate(bins.members):
        np.testing.assert_array_equal(bins.bin_of_node[members], b)


@pytest.mark.parametrize("strategy", ["log", "min_size"])
@pytest.mark.parametrize("min_bin_size", [25, 100, 250])
def test_degree_bins_respect_the_minimum_size(ba_graph, strategy, min_bin_size):
    bins = netprox.degree_bins(
        ba_graph, strategy=strategy, min_bin_size=min_bin_size
    )
    assert bins.smallest_bin >= min_bin_size


def test_degree_bins_are_ordered_by_degree(ba_graph):
    bins = netprox.degree_bins(ba_graph, strategy="log", min_bin_size=100)
    assert list(bins.low) == sorted(bins.low)
    assert all(lo <= hi for lo, hi in zip(bins.low, bins.high))
    # Log spacing should give the hub tail a far wider degree range than the
    # low-degree head.
    assert bins.high[-1] - bins.low[-1] > bins.high[0] - bins.low[0]


def test_degree_bins_handle_a_regular_graph():
    bins = netprox.degree_bins(nx.cycle_graph(50), min_bin_size=10)
    assert bins.n_bins == 1
    assert bins.members[0].size == 50


def test_sample_degree_matched_preserves_the_bin_profile(ba_graph):
    bins = netprox.degree_bins(ba_graph, min_bin_size=100)
    rng = np.random.default_rng(0)
    s_idx = ba_graph.index_of(
        [ba_graph.nodes[i] for i in np.argsort(ba_graph.degrees)[-8:]]
    )
    original = np.bincount(bins.bin_of_node[s_idx], minlength=bins.n_bins)
    for _ in range(25):
        drawn = netprox.sample_degree_matched(bins, s_idx, rng)
        assert drawn.size == s_idx.size
        np.testing.assert_array_equal(
            np.bincount(bins.bin_of_node[drawn], minlength=bins.n_bins), original
        )


def test_bins_built_from_another_graph_are_rejected(ba_graph, er_graph):
    bins = netprox.degree_bins(er_graph, min_bin_size=100)
    with pytest.raises(ValueError, match="build the bins from the same graph"):
        netprox.proximity(
            ba_graph,
            list(ba_graph.nodes[:3]),
            list(ba_graph.nodes[10:20]),
            n_samples=10,
            bins=bins,
        )


# --------------------------------------------------------------------------- #
# 4. Null behaviour -- the load-bearing tests
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("metric", METRICS)
def test_planted_adjacent_set_is_significantly_proximal(planted, metric):
    """A set wired adjacent to T must score a strongly negative z.

    S is deliberately low-degree, so the degree-preserving null gives it
    low-degree stand-ins: the signal cannot come from S being hubs.
    """
    pg, _, targets, sources, bins = planted
    result = netprox.proximity(
        pg, sources, targets, metric=metric, n_samples=300, seed=11, bins=bins
    )
    assert result.z < -3.0, f"{metric}: z={result.z:.2f}, expected strongly negative"
    assert result.p_value <= 0.01
    assert result.d < result.mu


@pytest.mark.parametrize("metric", METRICS)
def test_degree_matched_random_set_is_not_proximal(planted, metric):
    """The counterpart: random stand-ins for S must centre on z = 0.

    A single draw is N(0, 1)-ish, so the assertion is on the mean of several
    draws plus a cap on outliers -- a metric that cannot separate this case
    from the planted one above is broken.
    """
    pg, _, targets, sources, bins = planted
    z = _random_matched_z(
        pg, bins, sources, targets, metric, reps=12, n_samples=300, rng_seed=5
    )
    assert abs(z.mean()) < 1.25, f"{metric}: mean z={z.mean():.2f} over {z.size} draws"
    assert np.abs(z).max() < 3.0, f"{metric}: outlier z={z[np.argmax(abs(z))]:.2f}"


@pytest.mark.parametrize("metric", METRICS)
def test_planted_and_random_sets_are_well_separated(planted, metric):
    pg, _, targets, sources, bins = planted
    planted_z = netprox.proximity(
        pg, sources, targets, metric=metric, n_samples=300, seed=11, bins=bins
    ).z
    random_z = _random_matched_z(
        pg, bins, sources, targets, metric, reps=8, n_samples=300, rng_seed=23
    )
    assert planted_z < random_z.min() - 2.0


@pytest.mark.parametrize("metric", METRICS)
def test_null_is_calibrated_on_erdos_renyi(er_graph, metric):
    rng = np.random.default_rng(1)
    bins = netprox.degree_bins(er_graph, min_bin_size=100)
    T = [er_graph.nodes[i] for i in rng.choice(er_graph.n_nodes, 20, replace=False)]
    S = [er_graph.nodes[i] for i in rng.choice(er_graph.n_nodes, 5, replace=False)]
    z = _random_matched_z(
        er_graph, bins, S, T, metric, reps=12, n_samples=250, rng_seed=41
    )
    assert abs(z.mean()) < 1.0, f"{metric}: mean z={z.mean():.2f}"
    assert np.abs(z).max() < 3.0


@pytest.mark.parametrize("metric", METRICS)
def test_null_is_calibrated_on_barabasi_albert(ba_graph, metric):
    rng = np.random.default_rng(1)
    bins = netprox.degree_bins(ba_graph, min_bin_size=100)
    T = [ba_graph.nodes[i] for i in rng.choice(ba_graph.n_nodes, 20, replace=False)]
    S = [ba_graph.nodes[i] for i in rng.choice(ba_graph.n_nodes, 5, replace=False)]
    z = _random_matched_z(
        ba_graph, bins, S, T, metric, reps=12, n_samples=250, rng_seed=41
    )
    assert abs(z.mean()) < 1.0, f"{metric}: mean z={z.mean():.2f}"
    assert np.abs(z).max() < 3.0


@pytest.mark.parametrize("metric", METRICS)
def test_planted_dense_module_is_detected(planted, metric):
    """A set inside the planted dense module is proximal to a T inside it.

    Documented caveat: the degree-preserving null does not preserve how
    *cohesive* T is, and a tight community covers less of the graph than a
    degree-matched scattered set does.  So with a community as T the whole z
    scale shifts upward and random stand-ins land well above zero -- the
    assertion here is therefore on the separation between the module-internal
    set and random stand-ins, plus a negative sign, not on a calibrated z.
    """
    pg, module, _, _, bins = planted
    T, S = module[:15], module[20:25]
    planted_z = netprox.proximity(
        pg, S, T, metric=metric, n_samples=300, seed=11, bins=bins
    ).z
    random_z = _random_matched_z(
        pg, bins, S, T, metric, reps=8, n_samples=300, rng_seed=5
    )
    assert planted_z < 0.0
    assert planted_z < random_z.mean() - 3.0


# --------------------------------------------------------------------------- #
# 5. Result plumbing and input validation
# --------------------------------------------------------------------------- #


def test_proximity_is_reproducible_with_a_seed(planted):
    pg, _, targets, sources, bins = planted
    kwargs = dict(metric="closest", n_samples=120, bins=bins)
    first = netprox.proximity(pg, sources, targets, seed=99, **kwargs)
    again = netprox.proximity(pg, sources, targets, seed=99, **kwargs)
    other = netprox.proximity(pg, sources, targets, seed=100, **kwargs)
    np.testing.assert_array_equal(first.null, again.null)
    assert first.z == again.z
    assert not np.array_equal(first.null, other.null)


def test_p_value_is_bounded_and_consistent_with_the_null(planted):
    pg, _, targets, sources, bins = planted
    result = netprox.proximity(
        pg, sources, targets, n_samples=200, seed=3, bins=bins
    )
    assert 1 / 201 <= result.p_value <= 1.0
    expected = (1 + np.count_nonzero(result.null <= result.d)) / (1 + result.null.size)
    assert result.p_value == pytest.approx(expected)
    assert result.z == pytest.approx((result.d - result.mu) / result.sigma)
    assert result.null.size == result.n_samples == 200


def test_result_reports_nodes_dropped_by_the_policy(split_graph):
    result = netprox.proximity(
        split_graph, [0, 1], [2, 3, 11], n_samples=10, seed=0, min_bin_size=2, n_bins=3
    )
    assert result.n_source == 2
    assert result.n_target == 2  # node 11 is outside the largest component
    assert result.n_dropped_target == 1
    assert result.n_dropped_source == 0


def test_zero_variance_null_yields_zero_z():
    """In a star the hub is alone in its degree bin and every leaf is one step
    away, so every reference sample returns the same distance."""
    g = nx.star_graph(10)  # hub 0, leaves 1..10
    result = netprox.proximity(
        g, [0], [1], n_samples=20, seed=0, min_bin_size=1, n_bins=2
    )
    assert result.d == 1.0
    assert result.sigma == 0.0
    assert result.z == 0.0


@pytest.mark.parametrize(
    "kwargs, match",
    [
        (dict(metric="nearest"), "unknown metric"),
        (dict(n_samples=1), "n_samples must be"),
    ],
)
def test_proximity_rejects_bad_arguments(toy_graph, kwargs, match):
    with pytest.raises(ValueError, match=match):
        netprox.proximity(
            toy_graph, ["A"], ["B"], min_bin_size=2, n_bins=2, **kwargs
        )


def test_empty_sets_are_rejected(toy_graph):
    with pytest.raises(ValueError, match="non-empty"):
        netprox.closest(toy_graph, [], ["B"], unreachable="skip")


def test_unknown_nodes_are_reported(toy_graph):
    with pytest.raises(KeyError, match="ZZZ"):
        netprox.closest(toy_graph, ["ZZZ"], ["B"])


def test_metric_dispatch_covers_both_spellings(toy_graph):
    assert netprox.distance(
        toy_graph, ["A", "C"], ["B", "D", "E"], metric="center"
    ) == pytest.approx(
        netprox.distance(toy_graph, ["A", "C"], ["B", "D", "E"], metric="centre")
    )
    assert set(netprox.METRICS) == {
        "closest",
        "shortest",
        "kernel",
        "centre",
        "center",
    }
