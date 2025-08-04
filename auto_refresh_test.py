import streamlit as st
import datetime

st.experimental_autorefresh(interval=5000, key="refresh_test")

st.title("Auto Refresh Test")

st.write("Last refreshed at:", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
