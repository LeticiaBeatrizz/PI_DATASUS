"""Catálogo dos gráficos de vacinação exibidos em "Análise de Dados > Vacinação".

Cada item é um bloco da página: um título, um texto de análise em Markdown
(content/graficos/*.md) e um ou mais painéis. Cada painel é um app Streamlit
(streamlit_apps/vacinacao_<chave>.py) embutido via <iframe>; a porta vem de
Config.PORTAS_STREAMLIT_VACINAS. Os painéis de um mesmo bloco aparecem um abaixo
do outro, antes do texto.

Campos de cada painel:
  altura / altura_mobile: altura (px) do <iframe> no desktop e no celular. Foram
      medidas com o conteúdo inicial de cada painel; se ele crescer ou encolher,
      ajuste aqui.
  rolagem: True deixa o <iframe> com barra de rolagem própria. É usado quando o
      conteúdo muda de tamanho com o uso (legendas expansíveis) ou é grande demais
      para caber na página.
  titulo (opcional): descrição do painel para leitores de tela, quando o bloco tem
      mais de um painel.
"""

GRAFICOS_VACINAS = [
    {
        "titulo": "Doses aplicadas por macrorregião",
        "texto": "graficos/vacinacao_macrorregiao.md",
        "paineis": [
            {"chave": "macrorregiao", "altura": 980, "altura_mobile": 1330, "rolagem": True},
        ],
    },
    {
        "titulo": "Doses aplicadas por UF",
        "texto": "graficos/vacinacao_uf.md",
        "paineis": [
            {"chave": "uf", "altura": 850, "altura_mobile": 1160},
        ],
    },
    {
        "titulo": "Distribuição anual das doses por sexo",
        "texto": "graficos/vacinacao_sexo_anos.md",
        "paineis": [
            {"chave": "sexo_anos", "altura": 1030, "altura_mobile": 1360, "rolagem": True},
        ],
    },
    {
        "titulo": "Evolução mensal da quantidade total de doses aplicadas",
        "texto": "graficos/vacinacao_evolucao_mensal.md",
        "paineis": [
            {"chave": "evolucao_mensal", "altura": 810, "altura_mobile": 1010, "rolagem": True},
        ],
    },
    {
        "titulo": "Quantidade total de doses por estratégia de vacinação",
        "texto": "graficos/vacinacao_estrategia_total.md",
        "paineis": [
            {"chave": "estrategia_total", "altura": 1280, "altura_mobile": 1460, "rolagem": True},
        ],
    },
    {
        "titulo": "Distribuição por grupo de atendimento e por estratégia de vacinação",
        "texto": "graficos/vacinacao_grupos_estrategia.md",
        "paineis": [
            {"chave": "grupos", "titulo": "Distribuição por grupo de vacinação e sexo",
             "altura": 900, "altura_mobile": 900, "rolagem": True},
            {"chave": "estrategia", "titulo": "Distribuição por estratégia de vacinação e sexo",
             "altura": 900, "altura_mobile": 900, "rolagem": True},
        ],
    },
]
