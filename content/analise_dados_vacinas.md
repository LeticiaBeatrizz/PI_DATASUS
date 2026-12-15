## 1. Base de dados de vacinação

Esta seção analisa as doses de vacina contra a febre amarela aplicadas no Brasil, a partir dos dados de vacinação do Programa Nacional de Imunizações (PNI), disponibilizados no [Portal de Dados Abertos do SUS](https://dadosabertos.saude.gov.br/){target="_blank" rel="noopener"} e filtrados para a vacina de febre amarela. Diferentemente da análise de contaminação, que trabalha com casos humanos e epizootias, aqui o foco é a resposta de prevenção: quantas doses foram aplicadas, onde, em quem e dentro de qual estratégia.

Os registros foram resumidos em uma única tabela agregada, na qual cada linha reúne a quantidade de doses (`qtd_doses`) aplicadas em um mesmo dia, em uma mesma UF, para um mesmo sexo, grupo de atendimento e estratégia de vacinação. A base resultante tem **674.202 linhas**, que somam **54.569.370 doses** aplicadas entre janeiro de 2020 e novembro de 2026.

Os campos da tabela são:

- `dt_vacina`: data de aplicação das doses;
- `sg_uf_estabelecimento`: sigla da UF do estabelecimento de saúde onde as doses foram aplicadas;
- `tp_sexo_paciente`: sexo registrado do paciente (F, M ou I, de indefinido);
- `co_vacina_grupo_atendimento`: código do grupo de atendimento (faixa etária, categoria profissional, população específica etc.);
- `co_estrategia_vacinacao`: código da estratégia de vacinação (rotina, campanha, bloqueio etc.);
- `qtd_doses`: quantidade de doses reunidas na linha.

## 2. Painéis de análise

Foram construídos oito painéis interativos, exibidos logo abaixo, organizados em sete blocos, cada um com a sua análise. Em todos, os valores representam a soma de `qtd_doses`, ou seja, **doses aplicadas**, e não o número de pessoas vacinadas.

- **Por macrorregião e por UF:** mostram onde as doses foram aplicadas, no país e em cada estado, com filtros de sexo, grupo de atendimento e estratégia de vacinação.
- **Por sexo, ano a ano:** mostra a distribuição das doses entre os sexos em cada ano, com filtro de macrorregião e de período.
- **Por macrorregião e sexo, com comparação entre anos:** pirâmide que mostra as doses em homens e mulheres de cada macrorregião e permite colocar dois anos lado a lado.
- **Evolução mensal:** acompanha o total de doses aplicadas mês a mês, de janeiro de 2020 a novembro de 2026.
- **Por estratégia de vacinação:** compara o total de doses de cada estratégia.
- **Por grupo de atendimento e por estratégia, com divisão por sexo:** mostram como as doses de cada grupo e de cada estratégia se dividem entre os sexos.

## 3. Pontos de atenção na leitura

- Doses sem UF informada não entram nos gráficos regionais, pois a macrorregião depende da UF.
- Cerca de 74% das doses não têm grupo de atendimento informado, e aparecem como "Não informado". Por isso, os grupos específicos representam apenas uma parcela do total.
- A estratégia de rotina concentra cerca de 97% das doses, então as demais estratégias têm totais pequenos em comparação.
- A base guarda grupo de atendimento e estratégia apenas como códigos. Os nomes exibidos nos filtros vêm de listas da RNDS e do e-SUS APS. Não foi encontrada descrição para os grupos 119, 120, 121 e 122, e os códigos de estratégia 0 e 15 não constam na lista oficial da RNDS.
- A UF refere-se ao estabelecimento onde a dose foi aplicada, e não ao local de residência de quem foi vacinado.
