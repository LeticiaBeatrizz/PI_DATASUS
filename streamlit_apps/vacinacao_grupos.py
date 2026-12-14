import pandas as pd
import unicodedata
import re
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import text

from comum import liberar_largura_total
from comum_vacinas import get_engine

st.set_page_config(page_title="Vacinação por grupo e sexo", layout="wide")
liberar_largura_total()
TABELA = "vacinacao_agregada"
ROTULOS_SEXO = {"M": "Masculino", "F": "Feminino", "I": "Indefinido"}
ORDEM_SEXO = ["Masculino", "Feminino", "Indefinido"]
CORES_SEXO = {"Masculino": "#2878B5", "Feminino": "#E76F9A", "Indefinido": "#9A9A9A"}
SEM_DESCRICAO = "sem descrição encontrada"
GRUPOS = {'0': 'Sem registro no modelo de informação de origem',
 '101': 'Hemoglobinopatia grave',
 '102': 'Neoplasias',
 '103': 'Diabetes Mellitus',
 '104': 'Pneumopatias crônicas graves',
 '105': 'Doença renal crônica',
 '106': 'Doenças cardiovasculares e cerebrovasculares',
 '107': 'Hipertensão de difícil controle ou com complicações/lesão de órgão alvo',
 '108': 'Indivíduos transplantados de órgão sólido',
 '109': 'Obesidade grave (IMC ≥ 40)',
 '110': 'Síndrome de Down',
 '111': 'Outros imunocomprometidos',
 '112': 'Indivíduos transplantados de medula óssea',
 '114': 'Cirrose hepática',
 '115': 'Doença neurológica crônica',
 '116': 'Doença cardiovascular',
 '117': 'Imunocomprometidos',
 '118': 'Trissomias',
 '201': 'Pessoas de 18 a 64 anos',
 '202': 'Pessoas de 65 a 69 anos',
 '203': 'Pessoas de 70 a 74 anos',
 '204': 'Pessoas de 75 a 79 anos',
 '205': 'Pessoas de 80 anos ou mais',
 '206': 'Pessoas de 12 a 17 anos',
 '207': 'Pessoas de 5 a 11 anos',
 '208': 'Pessoas de 3 a 4 anos',
 '209': 'Pessoas de 6 meses a 2 anos',
 '210': 'Faixa etária',
 '301': 'Pessoas de 60 anos ou mais institucionalizadas',
 '302': 'Pessoas institucionalizadas',
 '401': 'Marinha do Brasil',
 '402': 'Exército Brasileiro',
 '403': 'Força Aérea Brasileira',
 '501': 'Bombeiro civil',
 '502': 'Bombeiro militar',
 '503': 'Guarda municipal',
 '504': 'Policial rodoviário federal',
 '505': 'Policial civil',
 '506': 'Policial federal',
 '507': 'Policial militar',
 '601': 'Quilombola',
 '602': 'Ribeirinha',
 '603': 'Crianças quilombolas',
 '604': 'Crianças ribeirinhas',
 '701': 'Povos indígenas em terras indígenas',
 '702': 'Crianças indígenas',
 '703': 'Povos indígenas vivendo em terras indígenas',
 '704': 'Povos indígenas vivendo fora das terras indígenas',
 '801': 'Ensino básico',
 '802': 'Ensino superior',
 '901': 'Auxiliar de veterinário',
 '902': 'Biólogo',
 '903': 'Biomédico',
 '904': 'Cozinheiro e auxiliares',
 '905': 'Cuidador de idosos',
 '906': 'Doula/Parteira',
 '907': 'Enfermeiro(a)',
 '908': 'Farmacêutico',
 '909': 'Fisioterapeutas',
 '910': 'Fonoaudiólogo',
 '911': 'Funcionário do sistema funerário com contato com cadáveres potencialmente '
        'contaminados',
 '912': 'Médico',
 '913': 'Médico veterinário',
 '914': 'Motorista de ambulância',
 '915': 'Nutricionista',
 '916': 'Odontologista',
 '917': 'Profissionais e auxiliares de limpeza',
 '918': 'Profissionais de educação física',
 '919': 'Psicólogo',
 '920': 'Recepcionista',
 '921': 'Segurança',
 '922': 'Assistente social',
 '923': 'Técnico de enfermagem',
 '924': 'Técnico de veterinário',
 '925': 'Terapeuta ocupacional',
 '926': 'Outros',
 '927': 'Auxiliar de enfermagem',
 '928': 'Técnico de odontologia',
 '929': 'Acadêmicos/estudantes em estágio em estabelecimentos de saúde',
 '930': 'Agente de combate a endemias (ACE)',
 '931': 'Agente comunitário de saúde (ACS)',
 '932': 'Auxiliar em saúde bucal (ASB)',
 '933': 'Técnico em saúde bucal (TSB)',
 '1001': 'Aéreo',
 '1002': 'Caminhoneiro',
 '1003': 'Coletivo rodoviário de passageiros urbano e de longo curso',
 '1004': 'Ferroviário',
 '1005': 'Metroviário',
 '1006': 'Aquaviário',
 '1101': 'Pessoas com deficiência institucionalizadas',
 '1102': 'Pessoas com deficiência permanente',
 '1201': 'Pessoas em situação de rua',
 '1301': 'Trabalhadores portuários',
 '1401': 'Funcionário do sistema de privação de liberdade',
 '1501': 'População privada de liberdade',
 '1502': 'Adolescentes cumprindo medidas socioeducativas',
 '1601': 'Trabalhadores industriais',
 '1701': 'Trabalhadores de limpeza urbana e manejo de resíduos sólidos',
 '1801': 'Gestante',
 '1901': 'Puérpera',
 '2001': 'População rural',
 '2101': 'Profissionais dos Correios',
 '999999': 'Outros grupos'}

