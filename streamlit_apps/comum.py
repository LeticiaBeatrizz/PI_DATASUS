import os
import sqlite3
from contextlib import closing

import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "datasus.db")


def liberar_largura_total():
    # --- Ajuste de largura: no modo embed (iframe do Flask) o Streamlit ignora o layout="wide"
    # e limita o conteúdo a 736px. Este CSS libera a largura total do iframe.
    st.markdown("""
        <style>
            .block-container { max-width: 100% !important; padding-left: 1.5rem; padding-right: 1.5rem; }
        </style>
    """, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _ler_tabela(tabela, versao_db):
    # versao_db (data de modificação do .db) faz parte da chave do cache:
    # se o banco for reimportado, o cache é invalidado automaticamente.
    with closing(sqlite3.connect(DB_PATH)) as conexao:
        return pd.read_sql(f"SELECT * FROM {tabela}", conexao)


def carregar_dados():
    """Lê as tabelas do banco SQLite (gerado por scripts/importar_json.py)
    e devolve (df_casos_humanos, df_epizootias_pnh) como DataFrames."""
    if not os.path.exists(DB_PATH):
        st.error(
            "Banco de dados não encontrado. Gere-o com "
            "`python -m scripts.importar_json` (ou inicie o projeto com `python run.py`)."
        )
        st.stop()

    versao_db = os.path.getmtime(DB_PATH)
    return _ler_tabela("casos_humanos", versao_db), _ler_tabela("epizootias_pnh", versao_db)


def fmt(n):
    return f"{int(n):,}".replace(",", ".")
