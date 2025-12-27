import streamlit as st
import pandas as pd

def inject_global_css():
    with open("assets/style.css", "r", encoding="utf-8") as f:
        css = f.read()

    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def create_brand_header(title) -> None:
    st.markdown(
        f"""
        <div class="brand-title">
            <h2 class="text-blue">{title}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )


def mostrar_tabela(df: pd.DataFrame, legenda: str):
    st.markdown("""
        <style>
        .titulo-tabela {
            background: linear-gradient(to right, #004B8D, #01A3E3);
            color: white;
            padding: 12px 18px;
            border-radius: 10px 10px 0 0;
            font-size: 20px;
            font-weight: 600;
            text-align: center;
        }
        [data-testid="stDataFrame"] thead tr th {
            background-color: #0056D2 !important;
            color: white !important;
            font-weight: 600 !important;
            text-align: center !important;
            border-bottom: 2px solid #0041A8 !important;
        }
        [data-testid="stDataFrame"] tbody tr:nth-child(odd) { background-color: #f8f9fa !important; }
        [data-testid="stDataFrame"] tbody tr:nth-child(even) { background-color: #eef3ff !important; }
        [data-testid="stDataFrame"] tbody td { text-align: center !important; padding: 10px !important; }
        [data-testid="stDataFrame"] { border-radius: 0 0 10px 10px; box-shadow: 0px 3px 10px rgba(0,0,0,0.1); }
        </style>
    """, unsafe_allow_html=True)

    st.markdown(f'<div class="titulo-tabela">{legenda}</div>', unsafe_allow_html=True)

    return st.data_editor(
        df,
        disabled=[col for col in df.columns],
        width="stretch",
        hide_index=True,
        num_rows="fixed",
    )
