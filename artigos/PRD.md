# PRD: autômato celular da invasão do peixe-leão em Pernambuco com manejo por captura

**Disciplina:** Fundamentos de Autômatos Celulares, BSI-UFRPE 14028, 2026.2. **Autor:** Pedro Antunes.
**Status:** rascunho para aprovação, em 05/12/2026. Nenhum código será escrito antes da aprovação.
**Prazo final:** 28/12/2026, às 23:59:59.
**Referências:** os códigos entre colchetes, como [C1] e [D4], apontam para [`referencias.md`](referencias.md).

---

## 1. Problema

O peixe-leão (*Pterois volitans*) é um predador do Indo-Pacífico que invadiu o Atlântico ocidental em pouco mais de três décadas.
- Um único peixe por recife reduz em 79% o recrutamento de peixes nativos [B8].
- No Atlântico, a espécie chega a densidades várias vezes maiores que na área nativa [B1, B8b].
- No Brasil, o primeiro registro foi em 2014 [BR1]. Desde 2020 a espécie avança pelo Norte e pelo Nordeste e, em 2025, já ocupava cerca de 4.000 km de costa e 18 áreas protegidas [BR4, BR6, BR7].
- Em Pernambuco, o primeiro registro no continente foi em Itamaracá, em 2023 [BR9]. Em novembro de 2026 houve três capturas na Região Metropolitana do Recife: Candeias em 14/11 e 16/11 e Boa Viagem em 28/11. Segundo a Semas, a de Boa Viagem foi o primeiro registro em águas rasas na praia [N5, N6].

Erradicar a espécie é considerado inviável. A ferramenta de manejo disponível é a **captura por mergulhadores e pescadores**:
- a Lei estadual 18.447/2023 [BR8] e o Plano de Ação de PE [BR9] preveem a captura;
- a IN IBAMA 10/2026 [BR10] regulamenta os petrechos e exige o abate;
- a literatura mostra que a captura funciona localmente, mas depende de frequência, esforço e localização [C1, C5, C8, C11].

**A lacuna.** O esforço de captura é limitado: são poucos mergulhadores para uma costa longa. O gestor precisa decidir **quanto** capturar e **onde**.
- O único autômato celular publicado sobre a invasão do peixe-leão [D1, D2] reproduz a expansão, mas não modela a captura.
- Os modelos de captura [C1, C4] não são espaciais e supõem população fechada. As evidências de campo, porém, mostram recolonização rápida a partir de recifes vizinhos [C5, C11].

## 2. Por que o código é relevante e para que serve

Esta seção responde ao que o professor pede no comunicado: explicar por que o código é relevante e para que serve.

- **Para que serve:** o código é um laboratório pequeno e reproduzível. Com ele se pode comparar estratégias de captura numa costa idealizada antes de gastar mergulho no mar. Ele não substitui monitoramento nem dados de campo. O que ele faz é mostrar **que tipo de resposta** se deve esperar: se existe um limiar de esforço e se a localização do esforço importa.
- **Por que um autômato celular:** a invasão de recifes é um processo local. Um recife é colonizado a partir de recifes vizinhos ocupados [BR2, BR5, C5], e é exatamente isso que uma regra de vizinhança representa. Já um modelo de campo médio, como uma EDO logística, não tem frente de invasão e erra o limiar de extinção [D3, D4]. É a frente que se quer conter.
- **Por que é relevante agora:** a frente está chegando ao Recife (Itamaracá em 2023, a Região Metropolitana em 2026). O Plano de Ação de PE vale até 2029, e ainda não há regra sobre onde concentrar o esforço.
- **Ligação com a disciplina:** é um autômato celular 2D estocástico de três estados, com vizinhança de Moore e atualização síncrona. Ele se aproxima do processo de contato [D4, D5], cujo limiar crítico é um resultado clássico. O tema é inédito nas planilhas de 2024.2 a 2026.2.

## 3. Perguntas

**P1. Quanta captura detém a invasão?**
Com a captura espalhada uniformemente pela costa, existe uma taxa de captura crítica c\* acima da qual a frente para e a população se extingue? Como c\* depende da taxa de colonização p e do tempo de maturação τ?

