% titulo: Um autômato celular mostra um limiar de captura e a vantagem da faixa de contenção contra a invasão do peixe-leão
% autor: Pedro Henrique Alves Antunes
% data: 12/2026

# Resumo

O peixe-leão é um predador invasor que avança pelo litoral brasileiro e, em 2026, foi capturado em praias urbanas do Recife. A única ferramenta de manejo disponível é a captura por mergulhadores e pescadores, e o esforço é limitado. Este trabalho apresenta um autômato celular pequeno e reproduzível para comparar estratégias de captura numa costa idealizada. Cada célula é um trecho de recife, livre ou ocupado por jovens ou adultos; recifes livres são colonizados a partir de vizinhos adultos, e peixes são capturados com uma probabilidade por passo. Com a captura espalhada pela costa, existe uma taxa crítica acima da qual a invasão se extingue, e essa taxa cai cerca de 41% quando os jovens demoram mais a se reproduzir. Com o mesmo esforço total, concentrar a captura numa faixa estreita protege um ponto da costa com 16 a 32 vezes menos esforço do que espalhá-la, mas deixa invadido todo o trecho anterior à faixa; espalhar só funciona acima da taxa crítica e então elimina a invasão da costa inteira. O modelo não foi calibrado com dados de Pernambuco: os resultados são qualitativos e servem para orientar perguntas de manejo, não para prever o litoral real.

**Palavras-chave:** autômato celular; peixe-leão; invasão biológica; manejo por captura; processo de contato; Pernambuco.

# 1 Introdução

O peixe-leão-vermelho (*Pterois volitans*) é um predador do Indo-Pacífico que invadiu o Atlântico ocidental. Nas Bahamas, um único peixe por recife reduziu em 79% o recrutamento de peixes nativos em cinco semanas [1], e no Caribe a frente de invasão avançou cerca de 250 a 300 km por ano [2]. No Brasil, o primeiro registro foi um adulto em Arraial do Cabo (RJ), em 2014 [3]. Desde 2020 a espécie avança pelo Norte e pelo Nordeste, ao que tudo indica com adultos passando de recife em recife [4,5]. Até março de 2023 havia 352 indivíduos registrados ao longo de 2.766 km de costa, em oito estados [6], e entre 2020 e 2024 ao menos 18 áreas marinhas protegidas foram invadidas num trecho de 4.000 km [7]. Em Pernambuco, o primeiro registro no continente foi em Itamaracá, em fevereiro de 2023 [8], e em novembro de 2026 houve três capturas na Região Metropolitana do Recife, em Candeias e em Boa Viagem [9].

A erradicação é considerada inviável, e o manejo disponível é a captura [10]. Ela reduz a população, mas exige esforço alto e frequente: um modelo estruturado por idade indica que é preciso remover de 35% a 65% dos peixes por ano para causar o declínio da população [10], e no Parque Nacional de Biscayne (EUA) remoções mensais reduziram a densidade em 52%, enquanto remoções a cada quatro meses não tiveram efeito apreciável [11]. Parte do problema é a recolonização rápida a partir de recifes vizinhos [11,12]. Com poucos mergulhadores e uma costa longa, o gestor precisa decidir quanto capturar e onde. O único autômato celular publicado sobre o peixe-leão reproduz a expansão no Atlântico ocidental a partir de profundidade, temperatura, salinidade e correntes, mas não inclui captura [13,14]; já o modelo de remoção de referência não é espacial e não considera a chegada de peixes de fora da área manejada [10].

**Por que este código é relevante e para que serve.** Este trabalho apresenta um autômato celular escrito em Python que inclui a captura na própria regra de transição. Ele serve como um laboratório pequeno e reproduzível para comparar, numa costa idealizada, quanto esforço de captura detém a invasão e onde esse esforço rende mais, antes de gastar mergulho no mar. O autômato é a ferramenta adequada porque a invasão é local: um recife é colonizado a partir de recifes vizinhos ocupados [4,5,12], e modelos espaciais discretos podem se comportar de forma qualitativamente diferente das equações de campo médio [15], que não têm frente de invasão. O código não prevê o que vai acontecer no litoral de Pernambuco: sem dados locais para calibrar o modelo, os resultados são qualitativos e relativos.

