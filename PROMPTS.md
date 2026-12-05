# Prompts

Os prompts usados no projeto, em ordem e transcritos sem edição.

## 1. 05/12/2026: criação do projeto

> Bom dia, temos um trabalho hoje, quero que você crie um projeto novo na pasta: 'S:\urfpe-celular-automata' Por faovr, quando fizer, quero uma subfolder para artigos e outra para códigos ( Quero que também inicialize um repo local lá, ok? )

## 2. 05/12/2026: contexto e pesquisa

> Agora o contexto. Estou fazendo o trabalho final da disciplina Fundamentos de Autômatos Celulares (BSI-UFRPE 14028, 2026.2). Já tenho pesquisa e material em S:\Codes\Celular_automata. Leia, sem alterar nada lá:
>
> • referencias/entrega.md: o comunicado do professor com os requisitos (prazo 28/12, artigo no formato Scientific Reports de 2 a 6 páginas, código no GitHub, link no texto);
> • 02_ENTREGAS_ANTERIORES.md e 10_MAPA_DOS_MATERIAIS_DO_PROFESSOR.md: as entregas dos semestres anteriores e os materiais do professor;
> • 12_LISTA_DE_PROBLEMAS.md: problemas que podem ser modelados.
>
> O tema que escolhi é a invasão do peixe-leão (Pterois volitans) no litoral de Pernambuco, com manejo por captura. Ninguém na disciplina fez esse tema, e ele é atual: houve capturas em Boa Viagem em novembro de 2026.
>
> Pesquise o tema na web: a biologia e a dispersão da espécie, a invasão no Brasil, a captura como forma de controle e modelos de invasão com autômatos celulares. Use só fontes públicas e confiáveis, com DOI quando houver. Salve em artigos/referencias.md um resumo com os links e o que cada fonte sustenta. Não escreva código ainda.

## 3. 05/12/2026: andamento

> Como está indo? me passa um report

## 4. 05/12/2026: material antigo

> Não, o projeto anterior veio de uma sessão perdida e corrompida de algum merge maluco do OMP, então não use-o e esqueça o completamente

## 5. 05/12/2026: PRD

> Ótima pesquisa Agora escreva o PRD do projeto em artigos/PRD.md, para eu aprovar antes de qualquer código. Ele deve ter:
>
> • o problema e por que ele é relevante (o professor pede que o artigo explique por que o código é relevante e para que serve);
> • as perguntas que o modelo vai responder. Quero focar em duas: quanta captura é preciso para deter a invasão, e se, com o mesmo esforço total, vale mais espalhar a captura pela costa ou concentrá-la numa faixa de contenção;
> • o escopo e o que fica de fora;
> • as entregas exigidas pelo professor e os critérios de pronto;
> • os riscos e as limitações, já que não temos dados de Pernambuco para calibrar o modelo.
>
> Requisitos: código em Python, pequeno e sem firula (NumPy e Matplotlib), e artigo de 2 a 6 páginas no formato Scientific Reports. Aproveite e crie o .gitignore de Python e faça o primeiro commit com a estrutura e as referências. Não escreva o código da simulação ainda.

## 6. 05/12/2026: aprovação do PRD e SPEC

> PRD aprovado, com estas decisões:
>
> 1. Artigo em português.
> 2. Artigo em Word, seguindo a formatação do meu artigo anterior em C:\Users\Pedro\Downloads\Artigo - RecPat.docx (use-o só como modelo de formato; o conteúdo não tem relação). Gere também o PDF.
> 3. Pode usar os parâmetros padrão e ajustar depois de um teste rápido.
> 4. Repositório no GitHub: urfpe-celular-automata, público, na minha conta. Só publique quando eu mandar.
>
> 5. Mantenha o PROMPTS.md com os meus prompts, mas sem nenhuma menção a IA no artigo nem no código.
>
> Agora escreva a tech spec em artigos/SPEC.md, para eu aprovar Quero a regra de transição exata, a ordem do passo, as estruturas de dados, a assinatura das funções de cada arquivo, o formato dos CSVs,   o critério para estimar c* e cada verificação com o resultado esperado. Não escreva o código ainda.