**P2. Com o mesmo esforço total, vale mais espalhar ou concentrar?**
Com o mesmo esforço E por passo, o que protege melhor um ponto da costa, o "Recife" do modelo?
- (a) espalhar a captura por toda a costa; ou
- (b) concentrá-la numa faixa fixa de contenção antes desse ponto.
A comparação é feita para vários valores de E e de largura da faixa.

Nenhuma resposta será presumida. A teoria sugere a hipótese de que existe c\* [D4] e a de que a contenção na frente rende mais [D6, C8]. O modelo vai testar as duas.

## 4. Modelo (especificação conceitual)

| Elemento | Definição |
|---|---|
| Espaço | Grade 2D de L × W células. L é o comprimento ao longo da costa (padrão 200) e W a largura da faixa de recife (padrão 10). Cada célula é um trecho de recife |
| Bordas | Abertas: fora da grade não há recife. Não são periódicas, porque a costa não é um anel |
| Estados | 0 = recife livre; 1 = colonizado (jovem, não se reproduz); 2 = estabelecido (adulto, coloniza vizinhos). Uma idade acompanha os jovens |
| Vizinhança | Moore, com 8 vizinhos, como em [D2] |
| Colonização | Um recife livre com k vizinhos adultos vira jovem com probabilidade 1 − (1 − p)^k |
| Maturação | O jovem vira adulto τ passos depois da colonização (τ ≥ 1) |
| Captura | Cada célula ocupada, jovem ou adulta, numa célula manejada volta a livre com probabilidade c_i, a taxa de captura daquela célula |
| Ordem do passo | (1) captura sobre o estado atual; (2) colonização e maturação, calculadas em paralelo a partir do estado após a captura |
| Condição inicial | As 5 primeiras colunas ocupadas por adultos, a invasão chegando pelo norte, como em PE (Itamaracá, depois o Recife) |
| Alvo | A coluna x_R = 150 é o "Recife" do modelo |
| Esforço | E é o número esperado de células inspecionadas por passo, E = Σ c_i. Ele é gasto mesmo em célula vazia, porque mergulho custa tempo com ou sem peixe |
| Estratégia uniforme | c_i = E / (L·W) em todas as células |
| Estratégia faixa | c_i = E / (B·W) nas B colunas imediatamente antes de x_R, e 0 fora delas. Só são válidas as combinações com c_i ≤ 1 |
| Aleatoriedade | Gerador do NumPy com semente explícita. A mesma semente reproduz a mesma trajetória |

**Escala.** Opcional e não calibrada. O modelo de [D2] usa um ciclo de cerca de 2,5 meses em células de cerca de 100 km, e a frente avança 250–400 km/ano no Caribe [B7]. O artigo pode sugerir uma correspondência aproximada entre célula e km e entre passo e mês, sempre marcada como ilustrativa.

## 5. Experimentos e medidas

| ID | Experimento | Varredura | Réplicas |
|---|---|---|---|
| E1 | Captura uniforme (P1) | c de 0 a 1, em passos de 0,025 (ajustado na SPEC §11) | 20 sementes por ponto |
| E1s | Sensibilidade de c\* | p ∈ {0,3; 0,6} × τ ∈ {1; 3}, dentro de E1 | 20 sementes |
| E2 | Uniforme × faixa com o mesmo E (P2) | E de 10 a 800 × B ∈ {5, 20, 80}, mais a ocupação final (ajustado na SPEC §11) | 20 sementes por combinação |

**Medidas.**
- Posição da frente: a coluna mais distante com célula ocupada. A velocidade é a inclinação dessa posição na fase de regime.
- Fração da grade ocupada ao longo do tempo.
- Extinção, ou seja, nenhuma célula ocupada, e o passo em que ela ocorre.
- Probabilidade de a frente alcançar x_R até o passo T, e o tempo até isso acontecer.
- c\* estimado como o menor c em que a velocidade fica em 0 dentro do erro e mais de 50% das réplicas se extinguem. O critério final será fixado antes de rodar.

