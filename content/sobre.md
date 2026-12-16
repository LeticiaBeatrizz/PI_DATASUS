Somos **Eli Ramalho de Araújo** e **Letícia Beatriz Freire de Sousa**, alunas do curso Técnico Integrado em Informática do IFRN *Câmpus* Ceará-Mirim, e esta página é o nosso Projeto Integrador (PI) e projeto final da disciplina de Programação para Internet (PPI). Nesta sessão, vamos contar um pouco como nasceu o nosso projeto, as nossas motivações e um pouco da trajetória até a finalização do nosso trabalho, fruto de vários meses de esforço e dedicação.

## Equipe

<div class="equipe">
  <figure class="equipe-membro">
    <img src="\static\img\eli.jpg" alt="Foto de Eli Ramalho de Araújo" loading="lazy">
    <figcaption><strong>Eli Ramalho de Araújo</strong><span>Aluna</span></figcaption>
  </figure>
  <figure class="equipe-membro">
    <img src="\static\img\leticia.jpg" alt="Foto de Letícia Beatriz Freire de Sousa" loading="lazy">
    <figcaption><strong>Letícia Beatriz Freire de Sousa</strong><span>Aluna</span></figcaption>
  </figure>
  <figure class="equipe-membro">
    <img src="\static\img/\luiz.jpg" alt="Foto de Luiz Paulo de Souza Medeiros" loading="lazy">
    <figcaption><strong>Luiz Paulo de Souza Medeiros</strong><span>Orientador</span></figcaption>
  </figure>
</div>

## O que é o Projeto Integrador?

O Projeto Integrador é uma atividade, realizada durante o curso, que busca unir os conhecimentos que foram ensinados em diferentes disciplinas ministradas em um único projeto ou pesquisa acadêmica. Nesse sentido, através da execução do PI, os alunos podem vir a experimentar a chance de desenvolver projetos que busquem solucionar ou otimizar problemas cotidianos, possibilitando aplicar os conhecimentos através de soluções criativas e originais. 

Trazendo para o nosso contexto, o projeto realizado por nós representa uma oportunidade de explorar a esfera da informática para além do conteúdo aprendido em sala de aula, visto que, além das tecnologias de programação, também podemos abordar tópicos da área da saúde e relacioná-los com pesquisa científica. Dessa forma, o PI permite que apliquemos os conhecimentos adquiridos ao longo do curso em uma pesquisa interdisciplinar, unificando tecnologia e saúde para transformar informações técnicas e científicas em conhecimento acessível para o público geral, corroborando para a compreensão de uma questão social importante.


## Por que escolher a Febre Amarela?

A Febre Amarela é uma doença transmitida por mosquitos, com informações sobre a doença disponibilizadas de diversas maneiras, visto que, no Brasil, há uma grande área de florestas tropicais que apresentam condições ideais para a reprodução desses vetores, possibilitando maior pesquisa sobre a temática. A problemática é que esses dados ficam guardados em arquivos muito extensos e pouco difundidos para a população, sendo disponibilizados principalmente para quem trabalha com pesquisa e não para quem só quer apenas acompanhar o que está acontecendo. Dessa forma, descobrir quantos casos houveram, em quais estados e como a vacinação está distribuída pode ser difícil para as demais pessoas. 

Assim, surgiu ideia do projeto: reunir esses dados brutos, disponibilizados pelo Portal de Dados Abertos do SUS (DATASUS), e organizá-los de maneira que a visualização fique mais fácil e intuitiva, contando com explicações simples e gráficos interativos. Ademais, é importante ressaltar que a intenção não é substituir os portais oficiais para consulta, e sim democratizar esse acesso para qualquer tipo de pessoa, independente de sua formação acadêmica.


## Como tudo começou

Em 2025, o nosso atual orientador, o professor e diretor-geral do *campus*, **Luiz Paulo de Souza Medeiros**, apresentou a Eli a oportunidade de desenvolver uma pesquisa que envolvesse programação e pudesse ser utilizada como Projeto Integrador do curso. Após aceitar o convite, Eli convidou Letícia para também integrar a equipe. Dessa forma, o grupo foi formado e permaneceu com a mesma composição até o encerramento do projeto.

Com a equipe definida, o orientador nos apresentou o DATASUS, um portal que disponibiliza dados sobre diversos temas relacionados à saúde no território nacional. Diante da variedade de possibilidades de pesquisa, escolhemos a Febre Amarela como objeto de estudo, principalmente por influência de Letícia e de seu interesse pela temática escolhida, por ser mais 'inusitada' ao envolver contaminação em primatas não-humanos e abrigar inúmeros subtemas.

A escolha pela área da saúde também esteve relacionada aos objetivos acadêmicos de Eli, que pretendia cursar Farmácia. Assim, a pesquisa representou uma oportunidade de aproximá-la de um campo pelo qual já possuía interesse, permitindo explorar a relação entre tecnologia, análise de dados e saúde pública.


## Os principais desafios

De longe, a parte que mais demandou trabalho e atenção foi a extração das estatísticas de vacinação, que também foram disponibilizadas pelo Portal de Dados Abertos. Os dados referentes ao Plano de Imunizção Nacional (PIN) são separados por meses, então para cada ano tínhamos: Janeiro em um arquivo, fevereiro em outro... até chegar os dados do ano seguinte. Vale ressaltar que, além de serem dados independentes, um arquivo bruto poderia passar de 20gbs e mais de 20 milhões de doses aplicadas. Então, abrir cada arquivo individualmente e extrair as informações era totalmente inviável.

Encontrar uma estratégia que funcionasse e fosse eficiente foi muito complicado e precisou ser aprimorada por muito tempo. No fim, a solução que encontramos foi fazer um programa que lesse os arquivos, que estariam todos juntos em uma mesma pasta, aos poucos, filtrando-os e realocando em um único arquivo que continha apenas as doses aplicadas contra a Febre Amarela e algumas variáveis, como: sexo, data de vacinação, estado em que a dose foi administrada, a estratégia de vacinação(campanhas, clínicas privadas...) e o grupo a qual o paciente pertencia(indígenas, gestantes...). 


## Considerações finais

Por fim, pudemos aprender muito mais do que esperávamos, principalmente em se organizar e aprimorar nossas habilidades como programadoras. Utilizamos muitas tecnologias e estratégias que nunca havíamos testado antes, como as utilizadas para gerar os gráficos interativos e a forma com que o banco de dados se estruturou no nosso código. Além disso, descobrimos na prática que um projeto como esse pede constância e disciplina, dividir o tempo de forma eficiente foi primordial para que conseguíssemos finalizar o projeto dentro do prazo estipulado. 

Gostaríamos de fazer um agradecimento especial ao professor Luiz Paulo, que nos orientou mesmo com seus afazeres de diretor-geral,  e acreditou em nós desde o começo. Sem sua orientação e paciência, não há dúvidas que este projeto não existiria ou sequer possuiria a excelência que foi alcançada.
