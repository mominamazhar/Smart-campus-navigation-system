"""
Smart Campus Navigation Agent
Course : Introduction to Artificial Intelligence (BSAI)
Agent  : Goal-based agent that searches a campus map for a route.

Problem formulation
  Initial state : user's current location
  Goal state    : destination location
  Actions       : walk along a pathway to a connected location
  Path cost     : walking distance in metres
  State space   : all accessible locations on the campus map

NOTE: The campus map below is a SAMPLE. Replace LOCATIONS and PATHS with the
real Air University layout (or measure distances yourself) for your final demo.
"""

import heapq
import math
import sys
from collections import deque

# --------------------------------------------------------------------------
# 1. CAMPUS MAP  (name -> (x, y) coordinates in metres, used for heuristic)
# --------------------------------------------------------------------------
LOCATIONS = {
    "Main Entrance":    (0, 0),
    "Parking":          (-60, 20),
    "Admin Block":      (80, 10),
    "Library":          (150, 60),
    "Cafeteria":        (60, 90),
    "Classrooms Block": (130, 140),
    "CS Department":    (220, 120),
    "Computer Lab":     (260, 170),
    "Auditorium":       (40, 180),
    "Sports Ground":    (-40, 150),
    "Mosque":           (200, 20),
}

# Pathways: (A, B, length in metres). Lengths are >= straight-line distance,
# which keeps the Euclidean heuristic admissible (A* stays optimal).
PATHS = [
    ("Main Entrance", "Parking", 70),
    ("Main Entrance", "Admin Block", 85),
    ("Main Entrance", "Cafeteria", 120),
    ("Parking", "Sports Ground", 140),
    ("Admin Block", "Library", 100),
    ("Admin Block", "Cafeteria", 90),
    ("Admin Block", "Mosque", 125),
    ("Library", "Mosque", 80),
    ("Library", "Classrooms Block", 90),
    ("Library", "CS Department", 100),
    ("Cafeteria", "Classrooms Block", 100),
    ("Cafeteria", "Auditorium", 100),
    ("Auditorium", "Sports Ground", 85),
    ("Auditorium", "Classrooms Block", 110),
    ("Classrooms Block", "CS Department", 95),
    ("CS Department", "Computer Lab", 65),
    ("Mosque", "CS Department", 110),
]


class CampusMap:
    def __init__(self, locations, paths):
        self.locations = dict(locations)
        self.graph = {name: {} for name in locations}
        self.blocked = set()
        for a, b, cost in paths:
            self.graph[a][b] = cost
            self.graph[b][a] = cost

    # --- dynamic environment: block / unblock a pathway ---------------------
    def block(self, a, b):
        self.blocked.add(frozenset((a, b)))

    def unblock(self, a, b):
        self.blocked.discard(frozenset((a, b)))

    def neighbors(self, node):
        for nxt, cost in self.graph[node].items():
            if frozenset((node, nxt)) not in self.blocked:
                yield nxt, cost

    def heuristic(self, node, goal):
        """Straight-line (Euclidean) distance: admissible estimate h(n)."""
        (x1, y1), (x2, y2) = self.locations[node], self.locations[goal]
        return math.hypot(x1 - x2, y1 - y2)


# --------------------------------------------------------------------------
# 2. SEARCH ALGORITHMS  -> each returns (path, cost, nodes_expanded)
# --------------------------------------------------------------------------
def _build_path(parent, goal):
    path = []
    while goal is not None:
        path.append(goal)
        goal = parent[goal]
    return path[::-1]


def path_cost(campus, path):
    return sum(campus.graph[a][b] for a, b in zip(path, path[1:]))


def bfs(campus, start, goal):
    """Fewest hops (ignores distances)."""
    frontier, parent, expanded = deque([start]), {start: None}, 0
    while frontier:
        node = frontier.popleft()
        expanded += 1
        if node == goal:
            path = _build_path(parent, goal)
            return path, path_cost(campus, path), expanded
        for nxt, _ in campus.neighbors(node):
            if nxt not in parent:
                parent[nxt] = node
                frontier.append(nxt)
    return None, math.inf, expanded


