import pandas as pd
import streamlit as st
from sqlalchemy import text

from banco import get_engine


def liberar_largura_total():
    st.markdown("""
        <style>
            .block-container { max-width: 100% !important; padding-left: 1.5rem; padding-right: 1.5rem; }
            @media (max-width: 640px) {
                .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; }
            }
        </style>
    """, unsafe_allow_html=True)


@st.cache_data(show_spinner=False, ttl=600)
def _ler_tabela(tabela):
    with get_engine().connect() as conexao:
        return pd.read_sql(text(f"SELECT * FROM {tabela}"), conexao)


def carregar_dados():
    return _ler_tabela("casos_humanos"), _ler_tabela("epizootias_pnh")


def fmt(n):
    return f"{int(n):,}".replace(",", ".")
