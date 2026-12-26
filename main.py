import streamlit as st
from core.dashboard import render_app

st.set_page_config(
    page_title="WRK - NEBULA4DEEP",
    page_icon="N",
    layout="wide",
    initial_sidebar_state="expanded",
)
render_app()
