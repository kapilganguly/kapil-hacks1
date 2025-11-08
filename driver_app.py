import streamlit as st
import json

# Use the config we set up earlier
st.set_page_config(page_title="Driver App", page_icon="🚑", layout="wide")
st.title("Ambulance Driver App")

# --- This is our hard-coded route ---
# A 10-point route from Manipal to St. John's
ROUTE = [
    {"lat": 12.9600, "lon": 77.6483}, # 1. Manipal Hospital
    {"lat": 12.9580, "lon": 77.6475}, # 2.
    {"lat": 12.9565, "lon": 77.6460}, # 3.
    {"lat": 12.9540, "lon": 77.6420}, # 4. Inner Ring Rd
    {"lat": 12.9520, "lon": 77.6390}, # 5.
    {"lat": 12.9490, "lon": 77.6350}, # 6. Near Koramangala
    {"lat": 12.9460, "lon": 77.6300}, # 7.
    {"lat": 12.9430, "lon": 77.6250}, # 8.
    {"lat": 12.9400, "lon": 77.6200}, # 9.
    {"lat": 12.9380, "lon": 77.6187}  # 10. St. John's Hospital
]

# --- We use session_state to remember our trip status ---
if 'trip_active' not in st.session_state:
    st.session_state.trip_active = False
    st.session_state.route_index = 0 # This is new!

# This is our helper function to write data to the "database"
def update_json_file():
    if st.session_state.trip_active:
        # Get the current GPS point from our route
        current_location = ROUTE[st.session_state.route_index]
        
        data = {
            "status": "active",
            "patient_status": st.session_state.patient_status,
            "destination": st.session_state.destination,
            "latitude": current_location['lat'],
            "longitude": current_location['lon']
        }
    else:
        # If trip is not active, write an empty file
        data = {}
    
    # Write the data to our "database" file
    try:
        with open("live_location.json", "w") as f:
            json.dump(data, f)
    except Exception as e:
        st.error(f"Error writing to file: {e}")

# --- Input Form ---
patient_status = st.selectbox(
    "Patient Status:",
    ["Critical", "Serious", "Stable"],
    index=0
)
destination = st.text_input("Destination:", "St. John's Hospital, Koramangala")

st.divider()

# --- Control Buttons ---
col1, col2, col3 = st.columns(3)

with col1:
    # START Button
    if st.button("START TRIP"):
        st.session_state.trip_active = True
        st.session_state.route_index = 0 # Start at the beginning
        
        st.session_state.patient_status = patient_status
        st.session_state.destination = destination
        
        update_json_file()
        st.success("TRIP STARTED! Police notified.")
        st.balloons()

with col2:
    # MOVE ALONG ROUTE Button
    if st.button("Move to Next Point"):
        if st.session_state.trip_active:
            # Check if we are at the end of the route
            if st.session_state.route_index < len(ROUTE) - 1:
                # Move to the next point
                st.session_state.route_index += 1
                update_json_file()
                st.info(f"Moving to point {st.session_state.route_index + 1} of {len(ROUTE)}")
            else:
                st.warning("You have arrived at the destination!")
        else:
            st.warning("Start a trip first!")

with col3:
    # END Button
    if st.button("END TRIP"):
        st.session_state.trip_active = False
        st.session_state.route_index = 0 # Reset index
        
        update_json_file()
        st.info("Trip ended. System is clear.")