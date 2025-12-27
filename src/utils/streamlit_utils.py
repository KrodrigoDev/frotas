import time
import streamlit as st
from src.model.database import read_table

def refresh_app(delay: float = 1.4, clear_cache: bool = True):
    """
    Aguarda um pequeno intervalo, limpa cache (se habilitado)
    e força o rerun da aplicação Streamlit.
    """
    time.sleep(delay)

    if clear_cache:
        read_table.clear()

    st.rerun()