**Figuras previstas (máximo de 4, como recomendado para artigos curtos).**
- F1: instantâneos da grade sem captura, com captura uniforme e com faixa.
- F2: velocidade da frente e probabilidade de extinção em função de c, com c\* marcado, uma curva por (p, τ).
- F3: probabilidade de proteger x_R em função de E, uniforme contra faixa, com uma curva por B.
- F4 (opcional): a posição da frente ao longo do tempo para casos típicos.

## 6. Escopo

**Dentro:**
- Um único autômato 2D com as regras da seção 4.
- Os experimentos E1, E1s e E2.
- Testes de verificação.
- Figuras e CSVs gerados por um único comando.
- O artigo, o README e o registro dos prompts de IA.

**Fora, com o motivo:**

| Item fora do escopo | Motivo |
|---|---|
| Calibração com dados de PE | Não existem dados de densidade ou de captura no litoral continental (ver seção 9) |
| Mapa real da costa de PE, batimetria, correntes | Exigiria dados que não temos e aumentaria muito o código. Fica uma grade idealizada |
| Dispersão larval de longa distância e núcleo de cauda longa | A expansão no Brasil é atribuída a adultos avançando de recife em recife [BR2, BR5]. Fica como limitação [D8, D9] |
| Refúgio profundo sem captura e células-fonte externas | Seria um terceiro experimento. Fica como limitação, apoiada por [C7, C11] |
| Comportamento de esquiva, estrutura de tamanho, densidade dentro da célula | A célula é binária (ocupada ou não). As fontes também divergem entre si [C6, C9] |
| Faixa móvel que acompanha a frente, otimização da alocação | É uma pergunta diferente da P2 [D6, C12] |
| Interface gráfica, animação interativa, Streamlit | Sem firula: as figuras estáticas bastam |
| Dimensão fractal da frente (box-counting) | Não responde P1 nem P2 |
| Previsão para o litoral real | O modelo é qualitativo |

## 7. Requisitos técnicos

- **Linguagem:** Python 3, apenas com **NumPy** e **Matplotlib**, em versões fixadas em `requirements.txt`. Sem pandas, SciPy, notebooks ou frameworks.
- **Tamanho:** a ordem de grandeza é de 300 a 400 linhas no total, em quatro arquivos:

  | Arquivo | Função |
  |---|---|
  | `codigos/modelo.py` | Grade, regra de transição e captura; funções puras |
  | `codigos/experimentos.py` | E1, E1s e E2; grava CSVs e JSON de parâmetros em `codigos/resultados/` |
  | `codigos/figuras.py` | Lê os CSVs e gera F1 a F4 em PNG |
  | `codigos/verificacoes.py` | Testes exatos, com `assert` simples e sem framework |

- **Atualização** vetorizada no NumPy, sem laço por célula.
- **Reprodutibilidade:** um comando por etapa, com sementes fixas e parâmetros gravados junto dos resultados.
- **Tempo de execução:** todos os experimentos rodam em menos de 5 minutos num notebook comum.
- **Ambiente:** um ambiente virtual local (`.venv/`). Hoje o Python do sistema (3.14) não tem o Matplotlib.

## 8. Entregas exigidas pelo professor e critérios de pronto

Fonte: o comunicado de 2026.2 e o cabeçalho da planilha.

| # | Entrega | Critério de pronto |
|---|---|---|
| 1 | Artigo científico no modelo *Scientific Reports* | Em português, em Word (.docx) com a formatação de `Artigo - RecPat.docx`, e também em PDF. De 2 a 6 páginas. Título com até 20 palavras, sem trocadilho. Resumo de até 200 palavras, sem referências nem subtítulos. Seções Introdução, Resultados (com subtítulos), Discussão, Métodos, Referências no estilo Nature, Disponibilidade de dados e código, Contribuições e Conflito de interesses. No máximo 4 figuras ou tabelas, sem notas de rodapé |
| 2 | Explicar a relevância e a utilidade do código | Feito na Introdução e na Discussão, seguindo a seção 2 deste PRD |
| 3 | Código-fonte no GitHub | Repositório público, ou privado com acesso para o usuário `joabr`. O README explica a instalação e os três comandos (verificar, rodar e gerar figuras). Um clone limpo reproduz as figuras |
| 4 | Texto dos prompts de IA no GitHub | `PROMPTS.md` na raiz do repositório, com os prompts de Pedro em ordem. O artigo e o código não mencionam IA (decisão 5) |
| 5 | Link do GitHub no texto do artigo | O link aparece em Disponibilidade de dados e código |
| 6 | Link na planilha da turma | Pedro preenche a planilha |
| 7 | Prazo | Tudo publicado até 28/12/2026, às 23:59:59 |

