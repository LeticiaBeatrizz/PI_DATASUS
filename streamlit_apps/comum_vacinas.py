import pandas as pd
import streamlit as st
from sqlalchemy import text

from banco import get_engine  # noqa: F401  (usado pelos painéis vacinacao_*)


@st.cache_data(ttl=600)
def _consultar(sql, params):
    with get_engine().connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


def consultar(sql, params=None):
    return _consultar(sql, params)
