"""Network-based set-to-set proximity metrics on undirected, unweighted graphs.

This module implements the four distance measures and the degree-preserving
reference (null) model of

    Guney E, Menche J, Vidal M, Barabasi A-L.
    "Network-based in silico drug efficacy screening."
    Nature Communications 7:10331 (2016).  doi:10.1038/ncomms10331

Orientation of the two node sets
--------------------------------
Every measure here is a distance *from* ``S`` *to* ``T``:

* the outer average always runs over the members of ``S``;
* the inner aggregation (min / mean / kernel / centre) always runs over ``T``.

The measures are therefore **not symmetric**: ``closest(G, S, T)`` generally
differs from ``closest(G, T, S)``.

Note on naming vs. the paper: the paper's Methods section names ``S`` the set
of disease proteins and ``T`` the set of drug targets, and averages its outer
sum over ``T`` while taking the min / centre over ``S`` -- i.e. the paper's
symbols are the mirror image of the ones used here.  The convention in this
module matches the authors' own reference implementation
(``emreg00/toolbox``: ``calculate_proximity(network, nodes_from, nodes_to)``,
which averages over ``nodes_from``).  To reproduce a paper number for a
drug/disease pair, call ``closest(G, S=drug_targets, T=disease_proteins)``.

Assumptions
-----------
* The graph is undirected and unweighted; every edge has length 1.
* Distances are shortest-path lengths in the **whole** graph, never in the
  subgraph induced by ``S`` or ``T``.  This includes the distances used to
  locate the topological centre of ``T``.
* ``S`` and ``T`` are treated as sets: duplicates are collapsed, order is
  irrelevant, and the sets may overlap (``d(x, x) = 0``).
* Self-loops are discarded; parallel edges are collapsed.

No module-level mutable state exists.  Shortest-path rows are memoised on the
``ProximityGraph`` instance that produced them, and all randomness flows
through an explicitly seeded ``numpy.random.Generator``.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, Literal, Mapping, Sequence, Tuple

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra, shortest_path
from scipy.special import logsumexp

__all__ = [
    "ProximityGraph",
    "DegreeBins",
    "ProximityResult",
    "UNREACHABLE_POLICIES",
    "METRICS",
    "closest",
    "shortest",
    "centre",
    "center",
    "kernel",
    "distance",
    "topological_centre",
    "degree_bins",
    "sample_degree_matched",
    "proximity",
]

Unreachable = Literal["lcc", "skip", "penalty", "raise"]

#: Accepted values for the ``unreachable`` parameter.  See :func:`distance`.
UNREACHABLE_POLICIES: Tuple[str, ...] = ("lcc", "skip", "penalty", "raise")

# Rows of the shortest-path matrix are cached as float32: 4 bytes * n_nodes per
# source node.  This bounds one batched csgraph call to roughly 64 MB.
_BYTES_PER_BATCH = 64 * 1024 * 1024


# --------------------------------------------------------------------------- #
# Graph container
# --------------------------------------------------------------------------- #


class ProximityGraph:
    """An undirected, unweighted graph in CSR form with a shortest-path cache.

    The container exists so that a single BFS/Dijkstra row (the distances from
    one node to every other node) is computed at most once per instance, which
    is what makes a 1000-sample null model affordable: degree-matched sampling
    draws repeatedly from the same degree bins, so the same source nodes recur
    many times across samples.

    Parameters
    ----------
    graph:
        Either a ``networkx``-style graph (anything exposing ``nodes()`` and
        ``edges()``) or a square scipy sparse adjacency matrix.  ``networkx``
        is never imported; the object is duck-typed.
    nodes:
        Node labels, required only when ``graph`` is an adjacency matrix.
        Defaults to ``range(n)``.
    max_cached_sources:
        Upper bound on the number of cached shortest-path rows (FIFO
        eviction).  Memory cost is ``4 * n_nodes`` bytes per row.  Set to 0 to
        disable caching.

    Notes
    -----
    The instance is logically immutable apart from the cache; metrics never
    mutate the graph.  The cache makes instances non-thread-safe.
    """

    __slots__ = (
        "_nodes",
        "_index",
        "_adjacency",
        "_degrees",
        "_cache",
        "_cache_order",
        "_max_cached_sources",
        "_batch_size",
        "_components",
    )

    def __init__(
        self,
        graph: Any,
        nodes: Sequence[Any] | None = None,
        *,
        max_cached_sources: int = 1024,
    ) -> None:
        if hasattr(graph, "edges") and callable(getattr(graph, "edges")):
            node_list = list(graph.nodes())
            index = {node: i for i, node in enumerate(node_list)}
            rows, cols = [], []
            for u, v in graph.edges():
                i, j = index[u], index[v]
                if i == j:  # self-loops do not affect shortest paths
                    continue
                rows.append(i)
                cols.append(j)
            n = len(node_list)
            adjacency = coo_matrix(
                (np.ones(len(rows), dtype=np.int8), (rows, cols)), shape=(n, n)
            ).tocsr()
        else:
            given = coo_matrix(graph)
            if given.shape[0] != given.shape[1]:
                raise ValueError("adjacency matrix must be square")
            off_diagonal = given.row != given.col  # drop self-loops
            adjacency = coo_matrix(
                (
                    given.data[off_diagonal],
                    (given.row[off_diagonal], given.col[off_diagonal]),
                ),
                shape=given.shape,
            ).tocsr()
            adjacency.eliminate_zeros()
            n = adjacency.shape[0]
            node_list = list(nodes) if nodes is not None else list(range(n))
            if len(node_list) != n:
                raise ValueError(
                    f"got {len(node_list)} node labels for a {n}x{n} adjacency matrix"
                )
            index = {node: i for i, node in enumerate(node_list)}

        if len(index) != len(node_list):
            raise ValueError("node labels must be unique")

        # Symmetrise and binarise: shortest_path(directed=False) would do this
        # internally on every call, so pay for it once.
        adjacency = adjacency.maximum(adjacency.T).tocsr()
        adjacency.data = np.ones_like(adjacency.data, dtype=np.int8)
        adjacency.sort_indices()

        self._nodes: Tuple[Any, ...] = tuple(node_list)
        self._index: Dict[Any, int] = index
        self._adjacency: csr_matrix = adjacency
        self._degrees: np.ndarray = np.diff(adjacency.indptr).astype(np.int64)
        self._cache: Dict[int, np.ndarray] = {}
        self._cache_order: deque[int] = deque()
        self._max_cached_sources = max(0, int(max_cached_sources))
        self._batch_size = max(1, _BYTES_PER_BATCH // (8 * max(1, len(node_list))))
        self._components: Tuple[int, np.ndarray] | None = None

    # -- introspection ----------------------------------------------------- #

    @classmethod
    def from_networkx(cls, graph: Any, **kwargs: Any) -> "ProximityGraph":
        """Build from a ``networkx.Graph`` (or any object with the same API)."""
        return cls(graph, **kwargs)

    @property
    def nodes(self) -> Tuple[Any, ...]:
        """Node labels, in adjacency-matrix order."""
        return self._nodes

    @property
    def n_nodes(self) -> int:
        return len(self._nodes)

    @property
    def n_edges(self) -> int:
        return int(self._adjacency.nnz // 2)

    @property
    def adjacency(self) -> csr_matrix:
        """Symmetric, binary CSR adjacency matrix (do not mutate)."""
        return self._adjacency

    @property
    def degrees(self) -> np.ndarray:
        """Degree of every node, in adjacency-matrix order (read-only view)."""
        view = self._degrees.view()
        view.flags.writeable = False
        return view

    def index_of(self, nodes: Iterable[Any]) -> np.ndarray:
        """Map node labels to sorted, de-duplicated matrix indices.

        Raises
        ------
        KeyError
            If a label is not present in the graph.
        """
        try:
            idx = [self._index[node] for node in nodes]
        except KeyError as exc:  # pragma: no cover - message clarity only
            raise KeyError(f"node {exc.args[0]!r} is not in the graph") from None
        return np.unique(np.asarray(idx, dtype=np.int64))

    def component_labels(self) -> np.ndarray:
        """Connected-component label of every node (computed once, cached)."""
        if self._components is None:
            n, labels = connected_components(
                self._adjacency, directed=False, return_labels=True
            )
            self._components = (n, labels)
        return self._components[1]

    def largest_component(self) -> "ProximityGraph":
        """Return the subgraph induced by the largest connected component.

        Node labels are preserved; the cache is not carried over because node
        indices change.
        """
        labels = self.component_labels()
        if labels.size == 0:
            return self
        keep = np.flatnonzero(labels == np.argmax(np.bincount(labels)))
        if keep.size == self.n_nodes:
            return self
        sub = self._adjacency[keep][:, keep]
        return ProximityGraph(
            sub,
            nodes=[self._nodes[i] for i in keep],
            max_cached_sources=self._max_cached_sources,
        )

    # -- shortest paths ---------------------------------------------------- #

    def _rows(self, sources: Sequence[int]) -> np.ndarray:
        """Shortest-path rows for ``sources``, shape ``(len(sources), n_nodes)``.

        Unreachable entries are ``inf``.  Missing rows are computed with one
        batched :func:`scipy.sparse.csgraph.shortest_path` call per chunk
        (``method="D"``, ``unweighted=True``, i.e. a BFS per source) and then
        memoised.
        """
        sources = np.asarray(sources, dtype=np.int64)
        if sources.size == 0:
            return np.empty((0, self.n_nodes), dtype=np.float64)

        if self._max_cached_sources == 0:
            return shortest_path(
                self._adjacency,
                method="D",
                unweighted=True,
                directed=False,
                indices=sources,
            )

        # Hold every row this call needs in a local mapping: FIFO eviction may
        # drop a row from the shared cache while the call is still running
        # (notably when a single request is larger than the cache).
        unique = [int(i) for i in dict.fromkeys(sources.tolist())]
        local = {i: self._cache[i] for i in unique if i in self._cache}
        missing = [i for i in unique if i not in local]
        for start in range(0, len(missing), self._batch_size):
            chunk = missing[start : start + self._batch_size]
            block = shortest_path(
                self._adjacency,
                method="D",
                unweighted=True,
                directed=False,
                indices=chunk,
            )
            for i, row in zip(chunk, np.atleast_2d(block)):
                row = row.astype(np.float32)
                local[i] = row
                self._store(i, row)

        out = np.empty((sources.size, self.n_nodes), dtype=np.float64)
        for k, i in enumerate(sources.tolist()):
            out[k] = local[i]
        return out

    def _store(self, source: int, row: np.ndarray) -> None:
        self._cache[source] = row
        self._cache_order.append(source)
        while len(self._cache_order) > self._max_cached_sources:
            self._cache.pop(self._cache_order.popleft(), None)

    def pair_distances(self, S: Iterable[Any], T: Iterable[Any]) -> np.ndarray:
        """Matrix of ``d(s, t)`` for ``s`` in ``S`` (rows) and ``t`` in ``T``.

        Rows follow ``index_of(S)`` and columns ``index_of(T)`` (both sorted
        and de-duplicated).  Unreachable pairs are ``inf``.
        """
        return self.pair_distances_by_index(self.index_of(S), self.index_of(T))

    def pair_distances_by_index(
        self, s_idx: np.ndarray, t_idx: np.ndarray
    ) -> np.ndarray:
        """Index-based :meth:`pair_distances`.

        Traverses from whichever of the two sets is smaller and transposes if
        necessary -- the graph is undirected, so ``d(s, t) == d(t, s)``.
        """
        if t_idx.size < s_idx.size:
            return self._rows(t_idx)[:, s_idx].T
        return self._rows(s_idx)[:, t_idx]

    def multi_source_distances(self, sources: Sequence[int]) -> np.ndarray:
        """``min`` over ``sources`` of ``d(source, v)`` for every node ``v``.

        A single multi-source traversal, which is why ``closest`` costs one
        BFS per set pair instead of ``min(|S|, |T|)``.  Not cached: the result
        is keyed by the whole source set, which in a null model never repeats.
        """
        sources = np.asarray(sources, dtype=np.int64)
        if sources.size == 0:
            return np.full(self.n_nodes, np.inf)
        return dijkstra(
            self._adjacency,
            directed=False,
            unweighted=True,
            indices=sources,
            min_only=True,
        )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return (
            f"ProximityGraph(n_nodes={self.n_nodes}, n_edges={self.n_edges}, "
            f"cached_rows={len(self._cache)})"
        )


def _as_graph(graph: Any) -> ProximityGraph:
    return graph if isinstance(graph, ProximityGraph) else ProximityGraph(graph)


# --------------------------------------------------------------------------- #
# Unreachable-pair handling
# --------------------------------------------------------------------------- #


def _prepare(
    graph: Any,
    S: Iterable[Any],
    T: Iterable[Any],
    unreachable: str,
) -> Tuple[ProximityGraph, np.ndarray, np.ndarray]:
    """Resolve ``(graph, S, T)`` into a graph plus index arrays, per policy."""
    if unreachable not in UNREACHABLE_POLICIES:
        raise ValueError(
            f"unreachable must be one of {UNREACHABLE_POLICIES}, got {unreachable!r}"
        )
    pg = _as_graph(graph)

    if unreachable == "lcc":
        # Validate the labels against the full graph first, so that a typo is
        # reported as an unknown node rather than silently filtered out as
        # "outside the largest component".
        pg.index_of(S)
        pg.index_of(T)
        pg = pg.largest_component()
        keep = set(pg.nodes)
        s_nodes = [n for n in dict.fromkeys(S) if n in keep]
        t_nodes = [n for n in dict.fromkeys(T) if n in keep]
        if not s_nodes or not t_nodes:
            raise ValueError(
                "unreachable='lcc' left one of the node sets empty "
                f"(|S|={len(s_nodes)}, |T|={len(t_nodes)}); the sets lie outside "
                "the largest connected component"
            )
        s_idx, t_idx = pg.index_of(s_nodes), pg.index_of(t_nodes)
    else:
        s_idx, t_idx = pg.index_of(S), pg.index_of(T)
        if s_idx.size == 0 or t_idx.size == 0:
            raise ValueError("S and T must both be non-empty")
        if unreachable == "raise":
            labels = pg.component_labels()
            present = np.unique(labels[np.concatenate([s_idx, t_idx])])
            if present.size > 1:
                raise ValueError(
                    "S and T span "
                    f"{present.size} connected components, so some pairs are "
                    "unreachable; pass unreachable='lcc', 'skip' or 'penalty'"
                )
    return pg, s_idx, t_idx


def _resolve_penalty(pg: ProximityGraph, penalty: float | None) -> float:
    if penalty is None:
        # Graph-scaled stand-in: strictly larger than any achievable finite
        # distance, but not so large that it swamps float arithmetic the way
        # the reference implementation's 999999 does.
        return float(pg.n_nodes)
    penalty = float(penalty)
    if not np.isfinite(penalty) or penalty < 0:
        raise ValueError(f"penalty must be a finite, non-negative number, got {penalty}")
    return penalty


def _mean_over_sources(values: np.ndarray, unreachable: str) -> float:
    """Average per-source values, dropping non-finite ones under ``skip``."""
    if unreachable == "skip":
        finite = values[np.isfinite(values)]
        if finite.size == 0:
            raise ValueError(
                "unreachable='skip': no node of S can reach any node of T, so the "
                "distance is undefined"
            )
        return float(finite.mean())
    return float(values.mean())


# --------------------------------------------------------------------------- #
# The four distance measures
# --------------------------------------------------------------------------- #


def _closest_by_index(
    pg: ProximityGraph,
    s_idx: np.ndarray,
    t_idx: np.ndarray,
    unreachable: str,
    penalty: float | None,
) -> float:
    per_source = pg.multi_source_distances(t_idx)[s_idx]
    if unreachable == "penalty":
        per_source = np.where(
            np.isfinite(per_source), per_source, _resolve_penalty(pg, penalty)
        )
    return _mean_over_sources(per_source, unreachable)


def _shortest_by_index(
    pg: ProximityGraph,
    s_idx: np.ndarray,
    t_idx: np.ndarray,
    unreachable: str,
    penalty: float | None,
) -> float:
    D = pg.pair_distances_by_index(s_idx, t_idx)
    if unreachable == "penalty":
        D = np.where(np.isfinite(D), D, _resolve_penalty(pg, penalty))
    if unreachable == "skip":
        per_source = _row_means_ignoring_inf(D)
    else:
        per_source = D.mean(axis=1)
    return _mean_over_sources(per_source, unreachable)


def _kernel_by_index(
    pg: ProximityGraph,
    s_idx: np.ndarray,
    t_idx: np.ndarray,
    unreachable: str,
    penalty: float | None,
) -> float:
    D = pg.pair_distances_by_index(s_idx, t_idx)
    if unreachable == "penalty":
        D = np.where(np.isfinite(D), D, _resolve_penalty(pg, penalty))
    with np.errstate(invalid="ignore"):
        per_source = np.log(D.shape[1]) - logsumexp(-(D + 1.0), axis=1)
    return _mean_over_sources(per_source, unreachable)


def _centre_by_index(
    pg: ProximityGraph,
    s_idx: np.ndarray,
    t_idx: np.ndarray,
    unreachable: str,
    penalty: float | None,
) -> float:
    centre_idx = _centre_indices(pg, t_idx, unreachable, penalty)
    D = pg.pair_distances_by_index(s_idx, centre_idx)
    if unreachable == "penalty":
        D = np.where(np.isfinite(D), D, _resolve_penalty(pg, penalty))
    per_source = _row_means_ignoring_inf(D) if unreachable == "skip" else D.mean(axis=1)
    return _mean_over_sources(per_source, unreachable)


def _row_means_ignoring_inf(D: np.ndarray) -> np.ndarray:
    """Per-row mean over finite entries; ``inf`` for rows with none."""
    finite = np.isfinite(D)
    counts = finite.sum(axis=1)
    totals = np.where(finite, D, 0.0).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(counts > 0, totals / np.maximum(counts, 1), np.inf)


def closest(
    graph: Any,
    S: Iterable[Any],
    T: Iterable[Any],
    *,
    unreachable: Unreachable = "lcc",
    penalty: float | None = None,
) -> float:
    r"""Closest measure :math:`d_c`.

    .. math:: d_c(S, T) = \frac{1}{|S|} \sum_{s \in S} \min_{t \in T} d(s, t)

    The paper's main measure.  ``d_c == 0`` iff every node of ``S`` is also in
    ``T``.  Costs a single multi-source traversal.

    Parameters
    ----------
    graph:
        A ``networkx``-style graph, a sparse adjacency matrix, or a
        :class:`ProximityGraph` (reuse one to share the shortest-path cache).
    S, T:
        Node labels.  Averaged over ``S``; the minimum is over ``T``.
    unreachable:
        How to treat pairs with no connecting path -- see :func:`distance`.
    penalty:
        Finite stand-in distance, only for ``unreachable='penalty'``.
    """
    pg, s_idx, t_idx = _prepare(graph, S, T, unreachable)
    return _closest_by_index(pg, s_idx, t_idx, unreachable, penalty)


def shortest(
    graph: Any,
    S: Iterable[Any],
    T: Iterable[Any],
    *,
    unreachable: Unreachable = "lcc",
    penalty: float | None = None,
) -> float:
    r"""Shortest (average) measure :math:`d_s`.

    .. math::

        d_s(S, T) = \frac{1}{|S|} \sum_{s \in S}
                    \frac{1}{|T|} \sum_{t \in T} d(s, t)

    With complete reachability this is exactly the mean over all
    :math:`|S| \cdot |T|` pairs.  Under ``unreachable='skip'`` it is the mean
    of per-source means, each taken over that source's reachable targets, so
    sources keep equal weight regardless of how many targets they can reach
    (this matches the reference implementation's nesting).
    """
    pg, s_idx, t_idx = _prepare(graph, S, T, unreachable)
    return _shortest_by_index(pg, s_idx, t_idx, unreachable, penalty)


def kernel(
    graph: Any,
    S: Iterable[Any],
    T: Iterable[Any],
    *,
    unreachable: Unreachable = "lcc",
    penalty: float | None = None,
) -> float:
    r"""Kernel measure :math:`d_k`.

    .. math::

        d_k(S, T) = \frac{1}{|S|} \sum_{s \in S}
                    -\ln \left(
                        \frac{\sum_{t \in T} e^{-(d(s,t) + 1)}}{|T|}
                    \right)

    A soft minimum: nearby targets dominate the inner sum, so ``d_k`` sits
    between ``d_c`` and ``d_s`` and rewards having several close targets
    rather than just one.  The ``+1`` keeps ``d_k(S, S) > 0``.

    Evaluated with :func:`scipy.special.logsumexp`, so large distances
    contribute without underflowing.  An unreachable target contributes
    exactly zero to the inner sum, which is the natural limit of the formula;
    a source with no reachable target yields ``inf``.
    """
    pg, s_idx, t_idx = _prepare(graph, S, T, unreachable)
    return _kernel_by_index(pg, s_idx, t_idx, unreachable, penalty)


def topological_centre(
    graph: Any,
    T: Iterable[Any],
    *,
    unreachable: Unreachable = "lcc",
) -> Tuple[Any, ...]:
    r"""Nodes of ``T`` minimising the summed distance to the rest of ``T``.

    .. math:: \mathrm{centre}_T = \arg\min_{u \in T} \sum_{t \in T} d(u, t)

    Distances are measured in the whole graph, not in the subgraph induced by
    ``T``.  All tied minimisers are returned, matching the paper ("in case the
    centre is not unique, all the nodes are used to define the centre").

    Under ``unreachable='skip'`` candidates are ranked first by how many
    members of ``T`` they cannot reach and only then by the sum of their
    finite distances; without that tie-break a node stranded in a tiny
    component would win with a near-zero sum.
    """
    pg, t_idx, _ = _prepare(graph, T, T, unreachable)
    return tuple(pg.nodes[i] for i in _centre_indices(pg, t_idx, unreachable, None))


def _centre_indices(
    pg: ProximityGraph,
    t_idx: np.ndarray,
    unreachable: str,
    penalty: float | None,
) -> np.ndarray:
    """Indices of the node(s) of ``T`` at the topological centre of ``T``."""
    D = pg.pair_distances_by_index(t_idx, t_idx)
    if unreachable == "penalty":
        D = np.where(np.isfinite(D), D, _resolve_penalty(pg, penalty))
    finite = np.isfinite(D)
    totals = np.where(finite, D, 0.0).sum(axis=1)
    unreached = D.shape[1] - finite.sum(axis=1)
    best = np.lexsort((totals, unreached))[0]
    tied = (unreached == unreached[best]) & np.isclose(totals, totals[best])
    return t_idx[np.flatnonzero(tied)]


def centre(
    graph: Any,
    S: Iterable[Any],
    T: Iterable[Any],
    *,
    unreachable: Unreachable = "lcc",
    penalty: float | None = None,
) -> float:
    r"""Centre measure :math:`d_{cc}`: distance from ``S`` to the centre of ``T``.

    .. math::

        d_{cc}(S, T) = \frac{1}{|S|} \sum_{s \in S} d(s, \mathrm{centre}_T)

    where :math:`\mathrm{centre}_T` is as in :func:`topological_centre`; when
    the centre is not unique the distances to all tied centre nodes are
    averaged.

    This is the most expensive measure: locating the centre needs the full
    ``|T| x |T|`` distance block, i.e. ``|T|`` traversals per call (vs. one
    for :func:`closest`).
    """
    pg, s_idx, t_idx = _prepare(graph, S, T, unreachable)
    return _centre_by_index(pg, s_idx, t_idx, unreachable, penalty)


#: ``centre`` under the US spelling.
center = centre

#: Metric name -> implementation.  Keys are accepted by :func:`distance` and
#: :func:`proximity`.
METRICS: Mapping[str, Callable[..., float]] = {
    "closest": closest,
    "shortest": shortest,
    "centre": centre,
    "center": centre,
    "kernel": kernel,
}

_METRIC_IMPL: Mapping[str, Callable[..., float]] = {
    "closest": _closest_by_index,
    "shortest": _shortest_by_index,
    "centre": _centre_by_index,
    "center": _centre_by_index,
    "kernel": _kernel_by_index,
}


def distance(
    graph: Any,
    S: Iterable[Any],
    T: Iterable[Any],
    *,
    metric: str = "closest",
    unreachable: Unreachable = "lcc",
    penalty: float | None = None,
) -> float:
    """Dispatch to one of :data:`METRICS`.

    Unreachable-pair policies
    -------------------------
    Disconnected graphs are the main correctness trap here, so the convention
    is an explicit parameter rather than a hidden default.

    ``'lcc'`` (default)
        Restrict the graph *and* both node sets to the largest connected
        component before measuring.  Every distance is then finite and the
        observed value and the null distribution are computed over the same
        universe of nodes, which is what makes the z-score meaningful.  This
        is what the paper does (it analyses "the largest connected component
        of the interactome") and what the reference implementation's
        ``get_network(..., only_lcc=True)`` does.  Trade-off: nodes outside
        the component are silently dropped, so the effective ``|S|`` and
        ``|T|`` can be smaller than requested -- and if a set lies entirely
        outside the component, a ``ValueError`` is raised rather than a
        meaningless number returned.

    ``'skip'``
        Keep the whole graph and ignore unreachable pairs: the inner
        aggregation runs over reachable targets only, and a source that can
        reach nothing is dropped from the outer average.  Trade-off: the
        effective set sizes now vary between the observation and each null
        sample, which biases the comparison optimistically -- a set stranded
        in a two-node component scores a perfect ``0``.  Useful for
        exploratory work on fragmented graphs, not for z-scores.

    ``'penalty'``
        Replace unreachable distances with a finite constant (``penalty``,
        default ``n_nodes``).  Keeps every node and keeps the measure
        monotone in connectivity, but the result is dominated by an arbitrary
        constant and the null distribution inherits its scale, so the z-score
        is driven largely by *how many* pairs are disconnected.

    ``'raise'``
        Refuse to guess: raise ``ValueError`` if ``S`` and ``T`` span more
        than one connected component.  The right choice in a pipeline that
        should never see fragmented input.
    """
    try:
        func = METRICS[metric]
    except KeyError:
        raise ValueError(
            f"unknown metric {metric!r}; expected one of {sorted(set(METRICS))}"
        ) from None
    return func(graph, S, T, unreachable=unreachable, penalty=penalty)


# --------------------------------------------------------------------------- #
# Degree-preserving null model
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class DegreeBins:
    """Groups of nodes with comparable degree, used for matched sampling.

    Attributes
    ----------
    members:
        One array of node indices per bin, in order of increasing degree.
    bin_of_node:
        ``bin_of_node[i]`` is the bin containing node index ``i``.
    low, high:
        Inclusive degree range covered by each bin.
    strategy:
        The binning strategy that produced this object.
    """

    members: Tuple[np.ndarray, ...]
    bin_of_node: np.ndarray
    low: Tuple[int, ...]
    high: Tuple[int, ...]
    strategy: str

    @property
    def n_bins(self) -> int:
        return len(self.members)

    @property
    def smallest_bin(self) -> int:
        return min((m.size for m in self.members), default=0)

    def __len__(self) -> int:
        return len(self.members)


def degree_bins(
    graph: Any,
    *,
    strategy: Literal["log", "min_size"] = "log",
    n_bins: int = 30,
    min_bin_size: int = 100,
) -> DegreeBins:
    """Bin the nodes of ``graph`` by degree.

    Degree binning exists because the degree distribution is heavy-tailed: a
    hub has no exact degree twin, so strict degree matching would resample the
    same handful of nodes forever.  Binning trades a little degree fidelity
    for a sampleable pool.

    Parameters
    ----------
    strategy:
        ``'log'`` (default) lays ``n_bins`` bins uniformly on a ``log1p``
        degree scale, then merges any bin holding fewer than ``min_bin_size``
        nodes into its neighbour.  Log spacing keeps the hub tail in wide bins
        and the dense low-degree head in narrow ones.

        ``'min_size'`` reproduces the paper exactly: walk the distinct degrees
        upward, accumulating nodes until the bin holds at least
        ``min_bin_size`` of them (the paper's
        ``B_ij = {u in V | i <= k_u < j}``, ``||B_ij|| >= 100``).  ``n_bins``
        is ignored.
    n_bins:
        Target number of log-spaced bins before merging.
    min_bin_size:
        Minimum nodes per bin.  The paper uses 100; the reference
        implementation suggests at least twice the size of the larger node
        set.  A bin smaller than ``|S|`` forces sampling with replacement.
    """
    pg = _as_graph(graph)
    degrees = np.asarray(pg.degrees)
    if degrees.size == 0:
        raise ValueError("cannot bin an empty graph")
    if min_bin_size < 1:
        raise ValueError("min_bin_size must be >= 1")

    if strategy == "log":
        if n_bins < 1:
            raise ValueError("n_bins must be >= 1")
        lo, hi = np.log1p(degrees.min()), np.log1p(degrees.max())
        if hi <= lo:
            raw = np.zeros(degrees.size, dtype=np.int64)
        else:
            scaled = (np.log1p(degrees) - lo) / (hi - lo)
            raw = np.clip((scaled * n_bins).astype(np.int64), 0, n_bins - 1)
        groups = [np.flatnonzero(raw == b) for b in range(raw.max() + 1)]
        groups = [g for g in groups if g.size]
    elif strategy == "min_size":
        order = np.argsort(degrees, kind="stable")
        sorted_degrees = degrees[order]
        groups, start = [], 0
        boundaries = np.flatnonzero(np.diff(sorted_degrees)) + 1
        for stop in list(boundaries) + [degrees.size]:
            if stop - start >= min_bin_size or stop == degrees.size:
                groups.append(order[start:stop])
                start = stop
        if start < degrees.size:  # pragma: no cover - covered by the stop check
            groups.append(order[start:])
    else:
        raise ValueError(f"unknown binning strategy {strategy!r}")

    merged = _merge_small_bins(groups, min_bin_size)
    bin_of_node = np.empty(degrees.size, dtype=np.int64)
    for b, idx in enumerate(merged):
        bin_of_node[idx] = b
    return DegreeBins(
        members=tuple(np.sort(idx) for idx in merged),
        bin_of_node=bin_of_node,
        low=tuple(int(degrees[idx].min()) for idx in merged),
        high=tuple(int(degrees[idx].max()) for idx in merged),
        strategy=strategy,
    )


def _merge_small_bins(
    groups: Sequence[np.ndarray], min_bin_size: int
) -> list[np.ndarray]:
    """Merge undersized bins forward, folding any trailing remainder back."""
    merged: list[np.ndarray] = []
    pending: list[np.ndarray] = []
    for g in groups:
        pending.append(g)
        if sum(p.size for p in pending) >= min_bin_size:
            merged.append(np.concatenate(pending))
            pending = []
    if pending:
        tail = np.concatenate(pending)
        if merged:
            merged[-1] = np.concatenate([merged[-1], tail])
        else:
            merged.append(tail)
    return merged


def sample_degree_matched(
    bins: DegreeBins,
    node_indices: np.ndarray,
    rng: np.random.Generator,
) -> np.ndarray:
    """Draw one bin-matched replacement for every node index given.

    The returned set has the same size as ``node_indices`` and the same
    bin-by-bin degree profile.  Draws within a bin are without replacement
    where the bin is large enough, and with replacement otherwise (in which
    case the sample can be smaller than requested after de-duplication; keep
    ``min_bin_size`` above ``|S|`` to avoid it).
    """
    out: list[np.ndarray] = []
    assigned = bins.bin_of_node[node_indices]
    for b in np.unique(assigned):
        k = int((assigned == b).sum())
        pool = bins.members[b]
        out.append(rng.choice(pool, size=k, replace=pool.size < k))
    return np.unique(np.concatenate(out)) if out else np.empty(0, dtype=np.int64)


@dataclass(frozen=True)
class ProximityResult:
    """Observed distance plus its degree-preserving reference distribution.

    Attributes
    ----------
    d:
        Observed distance between ``S`` and ``T``.
    z:
        ``(d - mu_null) / sigma_null``; ``0.0`` when ``sigma_null == 0``, as
        in the reference implementation.  Negative means closer than chance.
    p_value:
        One-sided empirical p-value for the proximal (left) tail, with the
        standard add-one correction:
        ``(1 + #{d_null <= d}) / (1 + n_samples)``.  Never zero, and bounded
        below by ``1 / (1 + n_samples)``.
    mu, sigma:
        Mean and population standard deviation of the reference distribution.
    null:
        The raw reference distances, for plotting or re-analysis.
    metric, n_samples, seed:
        Settings used, for reproducibility.
    n_source, n_target:
        Effective set sizes after the unreachable-pair policy was applied
        (smaller than the input under ``'lcc'`` if nodes were dropped).
    n_dropped_source, n_dropped_target:
        How many requested nodes the policy discarded.
    """

    d: float
    z: float
    p_value: float
    mu: float
    sigma: float
    null: np.ndarray = field(repr=False)
    metric: str
    n_samples: int
    seed: int | None
    n_source: int
    n_target: int
    n_dropped_source: int
    n_dropped_target: int


def proximity(
    graph: Any,
    S: Iterable[Any],
    T: Iterable[Any],
    *,
    metric: str = "closest",
    n_samples: int = 1000,
    seed: int | None = None,
    unreachable: Unreachable = "lcc",
    penalty: float | None = None,
    bins: DegreeBins | None = None,
    binning: Literal["log", "min_size"] = "log",
    n_bins: int = 30,
    min_bin_size: int = 100,
) -> ProximityResult:
    """Relative proximity: the observed distance against a degree-matched null.

    The reference model draws ``n_samples`` pairs ``(S', T')`` whose members
    sit in the same degree bins as ``S`` and ``T``, recomputes the distance
    for each, and reports the z-score and an empirical p-value.  ``S'`` and
    ``T'`` are drawn independently of each other, as in the reference
    implementation, so a ``S``/``T`` overlap is not itself preserved.

    Parameters
    ----------
    metric:
        One of :data:`METRICS`.
    n_samples:
        Reference-distribution size; the paper uses 1000.
    seed:
        Seed for ``numpy.random.default_rng``.  ``None`` means
        non-reproducible.
    bins, binning, n_bins, min_bin_size:
        Degree binning.  Pass a precomputed :class:`DegreeBins` as ``bins``
        when scoring many set pairs against the same graph; otherwise one is
        built with :func:`degree_bins`.  Note that the bins must be built from
        the *same* graph the metric is evaluated on -- with
        ``unreachable='lcc'`` that is the largest component, which this
        function handles for you.
    unreachable, penalty:
        As in :func:`distance`.  The same policy is applied to every null
        sample, so observation and reference stay comparable.

    Returns
    -------
    ProximityResult

    Notes
    -----
    Cost is dominated by the null: ``n_samples`` traversals for ``closest``,
    ``n_samples * min(|S|, |T|)`` for ``shortest``/``kernel`` (reduced by the
    row cache, since degree-matched draws repeat), and
    ``n_samples * |T|`` for ``centre``.
    """
    if n_samples < 2:
        raise ValueError("n_samples must be >= 2 to estimate a standard deviation")
    if metric not in METRICS:
        raise ValueError(
            f"unknown metric {metric!r}; expected one of {sorted(set(METRICS))}"
        )

    requested_s = len(set(S))
    requested_t = len(set(T))
    pg, s_idx, t_idx = _prepare(graph, S, T, unreachable)

    if bins is None:
        bins = degree_bins(
            pg, strategy=binning, n_bins=n_bins, min_bin_size=min_bin_size
        )
    elif bins.bin_of_node.size != pg.n_nodes:
        raise ValueError(
            f"bins describe {bins.bin_of_node.size} nodes but the graph in use has "
            f"{pg.n_nodes} (with unreachable='lcc' the graph is its largest "
            "component -- build the bins from the same graph)"
        )

    # Index-level implementations: the label lookup and, for 'lcc', the
    # restriction to the largest component have already been applied.
    func = _METRIC_IMPL[metric]
    d_obs = float(func(pg, s_idx, t_idx, unreachable, penalty))

    rng = np.random.default_rng(seed)
    null = np.empty(n_samples, dtype=np.float64)
    for i in range(n_samples):
        s_rand = sample_degree_matched(bins, s_idx, rng)
        t_rand = sample_degree_matched(bins, t_idx, rng)
        try:
            null[i] = func(pg, s_rand, t_rand, unreachable, penalty)
        except ValueError:
            # unreachable='skip' and this sample had no reachable pair at all;
            # record it as infinite and drop it from the summary below.
            null[i] = np.inf

    finite = null[np.isfinite(null)]
    if finite.size < 2:
        raise ValueError(
            "the reference distribution is degenerate (fewer than two finite "
            "samples); check the unreachable policy and the degree bins"
        )
    mu = float(finite.mean())
    sigma = float(finite.std())
    z = 0.0 if sigma == 0.0 else (d_obs - mu) / sigma
    p_value = float((1 + np.count_nonzero(finite <= d_obs)) / (1 + finite.size))

    return ProximityResult(
        d=d_obs,
        z=z,
        p_value=p_value,
        mu=mu,
        sigma=sigma,
        null=null,
        metric=metric,
        n_samples=n_samples,
        seed=seed,
        n_source=int(s_idx.size),
        n_target=int(t_idx.size),
        n_dropped_source=max(0, requested_s - int(s_idx.size)),
        n_dropped_target=max(0, requested_t - int(t_idx.size)),
    )


# --------------------------------------------------------------------------- #
# Benchmark entry point:  python -m netprox  /  python netprox.py
# --------------------------------------------------------------------------- #


def _benchmark(n: int = 20_000, m: int = 15, n_samples: int = 1000, seed: int = 7) -> None:  # pragma: no cover
    """Time one proximity call and one 1000-sample null on a BA graph."""
    import time

    import networkx as nx

    t0 = time.perf_counter()
    g = nx.barabasi_albert_graph(n, m, seed=seed)
    pg = ProximityGraph.from_networkx(g)
    t_build = time.perf_counter() - t0
    print(f"graph: {pg.n_nodes} nodes, {pg.n_edges} edges, built in {t_build:.2f}s")

    t0 = time.perf_counter()
    bins = degree_bins(pg, strategy="log", n_bins=30, min_bin_size=100)
    t_bins = time.perf_counter() - t0
    print(f"degree bins: {bins.n_bins} bins, smallest {bins.smallest_bin}, {t_bins:.3f}s")

    rng = np.random.default_rng(seed)
    S = [pg.nodes[i] for i in rng.choice(pg.n_nodes, 5, replace=False)]
    T = [pg.nodes[i] for i in rng.choice(pg.n_nodes, 50, replace=False)]

    for metric in ("closest", "shortest", "kernel", "centre"):
        fresh = ProximityGraph.from_networkx(g)
        t0 = time.perf_counter()
        d = distance(fresh, S, T, metric=metric)
        t_one = time.perf_counter() - t0
        print(f"{metric:>9}: d={d:.4f}   single call {t_one:8.3f}s", flush=True)

    for metric in ("closest", "shortest", "kernel", "centre"):
        fresh = ProximityGraph.from_networkx(g)
        t0 = time.perf_counter()
        res = proximity(fresh, S, T, metric=metric, n_samples=n_samples, seed=seed)
        t_null = time.perf_counter() - t0
        print(
            f"{metric:>9}: null n={n_samples} in {t_null:8.2f}s "
            f"({1000 * t_null / n_samples:6.1f} ms/sample)  "
            f"d={res.d:.4f} z={res.z:+.3f} p={res.p_value:.4f}",
            flush=True,
        )


if __name__ == "__main__":  # pragma: no cover
    _benchmark()