@st.cache_data(ttl=600)
def carregar_dados():
    sql = f"""
        SELECT
            YEAR(dt_vacina) AS ano,
            MONTH(dt_vacina) AS mes,
            co_vacina_grupo_atendimento AS grupo,
            tp_sexo_paciente AS sexo,
            SUM(qtd_doses) AS doses
        FROM {TABELA}
        WHERE
            dt_vacina >= '2020-01-01'
            AND dt_vacina < '2026-12-01'
        GROUP BY
            YEAR(dt_vacina),
            MONTH(dt_vacina),
            co_vacina_grupo_atendimento,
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
    df["grupo_codigo"] = df["grupo"].apply(
        lambda v: "Não informado" if pd.isna(v) else str(int(v))
    )
    df["grupo_nome"] = df["grupo_codigo"].apply(
        lambda c: "Não informado"
        if c == "Não informado"
        else f"{c} - {GRUPOS.get(c, SEM_DESCRICAO)}"
    )

    return df

def chave_alfabetica(valor):
    """Ordena descrições alfabeticamente, ignorando acentos e código numérico inicial."""
    texto = re.sub(r"^\s*\d+\s*[-–:]\s*", "", str(valor))
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").casefold()


def formatar(valor):
    return f"{int(round(valor)):,}".replace(",", ".")

def criar_grafico(df, grupos_exibidos, titulo):
    resumo = (df.groupby(["grupo_nome", "sexo_label"])["doses"].sum()
        .unstack(fill_value=0).reindex(index=grupos_exibidos, columns=ORDEM_SEXO, fill_value=0))
    totais = resumo.sum(axis=1)
    percentuais = resumo.div(totais.replace(0, pd.NA), axis=0).fillna(0) * 100
    fig = go.Figure()
    for sexo in ORDEM_SEXO:
        valores, perc = resumo[sexo].tolist(), percentuais[sexo].tolist()
        fig.add_trace(go.Bar(name=sexo, y=grupos_exibidos, x=perc, orientation="h",
            marker_color=CORES_SEXO[sexo], text=[f"{p:.1f}%" if p >= 4 else "" for p in perc],
            textposition="inside", insidetextanchor="middle",
            customdata=[[valores[i], perc[i], int(totais.iloc[i])] for i in range(len(grupos_exibidos))],
            hovertemplate=("%{y}<br>" + sexo + "<br>Doses: %{customdata[0]:,.0f}<br>"
                + "Participação no grupo: %{customdata[1]:.1f}%<br>Total do grupo: %{customdata[2]:,.0f}<extra></extra>")))
    fig.update_layout(barmode="stack", title=titulo, height=max(420, 42 * len(grupos_exibidos) + 150),
        xaxis=dict(title="Participação dentro do grupo (%)", range=[0, 100], ticksuffix="%"),
        yaxis=dict(title="Grupo de vacinação", categoryorder="array", categoryarray=grupos_exibidos, autorange="reversed"),
        legend=dict(title="Sexo", orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        margin=dict(l=35, r=25, t=95, b=55), hovermode="closest")
    return fig, resumo, totais

st.subheader("Distribuição por grupo de vacinação e sexo")

st.caption(
    "Fonte: DATASUS. Valores representam a soma de qtd_doses, "
    "agrupada por grupo de atendimento e sexo. "
    "O período considerado vai de janeiro de 2020 a novembro de 2026."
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

grupos_disponiveis = (
    sorted(df["grupo_nome"].dropna().unique().tolist(), key=chave_alfabetica)
)
opcoes_grupo = ["Todos os grupos"] + grupos_disponiveis
grupo_escolhido = st.selectbox(
    "Selecione o grupo de vacinação:",
    opcoes_grupo,
    key="grupo_vacinacao_selecionado",
)

if grupo_escolhido == "Todos os grupos":
    df_filtrado = df_periodo.copy()
    ordem = (
        sorted(df_filtrado["grupo_nome"].dropna().unique().tolist(), key=chave_alfabetica)
    )
else:
    df_filtrado = df_periodo[df_periodo["grupo_nome"] == grupo_escolhido].copy()
    ordem = [grupo_escolhido]

if df_filtrado.empty or not ordem:
    st.warning("Não há doses registradas para o grupo e período selecionados.")
    st.stop()

fig, resumo, totais = criar_grafico(
    df_filtrado,
    ordem,
    f"Distribuição por sexo nos grupos de vacinação — {titulo_periodo}",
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

st.subheader("Interpretação por grupo")
for nome in ordem:
    total = float(totais.loc[nome])
    if total <= 0:
        continue

    pm = float(resumo.loc[nome, "Masculino"] / total * 100)
    pf = float(resumo.loc[nome, "Feminino"] / total * 100)
    pi = float(resumo.loc[nome, "Indefinido"] / total * 100)

    st.markdown(
        f"No grupo **{nome}**, há **{pm:.1f}% de homens**, "
        f"**{pf:.1f}% de mulheres** e **{pi:.1f}% de pessoas "
        f"com sexo indefinido** (total: **{formatar(total)} doses**)."
    )

with st.expander("Consultar tabela com quantidades e percentuais"):
    linhas = []
    for nome in ordem:
        total = float(totais.loc[nome])
        linha = {
            "Grupo de vacinação": nome,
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
