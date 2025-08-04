import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from streamlit_autorefresh import st_autorefresh
import random

# Sri Lankan first and last names for users
first_names = [
    "Nimal", "Sunil", "Kamal", "Amal", "Lakmal", "Saman", "Ruwan", "Dilshan",
    "Ranjith", "Chamara", "Kasun", "Thilina", "Sandun", "Nadeesha", "Asela"
]
last_names = [
    "Perera", "Fernando", "Silva", "Jayasinghe", "Wijesinghe", "Kumarasinghe",
    "Bandara", "Gunasekara", "Herath", "Dissanayake", "Karunaratne", "De Silva",
    "Senanayake", "Rajapaksha", "Ekanayake"
]

# ---------------- Generate a Random User ----------------
def generate_user(user_id):
    ip_prefixes = {
        "LAN": ["192.168.1.", "192.168.0."],
        "VPN": ["10.8.0.", "10.9.0."],
        "External": ["203.0.113.", "198.51.100."]
    }

    activities = [
        "HTTP GET", "DNS request", "Accessed port 80", "Accessed port 443",
        "Ping", "Login request", "File download", "SQL Injection attempt",
        "Unauthorized access attempt", "Port scan detected"
    ]

    predictions = {
        "Normal": ["HTTP GET", "DNS request", "Accessed port 80", "Accessed port 443", "Ping", "Login request", "File download"],
        "Malicious": ["Unauthorized access attempt", "SQL Injection attempt", "Port scan detected"]
    }

    user_type = random.choice(list(ip_prefixes.keys()))
    ip = ip_prefixes[user_type][0] + str(random.randint(1, 254))
    activity = random.choice(activities)
    prediction = "Malicious" if activity in predictions["Malicious"] else "Normal"
    timestamp = datetime.now()
    duration = random.randint(2, 5)  # user stays online 2–5 minutes

    # Randomly assign names or mark as anonymous
    is_anonymous = random.random() < 0.05  # 5% chance user is anonymous
    if is_anonymous:
        first_name = "Anonymous"
        last_name = "User"
    else:
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)

    return {
        "User ID": user_id,
        "First Name": first_name,
        "Last Name": last_name,
        "Timestamp": timestamp,
        "IP": ip,
        "Activity": activity,
        "AI Prediction": prediction,
        "User Type": user_type,
        "Active Until": timestamp + timedelta(minutes=duration)
    }

# ---------------- Setup Session State ----------------
if "users" not in st.session_state:
    initial_count = random.randint(35, 70)
    st.session_state.users = []
    for i in range(initial_count):
        st.session_state.users.append(generate_user(i))
    st.session_state.user_id_counter = initial_count
if "user_id_counter" not in st.session_state:
    st.session_state.user_id_counter = 0
if "next_update_time" not in st.session_state:
    st.session_state.next_update_time = datetime.now()

# ---------------- Manage User Sessions (Add/Remove) ----------------
def update_users():
    now = datetime.now()

    # Remove expired users
    st.session_state.users = [
        user for user in st.session_state.users
        if user["Active Until"] > now
    ]

    current_user_count = len(st.session_state.users)

    # Update user list every 10 seconds for smoother real-time updates
    if now >= st.session_state.next_update_time:
        # Keep user count between 35 and 70 with small random changes
        if current_user_count < 35:
            action = "add"
        elif current_user_count > 70:
            action = "remove"
        else:
            # Higher chance to do nothing, small chance to add or remove
            action = random.choices(
                ["add", "remove", "none"], weights=[0.3, 0.3, 0.4], k=1
            )[0]

        if action == "add":
            new_user_count = random.randint(1, 3)  # add 1 to 3 users at a time
            for _ in range(new_user_count):
                user_id = st.session_state.user_id_counter
                st.session_state.user_id_counter += 1
                st.session_state.users.append(generate_user(user_id))

        elif action == "remove" and current_user_count > 35:
            remove_count = random.randint(1, min(3, current_user_count - 35))
            st.session_state.users = st.session_state.users[remove_count:]

        # Set next update 10 seconds later
        st.session_state.next_update_time = now + timedelta(seconds=10)

# ---------------- Load Live Data ----------------
@st.cache_data(ttl=5)
def load_data():
    update_users()
    df = pd.DataFrame(st.session_state.users)
    return df

# ---------------- Display the Dashboard ----------------
def show_dashboard(df):
    st.title("AI Network Traffic Monitoring Dashboard")

    # Format timestamps just before display for real-time update
    display_df = df.copy()
    display_df["Timestamp"] = display_df["Timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    display_df["Active Until"] = display_df["Active Until"].dt.strftime("%Y-%m-%d %H:%M:%S")

    drop_cols = [col for col in ["User ID", "Active Until"] if col in display_df.columns]
    st.header("📋 Network Traffic Logs")
    st.dataframe(display_df.drop(columns=drop_cols), use_container_width=True)

    # Summary
    total_logs = len(df)
    malicious_activities = (df["AI Prediction"] == "Malicious").sum()
    normal_activities = (df["AI Prediction"] == "Normal").sum()
    unauthorized_attempts = df[df["Activity"].str.contains("Unauthorized access attempt", case=False)].shape[0]

    st.header("📊 Traffic Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Logs", total_logs)
    col2.metric("Normal Activities", normal_activities)
    col3.metric("Malicious Activities", malicious_activities)
    col4.metric("Unauthorized Attempts", unauthorized_attempts)

    # User Access
    st.header("👥 User Access Table")
    lan_users = df[df["User Type"] == "LAN"]
    vpn_users = df[df["User Type"] == "VPN"]

    def behavior_count(sub_df):
        normal = (sub_df["AI Prediction"] == "Normal").sum()
        abnormal = (sub_df["AI Prediction"] == "Malicious").sum()
        return normal, abnormal

    lan_normal, lan_abnormal = behavior_count(lan_users)
    vpn_normal, vpn_abnormal = behavior_count(vpn_users)

    st.write(f"Total LAN users: {len(lan_users)}")
    st.write(f"LAN normal: {lan_normal} | LAN abnormal: {lan_abnormal}")
    st.write(f"Total VPN users: {len(vpn_users)}")
    st.write(f"VPN normal: {vpn_normal} | VPN abnormal: {vpn_abnormal}")

    if unauthorized_attempts > 0:
        st.warning(f"⚠️ High unauthorized attempts: {unauthorized_attempts}")

    # Show count of anonymous users currently connected
    anon_count = df[(df["First Name"] == "Anonymous") & (df["Last Name"] == "User")].shape[0]
    if anon_count > 0:
        st.warning(f"⚠️ {anon_count} anonymous user(s) currently logged in.")

    st.markdown("---")
    st.markdown("Dashboard powered by **AI Network Traffic Monitoring System**")

# ---------------- Main Function ----------------
def main():
    st.sidebar.title("🔄 Refresh Control")
    auto_refresh_enabled = st.sidebar.checkbox("Auto-Refresh Every 10 Seconds", value=True)
    manual_refresh = st.sidebar.button("🔁 Manual Refresh Now")

    # Use st_autorefresh for automatic refresh every 10 seconds to simulate near real-time
    if auto_refresh_enabled:
        st_autorefresh(interval=10 * 1000, key="auto_refresh")

    if manual_refresh:
        st.cache_data.clear()

    df = load_data()
    show_dashboard(df)

# ---------------- Run the App ----------------
if __name__ == "__main__":
    main()
