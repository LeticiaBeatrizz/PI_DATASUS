import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from comum import liberar_largura_total
from comum_vacinas import consultar

st.set_page_config(page_title="Vacinação por ano e sexo", layout="wide")
liberar_largura_total()

TABELA = "vacinacao_agregada"

REGIOES = {
    "Norte": ["AC", "AP", "AM", "PA", "RO", "RR", "TO"],
    "Nordeste": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "Centro-Oeste": ["DF", "GO", "MT", "MS"],
    "Sudeste": ["ES", "MG", "RJ", "SP"],
    "Sul": ["PR", "RS", "SC"],
}

REGIAO_DA_UF = {
    uf: regiao
    for regiao, ufs in REGIOES.items()
    for uf in ufs
}

ROTULOS_SEXO = {
    "M": "Masculino",
    "F": "Feminino",
    "I": "Indefinido",
}

ORDEM_SEXO = ["Masculino", "Feminino", "Indefinido"]

CORES_SEXO = {
    "Masculino": "#2878B5",
    "Feminino": "#E76F9A",
}

# conexao c/ banco
# consultando dados de sexo e ano, filtrando por macrorregião
@st.cache_data(ttl=600)
def carregar_dados():
    sql = f"""
        SELECT
            YEAR(dt_vacina) AS ano,
            sg_uf_estabelecimento AS uf,
            tp_sexo_paciente AS sexo,
            SUM(qtd_doses) AS total
        FROM {TABELA}
        WHERE
            dt_vacina IS NOT NULL
            AND sg_uf_estabelecimento IS NOT NULL
        GROUP BY
            YEAR(dt_vacina),
            sg_uf_estabelecimento,
            tp_sexo_paciente
        ORDER BY ano
    """

    df = consultar(sql)

    if df.empty:
        return df

    df["ano"] = pd.to_numeric(df["ano"], errors="coerce")
    df["total"] = pd.to_numeric(df["total"], errors="coerce").fillna(0)
    df = df.dropna(subset=["ano"])
    df["ano"] = df["ano"].astype(int)
    df["uf"] = df["uf"].astype(str).str.upper().str.strip()
    df["sexo"] = df["sexo"].fillna("I").astype(str).str.strip().str.upper()
    df["regiao"] = df["uf"].map(REGIAO_DA_UF)
    df["sexo_label"] = df["sexo"].map(ROTULOS_SEXO).fillna("Indefinido")

    return df.dropna(subset=["regiao"])


# gráfico
def grafico_por_ano(df, anos, titulo):
    resumo = (
        df.groupby(["ano", "sexo_label"])["total"]
        .sum()
        .unstack(fill_value=0)
        .reindex(index=anos, columns=ORDEM_SEXO, fill_value=0)
    )

    resumo_grafico = resumo[["Masculino", "Feminino"]]
    totais_grafico = resumo_grafico.sum(axis=1)
    totais_ano = resumo.sum(axis=1)
    percentuais = (
        resumo_grafico
        .div(totais_grafico.replace(0, pd.NA), axis=0)
        .fillna(0) * 100
    )

    fig = go.Figure()

    for sexo in ["Masculino", "Feminino"]:
        valores = resumo_grafico[sexo].tolist()
        perc = percentuais[sexo].tolist()

        fig.add_trace(
            go.Bar(
                name=sexo,
                y=[str(ano) for ano in anos],
                x=perc,
                orientation="h",
                marker_color=CORES_SEXO[sexo],
                text=[
                    f"{p:.1f}%" if p >= 4 else ""
                    for p in perc
                ],
                textposition="inside",
                insidetextanchor="middle",
                customdata=[
                    [valores[i], perc[i], int(totais_ano.iloc[i])]
                    for i in range(len(anos))
                ],
                hovertemplate=(
                    f"{sexo}<br>"
                    "Ano: %{y}<br>"
                    "Doses: %{customdata[0]:,.0f}<br>"
                    "Participação no ano: %{customdata[1]:.1f}%<br>"
                    "Total do ano: %{customdata[2]:,.0f}"
                    "<extra></extra>"
                ),
            )
        )

    altura = max(300, 55 * len(anos) + 120)

    fig.update_layout(
        barmode="stack",
        title=titulo,
        height=altura,
        xaxis=dict(
            title="Participação entre Masculino e Feminino (%)",
            range=[0, 100],
            ticksuffix="%",
            showgrid=True,
        ),
        yaxis=dict(
            title="Ano",
            categoryorder="array",
            categoryarray=[str(ano) for ano in anos],
            autorange="reversed",
        ),
        legend=dict(
            title="Sexo",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
        ),
        margin=dict(l=35, r=25, t=95, b=55),
        hovermode="closest",
    )

    return fig, resumo, totais_ano


