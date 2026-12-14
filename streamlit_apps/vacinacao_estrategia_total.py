import pandas as pd
import unicodedata
import re
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import text

from comum import liberar_largura_total
from comum_vacinas import get_engine

st.set_page_config(page_title="Total de doses por estratégia", layout="wide")
liberar_largura_total()

TABELA = "vacinacao_agregada"
SEM_DESCRICAO = "sem descrição encontrada"

ESTRATEGIAS = {
    "0": "Não classificado (sem código oficial)",
    "1": "Rotina",
    "2": "Especial",
    "3": "Bloqueio",
    "4": "Intensificação",
    "5": "Campanha indiscriminada",
    "6": "Campanha seletiva",
    "7": "Soroterapia",
    "8": "Serviço privado",
    "9": "Monitoramento rápido de cobertura vacinal",
    "10": "Pesquisa",
    "11": "Pré-exposição",
    "12": "Pós-exposição",
    "13": "Reexposição",
    "14": "Vacinação escolar",
    "15": "Vacinação escolar (código do e-SUS APS)",
}


@st.cache_data(ttl=600)
def carregar_dados():
    sql = f"""
        SELECT
            YEAR(dt_vacina) AS ano,
            MONTH(dt_vacina) AS mes,
            co_estrategia_vacinacao AS estrategia,
            SUM(qtd_doses) AS doses
        FROM {TABELA}
        WHERE
            dt_vacina >= '2020-01-01'
            AND dt_vacina < '2026-12-01'
        GROUP BY
            YEAR(dt_vacina),
            MONTH(dt_vacina),
            co_estrategia_vacinacao
        ORDER BY ano, mes
    """
    with get_engine().connect() as conn:
        df = pd.read_sql(text(sql), conn)

    if df.empty:
        return df

    df["ano"] = pd.to_numeric(df["ano"], errors="coerce")
    df["mes"] = pd.to_numeric(df["mes"], errors="coerce")
    df["doses"] = pd.to_numeric(df["doses"], errors="coerce").fillna(0)
    df = df.dropna(subset=["ano", "mes"])
    df["ano"] = df["ano"].astype(int)
    df["mes"] = df["mes"].astype(int)

    df["estrategia_codigo"] = df["estrategia"].apply(
        lambda v: "Não informado" if pd.isna(v) else str(int(v))
    )
    df["estrategia_nome"] = df["estrategia_codigo"].apply(
        lambda c: "Não informado"
        if c == "Não informado"
        else f"{c} - {ESTRATEGIAS.get(c, SEM_DESCRICAO)}"
    )
    return df


def chave_alfabetica(valor):
    """Ordena descrições alfabeticamente, ignorando acentos e código numérico inicial."""
    texto = re.sub(r"^\s*\d+\s*[-–:]\s*", "", str(valor))
    return (
        unicodedata.normalize("NFKD", texto)
        .encode("ascii", "ignore")
        .decode("ascii")
        .casefold()
    )

def formatar(valor):
    return f"{int(round(valor)):,}".replace(",", ".")


st.caption(
    "Fonte: DATASUS. Os valores representam a soma de qtd_doses por estratégia "
    "de vacinação, sem divisão por sexo. O período considerado vai de janeiro "
    "de 2020 a novembro de 2026."
)

#gerar página e gráfico
try:
    df = carregar_dados()
except Exception as erro:
    st.error("Não foi possível carregar os dados do banco de dados.")
    st.code(str(erro))
    st.stop()

if df.empty:
    st.warning("Não foram encontrados dados válidos para construir o gráfico.")
    st.stop()

# Recorte temporal mensal
meses_disponiveis = pd.date_range(
    "2020-01-01", "2026-11-01", freq="MS"
).to_pydatetime().tolist()


def rotulo_mes(data):
    return f"{data.month:02d}/{data.year}"


intervalo = st.select_slider(
    "Selecione o recorte temporal:",
    options=meses_disponiveis,
    value=(meses_disponiveis[0], meses_disponiveis[-1]),
    format_func=rotulo_mes,
)

data_inicio = pd.Timestamp(intervalo[0])
data_fim = pd.Timestamp(intervalo[1])
proximo_mes = data_fim + pd.offsets.MonthBegin(1)

datas_registro = pd.to_datetime(
    dict(year=df["ano"], month=df["mes"], day=1)
)
df_periodo = df[
    (datas_registro >= data_inicio) & (datas_registro < proximo_mes)
].copy()

periodo = f"{rotulo_mes(data_inicio)} a {rotulo_mes(data_fim)}"

if df_periodo.empty:
    st.warning("Não há dados para o recorte temporal selecionado.")
    st.stop()

# soma todas as doses por estratégia, exibindo valor total
resumo = (
    df_periodo.groupby("estrategia_nome", as_index=False)["doses"]
    .sum()
    .rename(columns={"doses": "total_doses"})
)
resumo = resumo.sort_values(
    "estrategia_nome",
    key=lambda coluna: coluna.map(chave_alfabetica),
    ascending=True,
)

if resumo.empty:
    st.warning("Não há doses registradas para o período selecionado.")
    st.stop()

fig = go.Figure()
fig.add_trace(
    go.Bar(
        x=resumo["total_doses"],
        y=resumo["estrategia_nome"],
        orientation="h",
        marker_color="#2878B5",
        text=[formatar(v) for v in resumo["total_doses"]],
        textposition="outside",
        cliponaxis=False,
        customdata=resumo[["total_doses"]],
        hovertemplate=(
            "%{y}<br>Total de doses: %{customdata[0]:,.0f}<extra></extra>"
        ),
    )
)

fig.update_layout(
    title=f"Total de doses por estratégia de vacinação — {periodo}",
    height=max(420, 42 * len(resumo) + 130),
    xaxis=dict(title="Quantidade total de doses", rangemode="tozero"),
    yaxis=dict(
        title="Estratégia de vacinação",
        categoryorder="array",
        categoryarray=resumo["estrategia_nome"].tolist(),
        autorange="reversed",
    ),
    showlegend=False,
    margin=dict(l=35, r=90, t=80, b=55),
    hovermode="closest",
)

st.plotly_chart(fig, use_container_width=True)

soma_periodo = float(resumo["total_doses"].sum())
st.markdown(
    f"<div style='text-align:center;font-size:30px;font-weight:600'>"
    f"{formatar(soma_periodo)}</div>"
    f"<div style='text-align:center;color:gray;font-size:14px'>"
    f"Total geral de doses — {periodo}</div>",
    unsafe_allow_html=True,
)

with st.expander("Consultar tabela com quantidade total por estratégia"):
    tabela = resumo.rename(
        columns={
            "estrategia_nome": "Estratégia de vacinação",
            "total_doses": "Total de doses",
        }
    ).copy()
    tabela["Total de doses"] = tabela["Total de doses"].round().astype("int64")
    st.dataframe(tabela, hide_index=True, use_container_width=True)

st.caption(
    f"Recorte temporal selecionado: {periodo}. A base consultada contempla "
    "janeiro de 2020 a novembro de 2026; dezembro de 2026 não está incluído."
)
