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
.stApp { background: #EAF4F4; color: var(--ink); }
[data-testid="stHeader"] { background: rgba(234,244,244,0.92); }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1450px; }
[data-testid="stSidebar"] { background: #10243A; }
[data-testid="stSidebar"] * { color: #F3F7FA !important; }
[data-testid="stSidebar"] [data-baseweb="select"] * { color: #182B3A !important; }
[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] { background: #12A89D; }
.hero {
    background:
        linear-gradient(rgba(16,36,58,.70), rgba(16,36,58,.70)),
        url("https://raw.githubusercontent.com/mominamazhar/Smart-campus-navigation-system/main/campus.jpg") center/cover no-repeat,
        linear-gradient(120deg, #10243A 0%, #183B56 60%, #146D70 100%);
    padding: 3.5rem 3rem; border-radius: 25px; color: white;
    position: relative; overflow: hidden; margin-bottom: 1.4rem;
    min-height: 350px; display: flex; flex-direction: column; justify-content: center;
    box-shadow: 0 18px 45px rgba(16,36,58,.16);
}
.hero:after {
    content: ""; position: absolute; width: 310px; height: 310px;
    right: -75px; top: -130px; border: 1px solid rgba(255,255,255,.16);
    border-radius: 50%; box-shadow: 0 0 0 35px rgba(255,255,255,.035), 0 0 0 75px rgba(255,255,255,.025);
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
}
