SMART CAMPUS NAVIGATION AGENT - GUI (STREAMLIT WEBSITE)
=======================================================

Course   : Introduction to Artificial Intelligence (BSAI)
University: Air University, Department of Computer Science
Student  : Momina Mazhar (Roll No. 2510161)
Submitted to: Sir Mateen


1. ABOUT THE GUI
----------------
This is a Streamlit website for the Smart Campus Navigation Agent. The user
selects a start location and a destination, and the AI agent finds a route
on the campus map using a search algorithm (BFS, UCS, Greedy or A*).


2. FILES REQUIRED (keep all in the same folder)
-----------------------------------------------
app.py                 - Streamlit website (GUI)
campus_navigation.py   - Agent, campus map and search algorithms
requirements.txt       - Python libraries needed


3. INSTALLATION
---------------
Step 1: Install Python 3.8 or higher.
Step 2: Open a terminal / command prompt in the project folder.
Step 3: Install the libraries:

        pip install -r requirements.txt


4. HOW TO RUN
-------------
In the same terminal, run:

        streamlit run app.py

The website opens in your browser automatically. If it does not, open:

        http://localhost:8501

To stop the website, press Ctrl + C in the terminal.


5. HOW TO USE
-------------
Sidebar controls:
  - Start location          : choose where you are.
  - Destination             : choose where you want to go.
  - Search algorithm        : BFS, UCS, Greedy or A* (A* is the default).
  - Block pathways          : select one or more paths to simulate
                              construction or restricted access.
                              The agent then finds an alternative route.

Tabs:
  - Route                   : shows total distance, walking time, locations
                              explored, the route on the campus map, and
                              step-by-step directions.
  - Compare algorithms      : table and chart comparing BFS, UCS, Greedy
                              and A* for the selected route.
  - About                   : short explanation of the agent.

If the destination becomes unreachable after blocking paths, the website
shows a "No route found" message.


6. AI CONCEPTS USED
-------------------
Agent type    : Goal-based agent
Initial state : User's current location
Goal state    : Selected destination
Actions       : Move between connected campus locations
Path cost     : Distance in metres
A* formula    : f(n) = g(n) + h(n)
                g(n) = cost travelled so far
                h(n) = straight-line distance to the destination


7. CUSTOMISING THE CAMPUS MAP
-----------------------------
The map in this project is a SAMPLE. To use the real Air University layout,
open campus_navigation.py and edit:
  LOCATIONS : location name and its (x, y) coordinates in metres
  PATHS     : (location A, location B, path length in metres)
Keep each path length at least as long as the straight-line distance between
its two locations so that A* remains optimal.


8. TROUBLESHOOTING
------------------
- "streamlit is not recognized": run  python -m streamlit run app.py
- "ModuleNotFoundError": run  pip install -r requirements.txt  again.
- "No module named campus_navigation": make sure app.py and
  campus_navigation.py are in the same folder.
- Port already in use: run  streamlit run app.py --server.port 8502
