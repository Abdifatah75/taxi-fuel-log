import streamlit as st
import sqlite3
import datetime
import pandas as pd

# Connect to SQLite database (creates if not exists)
conn = sqlite3.connect('taxi_fuel_logs.db')
cursor = conn.cursor()

# Create table if not exists
cursor.execute('''
CREATE TABLE IF NOT EXISTS fuel_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    driver_name TEXT NOT NULL,
    car_id INTEGER NOT NULL,  # e.g., 1, 2, or 3 for your cars
    km_reading REAL NOT NULL,
    fuel_type TEXT NOT NULL,  # e.g., Super 95, Diesel, etc.
    fuel_amount REAL  # Optional: amount in liters or euros
)
''')
conn.commit()

def log_fuel_entry(driver_name, car_id, km_reading, fuel_type, fuel_amount=None):
    """Log a new fuel entry."""
    date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
    INSERT INTO fuel_logs (date, driver_name, car_id, km_reading, fuel_type, fuel_amount)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (date, driver_name, car_id, km_reading, fuel_type, fuel_amount))
    conn.commit()
    st.success(f"Entry logged for {driver_name} on Car {car_id} at {km_reading} km with {fuel_type}.")

def view_all_logs():
    """View all logs."""
    df = pd.read_sql_query("SELECT * FROM fuel_logs", conn)
    if df.empty:
        st.info("No logs found.")
    else:
        st.dataframe(df)

def view_summary():
    """View summary: total fills, per driver/car."""
    df = pd.read_sql_query("""
    SELECT car_id, driver_name, COUNT(*) as total_fills, AVG(km_reading) as avg_km, 
           MAX(km_reading) - MIN(km_reading) as total_km_driven_approx
    FROM fuel_logs 
    GROUP BY car_id, driver_name
    """, conn)
    if df.empty:
        st.info("No summaries available.")
    else:
        st.dataframe(df)

# Streamlit App Interface
st.title("Taxi Fuel Logger App")
st.write("Log kilometer reading and fuel details every time you fill the tank.")

# Sidebar for navigation
menu = st.sidebar.selectbox("Menu", ["Log Entry", "View Logs", "View Summary"])

if menu == "Log Entry":
    with st.form("fuel_form"):
        driver_name = st.text_input("Driver Name")
        car_id = st.selectbox("Car ID", [1, 2, 3])  # For your 3 cars
        km_reading = st.number_input("Current KM Reading", min_value=0.0)
        fuel_type = st.selectbox("Fuel Type", ["Super 95", "Super 98", "Diesel", "E10", "Other"])
        fuel_amount = st.number_input("Fuel Amount (optional, in liters or euros)", min_value=0.0, value=0.0)
        submitted = st.form_submit_button("Log Entry")
        if submitted:
            if driver_name and km_reading > 0:
                log_fuel_entry(driver_name, car_id, km_reading, fuel_type, fuel_amount if fuel_amount > 0 else None)
            else:
                st.error("Please fill in Driver Name and KM Reading.")

elif menu == "View Logs":
    view_all_logs()

elif menu == "View Summary":
    view_summary()

# Close connection when done (but in Streamlit, it stays open during session)
# conn.close()  # Uncomment if running locally, but for deployment, handle in shutdown if needed
