"""Periodic quotient graphs: translations are part of an edge's identity."""
from __future__ import annotations

import copy
from collections import defaultdict, deque
from heapq import heapify, heappop, heappush

import numpy as np

from .io import InputError


def canonical(a, b, shift):
    s = tuple(int(x) for x in shift)
    return min((int(a), int(b), s), (int(b), int(a), tuple(-x for x in s)))


def adjacency(edges):
    neighbors = defaultdict(list)
    for a, b, s in edges:
        shift = np.array(s, dtype=int)
        neighbors[a].append((b, shift))
        neighbors[b].append((a, -shift))
    return neighbors


def simplify_graph(graph, contract_linkers=True):
    """Prune caps; suppress ditopic units without losing periodic self edges."""
    nodes = {int(n["id"]): copy.deepcopy(n) for n in graph["nodes"]}
    edges = {canonical(e["a"], e["b"], e["shift"]) for e in graph["edges"]}
    if any(a not in nodes or b not in nodes for a, b, _ in edges):
        raise InputError("Topology edge references an unknown node")
    caps = {k for k, n in nodes.items() if n.get("kind") == "cap"}
    edges = {e for e in edges if e[0] not in caps and e[1] not in caps}
    nodes = {k: n for k, n in nodes.items() if k not in caps}
    contracted = []
    # Keep the lowest-id suppression order. Only the two endpoints can change degree.
    neighbors = defaultdict(set)
    for a, b, shift in edges:
        neighbors[a].add((b, shift))
        neighbors[b].add((a, tuple(-x for x in shift)))
    queue = [i for i, pairs in neighbors.items() if len(pairs) == 2] if contract_linkers else []
    heapify(queue)
    while queue:
        i = heappop(queue)
        pairs = neighbors.get(i, ())
        if len(pairs) != 2 or any(j == i for j, _ in pairs):
            continue
        (a, sa), (b, sb) = pairs
        for j, s in pairs:
            neighbors[j].remove((i, tuple(-x for x in s)))
            edges.remove(canonical(i, j, s))
        shift = tuple(y - x for x, y in zip(sa, sb))
        edge = canonical(a, b, shift)
        if edge != (a, a, (0, 0, 0)):
            edges.add(edge)
            neighbors[a].add((b, shift))
            neighbors[b].add((a, tuple(-x for x in shift)))
        contracted.append(i)
        nodes.pop(i)
        del neighbors[i]
        for j in {a, b}:
            if len(neighbors[j]) == 2:
                heappush(queue, j)
    # Count loops twice, including a zero-translation self edge.
    for node in nodes.values():
        node["degree"] = 0
    for a, b, _ in edges:
        nodes[a]["degree"] += 1
        nodes[b]["degree"] += 1
    return {"nodes": list(nodes.values()),
            "edges": [{"a": a, "b": b, "shift": list(s)} for a, b, s in sorted(edges)],
            "contracted_unit_ids": contracted, "removed_cap_ids": sorted(caps)}


def _components(graph):
    """Traverse each quotient component once, collecting closed-walk translations."""
    edges = {canonical(e["a"], e["b"], e["shift"]) for e in graph["edges"]}
    neighbors = adjacency(edges)
    unseen = {int(n["id"]) for n in graph["nodes"]}
    for root in sorted(unseen):
        if root not in unseen:
            continue
        gauge = {root: np.zeros(3, dtype=int)}
        queue = deque([root])
        cycles = []
        while queue:
            a = queue.popleft()
            for b, shift in neighbors[a]:
                trial = gauge[a] + shift
                if b in gauge:
                    cycles.append(trial - gauge[b])
                else:
                    gauge[b] = trial
                    queue.append(b)
        unseen.difference_update(gauge)
        yield gauge, cycles


def periodic_dimensions(graph):
    """Rank of closed-walk lattice translations for each quotient component."""
    result = []
    for gauge, cycles in _components(graph):
        rank = int(np.linalg.matrix_rank(np.array(cycles))) if cycles else 0
        result.append({"node_ids": sorted(gauge), "dimension": rank})
    return result


def unwrap_nonperiodic_axes(graph):
    """Choose a continuous image gauge along nonperiodic lattice axes.

    A layer at z=0 may have numerical coordinates near z=1 for half its atoms.
    A finite one-layer crop would sever every such bond. Closed-walk translations
    identify axes along which image shifts are pure gauge, not lattice periodicity.
    """
    graph = copy.deepcopy(graph)
    shifts = {}
    for gauge, cycles in _components(graph):
        nonperiodic = ~np.any(np.asarray(cycles) != 0, axis=0) if cycles else np.ones(3, dtype=bool)
        for i, image in gauge.items():
            shifts[i] = np.where(nonperiodic, image, 0)
    for node in graph["nodes"]:
        offset = shifts[int(node["id"])]
        node["fractional"] = (np.asarray(node["fractional"]) + offset).tolist()
        if "ports_fractional" in node:
            node["ports_fractional"] = [(np.asarray(p) + offset).tolist()
                                        for p in node["ports_fractional"]]
    for edge in graph["edges"]:
        edge["shift"] = (np.asarray(edge["shift"]) + shifts[int(edge["a"])]
                         - shifts[int(edge["b"])]).tolist()
    return graph, {str(k): v.tolist() for k, v in shifts.items() if np.any(v)}
