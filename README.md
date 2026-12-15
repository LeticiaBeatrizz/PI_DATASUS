# PI DATASUS: Análise de dados do DATASUS (Febre Amarela)

Aplicação web desenvolvida em Python com Flask e Streamlit que apresenta o estudo teórico, a definição das bases de dados e painéis interativos sobre febre amarela em humanos e primatas não humanos (1994 a 2026) e sobre a vacinação contra a doença (2020 a 2026), a partir dos dados abertos do DATASUS.

## Tecnologias

- Python;
- Flask e Jinja2 (páginas);
- Markdown (conteúdo textual das páginas);
- SQLite (banco gerado a partir dos JSONs em `data/`);
- Streamlit, Altair, Plotly, SQLAlchemy e pandas (painéis interativos, embutidos via `<iframe>`);
- HTML e CSS.

## Descompactação de arquivos

1. Descompacte a pasta "vacinacao" (PI_DATASUS/data/vacinacao);
2. Mova os arquivos da pasta descompactada para "data";
3. Exclua a pasta compactada e a pasta gerada a partir da descompactação.

## Instalação

Crie o ambiente virtual (rode apenas uma vez, dentro da pasta do projeto):

```bash
python -m venv venv
```

Ative o ambiente virtual:

```bash
.\venv\Scripts\Activate.ps1      # Windows PowerShell
venv\Scripts\activate.bat        # Windows CMD
source venv/bin/activate         # macOS ou Linux
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Executando o projeto

Com o ambiente virtual ativado, execute:

```bash
python run.py
```

O `run.py` primeiro garante que o banco `data/datasus.db` exista e esteja atualizado (veja [Banco de dados](#banco-de-dados)) e então inicia o servidor Flask e, junto com ele, os apps Streamlit (definidos em `config.py`): dois de contaminação (portas `8501` e `8502`), exibidos em **Análise de Dados > Contaminação**, e oito de vacinação (portas `8503` a `8510`), exibidos em **Análise de Dados > Vacinação**.

Acesse no navegador: `http://127.0.0.1:5000/`.

## Estrutura do projeto

```text
PI_DATASUS/
├── app/
│   ├── services/        # Regras de negócio (leitura do Markdown e controle do Streamlit)
│   ├── static/
│   │   └── css/         # Estilos separados por responsabilidade
│   ├── templates/       # Templates Jinja2
│   │   └── shared/      # Partes reutilizáveis (cabeçalho e gráficos)
│   ├── __init__.py      # Criação da aplicação Flask
│   └── routes.py        # Rotas da aplicação
├── content/             # Textos da interface em Markdown (páginas, análises dos gráficos, apresentação da home)
├── data/                # Bases de dados (JSON e dump SQL) e os bancos SQLite gerados (.db)
├── scripts/             # Importação dos dados para os bancos (importar_json.py, importar_vacinacao.py)
├── streamlit_apps/      # Painéis Streamlit (app_*: contaminação; vacinacao_*: vacinação) e código comum
├── config.py            # Configurações (pastas e portas do Streamlit)
├── requirements.txt     # Dependências Python
└── run.py               # Ponto de entrada da aplicação
```

### Banco de dados

Os painéis Streamlit leem os dados de um banco **SQLite** (`data/datasus.db`), gerado a partir dos JSONs de `data/`. Os JSONs continuam sendo a fonte dos dados; o `.db` é um arquivo gerado (está no `.gitignore`).

| Tabela | Origem | Registros |
|---|---|---|
| `casos_humanos` | `fa_casoshumanos_1994-2026.json` | 2.911 |
| `epizootias_pnh` | `fa_epizpnh_1994-2026.json` | 2.637 |

O banco é criado automaticamente pelo `python run.py` quando não existe ou quando algum JSON é mais novo que ele. Para recriá-lo manualmente (por exemplo, após atualizar um JSON, ou ao rodar só um painel com `streamlit run`):

```bash
python -m scripts.importar_json
```

Tratamentos feitos na importação: a linha totalmente vazia de `casos_humanos` é descartada, a UF é padronizada em maiúsculas (havia um `pr` em `epizootias_pnh`) e as colunas de data são mantidas como no JSON (algumas têm valores como `Assintomático`).

Os dados de vacinação ficam em um segundo banco, `data/vacinacao.db`, gerado a partir do dump MySQL `data/vacinacao_resumo_vacinacao_agregada.sql` (não é necessário instalar o MySQL):

| Tabela | Origem | Registros |
|---|---|---|
| `vacinacao_agregada` | `vacinacao_resumo_vacinacao_agregada.sql` | 674.202 (54.569.370 doses) |

Ele também é criado automaticamente pelo `python run.py` e pode ser recriado com:

```bash
python -m scripts.importar_vacinacao
```

Os oito painéis de vacinação (`streamlit_apps/vacinacao_*.py`) acessam esse banco por `streamlit_apps/comum_vacinas.py`. As consultas são as mesmas escritas originalmente para MySQL (o módulo registra as funções `YEAR()` e `MONTH()` no SQLite); para voltar ao MySQL, basta trocar o `_criar_engine()` desse arquivo.

Para adicionar ou ajustar um gráfico de vacinação, edite `app/graficos_vacinas.py` (título do bloco, arquivo de texto, altura do `<iframe>` de cada painel) e a porta correspondente em `config.py`. Um bloco pode reunir mais de um painel (como grupos e estratégias), exibidos um abaixo do outro com uma única análise.

### Estilos (`app/static/css/`)

| Arquivo | Conteúdo |
|---|---|
| `base.css` | Variáveis de cor/fonte, reset e estilos globais |
| `header.css` | Cabeçalho, abas de navegação e menu suspenso |
| `content.css` | Cartão de conteúdo (texto vindo do Markdown) |
| `graficos.css` | Seção de gráficos e iframes do Streamlit |
| `index.css` | Página inicial |

A ordem dos `<link>` em `templates/base.html` importa (`base.css` primeiro).

## Observações

- O servidor de desenvolvimento do Flask é adequado para desenvolvimento local, não para produção.
- Todos os textos da interface ficam em Markdown na pasta `content/`; para alterar o conteúdo, edite esses arquivos (reinicie o servidor para ver a mudança). As análises dos gráficos ficam em `content/graficos/` (`vacinacao_*.md` e `contaminacao_*.md`) e o parágrafo de apresentação da home em `content/index_apresentacao.md`. Rótulos curtos, como itens de menu, botões e títulos dos gráficos, ficam nos templates e no catálogo `app/graficos_vacinas.py`.
