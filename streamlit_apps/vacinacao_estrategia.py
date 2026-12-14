import pandas as pd
import unicodedata
import re
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import text

from comum import liberar_largura_total
from comum_vacinas import get_engine

st.set_page_config(page_title="Vacinação por estratégia e sexo", layout="wide")
liberar_largura_total()
TABELA = "vacinacao_agregada"
ROTULOS_SEXO = {"M": "Masculino", "F": "Feminino", "I": "Indefinido"}
ORDEM_SEXO = ["Masculino", "Feminino", "Indefinido"]
CORES_SEXO = {"Masculino": "#2878B5", "Feminino": "#E76F9A", "Indefinido": "#9A9A9A"}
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
            tp_sexo_paciente AS sexo,
            SUM(qtd_doses) AS doses
        FROM {TABELA}
        WHERE
            dt_vacina >= '2020-01-01'
            AND dt_vacina < '2026-12-01'
        GROUP BY
            YEAR(dt_vacina),
            MONTH(dt_vacina),
            co_estrategia_vacinacao,
            tp_sexo_paciente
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
    df["sexo"] = df["sexo"].astype("string").str.strip().str.upper()
    df["sexo_label"] = df["sexo"].map(ROTULOS_SEXO).fillna("Indefinido")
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
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").casefold()


def formatar(valor):
    return f"{int(round(valor)):,}".replace(",", ".")

def criar_grafico(df, estrategias_exibidas, titulo):
    resumo = (df.groupby(["estrategia_nome", "sexo_label"])["doses"].sum()
        .unstack(fill_value=0).reindex(index=estrategias_exibidas, columns=ORDEM_SEXO, fill_value=0))
    totais = resumo.sum(axis=1)
    percentuais = resumo.div(totais.replace(0, pd.NA), axis=0).fillna(0) * 100
    fig = go.Figure()
    for sexo in ORDEM_SEXO:
        valores, perc = resumo[sexo].tolist(), percentuais[sexo].tolist()
        fig.add_trace(go.Bar(name=sexo, y=estrategias_exibidas, x=perc, orientation="h",
            marker_color=CORES_SEXO[sexo], text=[f"{p:.1f}%" if p >= 4 else "" for p in perc],
            textposition="inside", insidetextanchor="middle",
            customdata=[[valores[i], perc[i], int(totais.iloc[i])] for i in range(len(estrategias_exibidas))],
            hovertemplate=("%{y}<br>" + sexo + "<br>Doses: %{customdata[0]:,.0f}<br>"
                + "Participação na estratégia: %{customdata[1]:.1f}%<br>Total da estratégia: %{customdata[2]:,.0f}<extra></extra>")))
    fig.update_layout(barmode="stack", title=titulo, height=max(420, 42 * len(estrategias_exibidas) + 150),
        xaxis=dict(title="Participação dentro do grupo (%)", range=[0, 100], ticksuffix="%"),
        yaxis=dict(title="Estratégia de vacinação", categoryorder="array", categoryarray=estrategias_exibidas, autorange="reversed"),
        legend=dict(title="Sexo", orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        margin=dict(l=35, r=25, t=95, b=55), hovermode="closest")
    return fig, resumo, totais

st.subheader("Distribuição por estratégia de vacinação e sexo")

st.caption(
    "Fonte: DATASUS. Valores representam a soma de qtd_doses, "
    "agrupada por estratégia de vacinação e sexo. "
    "O período considerado vai de janeiro de 2020 a novembro de 2026."
)

# gerar página e gráfico
try:
    df = carregar_dados()
except Exception as erro:
    st.error("Não foi possível carregar os dados do banco de dados.")
    st.code(str(erro))
    st.stop()

if df.empty:
    st.warning("Não foram encontrados dados válidos para construir o gráfico.")
    st.stop()

# Recorte temporal independente da estratégia: permite selecionar qualquer intervalo
# mensal entre janeiro/2020 e novembro/2026.
meses_disponiveis = pd.date_range("2020-01-01", "2026-11-01", freq="MS").to_pydatetime().tolist()

def rotulo_mes(data):
    return f"{data.month:02d}/{data.year}"

intervalo = st.select_slider(
    "Selecione o recorte temporal:",
    options=meses_disponiveis,
    value=(meses_disponiveis[0], meses_disponiveis[-1]),
    format_func=rotulo_mes,
)

data_inicio, data_fim = pd.Timestamp(intervalo[0]), pd.Timestamp(intervalo[1])
# O limite superior é exclusivo para incluir todo o mês final selecionado.
proximo_mes = data_fim + pd.offsets.MonthBegin(1)
df_periodo = df[
    (pd.to_datetime(dict(year=df["ano"], month=df["mes"], day=1)) >= data_inicio)
    & (pd.to_datetime(dict(year=df["ano"], month=df["mes"], day=1)) < proximo_mes)
].copy()
periodo = f"{rotulo_mes(data_inicio)} a {rotulo_mes(data_fim)}"
titulo_periodo = periodo

if df_periodo.empty:
    st.warning("Não há dados para o recorte temporal selecionado.")
    st.stop()

# Todas as estratégias são exibidas em um único gráfico, em ordem alfabética.
df_filtrado = df_periodo.copy()
ordem = sorted(
    df_filtrado["estrategia_nome"].dropna().unique().tolist(),
    key=chave_alfabetica,
)

if df_filtrado.empty or not ordem:
    st.warning("Não há doses registradas para a estratégia e o período selecionados.")
    st.stop()

fig, resumo, totais = criar_grafico(
    df_filtrado,
    ordem,
    f"Distribuição por sexo nas estratégias de vacinação — {titulo_periodo}",
)
st.plotly_chart(fig, use_container_width=True)

soma_periodo = float(resumo.to_numpy().sum())
st.markdown(
    f"<div style='text-align:center;font-size:30px;font-weight:600'>"
    f"{formatar(soma_periodo)}</div>"
    f"<div style='text-align:center;color:gray;font-size:14px'>"
    f"Total de doses — {periodo}</div>",
    unsafe_allow_html=True,
)

st.subheader("Interpretação por estratégia")
for nome in ordem:
    total = float(totais.loc[nome])
    if total <= 0:
        continue

    pm = float(resumo.loc[nome, "Masculino"] / total * 100)
    pf = float(resumo.loc[nome, "Feminino"] / total * 100)
    pi = float(resumo.loc[nome, "Indefinido"] / total * 100)

    st.markdown(
        f"Na estratégia **{nome}**, há **{pm:.1f}% de homens**, "
        f"**{pf:.1f}% de mulheres** e **{pi:.1f}% de pessoas "
        f"com sexo indefinido** (total: **{formatar(total)} doses**)."
    )

with st.expander("Consultar tabela com quantidades e percentuais"):
    linhas = []
    for nome in ordem:
        total = float(totais.loc[nome])
        linha = {
            "Estratégia de vacinação": nome,
            "Total de doses": int(round(total)),
        }
        for sexo in ORDEM_SEXO:
            valor = float(resumo.loc[nome, sexo])
            linha[f"{sexo} (doses)"] = int(round(valor))
            linha[f"{sexo} (%)"] = round(valor / total * 100, 2) if total else 0
        linhas.append(linha)

    st.dataframe(
        pd.DataFrame(linhas),
        hide_index=True,
        use_container_width=True,
    )

st.caption(
    f"Recorte temporal selecionado: {periodo}. A base consultada contempla "
    "janeiro de 2020 a novembro de 2026; dezembro de 2026 não está incluído."
)
