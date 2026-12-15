import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from comum import liberar_largura_total
from comum_vacinas import consultar

st.set_page_config(page_title="Pirâmide de doses por macrorregião e sexo", layout="wide")
liberar_largura_total()


st.markdown(
    "<style>@media (max-width: 520px) { .js-plotly-plot .xtick text { display: none; } }</style>",
    unsafe_allow_html=True,
)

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
}

ORDEM_SEXO = ["Masculino", "Feminino", "Indefinido"]

# Mesmas cores dos demais gráficos por sexo. O ano de comparação usa a mesma cor,
# em tom mais claro, para diferenciar as duas barras de cada macrorregião.
CORES_REFERENCIA = {
    "Masculino": "#1c1a4a",
    "Feminino": "#f5a623",
}

CORES_COMPARACAO = {
    "Masculino": "#3a385a",
    "Feminino": "#e6bd7c",
}

# Legenda dos anos (tom forte = ano selecionado, tom claro = ano de comparação)
COR_LEGENDA_REFERENCIA = "#5F6B7A"
COR_LEGENDA_COMPARACAO = "#C9D0D9"

SEM_COMPARACAO = "Nenhum"


@st.cache_data(ttl=600)
def carregar_dados():
    df = consultar(
        "SELECT YEAR(dt_vacina) AS ano, "
        "sg_uf_estabelecimento AS uf, "
        "tp_sexo_paciente AS sexo, "
        "SUM(qtd_doses) AS total "
        f"FROM {TABELA} "
        "WHERE dt_vacina IS NOT NULL AND sg_uf_estabelecimento IS NOT NULL "
        "GROUP BY YEAR(dt_vacina), sg_uf_estabelecimento, tp_sexo_paciente"
    )

    df["ano"] = pd.to_numeric(df["ano"]).astype(int)
    df["total"] = pd.to_numeric(df["total"])
    df["regiao"] = df["uf"].map(REGIAO_DA_UF)
    df["sexo_label"] = (
        df["sexo"].astype(str).str.strip().str.upper().map(ROTULOS_SEXO).fillna("Indefinido")
    )

    return df.dropna(subset=["regiao"])


@st.cache_data(ttl=600)
def ultima_data():
    df = consultar(f"SELECT MAX(dt_vacina) AS fim FROM {TABELA}")
    return pd.Timestamp(df["fim"].iloc[0])


def resumo_do_ano(df, ano):
    """Uma linha por macrorregião, com as doses de cada sexo no ano."""
    resumo = (
        df[df["ano"] == ano]
        .pivot_table(
            index="regiao",
            columns="sexo_label",
            values="total",
            aggfunc="sum",
            fill_value=0,
        )
        .reindex(index=list(REGIOES), columns=ORDEM_SEXO, fill_value=0)
    )
    # total apresentado no gráfico: masculino + feminino
    resumo["Total"] = resumo["Masculino"] + resumo["Feminino"]
    return resumo


def formatar(valor):
    return f"{int(round(valor)):,}".replace(",", ".")


def passo_do_eixo(maximo):
    for potencia in range(10):
        for base in (1, 2, 5):
            passo = base * 10 ** potencia
            if maximo / passo <= 3:
                return passo
    return 10 ** 10


