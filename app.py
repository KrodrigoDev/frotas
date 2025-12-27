import streamlit as st

from src.utils.dashboard_components import inject_global_css

inject_global_css()

if st.session_state.get("logged_in", False):
    st.switch_page("./pages/2_dashboard.py")
else:
    st.switch_page('../modulo_frotas/pages/1_login.py')
