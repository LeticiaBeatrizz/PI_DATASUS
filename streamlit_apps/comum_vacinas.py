import os

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import URL

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_VACINAS_PATH = os.path.join(BASE_DIR, "data", "vacinacao.db")


def _ano(data):
    return int(data[:4]) if data else None


def _mes(data):
    return int(data[5:7]) if data else None


@st.cache_resource
def _criar_engine(caminho):
    engine = create_engine(URL.create("sqlite", database=caminho))

    @event.listens_for(engine, "connect")
    def _registrar_funcoes(conexao, _):
        conexao.create_function("YEAR", 1, _ano, deterministic=True)
        conexao.create_function("MONTH", 1, _mes, deterministic=True)

    return engine


@st.cache_data(ttl=600)
def _consultar(sql, params, versao_db):
    with _criar_engine(DB_VACINAS_PATH).connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


def _exigir_banco():
    if not os.path.exists(DB_VACINAS_PATH):
        st.error(
            "Banco de vacinação não encontrado. Gere-o com "
            "`python -m scripts.importar_vacinacao` (ou inicie o projeto com `python run.py`)."
        )
        st.stop()


def get_engine():
    _exigir_banco()
    return _criar_engine(DB_VACINAS_PATH)


def consultar(sql, params=None):
    _exigir_banco()
    return _consultar(sql, params, os.path.getmtime(DB_VACINAS_PATH))