Duas perguntas guiam o trabalho. (P1) Com a captura espalhada uniformemente pela costa, existe uma taxa crítica c\* acima da qual a invasão é detida? (P2) Com o mesmo esforço total, protege mais um ponto da costa espalhar a captura ou concentrá-la numa faixa de contenção antes dele?

# 2 Resultados

Na Figura 1, sem captura a frente alcança a coluna 150 no passo 459 (mediana de 20 réplicas); com o mesmo esforço espalhado pela costa (c = 0,1 por célula), no passo 510; com o esforço concentrado numa faixa de 20 colunas, ela para na coluna 130, a primeira da faixa, em todas as réplicas.

![**Figura 1.** Estado da costa em quatro instantes, com o mesmo esforço nas três estratégias (E = 200; p = 0,3; τ = 3). Areia: recife livre; laranja: jovens; vermelho-escuro: adultos; verde-água: faixa de contenção (B = 20); linha azul: o "Recife" do modelo (coluna 150).](../codigos/resultados/figuras/F1_instantaneos.png){largura=13}

## 2.1 Existe uma taxa crítica de captura

Sem captura, a frente avança 0,86 coluna por passo com p = 0,3 e τ = 1, e cerca de 0,32 com τ = 3 (Figura 2). Com a captura espalhada pela costa, a velocidade cai continuamente até zero, e a fração de réplicas em que a invasão se extingue passa de 0 para 1 num intervalo estreito de c. Com p = 0,3 e τ = 1, por exemplo, a invasão foi contida em 10% das réplicas com c = 0,575 e em 85% com c = 0,600. A taxa crítica foi c\* = 0,59 (p = 0,3; τ = 1), 0,34 (p = 0,3; τ = 3), 0,73 (p = 0,6; τ = 1) e 0,43 (p = 0,6; τ = 3), cada uma num intervalo de largura 0,025. Aumentar a maturação de τ = 1 para τ = 3 reduziu c\* em cerca de 41% nos dois valores de p, e dobrar a colonização aumentou c\* em 24% (τ = 1) e 26% (τ = 3).

![**Figura 2.** Captura espalhada uniformemente pela costa. Esquerda: velocidade média da frente (± desvio-padrão, 20 réplicas) em função da probabilidade de captura por célula, c. Direita: fração de réplicas em que a invasão se extinguiu; a estrela marca c\*, onde essa fração cruza 0,5.](../codigos/resultados/figuras/F2_captura_uniforme.png){largura=15}

## 2.2 Concentrar protege um ponto; espalhar limpa a costa

Com p = 0,3 e τ = 3, o menor esforço que protegeu o Recife em todas as 20 réplicas foi E = 50 com a faixa de 5 colunas, E = 100 com a de 20 colunas e E = 400 com a de 80 colunas; a captura espalhada precisou de E = 800, quando c = 0,4 já supera c\* e a invasão se extinguiu em todas as réplicas (Figura 3). Nas quatro combinações de p e τ, a faixa de 5 colunas protegeu com E = 50, enquanto a captura espalhada precisou de 800 a 1.600, isto é, de 16 a 32 vezes mais esforço.

A proteção tem um custo. A faixa deixa invadido todo o trecho anterior a ela: ao fim da simulação, 73% da costa estava ocupada com a faixa de 5 colunas, 66% com a de 20 e 35% com a de 80. A captura espalhada, quando passa de c\*, termina com a costa vazia. Em todas as combinações, a faixa só protegeu o Recife em todas as réplicas quando a taxa dentro dela, E/(10·B), era maior que c\*. A recíproca não vale para a faixa mais estreita: com taxa 0,5 ela protegeu em 75% das réplicas com p = 0,3 e τ = 3, e em nenhuma com p = 0,6 e τ = 3.

![**Figura 3.** Mesmo esforço total, duas estratégias (p = 0,3; τ = 3). Esquerda: fração das 20 réplicas em que a frente não alcançou o Recife em 1.000 passos. Direita: fração da costa ocupada no fim (média ± desvio-padrão). Combinações em que a taxa na faixa passaria de 1 (E > 10·B) não foram simuladas.](../codigos/resultados/figuras/F3_estrategias.png){largura=15}

# 3 Discussão

O limiar de P1 é o comportamento esperado de um processo de contato, em que a população sobrevive ou se extingue conforme a reprodução local supera ou não a remoção [16,17]. A existência do limiar se manteve nas quatro combinações de parâmetros testadas, mas os valores de c\* dependem de p e τ e não têm correspondência direta com taxas de captura reais. O efeito da maturação sugere que capturar peixes antes que se reproduzam rende mais do que o mesmo esforço sobre adultos já estabelecidos.

