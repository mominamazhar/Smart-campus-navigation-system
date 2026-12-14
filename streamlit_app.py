import streamlit as st
import heapq
import math
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Smart Campus Navigation", page_icon="🧭", layout="wide")

# -------------------- CAMPUS DATA --------------------
LOCATIONS = {
    "Main Entrance": (0, 0),
    "Parking": (-60, 20),
    "Admin Block": (80, 10),
    "Library": (150, 60),
    "Cafeteria": (60, 90),
    "Classrooms Block": (130, 140),
    "CS Department": (220, 120),
    "Computer Lab": (260, 170),
    "Auditorium": (40, 180),
    "Sports Ground": (-40, 150),
    "Mosque": (200, 20),
}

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

ALGORITHMS = ["BFS", "UCS", "Greedy Best-First", "A*"]

class CampusMap:
    def __init__(self, locations, paths, blocked=None):
        self.locations = dict(locations)
        self.graph = {name: {} for name in locations}
        self.blocked = set(blocked or [])
        for a, b, cost in paths:
            self.graph[a][b] = cost
            self.graph[b][a] = cost

    def neighbors(self, node):
        for nxt, cost in self.graph[node].items():
            if frozenset((node, nxt)) not in self.blocked:
                yield nxt, cost

    def heuristic(self, node, goal):
        x1, y1 = self.locations[node]
        x2, y2 = self.locations[goal]
        return math.hypot(x1 - x2, y1 - y2)

def build_path(parent, goal):
    result = []
    while goal is not None:
        result.append(goal)
        goal = parent[goal]
    return result[::-1]

def calculate_path_cost(campus, path):
    return sum(campus.graph[a][b] for a, b in zip(path, path[1:]))

def bfs(campus, start, goal):
    queue = [start]
    parent = {start: None}
    expanded = 0
    while queue:
        node = queue.pop(0)
        expanded += 1
        if node == goal:
            path = build_path(parent, goal)
            return path, calculate_path_cost(campus, path), expanded
        for nxt, _ in campus.neighbors(node):
            if nxt not in parent:
                parent[nxt] = node
                queue.append(nxt)
    return None, math.inf, expanded

def ucs(campus, start, goal):
    frontier = [(0, start)]
    parent = {start: None}
    best = {start: 0}
    visited = set()
    expanded = 0
    while frontier:
        cost_so_far, node = heapq.heappop(frontier)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        if node == goal:
            return build_path(parent, goal), cost_so_far, expanded
        for nxt, edge_cost in campus.neighbors(node):
            new_cost = cost_so_far + edge_cost
            if new_cost < best.get(nxt, math.inf):
                best[nxt] = new_cost
                parent[nxt] = node
                heapq.heappush(frontier, (new_cost, nxt))
    return None, math.inf, expanded

def greedy(campus, start, goal):
    frontier = [(campus.heuristic(start, goal), start)]
    parent = {start: None}
    visited = set()
    expanded = 0
    while frontier:
        _, node = heapq.heappop(frontier)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        if node == goal:
            path = build_path(parent, goal)
            return path, calculate_path_cost(campus, path), expanded
        for nxt, _ in campus.neighbors(node):
            if nxt not in parent:
                parent[nxt] = node
                heapq.heappush(frontier, (campus.heuristic(nxt, goal), nxt))
    return None, math.inf, expanded

def a_star(campus, start, goal):
    frontier = [(campus.heuristic(start, goal), 0, start)]
    parent = {start: None}
    best = {start: 0}
    visited = set()
    expanded = 0
    while frontier:
        _, current_cost, node = heapq.heappop(frontier)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        if node == goal:
            return build_path(parent, goal), current_cost, expanded
        for nxt, edge_cost in campus.neighbors(node):
            new_cost = current_cost + edge_cost
            if new_cost < best.get(nxt, math.inf):
                best[nxt] = new_cost
                parent[nxt] = node
                priority = new_cost + campus.heuristic(nxt, goal)
                heapq.heappush(frontier, (priority, new_cost, nxt))
    return None, math.inf, expanded

SEARCH = {
    "BFS": bfs,
    "UCS": ucs,
    "Greedy Best-First": greedy,
    "A*": a_star,
}