def ucs(campus, start, goal):
    """Uniform-Cost Search: lowest total distance, no heuristic."""
    frontier, parent, best, expanded = [(0, start)], {start: None}, {start: 0}, 0
    visited = set()
    while frontier:
        g, node = heapq.heappop(frontier)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        if node == goal:
            return _build_path(parent, goal), g, expanded
        for nxt, cost in campus.neighbors(node):
            new_g = g + cost
            if new_g < best.get(nxt, math.inf):
                best[nxt], parent[nxt] = new_g, node
                heapq.heappush(frontier, (new_g, nxt))
    return None, math.inf, expanded


def greedy(campus, start, goal):
    """Greedy Best-First: orders by h(n) only. Fast, not guaranteed optimal."""
    frontier, parent, expanded = [(campus.heuristic(start, goal), start)], {start: None}, 0
    visited = set()
    while frontier:
        _, node = heapq.heappop(frontier)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        if node == goal:
            path = _build_path(parent, goal)
            return path, path_cost(campus, path), expanded
        for nxt, _ in campus.neighbors(node):
            if nxt not in parent:
                parent[nxt] = node
                heapq.heappush(frontier, (campus.heuristic(nxt, goal), nxt))
    return None, math.inf, expanded


def a_star(campus, start, goal):
    """A* Search: f(n) = g(n) + h(n)."""
    frontier, parent, best, expanded = [(campus.heuristic(start, goal), 0, start)], {start: None}, {start: 0}, 0
    visited = set()
    while frontier:
        _, g, node = heapq.heappop(frontier)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        if node == goal:
            return _build_path(parent, goal), g, expanded
        for nxt, cost in campus.neighbors(node):
            new_g = g + cost
            if new_g < best.get(nxt, math.inf):
                best[nxt], parent[nxt] = new_g, node
                heapq.heappush(frontier, (new_g + campus.heuristic(nxt, goal), new_g, nxt))
    return None, math.inf, expanded


ALGORITHMS = {
    "BFS": bfs,
    "UCS": ucs,
    "Greedy": greedy,
    "A*": a_star,
}


# --------------------------------------------------------------------------
# 3. THE AGENT
# --------------------------------------------------------------------------
class CampusNavigationAgent:
    """Goal-based agent: perceives the map, takes a goal, plans a route."""

    def __init__(self, campus, algorithm="A*"):
        self.campus = campus
        self.algorithm = algorithm

    def plan(self, start, goal, algorithm=None):
        name = algorithm or self.algorithm
        return ALGORITHMS[name](self.campus, start, goal)

    def directions(self, start, goal, algorithm=None):
        name = algorithm or self.algorithm
        path, cost, expanded = self.plan(start, goal, name)
        if path is None:
            return f"No route found from {start} to {goal} (paths may be blocked)."
        lines = [f"Route using {name}: {start} -> {goal}"]
        for i, (a, b) in enumerate(zip(path, path[1:]), 1):
            lines.append(f"  {i}. Walk from {a} to {b} ({self.campus.graph[a][b]} m)")
        lines.append(f"Total distance: {cost} m (approx. {cost / 80:.1f} min walking)")
        lines.append(f"Locations explored by search: {expanded}")
        return "\n".join(lines)

    def compare(self, start, goal):
        rows = [f"{'Algorithm':<8}{'Cost (m)':>10}{'Hops':>6}{'Explored':>10}  Path"]
        for name in ALGORITHMS:
            path, cost, expanded = self.plan(start, goal, name)
            if path is None:
                rows.append(f"{name:<8}{'-':>10}{'-':>6}{expanded:>10}  no route")
            else:
                rows.append(f"{name:<8}{cost:>10}{len(path) - 1:>6}{expanded:>10}  {' > '.join(path)}")
        return "\n".join(rows)


