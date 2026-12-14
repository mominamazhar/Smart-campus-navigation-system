import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import heapq
from collections import deque
from math import hypot

# ------------------------------------------------------------
# SMART CAMPUS NAVIGATION SYSTEM
# Edit the CAMPUS_NODES and CAMPUS_PATHS sections for your campus.
# ------------------------------------------------------------

st.set_page_config(
    page_title="CampusPath | Smart Navigation",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- PROFESSIONAL UI ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --navy: #10243A;
    --navy2: #183B56;
    --teal: #12A89D;
    --gold: #E7B65C;
    --ink: #182B3A;
    --muted: #6C7D8B;
    --paper: #F4F7FA;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #F4F7FA; color: var(--ink); }
[data-testid="stHeader"] { background: rgba(244,247,250,0.92); }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1450px; }
[data-testid="stSidebar"] { background: #10243A; }
[data-testid="stSidebar"] * { color: #F3F7FA !important; }
[data-testid="stSidebar"] [data-baseweb="select"] * { color: #182B3A !important; }
[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] { background: #12A89D; }
.hero {
    background: linear-gradient(120deg, #10243A 0%, #183B56 60%, #146D70 100%);
    padding: 2.7rem 3rem; border-radius: 25px; color: white;
    position: relative; overflow: hidden; margin-bottom: 1.4rem;
    box-shadow: 0 18px 45px rgba(16,36,58,.16);
}
.hero {
    background: linear-gradient(rgba(16,36,58,0.72), rgba(16,36,58,0.72)),
    url('https://raw.githubusercontent.com/mominamazhar/Smart-campus-navigation-system/main/campus.jpg') center/cover no-repeat;
    padding: 2.7rem 3rem; border-radius: 25px; color: white;
}
.eyebrow { color: #8FE0D6; font-size: .76rem; font-weight: 800; letter-spacing: .19em; text-transform: uppercase; }
.hero h1 { color: white; font-family: Manrope, sans-serif; font-size: clamp(2.1rem, 4vw, 3.6rem); line-height: 1.08; margin: .7rem 0 .8rem; font-weight: 800; }
.hero p { color: #D5E3EB; max-width: 680px; font-size: 1.04rem; line-height: 1.7; margin-bottom: 1.2rem; }
.hero-chip { display: inline-block; border: 1px solid rgba(255,255,255,.24); background: rgba(255,255,255,.08); padding: .42rem .8rem; border-radius: 30px; margin: .2rem .35rem .1rem 0; color: #F5F8FA; font-size: .78rem; }
.section-kicker { color: #129B93; font-size: .72rem; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; margin-bottom: .35rem; }
.section-title { color: #10243A; font-family: Manrope, sans-serif; font-weight: 800; font-size: 1.55rem; margin: 0 0 .35rem; }
.section-sub { color: #71808D; margin: 0 0 1.1rem; }
.info-card {
    background: white; border: 1px solid #E5ECF1; border-radius: 18px;
    padding: 1.1rem 1.2rem; min-height: 128px;
    box-shadow: 0 7px 22px rgba(16,36,58,.045);
}
.info-card .big { font-family: Manrope,sans-serif; font-size: 1.7rem; color: #10243A; font-weight: 800; }
.info-card .small { color: #71808D; font-size: .83rem; margin-top: .18rem; }
.panel {
    background: white; border: 1px solid #E5ECF1; border-radius: 20px;
    padding: 1.35rem 1.45rem; box-shadow: 0 8px 24px rgba(16,36,58,.045);
}
.route-step {
    border-left: 3px solid #12A89D; background: #F3FAF9;
    padding: .75rem 1rem; margin: .45rem 0; border-radius: 0 12px 12px 0;
    color: #183B56; font-weight: 600;
}
.footer { color: #8795A1; font-size: .78rem; text-align: center; padding: 1.8rem 0 .5rem; }
div.stButton > button {
    background: #12A89D; color: white; border: 0; border-radius: 11px;
    padding: .62rem 1.1rem; font-weight: 700; min-height: 2.7rem;
}
div.stButton > button:hover { background: #0D827B; color: white; border: 0; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] { background: white; border-radius: 10px 10px 0 0; padding: .7rem 1.1rem; }
</style>
""", unsafe_allow_html=True)

# ---------- CAMPUS DATA: CUSTOMIZE THESE ----------
# x and y are map positions, not GPS coordinates.
CAMPUS_NODES = {
    "Main Gate":             {"x": 0, "y": 3, "type": "Entrance"},
    "Reception":             {"x": 2, "y": 3, "type": "Administration"},
    "Admin Block":           {"x": 4, "y": 4, "type": "Administration"},
    "Central Lawn":          {"x": 4, "y": 2, "type": "Open Area"},
    "Library":               {"x": 7, "y": 4, "type": "Academic"},
    "CS Department":         {"x": 9, "y": 5, "type": "Academic"},
    "Computer Lab":          {"x": 11, "y": 4, "type": "Academic"},
    "Classrooms Block":      {"x": 7, "y": 1, "type": "Academic"},
    "Cafeteria":             {"x": 10, "y": 1, "type": "Food"},
    "Auditorium":            {"x": 5, "y": -1, "type": "Events"},
    "Sports Ground":         {"x": 1, "y": -1, "type": "Sports"},
    "Mosque":                {"x": 8, "y": -2, "type": "Facility"},
    "Parking Area":          {"x": -2, "y": 1, "type": "Parking"},
}

# Each path is an undirected walkway and its approximate distance in metres.
CAMPUS_PATHS = [
    ("Main Gate", "Reception", 80),
    ("Main Gate", "Parking Area", 65),
    ("Reception", "Admin Block", 70),
    ("Reception", "Central Lawn", 55),
    ("Admin Block", "Library", 110),
    ("Admin Block", "Central Lawn", 45),
    ("Central Lawn", "Library", 95),
    ("Central Lawn", "Classrooms Block", 100),
    ("Central Lawn", "Auditorium", 85),
    ("Central Lawn", "Sports Ground", 120),
    ("Library", "CS Department", 60),
    ("CS Department", "Computer Lab", 55),
    ("Library", "Classrooms Block", 75),
    ("Classrooms Block", "Cafeteria", 70),
    ("Classrooms Block", "Mosque", 90),
    ("Cafeteria", "Computer Lab", 65),
    ("Auditorium", "Mosque", 105),
    ("Sports Ground", "Parking Area", 95),
    ("Sports Ground", "Auditorium", 80),
    ("Mosque", "Cafeteria", 115),
]

def build_graph(blocked_paths=None):
    blocked = set()
    for pair in (blocked_paths or []):
        blocked.add(tuple(sorted(pair.split(" ↔ "))))
    graph = {name: [] for name in CAMPUS_NODES}
    for a, b, distance in CAMPUS_PATHS:
        if tuple(sorted((a, b))) in blocked:
            continue
        graph[a].append((b, distance))
        graph[b].append((a, distance))
    return graph

def heuristic(a, b):
    p1, p2 = CAMPUS_NODES[a], CAMPUS_NODES[b]
    return hypot(p1["x"] - p2["x"], p1["y"] - p2["y"]) * 35

def reconstruct_path(parent, start, goal):
    if goal != start and goal not in parent:
        return []
    path, current = [goal], goal
    while current != start:
        current = parent[current]
        path.append(current)
    return list(reversed(path))

def bfs(graph, start, goal):
    queue = deque([start])
    parent, visited = {}, {start}
    while queue:
        current = queue.popleft()
        if current == goal:
            break
        for neighbor, _ in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)
    path = reconstruct_path(parent, start, goal)
    return path, sum(edge_distance(graph, path[i], path[i+1]) for i in range(len(path)-1))

def edge_distance(graph, a, b):
    for neighbor, distance in graph[a]:
        if neighbor == b:
            return distance
    return 0

def ucs(graph, start, goal):
    heap = [(0, start)]
    parent, best = {}, {start: 0}
    while heap:
        cost, current = heapq.heappop(heap)
        if cost != best.get(current):
            continue
        if current == goal:
            break
        for neighbor, distance in graph[current]:
            new_cost = cost + distance
            if new_cost < best.get(neighbor, float("inf")):
                best[neighbor] = new_cost
                parent[neighbor] = current
                heapq.heappush(heap, (new_cost, neighbor))
    path = reconstruct_path(parent, start, goal)
    return path, best.get(goal, 0) if path else 0

def greedy(graph, start, goal):
    heap = [(heuristic(start, goal), start)]
    parent, visited = {}, {start}
    while heap:
        _, current = heapq.heappop(heap)
        if current == goal:
            break
        for neighbor, _ in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                heapq.heappush(heap, (heuristic(neighbor, goal), neighbor))
    path = reconstruct_path(parent, start, goal)
    return path, sum(edge_distance(graph, path[i], path[i+1]) for i in range(len(path)-1))

def astar(graph, start, goal):
    heap = [(heuristic(start, goal), 0, start)]
    parent, best = {}, {start: 0}
    while heap:
        _, cost, current = heapq.heappop(heap)
        if cost != best.get(current):
            continue
        if current == goal:
            break
        for neighbor, distance in graph[current]:
            new_cost = cost + distance
            if new_cost < best.get(neighbor, float("inf")):
                best[neighbor] = new_cost
                parent[neighbor] = current
                heapq.heappush(heap, (new_cost + heuristic(neighbor, goal), new_cost, neighbor))
    path = reconstruct_path(parent, start, goal)
    return path, best.get(goal, 0) if path else 0

ALGORITHMS = {
    "A* Search": astar,
    "Uniform Cost Search (UCS)": ucs,
    "Breadth-First Search (BFS)": bfs,
    "Greedy Best-First Search": greedy,
}

def draw_network(path=None, start=None, goal=None, blocked_paths=None):
    path = path or []
    route_edges = {tuple(sorted((path[i], path[i+1]))) for i in range(len(path)-1)}
    blocked = set()
    for pair in (blocked_paths or []):
        blocked.add(tuple(sorted(pair.split(" ↔ "))))

    fig = go.Figure()
    # ordinary paths
    for a, b, distance in CAMPUS_PATHS:
        if tuple(sorted((a, b))) in blocked:
            continue
        p1, p2 = CAMPUS_NODES[a], CAMPUS_NODES[b]
        is_route = tuple(sorted((a, b))) in route_edges
        color = "#12A89D" if is_route else "#C9D5DE"
        width = 5 if is_route else 2
        fig.add_trace(go.Scatter(
            x=[p1["x"], p2["x"]], y=[p1["y"], p2["y"]],
            mode="lines", line=dict(color=color, width=width),
            hoverinfo="text", text=f"{a} ↔ {b} | {distance} m",
            showlegend=False
        ))
        mx, my = (p1["x"]+p2["x"])/2, (p1["y"]+p2["y"])/2
        fig.add_annotation(x=mx, y=my, text=f"{distance}m",
                           showarrow=False, font=dict(size=9, color="#81909B"),
                           bgcolor="rgba(255,255,255,.82)", borderpad=2)

    xs, ys, labels, colors, sizes, symbols = [], [], [], [], [], []
    for name, data in CAMPUS_NODES.items():
        xs.append(data["x"]); ys.append(data["y"]); labels.append(name)
        if name == start:
            colors.append("#E7B65C"); sizes.append(27); symbols.append("star")
        elif name == goal:
            colors.append("#12A89D"); sizes.append(25); symbols.append("diamond")
        elif name in path:
            colors.append("#183B56"); sizes.append(20); symbols.append("circle")
        else:
            colors.append("#FFFFFF"); sizes.append(17); symbols.append("circle")

    fig.add_trace(go.Scatter(
        x=xs, y=ys, mode="markers+text",
        text=labels, textposition="bottom center",
        textfont=dict(size=10, color="#24394A"),
        marker=dict(size=sizes, color=colors, symbol=symbols,
                    line=dict(color="#183B56", width=1.5)),
        hovertext=[f"{n}<br>{CAMPUS_NODES[n]['type']}" for n in labels],
        hoverinfo="text", showlegend=False
    ))
    fig.update_layout(
        height=590, margin=dict(l=15,r=15,t=20,b=20),
        paper_bgcolor="white", plot_bgcolor="white",
        xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
        showlegend=False, hoverlabel=dict(bgcolor="#10243A", font_color="white")
    )
    return fig

# ---------- SIDEBAR ----------
st.sidebar.markdown("## 🧭 CampusPath")
st.sidebar.caption("SMART CAMPUS NAVIGATION")
st.sidebar.markdown("---")
page = st.sidebar.radio("NAVIGATION", ["Overview", "Find a Route", "Campus Network", "About Project"])
st.sidebar.markdown("---")
st.sidebar.markdown("**Route planner**")
all_places = list(CAMPUS_NODES.keys())
start = st.sidebar.selectbox("Starting point", all_places, index=0)
goal_options = [p for p in all_places if p != start]
goal = st.sidebar.selectbox("Destination", goal_options, index=4 if len(goal_options) > 4 else 0)
algorithm_name = st.sidebar.selectbox("Search algorithm", list(ALGORITHMS.keys()), index=0)
all_path_labels = [f"{a} ↔ {b}" for a,b,_ in CAMPUS_PATHS]
blocked_paths = st.sidebar.multiselect("Temporarily close pathways", all_path_labels)
st.sidebar.caption("Tip: close a pathway to test an alternate route.")

graph = build_graph(blocked_paths)
route, total_distance = ALGORITHMS[algorithm_name](graph, start, goal)
reachable = bool(route)

# ---------- PAGE HEADER ----------
st.markdown("""
<div class="hero">
  <div class="eyebrow">INTELLIGENT CAMPUS WAYFINDING</div>
  <h1>Find your way.<br>Move with confidence.</h1>
  <p>Explore campus pathways, discover connected locations and find an efficient route with intelligent search algorithms — all in one simple navigation experience.</p>
  <span class="hero-chip">✦ AI-powered route search</span>
  <span class="hero-chip">⌖ Interactive pathway network</span>
  <span class="hero-chip">↗ Smart route alternatives</span>
</div>
""", unsafe_allow_html=True)

if page == "Overview":
    st.markdown('<div class="section-kicker">YOUR CAMPUS, CONNECTED</div><div class="section-title">Campus navigation at a glance</div><div class="section-sub">A clear view of the campus network and the tools available to plan your journey.</div>', unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    for col, number, label in [
        (c1, len(CAMPUS_NODES), "Mapped locations"),
        (c2, len(CAMPUS_PATHS), "Connected pathways"),
        (c3, len(ALGORITHMS), "Search algorithms"),
        (c4, "AI", "Navigation engine")
    ]:
        with col:
            st.markdown(f'<div class="info-card"><div class="big">{number}</div><div class="small">{label}</div></div>', unsafe_allow_html=True)
    st.write("")
    left, right = st.columns([1.25, .75], gap="large")
    with left:
        st.markdown('<div class="section-title">Campus pathway network</div><div class="section-sub">The complete connected map of locations and walkways.</div>', unsafe_allow_html=True)
        st.plotly_chart(draw_network(), use_container_width=True, config={"displayModeBar": False})
    with right:
        st.markdown('<div class="section-title">Plan a journey</div><div class="section-sub">Your selected route is ready to explore.</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown(f"**FROM**  \n🟡 {start}")
        st.markdown(f"**TO**  \n🟢 {goal}")
        st.markdown(f"**ALGORITHM**  \n{algorithm_name}")
        if reachable:
            st.metric("Estimated pathway distance", f"{total_distance} m")
            st.success(f"Route found with {len(route)-1} pathway segments.")
            st.write("**Route sequence**")
            st.write(" → ".join(route))
        else:
            st.error("No available route. Try another destination or reopen a pathway.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.write("")
        st.info("Use the sidebar to change locations, algorithms or temporarily close a pathway.")
    st.markdown('<div class="section-title">Designed for easier campus movement</div>', unsafe_allow_html=True)
    f1,f2,f3 = st.columns(3)
    with f1:
        st.markdown('<div class="info-card"><div class="big">01</div><b>Choose locations</b><div class="small">Select where your journey starts and ends.</div></div>', unsafe_allow_html=True)
    with f2:
        st.markdown('<div class="info-card"><div class="big">02</div><b>Run intelligent search</b><div class="small">Compare different AI search strategies.</div></div>', unsafe_allow_html=True)
    with f3:
        st.markdown('<div class="info-card"><div class="big">03</div><b>Follow the pathway</b><div class="small">View the highlighted route on the network.</div></div>', unsafe_allow_html=True)

elif page == "Find a Route":
    st.markdown('<div class="section-kicker">SMART ROUTE PLANNER</div><div class="section-title">Your journey, mapped clearly</div><div class="section-sub">Choose a route in the sidebar. The selected path will be highlighted on the network.</div>', unsafe_allow_html=True)
    if reachable:
        a,b,c = st.columns(3)
        a.metric("Total distance", f"{total_distance} m")
        b.metric("Pathway segments", len(route)-1)
        c.metric("Locations visited", len(route))
        left,right = st.columns([1.35,.65], gap="large")
        with left:
            st.plotly_chart(draw_network(route,start,goal,blocked_paths), use_container_width=True, config={"displayModeBar": False})
        with right:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            st.markdown("### Recommended route")
            st.caption(algorithm_name)
            for i, place in enumerate(route):
                prefix = "🟡" if i == 0 else ("🟢" if i == len(route)-1 else "📍")
                st.markdown(f'<div class="route-step">{prefix} {i+1}. {place}</div>', unsafe_allow_html=True)
                if i < len(route)-1:
                    st.caption(f"   ↓  {edge_distance(graph, place, route[i+1])} metres")
            st.markdown('</div>', unsafe_allow_html=True)
            st.write("")
            st.download_button(
                "Download route details",
                data=pd.DataFrame({"Step": range(1,len(route)+1), "Location": route}).to_csv(index=False),
                file_name="campus_route.csv", mime="text/csv", use_container_width=True
            )
    else:
        st.error("A route could not be found with the currently available pathways. Reopen a closed pathway or select another destination.")

elif page == "Campus Network":
    st.markdown('<div class="section-kicker">CAMPUS CONNECTIVITY</div><div class="section-title">Explore the pathway network</div><div class="section-sub">Each node represents a campus location. Lines represent walkable connections; labels show approximate pathway distances.</div>', unsafe_allow_html=True)
    st.plotly_chart(draw_network(route if reachable else [], start, goal, blocked_paths), use_container_width=True, config={"displayModeBar": False})
    st.markdown("#### Network directory")
    df = pd.DataFrame([{"Campus location": name, "Category": info["type"], "Connected pathways": len(graph[name])} for name,info in CAMPUS_NODES.items()])
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.caption("Map positions are illustrative. Replace the sample locations, connections and distances with verified campus information before publishing.")

else:
    st.markdown('<div class="section-kicker">PROJECT INFORMATION</div><div class="section-title">About Smart Campus Navigation</div><div class="section-sub">An academic AI project demonstrating graph-based campus navigation and intelligent pathfinding.</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("### Project objective")
    st.write("The Smart Campus Navigation System models campus locations as nodes and walkways as weighted edges. It helps a user explore the network and find a path between two selected locations.")
    st.markdown("### AI search algorithms")
    st.write("- **Breadth-First Search (BFS):** explores the network level by level.")
    st.write("- **Uniform Cost Search (UCS):** expands the route with the lowest accumulated distance.")
    st.write("- **Greedy Best-First Search:** prioritizes the estimated closeness to the destination.")
    st.write("- **A* Search:** combines the distance already travelled with a heuristic estimate to the goal.")
    st.markdown("### Technology stack")
    st.write("Python · Streamlit · Plotly · Pandas")
    st.markdown("### Important customization note")
    st.warning("The included campus names, map layout and distances are demonstration data. Update CAMPUS_NODES and CAMPUS_PATHS near the top of streamlit_app.py with your verified campus pathway information before presenting this as a real campus map.")
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="footer">CAMPUSPATH · SMART CAMPUS NAVIGATION SYSTEM · Built with Python & Streamlit</div>', unsafe_allow_html=True)