def draw_map(campus, path=None):
    fig, ax = plt.subplots(figsize=(11, 6.5))
    drawn = set()
    for a, neighbors in campus.graph.items():
        for b, distance in neighbors.items():
            edge = frozenset((a, b))
            if edge in drawn:
                continue
            drawn.add(edge)
            x1, y1 = campus.locations[a]
            x2, y2 = campus.locations[b]
            is_blocked = edge in campus.blocked
            ax.plot([x1, x2], [y1, y2],
                    linestyle="--" if is_blocked else "-",
                    color="red" if is_blocked else "#b8c4d6",
                    linewidth=2, zorder=1)
            ax.text((x1+x2)/2, (y1+y2)/2, str(distance),
                    fontsize=7, color="#526174",
                    bbox=dict(facecolor="white", alpha=.75, edgecolor="none", pad=1))
    if path:
        xs = [campus.locations[n][0] for n in path]
        ys = [campus.locations[n][1] for n in path]
        ax.plot(xs, ys, color="#16a34a", linewidth=4, zorder=2, label="Selected route")
    for name, (x, y) in campus.locations.items():
        on_route = path is not None and name in path
        ax.scatter(x, y, s=150, color="#16a34a" if on_route else "#2563eb",
                   edgecolors="white", linewidths=1.5, zorder=3)
        ax.annotate(name, (x, y), xytext=(0, 10), textcoords="offset points",
                    ha="center", fontsize=8, fontweight="bold")
    ax.set_title("Sample Campus Map", fontsize=15, fontweight="bold")
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(alpha=.15)
    ax.legend(loc="best")
    fig.tight_layout()
    return fig

# -------------------- STREAMLIT INTERFACE --------------------
st.title("🧭 Smart Campus Navigation Agent")
st.caption("A goal-based AI agent that finds routes between campus locations.")
st.info("This is a sample campus map. Replace the locations and pathway distances with the actual Air University campus layout before your final demonstration.")

with st.sidebar:
    st.header("Route Settings")
    start = st.selectbox("Starting location", list(LOCATIONS.keys()), index=0)
    destination_options = [x for x in LOCATIONS if x != start]
    goal = st.selectbox("Destination", destination_options,
                        index=destination_options.index("Computer Lab") if "Computer Lab" in destination_options else 0)
    algorithm = st.selectbox("Search algorithm", ALGORITHMS, index=3)
    st.divider()
    st.subheader("Campus pathway controls")
    edge_labels = [f"{a} ↔ {b} ({d} m)" for a, b, d in PATHS]
    selected_block_labels = st.multiselect(
        "Block pathways (optional)",
        edge_labels,
        help="Selected pathways will be unavailable to the navigation agent."
    )
    label_to_edge = {f"{a} ↔ {b} ({d} m)": frozenset((a, b)) for a, b, d in PATHS}
    blocked = [label_to_edge[label] for label in selected_block_labels]
    st.caption("Red dashed lines on the map represent blocked pathways.")

campus = CampusMap(LOCATIONS, PATHS, blocked)
path, total_cost, expanded = SEARCH[algorithm](campus, start, goal)

tab_route, tab_compare, tab_map, tab_about = st.tabs(
    ["🗺️ Find a Route", "📊 Compare Algorithms", "📍 Campus Map", "ℹ️ About Project"]
)

with tab_route:
    st.subheader("Your navigation result")
    if start == goal:
        st.warning("Please select two different locations.")
    elif path is None:
        st.error("No route is available between these locations with the currently blocked pathways.")
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total distance", f"{total_cost:.0f} m")
        col2.metric("Estimated walking time", f"{total_cost / 80:.1f} min")
        col3.metric("Locations explored", expanded)
        st.success(f"Route found using {algorithm}")
        st.markdown("**Route:** " + "  →  ".join(path))
        st.markdown("**Step-by-step directions**")
        for i, (a, b) in enumerate(zip(path, path[1:]), start=1):
            distance = campus.graph[a][b]
            st.write(f"{i}. Walk from **{a}** to **{b}** — {distance} metres.")
        st.pyplot(draw_map(campus, path), use_container_width=True)
        st.caption("Walking time is an estimate based on 80 metres per minute.")

with tab_compare:
    st.subheader("Search algorithm comparison")
    rows = []
    for name, function in SEARCH.items():
        p, cost, count = function(campus, start, goal)
        rows.append({
            "Algorithm": name,
            "Distance (m)": round(cost, 1) if p else "No route",
            "Hops": len(p) - 1 if p else "—",
            "Locations explored": count,
            "Route": " → ".join(p) if p else "No route found"
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.caption("BFS minimizes the number of edges (hops), UCS minimizes total distance, Greedy uses the heuristic, and A* combines path cost with the heuristic.")

with tab_map:
    st.subheader("Campus pathway map")
    st.pyplot(draw_map(campus, path if path else None), use_container_width=True)
    st.markdown("- 🔵 Blue: campus location\n- 🟢 Green: location on the selected route\n- 🔴 Red dashed: blocked pathway\n- Numbers: pathway distance in metres")

with tab_about:
    st.subheader("Problem formulation")
    st.write("**Agent type:** Goal-based search agent")
    st.write("**Initial state:** User's current location")
    st.write("**Goal state:** Selected destination")
    st.write("**Actions:** Walk along a pathway to a connected location")
    st.write("**Path cost:** Walking distance in metres")
    st.write("**State space:** All accessible locations in the sample campus map")
    st.warning("The campus layout and distances in this project are sample data, not verified real-world Air University measurements.")

st.divider()
st.caption("Introduction to Artificial Intelligence • BSAI • Smart Campus Navigation Agent")
