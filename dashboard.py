import streamlit as st
import pandas as pd
import pickle

# Load AI model and vectorizer
with open("model.pkl", "rb") as f:
    model = pickle.load(f)
with open("vectorizer.pkl", "rb") as f:
    vectorizer = pickle.load(f)

st.title("AI Network Traffic Monitoring Dashboard")

# 1. Load and process packets log file with AI prediction
try:
    with open("packets_log.txt") as f:
        logs = f.readlines()
except FileNotFoundError:
    st.error("No log file found. Please run capture.py first to generate logs.")
    st.stop()

log_data = []
unauthorized_attempts = 0

for log in logs:
    log = log.strip()
    if not log:
        continue
    X_test = vectorizer.transform([log])
    pred = model.predict(X_test)[0]
    label = "Malicious" if pred == 1 else "Normal"
    if "Unauthorized access attempt" in log:
        unauthorized_attempts += 1
    log_data.append({"Log Entry": log, "AI Prediction": label})

# 2. Show logs with AI labels
st.subheader("Network Traffic Logs")
st.table(log_data)

# 3. Summary for logs
total_logs = len(log_data)
malicious_count = sum(1 for d in log_data if d["AI Prediction"] == "Malicious")
normal_count = total_logs - malicious_count

st.subheader("Traffic Summary")
st.markdown(f"- Total log entries: **{total_logs}**")
st.markdown(f"- Malicious activities detected: **{malicious_count}**")
st.markdown(f"- Normal activities: **{normal_count}**")
st.markdown(f"- Unauthorized access attempts: **{unauthorized_attempts}**")

# 4. Load user access table
try:
    access_df = pd.read_csv("access_table.csv")
except FileNotFoundError:
    st.warning("User access table (access_table.csv) not found.")
    access_df = pd.DataFrame()

if not access_df.empty:
    st.subheader("User Access Table")
    st.dataframe(access_df)

    # 5. Count users by type and status
    lan_users = access_df[access_df['ConnectionType'].str.lower() == 'lan']
    dongle_users = access_df[access_df['ConnectionType'].str.lower() == 'dongle']

    st.subheader("User Connection Summary")
    st.markdown(f"- Total LAN users: **{len(lan_users)}**")
    st.markdown(f"- Total Dongle users: **{len(dongle_users)}**")

    # Show counts of normal vs abnormal behavior (assuming 'Status' column)
    normal_lan = len(lan_users[lan_users['Status'].str.lower() == 'normal'])
    abnormal_lan = len(lan_users) - normal_lan
    normal_dongle = len(dongle_users[dongle_users['Status'].str.lower() == 'normal'])
    abnormal_dongle = len(dongle_users) - normal_dongle

    st.markdown(f"- LAN users with normal behavior: **{normal_lan}**")
    st.markdown(f"- LAN users with abnormal behavior: **{abnormal_lan}**")
    st.markdown(f"- Dongle users with normal behavior: **{normal_dongle}**")
    st.markdown(f"- Dongle users with abnormal behavior: **{abnormal_dongle}**")

# 6. Alert if too many unauthorized attempts
if unauthorized_attempts > 3:
    st.error(f"⚠️ Warning: High number of unauthorized access attempts detected ({unauthorized_attempts})!")

st.markdown("---")
st.markdown("Dashboard powered by AI Network Traffic Monitoring System")
