
import streamlit as st
import heapq
import math
import pandas as pd
import matplotlib.pyplot as plt

# PAGE CONFIG
st.set_page_config(
    page_title="Smart Campus Navigator",
    page_icon="🧭",
    layout="wide"
)

# CUSTOM DESIGN
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700;800&display=swap');

.stApp {
    background:
    radial-gradient(circle at top left, #d8f2ed, transparent 35%),
    linear-gradient(135deg, #f5f8fb, #e8f0f5);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#10243A,#155B63);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.hero {
    background: linear-gradient(115deg,#10243A,#17465B,#117B79);
    padding: 40px;
    border-radius: 24px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 15px 35px #10243A30;
}

.hero h1 {
    color: white;
    font-size: 42px;
    font-weight: 800;
}

.hero p {
    color: #D8E9EF;
    font-size: 17px;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 5px 20px #10243A12;
    border: 1px solid #dce8ed;
}

.stButton button {
    background: linear-gradient(90deg,#117F80,#16A6A1);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: bold;
}

.stTabs [aria-selected="true"] {
    color: #117F80 !important;
}

.route-card {
    background: white;
    border-left: 5px solid #16A6A1;
    padding: 14px;
    margin: 8px 0;
    border-radius: 10px;
    box-shadow: 0 4px 12px #10243A10;
}

.section-title {
    color: #15364B;
    font-size: 23px;
    font-weight: 800;
    margin: 15px 0;
}

</style>
""", unsafe_allow_html=True)


# CAMPUS LOCATIONS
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
    "Mosque": (200, 20)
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
    ("Mosque", "CS Department", 110)
]


# CAMPUS GRAPH
class CampusMap:

    def __init__(self, locations, paths, blocked=None):
        self.locations = locations
        self.graph = {n: {} for n in locations}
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
        return math.hypot(x1-x2, y1-y2)


# COMMON FUNCTIONS
def build_path(parent, goal):
    path = []

    while goal is not None:
        path.append(goal)
        goal = parent[goal]

    return path[::-1]


def path_cost(campus, path):
    return sum(
        campus.graph[a][b]
        for a, b in zip(path, path[1:])
    )


# BFS
def bfs(campus, start, goal):

    queue = [start]
    parent = {start: None}
    expanded = 0

    while queue:

        node = queue.pop(0)
        expanded += 1

        if node == goal:
            path = build_path(parent, goal)
            return path, path_cost(campus, path), expanded

        for nxt, cost in campus.neighbors(node):

            if nxt not in parent:
                parent[nxt] = node
                queue.append(nxt)

    return None, math.inf, expanded


# UCS
def ucs(campus, start, goal):

    frontier = [(0, start)]
    parent = {start: None}
    best = {start: 0}
    visited = set()
    expanded = 0

    while frontier:

        cost, node = heapq.heappop(frontier)

        if node in visited:
            continue

        visited.add(node)
        expanded += 1

        if node == goal:
            return build_path(parent, goal), cost, expanded

        for nxt, edge in campus.neighbors(node):

            new_cost = cost + edge

            if new_cost < best.get(nxt, math.inf):
                best[nxt] = new_cost
                parent[nxt] = node
                heapq.heappush(frontier, (new_cost, nxt))

    return None, math.inf, expanded


# GREEDY BEST FIRST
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
            return path, path_cost(campus, path), expanded

        for nxt, cost in campus.neighbors(node):

            if nxt not in parent:
                parent[nxt] = node
                heapq.heappush(
                    frontier,
                    (campus.heuristic(nxt, goal), nxt)
                )

    return None, math.inf, expanded


# A STAR
def a_star(campus, start, goal):

    frontier = [(campus.heuristic(start, goal), 0, start)]
    parent = {start: None}
    best = {start: 0}
    visited = set()
    expanded = 0

    while frontier:

        _, cost, node = heapq.heappop(frontier)

        if node in visited:
            continue

        visited.add(node)
        expanded += 1

        if node == goal:
            return build_path(parent, goal), cost, expanded

        for nxt, edge in campus.neighbors(node):

            new_cost = cost + edge

            if new_cost < best.get(nxt, math.inf):

                best[nxt] = new_cost
                parent[nxt] = node

                priority = new_cost + campus.heuristic(nxt, goal)

                heapq.heappush(
                    frontier,
                    (priority, new_cost, nxt)
                )

    return None, math.inf, expanded


ALGORITHMS = {
    "BFS": bfs,
    "UCS": ucs,
    "Greedy Best-First": greedy,
    "A*": a_star
}


# CAMPUS MAP DRAWING
def draw_map(campus, path=None):

    fig, ax = plt.subplots(figsize=(11, 7))

    fig.patch.set_facecolor("#F5F8FB")
    ax.set_facecolor("#F5F8FB")

    drawn = set()

    for a, neighbors in campus.graph.items():

        for b, cost in neighbors.items():

            edge = frozenset((a, b))

            if edge in drawn:
                continue

            drawn.add(edge)

            x1, y1 = campus.locations[a]
            x2, y2 = campus.locations[b]

            blocked = edge in campus.blocked

            ax.plot(
                [x1, x2], [y1, y2],
                linestyle="--" if blocked else "-",
                color="#D65A58" if blocked else "#C4D3DC",
                linewidth=2.5
            )

            ax.text(
                (x1+x2)/2,
                (y1+y2)/2,
                str(cost),
                fontsize=8,
                color="#526B7A"
            )

    if path:

        xs = [campus.locations[n][0] for n in path]
        ys = [campus.locations[n][1] for n in path]

        ax.plot(
            xs, ys,
            color="#13A394",
            linewidth=5,
            label="Selected Route"
        )

    for name, (x, y) in campus.locations.items():

        color = "#13A394" if path and name in path else "#244F70"

        ax.scatter(
            x, y,
            s=180,
            color=color,
            edgecolors="white",
            linewidths=2,
            zorder=3
        )

        ax.annotate(
            name,
            (x, y),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            fontweight="bold"
        )

    ax.set_title(
        "CAMPUS PATHWAY NETWORK",
        fontsize=15,
        fontweight="bold",
        color="#183247"
    )

    ax.grid(alpha=0.15)
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")

    if path:
        ax.legend()

    fig.tight_layout()

    return fig


# SIDEBAR
with st.sidebar:

    st.markdown("## 🧭 Campus Navigator")
    st.caption("Plan your campus journey")

    st.divider()

    start = st.selectbox(
        "Starting Location",
        list(LOCATIONS.keys())
    )

    goals = [n for n in LOCATIONS if n != start]

    goal = st.selectbox(
        "Destination",
        goals,
        index=goals.index("Computer Lab") if "Computer Lab" in goals else 0
    )

    algorithm = st.selectbox(
        "Search Algorithm",
        list(ALGORITHMS.keys()),
        index=3
    )

    st.divider()

    edge_labels = [
        f"{a} ↔ {b} ({d} m)"
        for a, b, d in PATHS
    ]

    selected = st.multiselect(
        "Block Pathways",
        edge_labels
    )

    lookup = {
        f"{a} ↔ {b} ({d} m)": frozenset((a, b))
        for a, b, d in PATHS
    }

    blocked = [lookup[x] for x in selected]

    st.divider()
    st.caption("BSAI | Introduction to AI")


campus = CampusMap(LOCATIONS, PATHS, blocked)

path, distance, explored = ALGORITHMS[algorithm](
    campus, start, goal
)


# HERO SECTION
st.markdown("""
<div class="hero">
    <h1>🧭 Smart Campus Navigation Agent</h1>
    <p>
    Intelligent campus route planning using
    Artificial Intelligence search algorithms.
    </p>
    <p>GOAL-BASED AGENT • ROUTE OPTIMIZATION</p>
</div>
""", unsafe_allow_html=True)


# TABS
tab1, tab2, tab3, tab4 = st.tabs([
    "🧭 Route Planner",
    "📊 Algorithm Comparison",
    "🗺️ Campus Map",
    "📘 About Project"
])


# ROUTE PLANNER
with tab1:

    st.markdown(
        '<div class="section-title">Your Navigation Summary</div>',
        unsafe_allow_html=True
    )

    if path is None:

        st.error("No route found. Please unblock some pathways.")

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Distance", f"{distance:.0f} m")
        c2.metric("Walking Time", f"{distance/80:.1f} min")
        c3.metric("Locations Explored", explored)

        st.success(f"Route found using {algorithm}")

        st.markdown("### Route")

        st.write(" → ".join(path))

        st.markdown("### Step-by-Step Directions")

        for i, (a, b) in enumerate(
            zip(path, path[1:]), 1
        ):

            d = campus.graph[a][b]

            st.markdown(
                f'<div class="route-card">'
                f'<b>{i}.</b> Walk from <b>{a}</b> '
                f'to <b>{b}</b> — <b>{d} metres</b>'
                f'</div>',
                unsafe_allow_html=True
            )

        st.pyplot(
            draw_map(campus, path),
            use_container_width=True
        )

        st.caption(
            "Walking time is estimated at 80 metres per minute."
        )


# ALGORITHM COMPARISON
with tab2:

    st.markdown(
        '<div class="section-title">AI Algorithm Performance</div>',
        unsafe_allow_html=True
    )

    rows = []

    for name, function in ALGORITHMS.items():

        p, cost, count = function(campus, start, goal)

        rows.append({
            "Algorithm": name,
            "Distance (m)": round(cost, 1) if p else "No route",
            "Hops": len(p)-1 if p else "-",
            "Nodes Explored": count,
            "Path": " → ".join(p) if p else "No route"
        })

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Search Algorithms")

    st.write("**BFS:** Finds a path with minimum number of edges.")
    st.write("**UCS:** Finds the path with minimum total distance.")
    st.write("**Greedy:** Uses heuristic distance to select the next node.")
    st.write("**A*:** Combines actual cost and heuristic using f(n) = g(n) + h(n).")


# CAMPUS MAP
with tab3:

    st.markdown(
        '<div class="section-title">Campus Pathway Network</div>',
        unsafe_allow_html=True
    )

    st.pyplot(
        draw_map(campus, path),
        use_container_width=True
    )

    st.write("🔵 Blue: Campus location")
    st.write("🟢 Green: Selected route")
    st.write("🔴 Red dashed: Blocked pathway")


# ABOUT PROJECT
with tab4:

    st.markdown(
        '<div class="section-title">Problem Formulation</div>',
        unsafe_allow_html=True
    )

    st.write("**Agent Type:** Goal-based search agent")
    st.write("**Initial State:** User's current location")
    st.write("**Goal State:** Destination location")
    st.write("**Actions:** Walk along connected pathways")
    st.write("**Path Cost:** Walking distance in metres")
    st.write("**State Space:** All accessible campus locations")

    st.info(
        "Note: The campus map and distances are sample data. "
        "Replace them with verified Air University campus information."
    )


# FOOTER
st.markdown("---")

st.markdown(
    "<center>SMART CAMPUS NAVIGATION AGENT | BSAI | INTRODUCTION TO AI</center>",
    unsafe_allow_html=True
)

