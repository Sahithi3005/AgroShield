# app.py

import numpy as np
import streamlit as st
import plotly.express as px

# --- Page Setup ---
st.set_page_config(page_title="Pest Spread Simulation", layout="wide")

st.title("🌾 AgroShield 🌾")
st.markdown("""
Simulates pest spread in farmland using a **grid-based cellular automata model**.  
- **Red cells:** initial pest outbreak  
- **Orange cells:** spread over time
""")

# --- Sidebar Controls ---
st.sidebar.header("Simulation Controls")
grid_size = st.sidebar.slider("Grid Size", min_value=10, max_value=50, value=30, step=5)
initial_infection_ratio = st.sidebar.slider("Initial Infection Ratio", 0.01, 0.2, 0.05)
humidity_effect = st.sidebar.slider("Humidity Effect (Spread Bias 0-1)", 0.0, 1.0, 0.2)
wind_direction = st.sidebar.selectbox(
    "Wind Direction",
    options=["None", "North", "South", "East", "West",
             "Northeast", "Northwest", "Southeast", "Southwest"]
)

# --- Initialize Grid ---
@st.cache_data
def initialize_grid(grid_size, infection_ratio):
    grid = np.zeros((grid_size, grid_size))
    initial_infected = np.zeros((grid_size, grid_size))
    num_infected = int(grid_size * grid_size * infection_ratio)
    infected_indices = np.random.choice(grid_size * grid_size, num_infected, replace=False)
    for idx in infected_indices:
        row = idx // grid_size
        col = idx % grid_size
        grid[row, col] = 1
        initial_infected[row, col] = 1
    return grid, initial_infected

simulation, initial_infected = initialize_grid(grid_size, initial_infection_ratio)
current_step = 0

# --- Cellular Automata Spread Function ---
def spread(grid, initial_grid, wind_dir):
    new_grid = grid.copy()
    base_prob = 0.25  # base spread probability
    for i in range(grid_size):
        for j in range(grid_size):
            if grid[i, j] == 1:
                for x in range(max(0, i-1), min(grid_size, i+2)):
                    for y in range(max(0, j-1), min(grid_size, j+2)):
                        if grid[x, y] == 0:
                            prob = base_prob + humidity_effect
                            # Wind direction effect
                            if wind_dir != "None":
                                if wind_dir == "North" and x < i: prob += 0.2
                                elif wind_dir == "South" and x > i: prob += 0.2
                                elif wind_dir == "West" and y < j: prob += 0.2
                                elif wind_dir == "East" and y > j: prob += 0.2
                                elif wind_dir == "Northeast" and x < i and y > j: prob += 0.2
                                elif wind_dir == "Northwest" and x < i and y < j: prob += 0.2
                                elif wind_dir == "Southeast" and x > i and y > j: prob += 0.2
                                elif wind_dir == "Southwest" and x > i and y < j: prob += 0.2
                            if np.random.rand() < min(prob, 1):
                                new_grid[x, y] = 1
    return new_grid

# --- Prediction Functions ---
def percentage_affected(grid):
    return (np.sum(grid == 1) / (grid_size * grid_size)) * 100

def approx_steps_to_full_spread(grid):
    total_cells = grid_size * grid_size
    infected_cells = np.sum(grid == 1)
    temp_grid = grid.copy()
    future_infected = np.sum(spread(temp_grid, initial_infected, wind_direction) == 1)
    spread_rate = future_infected - infected_cells
    if spread_rate <= 0:
        return "Very Slow"
    steps = int((total_cells - infected_cells) / spread_rate)
    return steps

# --- Run Simulation Step ---
if st.button("Run One Simulation Step"):
    simulation = spread(simulation, initial_infected, wind_direction)
    current_step += 1

# --- Prepare Heatmap Colors ---
# 0 = uninfected → white
# 1 = initial infection → red
# 2 = newly infected → orange
display_grid = np.zeros_like(simulation)
display_grid[simulation == 1] = 2  # all infected
display_grid[initial_infected == 1] = 1  # initial infection red

colors = ["white", "red", "orange"]

fig = px.imshow(display_grid,
                color_continuous_scale=colors,
                zmin=0, zmax=2,
                title=f"Pest Risk Heatmap (Step {current_step})")
st.plotly_chart(fig, use_container_width=True)

# --- Display Stats ---
perc = percentage_affected(simulation)
steps_needed = approx_steps_to_full_spread(simulation)

st.write(f"**Percentage of Area Affected:** {perc:.2f}%")
st.write(f"**Approximate Steps to Full Spread(hrs/days):** {steps_needed}")

st.markdown("""
---
**Legend:**  
- **Red:** Initial infected cells  
- **Orange:** Newly infected / spread cells  
- **White:** Safe area
""")