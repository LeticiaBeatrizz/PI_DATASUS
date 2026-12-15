import pandas as pd
import unicodedata
import re
import plotly.express as px
import streamlit as st

from comum import liberar_largura_total
from comum_vacinas import consultar

st.set_page_config(page_title="Vacinação por macrorregião", layout="wide")
liberar_largura_total()


TABELA = "vacinacao_agregada"


# macrorregiões
REGIOES = {
    "Norte": ["AC", "AP", "AM", "PA", "RO", "RR", "TO"],
    "Nordeste": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "Centro-Oeste": ["DF", "GO", "MT", "MS"],
    "Sudeste": ["ES", "MG", "RJ", "SP"],
    "Sul": ["PR", "RS", "SC"],
}
REGIAO_DA_UF = {uf: regiao for regiao, ufs in REGIOES.items() for uf in ufs}

# filtros
TODOS = None            # opção "Todos" do selectbox
NULO = "__nulo__"       # opção "Não informado" (valor NULL no banco)
ROTULO_SEXO = {"F": "Feminino", "M": "Masculino", "I": "Não Informado"}

# legendas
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

GRUPOS = {
    "0": "Sem registro no modelo de informação de origem",
    "101": "Hemoglobinopatia grave",
    "102": "Neoplasias",
    "103": "Diabetes Mellitus",
    "104": "Pneumopatias crônicas graves",
    "105": "Doença renal crônica",
    "106": "Doenças cardiovasculares e cerebrovasculares",
    "107": "Hipertensão de difícil controle ou com complicações/lesão de órgão alvo",
    "108": "Indivíduos transplantados de órgão sólido",
    "109": "Obesidade grave (IMC ≥ 40)",
    "110": "Síndrome de Down",
    "111": "Outros imunocomprometidos",
    "112": "Indivíduos transplantados de medula óssea",
    "114": "Cirrose hepática",
    "115": "Doença neurológica crônica",
    "116": "Doença cardiovascular",
    "117": "Imunocomprometidos",
    "118": "Trissomias",
    "201": "Pessoas de 18 a 64 anos",
    "202": "Pessoas de 65 a 69 anos",
    "203": "Pessoas de 70 a 74 anos",
    "204": "Pessoas de 75 a 79 anos",
    "205": "Pessoas de 80 anos ou mais",
    "206": "Pessoas de 12 a 17 anos",
    "207": "Pessoas de 5 a 11 anos",
    "208": "Pessoas de 3 a 4 anos",
    "209": "Pessoas de 6 meses a 2 anos",
    "210": "Faixa etária",
    "301": "Pessoas de 60 anos ou mais institucionalizadas",
    "302": "Pessoas institucionalizadas",
    "401": "Marinha do Brasil",
    "402": "Exército Brasileiro",
    "403": "Força Aérea Brasileira",
    "501": "Bombeiro civil",
    "502": "Bombeiro militar",
    "503": "Guarda municipal",
    "504": "Policial rodoviário federal",
    "505": "Policial civil",
    "506": "Policial federal",
    "507": "Policial militar",
    "601": "Quilombola",
    "602": "Ribeirinha",
    "603": "Crianças quilombolas",
    "604": "Crianças ribeirinhas",
    "701": "Povos indígenas em terras indígenas",
    "702": "Crianças indígenas",
    "703": "Povos indígenas vivendo em terras indígenas",
    "704": "Povos indígenas vivendo fora das terras indígenas",
    "801": "Ensino básico",
    "802": "Ensino superior",
    "901": "Auxiliar de veterinário",
    "902": "Biólogo",
    "903": "Biomédico",
    "904": "Cozinheiro e auxiliares",
    "905": "Cuidador de idosos",
    "906": "Doula/Parteira",
    "907": "Enfermeiro(a)",
    "908": "Farmacêutico",
    "909": "Fisioterapeutas",
    "910": "Fonoaudiólogo",
    "911": "Funcionário do sistema funerário com contato com cadáveres potencialmente contaminados",
    "912": "Médico",
    "913": "Médico veterinário",
    "914": "Motorista de ambulância",
    "915": "Nutricionista",
    "916": "Odontologista",
    "917": "Profissionais e auxiliares de limpeza",
    "918": "Profissionais de educação física",
    "919": "Psicólogo",
    "920": "Recepcionista",
    "921": "Segurança",
    "922": "Assistente social",
    "923": "Técnico de enfermagem",
    "924": "Técnico de veterinário",
    "925": "Terapeuta ocupacional",
    "926": "Outros",
    "927": "Auxiliar de enfermagem",
    "928": "Técnico de odontologia",
    "929": "Acadêmicos/estudantes em estágio em estabelecimentos de saúde",
    "930": "Agente de combate a endemias (ACE)",
    "931": "Agente comunitário de saúde (ACS)",
    "932": "Auxiliar em saúde bucal (ASB)",
    "933": "Técnico em saúde bucal (TSB)",
    "1001": "Aéreo",
    "1002": "Caminhoneiro",
    "1003": "Coletivo rodoviário de passageiros urbano e de longo curso",
    "1004": "Ferroviário",
    "1005": "Metroviário",
    "1006": "Aquaviário",
    "1101": "Pessoas com deficiência institucionalizadas",
    "1102": "Pessoas com deficiência permanente",
    "1201": "Pessoas em situação de rua",
    "1301": "Trabalhadores portuários",
    "1401": "Funcionário do sistema de privação de liberdade",
    "1501": "População privada de liberdade",
    "1502": "Adolescentes cumprindo medidas socioeducativas",
    "1601": "Trabalhadores industriais",
    "1701": "Trabalhadores de limpeza urbana e manejo de resíduos sólidos",
    "1801": "Gestante",
    "1901": "Puérpera",
    "2001": "População rural",
    "2101": "Profissionais dos Correios",
    "999999": "Outros grupos",
}
SEM_DESCRICAO = "sem descrição encontrada"