**Critérios de pronto do código:**
- Todas as verificações passam:
  - p = 0: nada se espalha além das colunas iniciais;
  - c = 1 em todas as células: a população vai a zero num passo;
  - p = 1, c = 0: a frente avança exatamente 1 coluna a cada τ passos;
  - um recife livre sem vizinho adulto nunca é colonizado;
  - a mesma semente produz a mesma trajetória;
  - as duas estratégias gastam o mesmo E, e a faixa não captura fora dela.
- As figuras e os CSVs saem de um clone limpo, com os comandos do README.
- Todo número citado no artigo vem de um CSV gerado pelo código ou de uma referência de `referencias.md`.

## 9. Riscos e limitações

| Risco | Impacto | Mitigação |
|---|---|---|
| **Sem dados de PE para calibrar** p, τ, c e a escala | Os valores numéricos de c\* e de E não valem para o mar real | Apresentar só resultados **qualitativos e relativos**: existe um limiar? qual estratégia ganha e em que faixa de E? Testar a robustez com E1s. Escrever isso no resumo e na discussão |
| A conclusão de P2 depender dos parâmetros | Uma afirmação forte pode estar errada | Rodar E2 para cada combinação da sensibilidade antes de concluir e relatar onde o resultado se inverte, se isso acontecer |
| Célula binária sem densidade | Não representa o retorno decrescente em densidade baixa [C11] nem a recolonização parcial | Declarar como limitação. A recolonização pelos vizinhos, o mecanismo central [C5], está no modelo |
| Sem dispersão longa nem refúgio profundo | O modelo tende a subestimar a velocidade [D8] e a superestimar a eficácia da captura [C7, C11] | Declarar como limitação. O resultado é um limite otimista para a captura |
| c\* em grade finita | O efeito de tamanho desloca o limiar | Usar L longo, relatar c\* com intervalo e não comparar o valor com o limiar teórico da rede infinita, apenas a sua existência [D4] |
| Formato e páginas | Passar de 6 páginas ou fugir do modelo pedido | Gerar o .docx com a formatação do RecPat e a estrutura da *Scientific Reports* (SPEC §9) e conferir as páginas no PDF antes de publicar |
| Prazo (23 dias) e período de festas | Atraso | Ver o cronograma na seção 10. O código é pequeno de propósito |
| Prompts desatualizados | Descumprir o pedido do professor | Manter `PROMPTS.md` atualizado a cada etapa |

## 10. Cronograma proposto

| Até | Marco |
|---|---|
| 07/12 | PRD aprovado |
| 10/12 | `modelo.py` e `verificacoes.py` passando |
| 13/12 | E1, E1s e E2 rodados; figuras em rascunho |
| 19/12 | Primeira versão completa do artigo |
| 23/12 | Revisão de Pedro; README e PROMPTS finais |
| 26/12 | Repositório público no GitHub e link no artigo; planilha preenchida |
| 28/12 | Prazo final, com dois dias de folga |

## 11. Decisões (aprovadas em 05/12/2026)

1. **Idioma do artigo:** português.
2. **Ferramenta do artigo:** Word (.docx) com a formatação visual de `Artigo - RecPat.docx`, e também em PDF.
3. **Parâmetros padrão** (L = 200, W = 10, x_R = 150, p = 0,3, τ = 3, T = 1.000 passos): podem ser ajustados depois de um teste rápido, mantendo as perguntas.
4. **Repositório no GitHub:** `urfpe-celular-automata`, público, na conta de Pedro, publicado só quando Pedro mandar.
5. **IA:** `PROMPTS.md` com os prompts de Pedro, sem nenhuma menção a IA no artigo nem no código.