def eixo_simetrico(maximo):
    passo = passo_do_eixo(maximo)
    limite = passo * (int(maximo // passo) + 1)
    valores = list(range(-limite, limite + 1, passo))
    return valores, [formatar(abs(v)) for v in valores], limite


def grafico_piramide(resumos, anos, ordem, titulo):
    comparando = len(anos) > 1
    maximo = max(
        resumos[ano][["Masculino", "Feminino"]].to_numpy().max() for ano in anos
    )
    tick_valores, tick_textos, limite = eixo_simetrico(maximo)

    fig = go.Figure()

    for posicao, ano in enumerate(anos):
        cores = CORES_REFERENCIA if posicao == 0 else CORES_COMPARACAO
        resumo = resumos[ano].reindex(ordem)

        for sexo, sinal in (("Masculino", -1), ("Feminino", 1)):
            valores = resumo[sexo]
            perc = (valores / resumo["Total"].replace(0, pd.NA) * 100).fillna(0)

            fig.add_trace(
                go.Bar(
                    name=f"{sexo} · {ano}",
                    showlegend=False,
                    y=ordem,
                    x=(sinal * valores).tolist(),
                    orientation="h",
                    offsetgroup=str(ano),
                    marker_color=cores[sexo],
                    text=[formatar(v) for v in valores],
                    textposition="outside",
                    cliponaxis=False,
                    customdata=[
                        [v, p, int(t)]
                        for v, p, t in zip(valores, perc, resumo["Total"])
                    ],
                    hovertemplate=(
                        f"{sexo} — {ano}<br>"
                        "Macrorregião: %{y}<br>"
                        "Doses: %{customdata[0]:,.0f}<br>"
                        "Participação na macrorregião: %{customdata[1]:.1f}%<br>"
                        "Total da macrorregião: %{customdata[2]:,.0f}"
                        "<extra></extra>"
                    ),
                )
            )

    if comparando:
        for posicao, ano in enumerate(anos):
            fig.add_trace(
                go.Scatter(
                    x=[None],
                    y=[None],
                    mode="markers",
                    marker=dict(
                        symbol="square",
                        size=12,
                        color=COR_LEGENDA_REFERENCIA if posicao == 0 else COR_LEGENDA_COMPARACAO,
                    ),
                    name=str(ano),
                    hoverinfo="skip",
                )
            )

    for texto, cor, ancora, deslocamento in (
        ("Masculino", CORES_REFERENCIA["Masculino"], "right", -6),
        ("Feminino", CORES_REFERENCIA["Feminino"], "left", 6),
    ):
        fig.add_annotation(
            x=0.5,
            y=1,
            xref="paper",
            yref="paper",
            text=f"<b>{texto}</b>",
            showarrow=False,
            xanchor=ancora,
            yanchor="bottom",
            xshift=deslocamento,
            yshift=6,
            font=dict(color=cor, size=12),
        )

    altura = 140 + len(ordem) * (100 if comparando else 62)

    fig.update_layout(
        barmode="group",
        bargap=0.25,
        bargroupgap=0.06,
        title=dict(text=titulo, y=1 - 30 / altura, yanchor="middle"),
        height=altura,
        xaxis=dict(
            title="Doses aplicadas (masculino à esquerda, feminino à direita)",
            range=[-limite * 1.18, limite * 1.18],
            tickvals=tick_valores,
            ticktext=tick_textos,
            showgrid=True,
            zeroline=True,
            zerolinewidth=2,
        ),
        yaxis=dict(
            title="Macrorregião",
            categoryorder="array",
            categoryarray=ordem,
            autorange="reversed",
        ),
        legend=dict(
            title=dict(text="Ano:"),
            orientation="h",
            yref="container",
            y=1 - 62 / altura,
            yanchor="middle",
            xanchor="right",
            x=1,
        ),
        showlegend=comparando,
        margin=dict(l=35, r=60, t=110 if comparando else 95, b=55),
        hovermode="closest",
    )

    return fig


st.caption(
    "Fonte: DATASUS. Os valores representam a soma de qtd_doses, agrupada por "
    "macrorregião, sexo e ano da aplicação. Doses sem UF identificada não entram no gráfico."
)

try:
    df = carregar_dados()
    ultima = ultima_data()
except Exception as erro:
    st.error("Não foi possível ler o banco de dados de vacinação.")
    st.code(str(erro))
    st.stop()

if df.empty:
    st.warning("Não foram encontrados dados válidos para construir o gráfico.")
    st.stop()


anos_disponiveis = sorted(df["ano"].unique().tolist())

col1, col2 = st.columns(2)

with col1:
    ano_ref = st.selectbox(
        "Selecione o ano:",
        anos_disponiveis,
        index=len(anos_disponiveis) - 1,
    )

with col2:
    ano_comp_sel = st.selectbox(
        "Comparar com o ano:",
        [SEM_COMPARACAO] + [str(a) for a in anos_disponiveis if a != ano_ref],
        index=0,
    )

anos = [ano_ref] if ano_comp_sel == SEM_COMPARACAO else [ano_ref, int(ano_comp_sel)]

resumos = {ano: resumo_do_ano(df, ano) for ano in anos}

ordem = resumos[ano_ref]["Total"].sort_values(ascending=False).index.tolist()

if sum(float(r["Total"].sum()) for r in resumos.values()) == 0:
    st.warning("Nenhuma dose encontrada para o ano selecionado.")
    st.stop()

titulo = (
    f"Doses por macrorregião — {ano_ref}"
    if len(anos) == 1
    else f"Doses por macrorregião — {ano_ref} × {anos[1]}"
)

st.plotly_chart(grafico_piramide(resumos, anos, ordem, titulo), use_container_width=True)

for ano in anos:
    resumo = resumos[ano]
    c1, c2, c3 = st.columns(3)
    c1.metric(f"Masculino ({ano})", formatar(resumo["Masculino"].sum()))
    c2.metric(f"Feminino ({ano})", formatar(resumo["Feminino"].sum()))
    c3.metric(f"Indefinidos ({ano}, fora do gráfico)", formatar(resumo["Indefinido"].sum()))

with st.expander("Consultar doses por macrorregião, ano e sexo"):
    linhas = []
    for regiao in ordem:
        for ano in anos:
            r = resumos[ano].loc[regiao]
            linhas.append({
                "Macrorregião": regiao,
                "Ano": ano,
                "Masculino": int(r["Masculino"]),
                "Feminino": int(r["Feminino"]),
                "Indefinido": int(r["Indefinido"]),
                "Total (masculino + feminino)": int(r["Total"]),
            })
    st.dataframe(pd.DataFrame(linhas), hide_index=True, use_container_width=True)

notas = [f"Macrorregiões ordenadas pelo total de doses de {ano_ref} (masculino + feminino)."]
if ultima.year in anos and ultima < pd.Timestamp(year=ultima.year, month=12, day=31):
    notas.append(
        f"Os dados de {ultima.year} vão até {ultima.strftime('%d/%m/%Y')}; "
        "ao comparar com um ano completo, considere que o ano mais recente está incompleto."
    )
st.caption(" ".join(notas))