def chave_alfabetica(valor):
    """Ordena descrições alfabeticamente, ignorando acentos e código numérico inicial."""
    texto = re.sub(r"^\s*\d+\s*[-–:]\s*", "", str(valor))
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").casefold()


def rotulo(valor):
    if valor is TODOS:
        return "Todos"
    if valor == NULO:
        return "Não informado"
    return str(valor)


def rotulo_sexo(valor):
    return ROTULO_SEXO.get(valor, rotulo(valor))


def rotulo_grupo(valor):
    if valor is TODOS or valor == NULO:
        return rotulo(valor)
    return f"{valor} - {GRUPOS.get(valor, SEM_DESCRICAO)}"


def rotulo_estrategia(valor):
    if valor is TODOS or valor == NULO:
        return rotulo(valor)
    return f"{valor} - {ESTRATEGIAS.get(valor, SEM_DESCRICAO)}"


def tabela_legenda(dicionario):
    return pd.DataFrame({"Código": list(dicionario), "Descrição": list(dicionario.values())})


@st.cache_data(ttl=3600)
def opcoes(coluna):
    """Valores existentes na coluna, do mais ao menos frequente (em doses)."""
    df = consultar(
        f"SELECT {coluna} AS valor, SUM(qtd_doses) AS doses FROM {TABELA} "
        "GROUP BY valor ORDER BY doses DESC"
    )
    valores = []
    for v in df["valor"]:
        if pd.isna(v):
            valores.append(NULO)
        elif coluna == "tp_sexo_paciente":
            valores.append(str(v))
        else:
            valores.append(str(int(v)))

    def chave(valor):
        if valor is NULO:
            rotulo_opcao = "Não informado"
        elif coluna == "tp_sexo_paciente":
            rotulo_opcao = rotulo_sexo(valor)
        elif coluna == "co_vacina_grupo_atendimento":
            rotulo_opcao = rotulo_grupo(valor)
        elif coluna == "co_estrategia_vacinacao":
            rotulo_opcao = rotulo_estrategia(valor)
        else:
            rotulo_opcao = str(valor)
        return chave_alfabetica(rotulo_opcao)

    return [TODOS] + sorted(valores, key=chave)


def montar_where(filtros, exigir_uf=True):
    clausulas = (
        ["sg_uf_estabelecimento IS NOT NULL AND TRIM(sg_uf_estabelecimento) <> ''"]
        if exigir_uf else []
    )
    params = {}
    for i, (coluna, valor) in enumerate(filtros.items()):
        if valor is TODOS:
            continue
        if valor == NULO:
            clausulas.append(f"{coluna} IS NULL")
        else:
            clausulas.append(f"{coluna} = :f{i}")
            params[f"f{i}"] = valor
    where = "WHERE " + " AND ".join(clausulas) if clausulas else ""
    return where, params


def doses_por_uf(where, params):
    df = consultar(
        f"SELECT sg_uf_estabelecimento AS uf, SUM(qtd_doses) AS doses "
        f"FROM {TABELA} {where} GROUP BY uf",
        params,
    )
    df["doses"] = pd.to_numeric(df["doses"])
    return df


def doses_sem_uf(filtros):
    where, params = montar_where(filtros, exigir_uf=False)
    condicao = "(sg_uf_estabelecimento IS NULL OR TRIM(sg_uf_estabelecimento) = '')"
    if where:
        where += " AND " + condicao
    else:
        where = "WHERE " + condicao
    resultado = consultar(
        f"SELECT COALESCE(SUM(qtd_doses), 0) AS doses FROM {TABELA} {where}",
        params,
    )
    return int(pd.to_numeric(resultado.loc[0, "doses"]))


