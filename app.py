"""Streamlit website for the Smart Campus Navigation Agent.
Run with:  streamlit run app.py
"""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from campus_navigation import (
    ALGORITHMS, LOCATIONS, PATHS, CampusMap, CampusNavigationAgent,
)

st.set_page_config(page_title="Smart Campus Navigation Agent", page_icon="🧭", layout="wide")


def draw_figure(campus, path=None):
    fig, ax = plt.subplots(figsize=(9, 6.5))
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
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{cost} m", fontsize=7, color="gray")
    if path:
        ax.plot([campus.locations[n][0] for n in path], [campus.locations[n][1] for n in path],
                color="#1f77b4", lw=4, zorder=2)
    for name, (x, y) in campus.locations.items():
        on_route = bool(path) and name in path
        ax.scatter(x, y, s=150, color="#ff7f0e" if on_route else "#2a6f97", zorder=3)
        ax.annotate(name, (x, y), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=8)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.axis("off")
    return fig


# ---------------------------------------------------------------- sidebar
st.sidebar.title("🧭 Controls")
names = list(LOCATIONS)
start = st.sidebar.selectbox("Start location", names, index=names.index("Main Entrance"))
goal = st.sidebar.selectbox("Destination", names, index=names.index("Computer Lab"))
algorithm = st.sidebar.selectbox("Search algorithm", list(ALGORITHMS), index=list(ALGORITHMS).index("A*"))

all_paths = sorted({tuple(sorted((a, b))) for a, b, _ in PATHS})
labels = [f"{a}  ↔  {b}" for a, b in all_paths]
blocked_labels = st.sidebar.multiselect("Block pathways (simulate construction)", labels)

campus = CampusMap(LOCATIONS, PATHS)
for lab in blocked_labels:
    a, b = all_paths[labels.index(lab)]
    campus.block(a, b)
agent = CampusNavigationAgent(campus, algorithm)

# ------------------------------------------------------------------- main
st.title("Smart Campus Navigation Agent")
st.caption("Introduction to AI · BSAI · Air University · Momina Mazhar (2510161)")

tab_route, tab_compare, tab_about = st.tabs(["🗺️ Route", "📊 Compare algorithms", "ℹ️ About"])

with tab_route:
    if start == goal:
        st.info("Start and destination are the same. Please choose a different destination.")
    else:
        path, cost, expanded = agent.plan(start, goal)
        if path is None:
            st.error("No route found. The blocked pathways may have cut off the destination.")
            st.pyplot(draw_figure(campus))
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Total distance", f"{cost} m")
            c2.metric("Walking time", f"{cost / 80:.1f} min")
            c3.metric("Locations explored", expanded)
            left, right = st.columns([3, 2])
            with left:
                st.pyplot(draw_figure(campus, path))
            with right:
                st.subheader(f"Directions ({algorithm})")
                for i, (a, b) in enumerate(zip(path, path[1:]), 1):
                    st.write(f"**{i}.** Walk from **{a}** to **{b}** ({campus.graph[a][b]} m)")
                st.success(f"You have reached {goal}.")

with tab_compare:
    if start == goal:
        st.info("Choose two different locations to compare algorithms.")
    else:
        rows = []
        for name in ALGORITHMS:
            p, c, e = agent.plan(start, goal, name)
            rows.append({
                "Algorithm": name,
                "Cost (m)": c if p else None,
                "Hops": len(p) - 1 if p else None,
                "Locations explored": e,
                "Path": " → ".join(p) if p else "No route",
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, hide_index=True)
        valid = df.dropna(subset=["Cost (m)"])
        if not valid.empty:
            best = valid["Cost (m)"].min()
            st.write("Shortest distance found by:", ", ".join(valid[valid["Cost (m)"] == best]["Algorithm"]))
            st.bar_chart(valid.set_index("Algorithm")[["Locations explored"]])

with tab_about:
    st.markdown("""
### About
A **goal-based AI agent** that finds routes on a university campus. The campus is a weighted graph,
and the agent searches it with BFS, UCS, Greedy Best-First Search and **A\\***.

| Element | Definition |
|---|---|
| Initial state | User's current location |
| Goal state | Destination |
| Actions | Move between connected locations |
| Path cost | Distance in metres |

**A\\*** uses `f(n) = g(n) + h(n)` where g(n) is the cost so far and h(n) is the straight-line distance to the goal.
Use the sidebar to block a pathway and watch the agent re-plan.

*The map is a sample. Edit `LOCATIONS` and `PATHS` in `campus_navigation.py` for the real campus.*
""")
