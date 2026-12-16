from app import app
from flask import abort, render_template

from app.graficos_vacinas import GRAFICOS_VACINAS
from app.services.ConteudoService import ConteudoService
from config import Config


ESTUDO_TEORICO_HTML = ConteudoService.carregar_markdown("estudo_teorico.md")
DEFINICAO_BASE_DADOS_HTML = ConteudoService.carregar_markdown("def_dados.md")
ANALISE_DADOS_HTML = ConteudoService.carregar_markdown("analise_dados.md")
DEFINICAO_BASE_DADOS_VACINAS_HTML = ConteudoService.carregar_markdown("def_dados_vacinas.md")
ANALISE_DADOS_VACINAS_HTML = ConteudoService.carregar_markdown("analise_dados_vacinas.md")
SOBRE_HTML = ConteudoService.carregar_markdown("sobre.md")

APRESENTACAO_HTML = ConteudoService.carregar_markdown("index_apresentacao.md")
TEXTO_GRAFICO_ANOS_HTML = ConteudoService.carregar_markdown("graficos/contaminacao_anos.md")
TEXTO_GRAFICO_ESTADO_HTML = ConteudoService.carregar_markdown("graficos/contaminacao_estado.md")


def _montar_graficos_vacinas():
    return [
        {
            **bloco,
            "texto_html": ConteudoService.carregar_markdown(bloco["texto"]),
            "paineis": [
                {**painel,
                 "url": f"{Config.STREAMLIT_BASE_URL}:{Config.PORTAS_STREAMLIT_VACINAS[painel['chave']]}"}
                for painel in bloco["paineis"]
            ],
        }
        for bloco in GRAFICOS_VACINAS
    ]


GRAFICOS_VACINAS_HTML = _montar_graficos_vacinas()


OPCOES = {
    1: {
        "titulo": "Estudo Teórico",
        "subtitulo": "Febre Amarela",
        "texto": ESTUDO_TEORICO_HTML,
        "html": True,
    },
    2: {
        "titulo": "Definição da Base de Dados",
        "subtitulo": "Febre Amarela",
        "texto": DEFINICAO_BASE_DADOS_HTML,
        "html": True,
    },
    4: {
        "titulo": "Análise de Dados",
        "subtitulo": "Febre Amarela",
        "texto": ANALISE_DADOS_HTML,
        "graficos_streamlit": True,
        "html": True,
    },
    5: {
        "titulo": "Definição da Base de Dados: Dados Vacinais",
        "subtitulo": "Febre Amarela",
        "texto": DEFINICAO_BASE_DADOS_VACINAS_HTML,
        "html": True,
    },
    6: {
        "titulo": "Análise de Dados: Vacinação",
        "subtitulo": "Febre Amarela",
        "texto": ANALISE_DADOS_VACINAS_HTML,
        "graficos_vacinas": True,
        "html": True,
    },
    7: {
        "titulo": "Sobre",
        "subtitulo": "Febre Amarela",
        "texto": SOBRE_HTML,
        "html": True,
    }
}


@app.route('/')
def home():
    return render_template(
        "index.html",
        dados={"subtitulo": "Febre Amarela"},
        texto_apresentacao=APRESENTACAO_HTML,
    )


@app.route("/opcao/<int:num>")
def opcao(num):
    dados = OPCOES.get(num)
    if not dados:
        abort(404)

    graficos_streamlit = None
    if dados.get("graficos_streamlit"):
        graficos_streamlit = {
            "url_anos": f"{Config.STREAMLIT_BASE_URL}:{Config.PORTA_STREAMLIT_ANOS}",
            "url_estado": f"{Config.STREAMLIT_BASE_URL}:{Config.PORTA_STREAMLIT_ESTADO}",
            "texto_anos": TEXTO_GRAFICO_ANOS_HTML,
            "texto_estado": TEXTO_GRAFICO_ESTADO_HTML,
        }

    graficos_vacinas = GRAFICOS_VACINAS_HTML if dados.get("graficos_vacinas") else None

    return render_template(
        "opcao.html",
        dados=dados,
        graficos_streamlit=graficos_streamlit,
        graficos_vacinas=graficos_vacinas,
    )
