import os

from dotenv import load_dotenv

BASE_DIR_ENV = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR_ENV, ".env"))


class Config:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    CONTENT_DIR = os.path.join(BASE_DIR, "content")
    STREAMLIT_APPS_DIR = os.path.join(BASE_DIR, "streamlit_apps")

    # Endereço (sem porta) pelo qual o NAVEGADOR do visitante acessa os painéis
    # Streamlit. Local: http://localhost. No servidor: http://IP_OU_DOMINIO
    STREAMLIT_BASE_URL = os.getenv("STREAMLIT_BASE_URL", "http://localhost").rstrip("/")

    # Portas onde os apps Streamlit ficam disponíveis. São embutidos na página
    # de "Análise de Dados" via <iframe> (ver templates/shared/graficos_streamlit.html).
    PORTA_STREAMLIT_ANOS = 8501
    PORTA_STREAMLIT_ESTADO = 8502

    # Painéis de vacinação: um app Streamlit por gráfico, cada um na sua porta,
    # embutidos na página "Análise de Dados > Vacinação" (ver app/graficos_vacinas.py).
    PORTAS_STREAMLIT_VACINAS = {
        "macrorregiao": 8503,
        "uf": 8504,
        "sexo_anos": 8505,
        "evolucao_mensal": 8506,
        "estrategia_total": 8507,
        "grupos": 8508,
        "estrategia": 8509,
        "piramide": 8510,
    }