Em P2, a vantagem da faixa concorda com a recomendação de tratar a frente da invasão em modelos de controle ótimo sobre autômatos [18] e com o efeito local das remoções em redes de recifes [19]: o lugar da captura importa tanto quanto a quantidade capturada. A escolha, porém, depende do objetivo. Proteger um trecho prioritário, como uma área protegida ou uma praia urbana, favorece a faixa, desde que a taxa dentro dela fique acima do limiar; reduzir a invasão em toda a costa exige espalhar o esforço acima de c\*, o que custa muito mais. Para Pernambuco, onde o primeiro registro no continente foi no litoral norte [8] e as capturas de 2026 ocorreram em praias urbanas do Recife e de Jaboatão dos Guararapes [9], o modelo sugere, de forma qualitativa, que a contenção à frente de um trecho prioritário é a opção de menor esforço.

Os resultados têm limites claros. O modelo não foi calibrado: célula e passo não correspondem a quilômetros e meses. A célula é binária e não representa densidade, então o modelo não capta o retorno decrescente da captura em densidade baixa [11]. Não há dispersão de longa distância, o que tende a subestimar a velocidade da invasão [20], nem refúgios profundos sem captura, que alimentam a recolonização [21] e tornariam a faixa menos eficaz. Também não há mortalidade natural, e em P2 a proteção foi medida num horizonte de 1.000 passos.

# 4 Métodos

**Autômato.** A costa é uma grade de 200 × 10 células (comprimento × largura do recife) com bordas abertas, em que cada célula é um trecho de recife [22]. O estado de uma célula é a idade a ∈ {0, 1, …, τ}: 0 é recife livre, de 1 a τ − 1 são jovens e τ são adultos. A cada passo, aplicam-se duas fases em todas as células ao mesmo tempo: (1) captura, em que cada célula ocupada volta a livre com probabilidade c; (2) colonização e maturação, calculadas a partir do estado após a captura, em que uma célula livre com k vizinhos adultos (vizinhança de Moore) é colonizada com probabilidade 1 − (1 − p)ᵏ e uma célula ocupada envelhece até τ. No início, as cinco primeiras colunas têm adultos. A coluna 150 representa o ponto a proteger.

**Estratégias e esforço.** O esforço E é a soma das probabilidades de captura de todas as células, ou seja, o número esperado de células inspecionadas por passo, gasto mesmo em células vazias. Na estratégia uniforme, c = E/2.000 em toda a grade; na faixa, c = E/(10·B) nas B colunas imediatamente antes da coluna 150 e zero no resto, com B ∈ {5, 20, 80}. Foram usados E ∈ {10, 25, 50, 100, 200, 400, 600, 800, 1.200, 1.600}, só nas combinações em que c ≤ 1.

**Experimentos e medidas.** Cada ponto teve 20 réplicas. Em P1, c variou de 0 a 1 em passos de 0,025, com p ∈ {0,3; 0,6} e τ ∈ {1; 3}, até a extinção, a chegada à última coluna ou 10.000 passos. A velocidade é o avanço da frente entre o passo 100 e a chegada ao fim da grade. c\* é o ponto em que a fração de réplicas extintas cruza 0,5, por interpolação linear; no intervalo de c\*, no máximo 2,5% das réplicas ficaram sem desfecho. Em P2, cada simulação durou 1.000 passos, e mediram-se a fração de réplicas cuja frente não alcançou a coluna 150 e a fração da costa ocupada no fim.

**Verificação e reprodutibilidade.** Dez testes automáticos conferem a implementação contra resultados exatos; por exemplo, com p = 1 e sem captura a frente avança exatamente uma coluna a cada τ passos. O código usa Python 3.12, NumPy 2.5.5 e Matplotlib 3.11.2, com sementes fixas, e reproduz todos os resultados em cerca de 2,3 minutos num computador pessoal.

**Disponibilidade de dados e código.** O código-fonte, os resultados em CSV, as figuras e uma visualização animada da simulação estão em https://github.com/Pepepop0/urfpe-celular-automata.

**Contribuições do autor.** P.H.A.A. concebeu o estudo, implementou o modelo, realizou as simulações, analisou os resultados e escreveu o manuscrito.