COR_BARRAS = "#1c1a4a"


def grafico_barras(df, coluna, titulo):
    df = df.sort_values(coluna, key=lambda serie: serie.map(chave_alfabetica))
    # título em duas linhas para não estourar a largura em telas pequenas
    titulo = titulo.replace(" entre ", "<br><sup>entre ", 1)
    if "<sup>" in titulo:
        titulo += "</sup>"
    fig = px.bar(df, x=coluna, y="doses", title=titulo,
                 category_orders={coluna: df[coluna].tolist()})
    fig.update_traces(
        marker_color=COR_BARRAS,
        text=df["doses"],
        texttemplate="%{text:,.0f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{x}: %{y:,.0f} doses<extra></extra>",
    )
    fig.update_layout(
        separators=",.",
        xaxis_title="",
        yaxis_title="Doses aplicadas",
        title=dict(x=0, xanchor="left", font=dict(size=16)),
        margin=dict(l=10, r=10, t=80, b=10),
        # esconde rótulos que não cabem na barra em vez de sobrepô-los
        uniformtext=dict(minsize=9, mode="hide"),
    )
    # tickangle automático: o Plotly gira/pula rótulos quando a tela é estreita
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    return fig


def formatar(n):
    return f"{int(n):,}".replace(",", ".")


MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


def texto_periodo(ini, fim):
    ini, fim = pd.Timestamp(ini), pd.Timestamp(fim)
    inicio = ini.year if ini.month == 1 else f"{MESES[ini.month - 1]} de {ini.year}"
    return f"entre {inicio} e {MESES[fim.month - 1]} de {fim.year}"


try:
    periodo = consultar(f"SELECT MIN(dt_vacina) AS ini, MAX(dt_vacina) AS fim FROM {TABELA}")
except Exception as erro:
    st.error("Não foi possível ler o banco de dados de vacinação.")
    st.code(str(erro))
    st.stop()
PERIODO = texto_periodo(periodo["ini"][0], periodo["fim"][0])


st.caption("Fonte: DATASUS. Doses sem UF identificada são contabilizadas separadamente.")

c1, c2, c3 = st.columns(3)
sexo = c1.selectbox("Sexo", opcoes("tp_sexo_paciente"),
                    format_func=rotulo_sexo)
grupo = c2.selectbox("Grupo de atendimento", opcoes("co_vacina_grupo_atendimento"),
                     format_func=rotulo_grupo)
estrategia = c3.selectbox("Estratégia de vacinação", opcoes("co_estrategia_vacinacao"),
                          format_func=rotulo_estrategia)

filtros_selecionados = {
    "tp_sexo_paciente": sexo,
    "co_vacina_grupo_atendimento": grupo,
    "co_estrategia_vacinacao": estrategia,
}
where, params = montar_where(filtros_selecionados)
sem_uf = doses_sem_uf(filtros_selecionados)
df = doses_por_uf(where, params)
df["regiao"] = df["uf"].map(REGIAO_DA_UF)
por_regiao = (
    df.dropna(subset=["regiao"]).groupby("regiao")["doses"].sum()
    .reindex(sorted(REGIOES, key=chave_alfabetica), fill_value=0).reset_index()
)

if por_regiao["doses"].sum() == 0:
    st.warning("Nenhuma dose encontrada para essa combinação de filtros.")
else:
    st.plotly_chart(
        grafico_barras(por_regiao, "regiao",
                       f"Doses aplicadas por macrorregião {PERIODO}"),
        use_container_width=True,
    )
    st.caption(f"Total de doses com os filtros atuais: {formatar(por_regiao['doses'].sum())}")
    st.caption(
        f"Filtros aplicados: sexo = {rotulo_sexo(sexo)}; "
        f"grupo de atendimento = {rotulo_grupo(grupo)}; "
        f"estratégia = {rotulo_estrategia(estrategia)}."
    )

if sem_uf > 0:
    st.info(f"Há {formatar(sem_uf)} doses sem identificação de UF registradas "
            "para os filtros selecionados.")

with st.expander("Legenda dos grupos de atendimento"):
    st.caption("Os códigos 119, 120, 121 e 122 não foram encontrados no dicionário consultado.")
    st.dataframe(tabela_legenda(GRUPOS), hide_index=True)

with st.expander("Legenda das estratégias de vacinação"):
    st.caption("Os códigos 0 e 15 não constam na lista oficial da RNDS; as descrições são a interpretação mais provável.")
    st.dataframe(tabela_legenda(ESTRATEGIAS), hide_index=True)