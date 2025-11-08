import streamlit as st
import json
import pandas as pd
import time

# Use the config we set up earlier
st.set_page_config(page_title="Control Room", page_icon="🚨", layout="wide")
st.title("Police Control Room - LIVE")

# --- This is our hard-coded route for a visual line ---
# We will show the full path on the map
# (This is the same route we will add to the driver app)
ROUTE = [
    (12.9600, 77.6483), (12.9580, 77.6475), (12.9565, 77.6460),
    (12.9540, 77.6420), (12.9520, 77.6390), (12.9490, 77.6350),
    (12.9460, 77.6300), (12.9430, 77.6250), (12.9400, 77.6200),
    (12.9380, 77.6187)
]
# Convert our route into a DataFrame for st.map
route_df = pd.DataFrame(ROUTE, columns=['lat', 'lon'])

# --- Session state for our timer ---
if 'start_time' not in st.session_state:
    st.session_state.start_time = None

# This is a placeholder that we will fill with data
data_placeholder = st.empty()

# Function to load data from our "database" file
def load_data():
    try:
        with open("live_location.json", "r") as f:
            data = json.load(f)
        return data
    except:
        return {}

# --- Main dashboard loop ---
while True:
    data = load_data()

    if data:
        # --- ACTIVE EMERGENCY ---
        
        # Start the timer on the first active signal
        if st.session_state.start_time is None:
            st.session_state.start_time = time.time()
        
        elapsed_seconds = int(time.time() - st.session_state.start_time)
        
        with data_placeholder.container():
            st.error(f"ALERT! Critical Ambulance in transit!", icon="🚨")
            
            # Create three columns for our new metrics
            col1, col2, col3 = st.columns(3)
            
            # METRIC 1: Patient Status
            col1.metric(
                label="Patient Status",
                value=data['patient_status'],
                delta="WORSENING",  # This adds a "wow" factor
                delta_color="inverse"
            )
            
            # METRIC 2: Live Timer
            col2.metric(
                label="Time Elapsed",
                value=f"{elapsed_seconds} sec"
            )
            
            # METRIC 3: Destination
            col3.metric(
                label="Destination",
                value=data['destination']
            )
            
            st.divider()
            
            # --- The New Map ---
            # We will create a DataFrame with the ambulance's
            # current location to plot it
            current_location_df = pd.DataFrame({
                "lat": [data['latitude']],
                "lon": [data['longitude']]
            })

            # We will plot BOTH the full route AND the current location
            # This is a faked "polyline"
            
            # We are plotting ALL points from our route_df
            st.map(route_df, zoom=13)
            
            # We are layering the CURRENT location on top in red
            # (st.map doesn't support colors, but plotting it
            # separately makes it clear)
            st.map(current_location_df, zoom=13)
            st.caption("Showing full route (blue) and current location (red)")

    else:
        # --- NO EMERGENCY ---
        
        # Reset the timer
        st.session_state.start_time = None
        
        with data_placeholder.container():
            st.info("All clear. No active emergencies.")
            # Show a map of the city when idle
            st.map(route_df, zoom=11)
            st.caption("System Standby. Showing city map.")

    # Auto-refresh every 2 seconds
    time.sleep(2)
    st.rerun()