"""Acesso ao banco de vacinação (SQLite) compartilhado pelos painéis vacinacao_*.py.

O banco data/vacinacao.db é gerado a partir do dump MySQL por
`python -m scripts.importar_vacinacao` (o run.py faz isso automaticamente).

As consultas dos painéis foram escritas para MySQL e usam YEAR() e MONTH().
Essas duas funções são registradas aqui no SQLite, então as consultas continuam
as mesmas. Para voltar ao MySQL, basta trocar o conteúdo de _criar_engine().
"""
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
    # URL.create evita interpretar o caminho como texto (espaços e parênteses, comuns no Windows)
    engine = create_engine(URL.create("sqlite", database=caminho))

    @event.listens_for(engine, "connect")
    def _registrar_funcoes(conexao, _):
        conexao.create_function("YEAR", 1, _ano, deterministic=True)
        conexao.create_function("MONTH", 1, _mes, deterministic=True)

    return engine


@st.cache_data(ttl=600)
def _consultar(sql, params, versao_db):
    # versao_db (data de modificação do .db) entra na chave do cache: se o banco for
    # reimportado, os resultados antigos deixam de ser usados.
    with _criar_engine(DB_VACINAS_PATH).connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


def _exigir_banco():
    """Mostra uma mensagem amigável (em vez de um erro técnico) se o banco não existir."""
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