def formatar(valor):
    return f"{int(round(valor)):,}".replace(",", ".")


# gráfico

st.caption(
    "Fonte: DATASUS. Os valores representam a soma de qtd_doses, "
    "agrupada pelo ano da aplicação, macrorregião e sexo."
)

# gerar página e gráfico
try:
    df = carregar_dados()
except Exception as erro:
    st.error("Não foi possível ler o banco de dados de vacinação.")
    st.code(str(erro))
    st.stop()

if df.empty:
    st.warning("Não foram encontrados dados válidos para construir o gráfico.")
    st.stop()


# filtros
anos_com_dados = sorted(df["ano"].unique().tolist())
anos_disponiveis = list(
    range(int(anos_com_dados[0]), int(anos_com_dados[-1]) + 1)
)

col1, col2 = st.columns(2)

with col1:
    regiao_sel = st.selectbox(
        "Selecione a macrorregião:",
        ["Todas"] + list(REGIOES.keys()),
        index=0,
    )

with col2:
    ano_ini, ano_fim = st.select_slider(
        "Selecione o recorte temporal:",
        options=anos_disponiveis,
        value=(anos_disponiveis[0], anos_disponiveis[-1]),
    )

anos_exibidos = list(range(ano_ini, ano_fim + 1))

df_filtrado = df[df["ano"].between(ano_ini, ano_fim)].copy()

if regiao_sel != "Todas":
    df_filtrado = df_filtrado[df_filtrado["regiao"] == regiao_sel]


# totais e gráficos
periodo_txt = (
    str(ano_ini)
    if ano_ini == ano_fim
    else f"{ano_ini}–{ano_fim}"
)

if regiao_sel == "Todas":
    titulo = f"Distribuição por sexo — Brasil ({periodo_txt})"
    titulo_total = "Total de doses no período selecionado"
else:
    titulo = f"Distribuição por sexo — {regiao_sel} ({periodo_txt})"
    titulo_total = f"Total de doses — {regiao_sel}"

fig, resumo_ano_sexo, totais_ano = grafico_por_ano(
    df_filtrado,
    anos_exibidos,
    titulo,
)

total_periodo = float(resumo_ano_sexo.to_numpy().sum())

if total_periodo == 0:
    st.warning("Nenhuma dose encontrada para a combinação de filtros selecionada.")
else:
    st.plotly_chart(fig, use_container_width=True)

    # Total acumulado de todos os anos atualmente selecionados.
    st.markdown(
        f"<div style='text-align:center; font-size:30px; font-weight:600;'>"
        f"{formatar(total_periodo)}</div>"
        f"<div style='text-align:center; color:gray; font-size:14px;'>"
        f"{titulo_total}</div>",
        unsafe_allow_html=True,
    )

    totais_sexo = resumo_ano_sexo.sum(axis=0)

    c1, c2, c3 = st.columns(3)
    c1.metric("Masculino", formatar(totais_sexo["Masculino"]))
    c2.metric("Feminino", formatar(totais_sexo["Feminino"]))
    c3.metric("Indefinidos", formatar(totais_sexo["Indefinido"]))

    with st.expander("Consultar total de doses por ano"):
        tabela_anos = pd.DataFrame({
            "Ano": anos_exibidos,
            "Masculino": resumo_ano_sexo["Masculino"].round().astype("int64").values,
            "Feminino": resumo_ano_sexo["Feminino"].round().astype("int64").values,
            "Indefinido": resumo_ano_sexo["Indefinido"].round().astype("int64").values,
            "Total": totais_ano.round().astype("int64").values,
        })
        st.dataframe(tabela_anos, hide_index=True, use_container_width=True)

st.caption(
    f"Macrorregião: {regiao_sel} | Recorte temporal: {periodo_txt}"
)