# --------------------------------------------------------------------------
# 4. MAP IMAGE (needs matplotlib:  pip install matplotlib)
# --------------------------------------------------------------------------
def draw_map(campus, path=None, filename="campus_route.png", title="Campus Map"):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; run: pip install matplotlib")
        return
    fig, ax = plt.subplots(figsize=(10, 7))
    drawn = set()
    for a, nbrs in campus.graph.items():
        for b, cost in nbrs.items():
            key = frozenset((a, b))
            if key in drawn:
                continue
            drawn.add(key)
            (x1, y1), (x2, y2) = campus.locations[a], campus.locations[b]
            blocked = key in campus.blocked
            ax.plot([x1, x2], [y1, y2], linestyle="--" if blocked else "-",
                    color="red" if blocked else "lightgray", lw=2, zorder=1)
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, str(cost), fontsize=7, color="gray")
    if path:
        xs = [campus.locations[n][0] for n in path]
        ys = [campus.locations[n][1] for n in path]
        ax.plot(xs, ys, "-", color="#1f77b4", lw=4, zorder=2, label="Route")
    for name, (x, y) in campus.locations.items():
        on_route = path and name in path
        ax.scatter(x, y, s=140, color="#ff7f0e" if on_route else "#2a6f97", zorder=3)
        ax.annotate(name, (x, y), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=8)
    ax.set_title(title)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.axis("off")
    if path:
        ax.legend()
    fig.savefig(filename, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Map saved to {filename}")


# --------------------------------------------------------------------------
# 5. COMMAND-LINE INTERFACE
# --------------------------------------------------------------------------
def pick(prompt, names):
    for i, n in enumerate(names, 1):
        print(f"  {i:>2}. {n}")
    while True:
        raw = input(prompt).strip()
        if raw.isdigit() and 1 <= int(raw) <= len(names):
            return names[int(raw) - 1]
        print("Please enter a valid number.")


def menu():
    campus = CampusMap(LOCATIONS, PATHS)
    agent = CampusNavigationAgent(campus)
    names = list(LOCATIONS)
    print("=== Smart Campus Navigation Agent ===")
    while True:
        print("\n1. Find route   2. Compare algorithms   3. Block a path")
        print("4. Unblock all paths   5. Save map image   6. Quit")
        choice = input("Choose: ").strip()
        if choice in ("1", "2", "5"):
            print("Start location:")
            start = pick("Start #: ", names)
            print("Destination:")
            goal = pick("Destination #: ", names)
            if choice == "1":
                print("Algorithm:")
                algo = pick("Algorithm #: ", list(ALGORITHMS))
                print(agent.directions(start, goal, algo))
            elif choice == "2":
                print(agent.compare(start, goal))
            else:
                path, _, _ = agent.plan(start, goal)
                draw_map(campus, path, title=f"{start} to {goal} (A*)")
        elif choice == "3":
            print("First end of the path:")
            a = pick("#: ", names)
            print("Second end:")
            b = pick("#: ", list(campus.graph[a]))
            campus.block(a, b)
            print(f"Path {a} <-> {b} is now blocked.")
        elif choice == "4":
            campus.blocked.clear()
            print("All paths reopened.")
        elif choice == "6":
            break
        else:
            print("Invalid choice.")


def demo():
    """Non-interactive demo that produces output for your report."""
    campus = CampusMap(LOCATIONS, PATHS)
    agent = CampusNavigationAgent(campus)
    start, goal = "Main Entrance", "Computer Lab"

    print("### Scenario 1: Normal route")
    print(agent.directions(start, goal))
    print("\n### Algorithm comparison")
    print(agent.compare(start, goal))
    path, _, _ = agent.plan(start, goal)
    draw_map(campus, path, "route_normal.png", f"{start} to {goal} (A*)")

    print("\n### Scenario 2: Library <-> CS Department corridor is blocked")
    campus.block("Library", "CS Department")
    print(agent.directions(start, goal))
    print("\n" + agent.compare(start, goal))
    path, _, _ = agent.plan(start, goal)
    draw_map(campus, path, "route_blocked.png", "Rerouted: corridor blocked (red dashed)")


if __name__ == "__main__":
    demo() if "--demo" in sys.argv else menu()
