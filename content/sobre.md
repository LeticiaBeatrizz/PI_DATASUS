Somos **Eli Ramalho de Araújo** e **Letícia Beatriz Freire de Sousa**, alunas do curso Médio Técnico em Informática do IFRN *Câmpus* Ceará-Mirim, e esta interface é o nosso Projeto Integrador (PI) e projeto final da disciplina de Programação para Internet (PPI). Nesta sessão, vamos contar um pouco como nasceu o nosso projeto, as nossas motivações e um pouco da trajetória até a finalização do nosso trabalho, fruto de vários meses de esforço e dedicação.

## O que é o Projeto Integrador?

O Projeto Integrador 


## Por que escolher a Febre Amarela?

A Febre Amarela é uma doença transmitida por mosquitos, e existe muita informação pública sobre ela, visto que, no Brasil, há uma grande área de florestas tropicais que apresentam condições ideais para a reprodução desses vetores, possibilitando maior pesquisa sobre a temática. O problema é que esses dados ficam guardados em arquivos muito grandes e pouco difundidos para a população, sendo feitos principalmente para quem trabalha com pesquisa, não para quem só quer entender o que está acontecendo. Dessa forma, descobrir quantos casos houveram, em quais estados e como anda a vacinação pode ser difícil para as demais pessoas. 

Assim, surgiu nossa ideia: pegar esses dados brutos, disponibilizados pelo Portal de Dados Abertos do SUS (DATASUS), e organizá-los de maneira que a visualização fique mais fácil e entendível, contando com explicações simples e gráficos interativos. Ademais, é importante ressaltar que a intenção não é substituir os portais oficiais para consulta, e sim democratizar esse acesso para qualquer tipo de pessoa, independente de sua formação acadêmica.


## Como tudo começou

Em 2025, o nosso atual orientador, o professor e diretor-geral do *campus* **Luiz Paulo de Souza Medeiros**, apresentou para Eli a oportunidade de realizar uma pesquisa que em uma área com a qual ela se identificasse, contendo programação, para utilizar como PI do curso. Posteriormente, após o convite ser aceito, Letícia foi convidada por Eli para também fazer parte dessa pesquisa. Dessa forma, a equipe se tornou completa e permaneceu a mesma até o fim da realização do projeto.

Com a equipe definida, o nosso orientador, Luiz, nos apresentou o DATASUS, um portal que dispõe de dados sobre vários temas da saúde no território nacional. Diante disso, existiam milhares de possibilidades e de temas para serem seguidos, e nisso, o escolhido foi Febre Amarela. 

Nesse sentido, um dos principais motivadores que fizeram a pesquisa girar entorno da área da saúde foi o fato de que, ao convidar Eli para participar do projeto, Luiz Paulo gostaria que a temática fosse de escolha dela e que se relacionasse com seus interesses pessoais e objetivos acadêmicos, como a faculdade de Farmácia que pretendia cursar.


## Os principais desafios

De longe, a parte que mais demandou trabalho e atenção foi a extração das estatísticas de vacinação, que também foram disponibilizadas pelo Portal de Dados Abertos. Os dados referentes ao Plano de Imunizção Nacional (PIN) são separados por meses, então para cada ano tínhamos: Janeiro em um arquivo, fevereiro em outro... até chegar os dados do ano seguinte. Vale ressaltar que, além de serem dados independentes, um arquivo bruto poderia passar de 20gbs e mais de 20 milhões de doses aplicadas. Então, abrir cada arquivo individualmente e extrair as informações era totalmente inviável.

Encontrar uma estratégia que funcionasse e fosse eficiente foi muito complicado e precisou ser aprimorada por muito tempo. No fim, a solução que encontramos foi fazer um programa que lesse os arquivos, que estariam todos juntos em uma mesma pasta, aos poucos, filtrando-os e realocando em um único arquivo que continha apenas as doses aplicadas contra a Febre Amarela e algumas variáveis, como: sexo, data de vacinação, estado em que a dose foi administrada, a estratégia de vacinação(campanhas, clínicas privadas...) e o grupo a qual o paciente pertencia(indígenas, gestantes...). 


## Considerações finais

Por fim, pudemos aprender muito mais do que esperávamos, principalmente em se organizar e aprimorar nossas habilidades como programadoras. Utilizamos muitas tecnologias e estratégias que nunca havíamos testado antes, como as utilizadas para gerar os gráficos interativos e a forma com que o banco de dados se estruturou no nosso código. Além disso, descobrimos na prática que um projeto como esse pede constância e disciplina, dividir o tempo de forma eficiente foi primordial para que conseguíssemos finalizar o projeto dentro do prazo estipulado. 

Gostaríamos de fazer um agradecimento especial ao professor Luiz Paulo, que nos orientou mesmo com seus afazeres de diretor-geral,  e acreditou em nós desde o começo. Sem sua orientação e paciência, não há dúvidas que este projeto não existiria ou sequer possuiria a excelência que foi alcançada.
