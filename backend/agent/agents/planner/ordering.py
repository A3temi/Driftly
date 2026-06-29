"""Pure topological sort function for migration ordering.

Implements Kahn's algorithm for determining migration order based on
service dependencies. This module has no external dependencies and is
fully testable without mocks.

Requirements: 4.1
"""

from collections import deque


def topological_sort(
    nodes: list[str],
    edges: list[tuple[str, str]],
) -> list[str]:
    """Compute a topological ordering of nodes using Kahn's algorithm.

    Given a directed acyclic graph defined by nodes and edges, produces
    an ordering where each node appears after all nodes it depends on.

    Edges are directed: (A, B) means "A depends on B", so B must come
    before A in the migration order.

    Args:
        nodes: List of node identifiers.
        edges: List of (dependent, dependency) tuples. Each tuple means
               the first node depends on the second node.

    Returns:
        List of node IDs in valid migration order (dependencies first).

    Raises:
        ValueError: If the graph contains a cycle (no valid ordering exists).

    Examples:
        >>> topological_sort(['a', 'b', 'c'], [('a', 'b'), ('b', 'c')])
        ['c', 'b', 'a']
        >>> topological_sort(['a', 'b', 'c'], [])
        ['a', 'b', 'c']
    """
    # Build adjacency list and in-degree map
    # adj[dependency] = list of dependents (nodes that depend on it)
    adj: dict[str, list[str]] = {node: [] for node in nodes}
    in_degree: dict[str, int] = {node: 0 for node in nodes}

    for dependent, dependency in edges:
        if dependency not in adj:
            adj[dependency] = []
        if dependent not in in_degree:
            in_degree[dependent] = 0

        adj[dependency].append(dependent)
        in_degree[dependent] = in_degree.get(dependent, 0) + 1

    # Initialize queue with nodes that have no dependencies (in_degree == 0)
    queue: deque[str] = deque(
        node for node, degree in in_degree.items() if degree == 0
    )

    result: list[str] = []

    while queue:
        node = queue.popleft()
        result.append(node)

        for neighbor in adj.get(node, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    if len(result) != len(in_degree):
        sorted_count = len(result)
        total_count = len(in_degree)
        raise ValueError(
            f"Cycle detected in dependency graph. "
            f"Sorted {sorted_count} of {total_count} nodes. "
            f"Unsorted nodes: {[n for n in in_degree if n not in result]}"
        )

    return result


def group_by_level(
    nodes: list[str],
    edges: list[tuple[str, str]],
) -> list[list[str]]:
    """Group nodes into levels based on dependency depth.

    Nodes at the same level have no dependencies on each other and
    could theoretically be migrated in parallel.

    Args:
        nodes: List of node identifiers.
        edges: List of (dependent, dependency) tuples.

    Returns:
        List of lists, where each inner list contains nodes at the same
        dependency level. Level 0 has no dependencies, level 1 depends
        only on level 0, etc.

    Raises:
        ValueError: If the graph contains a cycle.
    """
    # Build dependency sets
    deps: dict[str, set[str]] = {node: set() for node in nodes}
    for dependent, dependency in edges:
        if dependent not in deps:
            deps[dependent] = set()
        deps[dependent].add(dependency)

    levels: list[list[str]] = []
    remaining = set(nodes)
    processed: set[str] = set()

    while remaining:
        # Find nodes whose dependencies are all processed
        current_level = [
            node for node in remaining
            if deps.get(node, set()).issubset(processed)
        ]

        if not current_level:
            raise ValueError(
                f"Cycle detected. Remaining nodes: {list(remaining)}"
            )

        levels.append(sorted(current_level))  # Sort for determinism
        processed.update(current_level)
        remaining -= set(current_level)

    return levels