**Conflito de interesses.** O autor declara não haver conflito de interesses.

# Referências

[1] Albins, M. A. & Hixon, M. A. Invasive Indo-Pacific lionfish *Pterois volitans* reduce recruitment of Atlantic coral-reef fishes. *Mar. Ecol. Prog. Ser.* **367**, 233–238 (2008).
[2] Côté, I. M., Green, S. J. & Hixon, M. A. Predatory fish invaders: insights from Indo-Pacific lionfish in the western Atlantic and Caribbean. *Biol. Conserv.* **164**, 50–61 (2013).
[3] Ferreira, C. E. L. et al. First record of invasive lionfish (*Pterois volitans*) for the Brazilian coast. *PLoS ONE* **10**, e0123002 (2015).
[4] Luiz, O. J. et al. Multiple lionfish (*Pterois* spp.) new occurrences along the Brazilian coast confirm the invasion pathway into the Southwestern Atlantic. *Biol. Invasions* **23**, 3013–3019 (2021).
[5] Maggioni, R. et al. Genetic diversity patterns of lionfish in the Southwestern Atlantic Ocean reveal a rapidly expanding stepping-stone bioinvasion process. *Sci. Rep.* **13**, 13469 (2023).
[6] Soares, M. O. et al. Lessons from the invasion front: integration of research and management of the lionfish invasion in Brazil. *J. Environ. Manage.* **340**, 117954 (2023).
[7] Soares, M. O. et al. Invasive lionfish spread through southwestern Atlantic marine protected areas. *Mar. Environ. Res.* **208**, 107099 (2025).
[8] Semas & CPRH. *Plano de Ação para Controle e Monitoramento da Bioinvasão do Peixe-leão em Pernambuco* (Governo de Pernambuco, 2024).
[9] Henrique, G. Peixe-leão é capturado no mar da Praia de Boa Viagem; caso é o terceiro em 13 dias na RMR. *Folha de Pernambuco* https://www.folhape.com.br/noticias/peixe-leao-e-capturado-no-mar-da-praia-de-boa-viagem-caso-e-o/526912 (2026).
[10] Barbour, A. B., Allen, M. S., Frazer, T. K. & Sherman, K. D. Evaluating the potential efficacy of invasive lionfish (*Pterois volitans*) removals. *PLoS ONE* **6**, e19666 (2011).
[11] Hyman, A. C. et al. Evidence of a limit to benefits from culling lionfish. *Sci. Rep.* **16**, 32236 (2026).
[12] Smith, N. S., Green, S. J., Akins, J. L., Miller, S. & Côté, I. M. Density-dependent colonization and natural disturbance limit the effectiveness of invasive lionfish culling efforts. *Biol. Invasions* **19**, 2385–2399 (2017).
[13] Johnston, M. W. & Purkis, S. J. Spatial analysis of the invasion of lionfish in the western Atlantic and Caribbean. *Mar. Pollut. Bull.* **62**, 1218–1226 (2011).
[14] Johnston, M. W. & Purkis, S. J. Invasionsoft: a web-enabled tool for invasive species colonization predictions. *Aquat. Invasions* **7**, 405–417 (2012).
[15] Durrett, R. & Levin, S. The importance of being discrete (and spatial). *Theor. Popul. Biol.* **46**, 363–394 (1994).
[16] Harris, T. E. Contact interactions on a lattice. *Ann. Probab.* **2**, 969–988 (1974).
[17] Durrett, R. Stochastic spatial models. *SIAM Rev.* **41**, 677–718 (1999).
[18] Yoshimoto, A., Asante, P., Konoshima, M. & Surový, P. Integer programming approach to control invasive species spread based on cellular automaton model. *Nat. Resour. Model.* **30**, e12101 (2017).
[19] Tamburello, N., Ma, B. O. & Côté, I. M. From individual movement behaviour to landscape-scale invasion dynamics and management: a case study of lionfish metapopulations. *Phil. Trans. R. Soc. B* **374**, 20180057 (2019).
[20] Kot, M., Lewis, M. A. & van den Driessche, P. Dispersal data and the spread of invading organisms. *Ecology* **77**, 2027–2042 (1996).
[21] de León, R. et al. Effectiveness of lionfish removal efforts in the southern Caribbean. *Endang. Species Res.* **22**, 175–182 (2013).
[22] Schiff, J. L. *Cellular Automata: A Discrete View of the World* (Wiley, 2008).
