import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import text

from comum import liberar_largura_total
from comum_vacinas import get_engine

st.set_page_config(
    page_title="Evolução mensal das doses",
    page_icon="📈",
    layout="wide",
)
liberar_largura_total()

TABELA = "vacinacao_agregada"


@st.cache_data(ttl=600)
def carregar_dados():
    sql = f"""
        SELECT
            YEAR(dt_vacina) AS ano,
            MONTH(dt_vacina) AS mes,
            SUM(qtd_doses) AS total_doses
        FROM {TABELA}
        WHERE
            dt_vacina >= '2020-01-01'
            AND dt_vacina < '2026-12-01'
        GROUP BY
            YEAR(dt_vacina),
            MONTH(dt_vacina)
        ORDER BY ano, mes
    """
    with get_engine().connect() as conn:
        df = pd.read_sql(text(sql), conn)

    if df.empty:
        return df

    df["ano"] = pd.to_numeric(df["ano"], errors="coerce")
    df["mes"] = pd.to_numeric(df["mes"], errors="coerce")
    df["total_doses"] = pd.to_numeric(
        df["total_doses"], errors="coerce"
    ).fillna(0)

    df = df.dropna(subset=["ano", "mes"])
    df["data"] = pd.to_datetime(
        dict(
            year=df["ano"].astype(int),
            month=df["mes"].astype(int),
            day=1,
        )
    )
    return df[["data", "total_doses"]]


def formatar(valor):
    return f"{int(round(valor)):,}".replace(",", ".")


st.caption(
    "Soma de qtd_doses por mês, considerando todas as estratégias e "
    "todos os demais registros, sem filtros. Período: janeiro de 2020 "
    "a novembro de 2026."
)

#gerar página e gráfico
try:
    df = carregar_dados()
except Exception as erro:
    st.error("Não foi possível carregar os dados do banco de dados.")
    st.code(str(erro))
    st.stop()

if df.empty:
    st.warning("Não foram encontrados dados para o período solicitado.")
    st.stop()

# exibe todos os meses registrados, mesmo que não haja doses aplicadas (valor zero)
calendario = pd.date_range("2020-01-01", "2026-11-01", freq="MS")
serie = (
    df.groupby("data")["total_doses"]
    .sum()
    .reindex(calendario, fill_value=0)
    .rename_axis("data")
    .reset_index()
)

fig = go.Figure()
fig.add_trace(
    go.Scatter(
        x=serie["data"],
        y=serie["total_doses"],
        mode="lines+markers",
        name="Doses aplicadas",
        line=dict(width=2.5, color="#2878B5"),
        marker=dict(size=5),
        customdata=serie["total_doses"],
        hovertemplate=(
            "%{x|%m/%Y}<br>"
            "Total de doses: %{y:,.0f}<extra></extra>"
        ),
    )
)

fig.update_layout(
    title="Total de doses aplicadas por mês (2020–novembro/2026)",
    xaxis=dict(
        title="Mês/ano",
        tickformat="%m/%Y",
        dtick="M3",
        tickangle=-45,
    ),
    yaxis=dict(
        title="Quantidade total de doses",
        rangemode="tozero",
        tickformat=",",
    ),
    showlegend=False,
    hovermode="x unified",
    margin=dict(l=55, r=30, t=75, b=90),
)

st.plotly_chart(fig, use_container_width=True)

total_periodo = serie["total_doses"].sum()
media_mensal = serie["total_doses"].mean()
col1, col2 = st.columns(2)
col1.metric("Total de doses no período", formatar(total_periodo))
col2.metric("Média mensal de doses", formatar(media_mensal))

with st.expander("Consultar os valores mês a mês"):
    tabela = serie.rename(
        columns={"data": "Mês", "total_doses": "Total de doses"}
    ).copy()
    tabela["Mês"] = tabela["Mês"].dt.strftime("%m/%Y")
    tabela["Total de doses"] = tabela["Total de doses"].round().astype("int64")
    st.dataframe(tabela, hide_index=True, use_container_width=True)

st.caption(
    "Os meses sem registros na consulta são apresentados com valor zero. "
    "Dezembro de 2026 não está incluído."
)
