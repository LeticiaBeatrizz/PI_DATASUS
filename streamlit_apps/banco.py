"""Conexão dos painéis Streamlit com o PostgreSQL do Supabase.

Lê DB_USERNAME, DB_PASSWORD, DB_HOST, DB_PORT e DB_NAME do arquivo .env
(ou das variáveis de ambiente do servidor).
"""
import os

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

VARIAVEIS = ["DB_USERNAME", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME"]


@st.cache_resource
def _criar_engine():
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USERNAME"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME"),
    )
    return create_engine(
        url,
        pool_size=2,
        max_overflow=2,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={"connect_timeout": 10},
    )


def get_engine():
    faltando = [v for v in VARIAVEIS if not os.getenv(v)]
    if faltando:
        st.error(
            "Configuração do banco incompleta. Defina no arquivo `.env`: "
            + ", ".join(f"`{v}`" for v in faltando)
        )
        st.stop()
    return _criar_engine()