## 7. 05/12/2026: aprovação da SPEC e implementação

> SPEC aprovada, com três complementos:
>
> 1. PDF: opção A, pode instalar o LibreOffice e converter automaticamente. Confira a contagem de páginas pelo PDF.
> 2. Quero uma visualização simples para eu ver a simulação rodando: um codigos/visualizar.py que gere um único arquivo codigos/resultados/visualizacao.html, estático, que abra direto no navegador sem servidor nem internet. Ele deve mostrar a grade ao longo do tempo, com um controle deslizante de passos e play/pause, para as três estratégias do E0 lado a lado. Sem framework, só HTML e JavaScript simples dentro do arquivo.
> 3. Cores: nada de preto para célula invadida. Use cores claras e intuitivas, por exemplo recife livre em areia ou azul-claro, jovem em laranja, adulto em vermelho-escuro e a faixa de contenção destacada. Isso vale para as figuras e para o HTML.
>
> Pode começar a implementação pelo modelo.py e pelo verificacoes.py. Se ajudar, divida o trabalho em dois agentes em paralelo: um com o modelo e as verificações, outro com os experimentos, as figuras e o HTML. Rode as verificações e o teste rápido de parâmetros da seção 10 e me traga um relatório antes de rodar os experimentos completos. Ainda não escreva o artigo.

## 8. 05/12/2026: enxugar o código e rodar os experimentos

> Perfeit, Abri o html direto no navegador. Aprovo os dois ajustes: 2.000 passos no E1 e os esforços 600, 1.200 e 1.600 na GRADE_E.
>
> Antes de rodar os experimentos, enxugue o código. Quero  mais perto da meta do PRD, sem coisa a mais, corte duplicações e opções que nenhum experimento usa, e simplifique a gravação dos CSVs e as figuras. Não mude a regra, as medidas nem o formato dos resultados. Se o HTML embutido for o que mais pesa, pode deixá-lo num template simples dentro do visualizar.py, mas sem perder o play/pause e o controle deslizante. Depois de enxugar, rode de novo as 10 verificações e o teste rápido, para confirmar que os números não mudaram.
>
> Então rode os experimentos, gere as figuras finais e o HTML, e me traga um relatório com os números de P1 P2 e o novo tamanho do código. Atualize o PROMPTS.md e faça um commit desta etapa. Ainda não escreva o artigo.

## 9. 05/12/2026: E1 com 10.000 passos, artigo e README

> Ótimo. Sim, rode de novo o E1 com 10.000 passos para a checagem de qualidade passar, e atualize as figuras e os números.
>
> Agora escreva o artigo, seguindo a SPEC §9: em português, no formato Scientific Reports, com a formatação do meu RecPat, em Word e PDF pelo LibreOffice, com no máximo 6 páginas contadas no PDF. Pontos importantes:
>
> • explique logo na Introdução por que o código é relevante e para que serve (o professor cobra isso);
> • todo número do texto tem de vir dos CSVs ou do referencias.md;
> • deixe claro que o modelo é qualitativo, sem previsão para o litoral real;
> • não mencione IA;
> • em "Disponibilidade de dados e código", coloque o link https://github.com/Pepepop0/urfpe-celular-automata (ainda não publique).
>
> Atualize também o README da raiz com a explicação do projeto e os comandos para rodar. Depois me mande o caminho do PDF, o número de páginas e um resumo do que ficou em cada seção. Faça um commit desta etapa.

## 10. 05/12/2026: revisão das figuras

> 1. A Figura 1 está ilegível no PDF: os rótulos e as faixas ficam minúsculos. Refaça para ficar legível na largura da página, por exemplo só com os instantes t = 300 e t = 600, com as grades mais altas e letras maiores.
> 2. Aumente as fontes de todas as figuras (eixos, ticks e legendas), para lerem bem em tamanho de impressão.
> 3. Tire os títulos de dentro das figuras; o título fica só na legenda, como na Scientific Reports.
> 4. Troque o texto de "Contribuições do autor" por: "P.H.A.A. concebeu o estudo, definiu as perguntas e o modelo, analisou os resultados, revisou o manuscrito e aprovou a versão final."
