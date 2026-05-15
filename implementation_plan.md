# Add Battery Feasibility to Dashboard

Per your request, I have successfully killed both the backend and frontend background servers. They are no longer running continuously!

Here is the plan to calculate and display whether the input material makes a good battery candidate.

## Proposed Changes

### Backend (`d:\GNN 2.0\api.py`)
- We will add the `assess_battery_feasibility(v_red, v_ox, stability)` function to the FastAPI code.
- This function uses rule-based logic to classify the material into categories like **"Excellent Candidate"**, **"Possible with caution"**, or **"Not recommended"** based on the ESW voltage width and position relative to Lithium.
- We will attach this result to the JSON payload returned by the `/api/predict` endpoint.

### Frontend (`d:\GNN\frontend`)
- Because the frontend is stored in a separate project directory (`d:\GNN`), I will write a custom patching script to safely edit `DashboardPage.jsx` and `index.css`.
- **UI Update:** We will insert a `battery-feasibility-banner` directly below the Oxidation/Reduction/Width values.
- **Styling:** The banner will glow neon green if the material is a viable battery candidate, or neon red/orange if it is thermodynamically unstable or the ESW is too narrow.

## User Review Required

> [!IMPORTANT]
> Since the frontend is in a different folder outside my primary workspace, I will be running a Python script to patch the `.jsx` and `.css` files. 

Does this plan cover exactly what you want for the feasibility indicator? Once you approve, I will make the edits without starting the servers.
