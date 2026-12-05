# SPEC: especificação técnica do autômato do peixe-leão

**Status:** rascunho para aprovação, em 05/12/2026. Nenhum código será escrito antes da aprovação.
**Base:** [`PRD.md`](PRD.md), aprovado em 05/12/2026 com as decisões da seção 0. Os códigos entre colchetes apontam para [`referencias.md`](referencias.md).
**Precedência:** quando esta SPEC detalhar ou ajustar o PRD, vale a SPEC. Os ajustes estão listados na seção 11.

---

## 0. Decisões aprovadas (PRD §11)

| # | Decisão |
|---|---|
| 1 | Artigo em português |
| 2 | Artigo em Word (.docx), com a formatação visual de `Artigo - RecPat.docx` (seção 9), e também em PDF |
| 3 | Parâmetros padrão do PRD, ajustáveis depois de um teste rápido (seção 10) |
| 4 | Repositório `urfpe-celular-automata`, público, na conta de Pedro, publicado só quando Pedro mandar |
| 5 | `PROMPTS.md` na raiz do repositório com os prompts de Pedro. O artigo e o código não mencionam IA |

## 1. Notação e parâmetros

| Símbolo | Nome no código | Padrão | Significado |
|---|---|---|---|
| L | `L` | 200 | Número de colunas, ao longo da costa |
| W | `W` | 10 | Número de linhas, a largura da faixa de recife |
| p | `p` | 0,3 | Probabilidade de colonização por vizinho adulto, por passo |
| τ | `tau` | 3 | Passos de jovem até virar adulto (τ ≥ 1) |
| x₀ | `x_inicial` | 5 | Número de colunas ocupadas por adultos no início (colunas 0 a 4) |
| x_R | `x_recife` | 150 | Coluna que representa o "Recife" |
| T | `T` | 1000 | Número máximo de passos |
| R | `R` | 20 | Número de réplicas simuladas juntas (num lote) |
| c_{y,x} | `taxa[y, x]` | — | Probabilidade de captura, por passo, de uma célula ocupada |
| E | `E` | — | Esforço total por passo: E = Σ c_{y,x}, medido em "células inspecionadas por passo" |
| B | `B` | — | Largura da faixa de contenção, em colunas |

As coordenadas são y (linha), de 0 a W−1, e x (coluna), de 0 a L−1. A invasão entra pela coluna 0, que é o norte, e segue em direção a x_R.

## 2. Estado e estruturas de dados

**Estado de uma célula: a idade a.** a ∈ {0, 1, …, τ}:
- a = 0: recife livre (estado 0 do PRD);
- 1 ≤ a < τ: colonizado, jovem (estado 1);
- a = τ: estabelecido, adulto (estado 2).

A idade para de crescer em τ, então o conjunto de estados é finito, com τ + 1 valores: é um autômato celular clássico. Os três estados do PRD saem da idade por `classes(idade, tau)`. Com τ = 1, o colonizado vira adulto no mesmo passo e não existe estado jovem.

| Estrutura | Tipo e forma | Conteúdo |
|---|---|---|
| `idade` | `np.ndarray`, `int8`, forma (R, W, L) | Idade de cada célula em cada réplica. O eixo 0 são réplicas independentes que evoluem juntas |
| `taxa` | `np.ndarray`, `float64`, forma (W, L) | c_{y,x}. É igual para todas as réplicas e fixa durante a simulação |
| `rng` | `np.random.Generator` (PCG64) | Criado com `np.random.default_rng(semente)`. É a única fonte de aleatoriedade |
| `Parametros` | `@dataclass(frozen=True)` | L, W, p, tau, x_inicial, x_recife, T |
| `Trajetoria` | `@dataclass` | Séries registradas: `frente` com forma (R, T+1) e tipo `int16`; `ocupacao` com forma (R, T+1) e tipo `float32`; `passos`, `int`, o número de passos executados; `idade_final` com forma (R, W, L); `instantaneos`, um `dict[int, ndarray]` de passo t para `idade` com forma (R, W, L), só nos passos pedidos |

**Medidas instantâneas, por réplica:**
- `frente(idade)` é a maior coluna x que tem alguma célula ocupada (a > 0), ou −1 se a réplica está extinta.
- `ocupacao(idade)` é a fração das W·L células com a > 0.

## 3. Regra de transição exata

Dado o estado no passo t, `idade_t`, o passo t → t+1 é feito em duas fases, nesta ordem, para todas as células e réplicas ao mesmo tempo:

**Fase 1, captura.** Sorteia U₁ ~ Uniforme[0,1), com forma (R, W, L).

$$
\hat a_{y,x} = \begin{cases} 0 & \text{se } a_{y,x} > 0 \text{ e } U_{1,y,x} < c_{y,x} \\ a_{y,x} & \text{caso contrário} \end{cases}
$$

**Fase 2, colonização e maturação, calculada a partir de â:**
1. Adultos: D_{y,x} = 1 se â_{y,x} = τ, e 0 caso contrário.
2. Vizinhos adultos (Moore, 8 vizinhos, bordas abertas):

   $$k_{y,x} = \sum_{(dy,dx) \in \{-1,0,1\}^2 \setminus (0,0)} D_{y+dy,\,x+dx}$$

   Posições fora da grade contam como 0. Na implementação, D recebe uma moldura de zeros (`np.pad`) nos dois últimos eixos, e as 8 fatias deslocadas são somadas.
3. Probabilidade de colonização: π(k) = 1 − (1 − p)^k. Os nove valores π(0), …, π(8) são pré-calculados numa tabela. π(0) = 0 para qualquer p, inclusive p = 1.
4. Sorteia U₂ ~ Uniforme[0,1), com forma (R, W, L).
5. Novo estado:

$$
a'_{y,x} = \begin{cases} \min(\hat a_{y,x} + 1,\ \tau) & \text{se } \hat a_{y,x} > 0 \quad \text{(envelhece)} \\ 1 & \text{se } \hat a_{y,x} = 0 \text{ e } U_{2,y,x} < \pi(k_{y,x}) \quad \text{(colonizada)} \\ 0 & \text{caso contrário} \end{cases}
$$

**Propriedades da regra:**
- **Atualização síncrona:** a vizinhança é calculada inteira a partir de â antes de qualquer escrita.
- **Captura antes da colonização:** um peixe capturado no passo não coloniza no mesmo passo.
- **Consumo de números aleatórios:** U₁ e U₂ são sorteados em todo passo, inteiros, mesmo quando c = 0 ou p = 0. Assim o consumo do gerador não depende dos parâmetros.
- **Maturação:** uma célula colonizada na transição t → t+1 tem a = 1 em t+1, vira adulta em t+τ e coloniza vizinhos a partir da transição t+τ → t+τ+1. Com p = 1 e c = 0, a frente avança exatamente uma coluna a cada τ passos (verificação V3).
- **Retorno ao livre:** uma célula só volta a 0 pela captura. Não há morte natural, porque o objetivo é isolar o efeito da captura. Isso fica declarado no artigo como limitação.

**Condição inicial.** `idade[:, :, 0:x_inicial] = tau` (adultos) e 0 no resto.

**Parada antecipada.** Extinção é um estado absorvente: se todas as R réplicas estão extintas, as séries restantes são preenchidas com o último valor (frente = −1, ocupação = 0) e o laço para. Esse preenchimento é exato.
- Em E1 (`parar_decidido=True`) também se para quando toda réplica já está extinta ou já tem frente = L−1. O desfecho de E1 fica decidido nesse ponto (seção 6). As séries restantes também são preenchidas com o último valor, mas esse preenchimento não é exato para a ocupação. Por isso, em E1, a ocupação final é a do último passo simulado (`passos`) e não entra nas conclusões.
- Em E2 não se usa essa segunda regra, porque a ocupação no passo T importa.

## 4. Esforço e estratégias de captura

| Estratégia | `taxa[y, x]` | Validade |
|---|---|---|
| Sem captura | 0 em toda a grade | — |
| Uniforme | E / (W·L) em toda a grade | 0 ≤ E ≤ W·L |
| Faixa (B) | E / (W·B) nas colunas x_R − B ≤ x < x_R, e 0 no resto | E ≤ W·B, e x_R − B ≥ x_inicial (a faixa não cobre a área inicial) |

Nos dois casos Σ taxa = E. Combinações inválidas levantam `ValueError` e não são simuladas.

O esforço é gasto ao inspecionar a célula, esteja ela ocupada ou vazia. É isso que torna justa a comparação entre as estratégias.

## 5. Arquivos e assinaturas

Todos os arquivos ficam em `codigos/`. Só a biblioteca padrão, o NumPy e o Matplotlib são usados. Os nomes em português são sem acento, com docstrings curtas e sem menção a IA.

### 5.1 `modelo.py`: regra, estado e medidas, sem entrada nem saída de arquivos

```text
@dataclass(frozen=True)
class Parametros:
    L: int = 200; W: int = 10; p: float = 0.3; tau: int = 3
    x_inicial: int = 5; x_recife: int = 150; T: int = 1000

@dataclass
class Trajetoria:
    frente: np.ndarray        # (R, T+1) int16
    ocupacao: np.ndarray      # (R, T+1) float32
    passos: int
    idade_final: np.ndarray   # (R, W, L) int8
    instantaneos: dict[int, np.ndarray]

def estado_inicial(par: Parametros, R: int) -> np.ndarray
def taxa_sem_captura(par: Parametros) -> np.ndarray
def taxa_uniforme(par: Parametros, E: float) -> np.ndarray
def taxa_faixa(par: Parametros, E: float, B: int) -> np.ndarray          # ValueError se inválida
def classes(idade: np.ndarray, tau: int) -> np.ndarray                    # 0 livre, 1 jovem, 2 adulto
def vizinhos_adultos(idade: np.ndarray, tau: int) -> np.ndarray          # k, int8, (R, W, L)
def passo(idade: np.ndarray, taxa: np.ndarray, par: Parametros,
          rng: np.random.Generator) -> np.ndarray                         # devolve um array novo
def frente(idade: np.ndarray) -> np.ndarray                               # (R,) int16; -1 se extinta
def ocupacao(idade: np.ndarray) -> np.ndarray                             # (R,) float32
def simular(par: Parametros, taxa: np.ndarray, R: int, semente: int, *,
            parar_decidido: bool = False,
            instantes: tuple[int, ...] = ()) -> Trajetoria
```

- `passo` não altera a entrada.
- `simular` registra `frente` e `ocupacao` em t = 0, …, T. Também aplica a parada antecipada da seção 3; `parar_decidido=True` liga a regra de E1.

### 5.2 `experimentos.py`: roda os experimentos e grava os resultados

```text
COMBINACOES = [(0.3, 1), (0.3, 3), (0.6, 1), (0.6, 3)]      # (p, tau)
GRADE_C     = [0.000, 0.025, ..., 1.000]                   # 41 valores
GRADE_E     = [10, 25, 50, 100, 200, 400, 600, 800, 1200, 1600]   # células por passo
LARGURAS_B  = [5, 20, 80]
SEMENTE_BASE = 2026

def configuracao(rapido: bool) -> dict                       # R, grades, T (E0, E2), T_e1 e pasta de saída
def estrategias_e0(par: Parametros) -> list[tuple[str, np.ndarray, int]]   # (nome, taxa, semente)
def primeiro(mascara: np.ndarray) -> np.ndarray              # primeiro t True por réplica, ou -1
def avanco_maximo(frente: np.ndarray) -> np.ndarray          # M(t) = max_{s<=t} frente(s), (R, T+1)
def velocidade(frente: np.ndarray, L: int, t0: int = 100) -> np.ndarray   # (R,), seção 6
def desfecho_e1(frente: np.ndarray, L: int) -> tuple[np.ndarray, np.ndarray]   # desfecho e passo_fim
def estimar_c_estrela(c: list[float], f: list[float]) -> tuple[float, float, float]
def gravar_csv(caminho: Path, cabecalho: str, linhas: list[tuple]) -> None
def executar_e0(cfg: dict) -> None                           # instantâneos (F1) e frente (F4)
def executar_e1(cfg: dict) -> None                           # E1 e sensibilidade (P1), T = T_e1 = 2000
def executar_e2(cfg: dict) -> None                           # uniforme × faixa (P2), T = 1000
def main(argv: list[str] | None = None) -> int               # CLI
```

- **Sementes.** Cada ponto da varredura recebe `semente = SEMENTE_BASE * 100_000 + i`. O índice i é a posição do ponto na ordem fixa do laço: E0, depois E1 e por fim E2. A semente fica registrada no CSV, e as R réplicas do ponto compartilham o lote.
- **Linha de comando:** `python codigos/experimentos.py [--rapido]`. O `--rapido` usa R = 4, a grade de c de 0 a 1 em passos de 0,1, E ∈ {25, 200} e T = 300, para testes de fumaça. Os resultados vão para `codigos/resultados/`, ou `codigos/resultados_rapido/` com `--rapido`, que fica no `.gitignore`.

### 5.3 `figuras.py`: lê os CSVs e o NPZ e gera as figuras, sem simular nada

```text
def figura_instantaneos(info: dict, entrada: Path, saida: Path) -> None   # F1
def figura_captura_uniforme(info: dict, entrada: Path, saida: Path) -> None   # F2
def figura_estrategias(info: dict, entrada: Path, saida: Path) -> None    # F3
def figura_frente_tempo(info: dict, entrada: Path, saida: Path) -> None   # F4
def main() -> int    # python codigos/figuras.py [pasta]; info = parametros.json
```

- Usa o backend `Agg` e grava PNG a 300 dpi em `codigos/resultados/figuras/`.
- Os rótulos das figuras são em português.
- A paleta distingue as séries também por marcador, para continuar legível em preto e branco.

### 5.4 `verificacoes.py`: testes da seção 7

```text
def v1_sem_colonizacao() -> None
...
def v10_probabilidade_colonizacao() -> None
def main() -> int     # roda todas, imprime "OK Vn ..." e devolve 1 se alguma falhar
```

- Testes com `assert` simples, sem framework.
- Linha de comando: `python codigos/verificacoes.py`.

### 5.5 Outros arquivos

| Arquivo | Conteúdo |
|---|---|
| `codigos/requirements.txt` | Versões fixadas de `numpy` e `matplotlib` |
| `README.md` (raiz) | O que é o projeto, como instalar (`py -3.12 -m venv .venv`, `pip install -r codigos/requirements.txt`), os três comandos e o mapa dos arquivos |
| `PROMPTS.md` (raiz) | Os prompts de Pedro, em ordem e com data, transcritos sem edição |
| `artigos/artigo.md` | Texto-fonte do artigo (seção 9) |
| `artigos/gerar_artigo.py` | Monta `artigo.docx` a partir de `artigo.md` e das figuras (seção 9) |
| `artigos/requirements.txt` | `python-docx`. É uma dependência só do artigo, separada da simulação |

O ambiente da simulação usa o Python 3.12, que já está instalado. O 3.14 é recente demais para ter certeza de que existem wheels de NumPy e Matplotlib.

## 6. Medidas, critério de c\* e experimentos

### 6.1 Medidas por réplica

| Medida | Definição |
|---|---|
| Avanço máximo M(t) | max_{s ≤ t} frente(s). Nunca diminui, mesmo depois da extinção |
| Velocidade v | (M(t₁) − M(t₀)) / (t₁ − t₀), com t₀ = 100 e t₁ = o primeiro t em que M(t) = L − 1, ou o último passo simulado. Unidade: colunas por passo. O t₀ descarta o transiente inicial: como v ≤ 1, a frente não chega ao fim antes de t = L − x₀ = 195 > t₀ |
| Desfecho E1 | `contida` se a réplica se extingue antes de M atingir L−1; `invadiu` se M(t) = L−1 em algum t ≤ T; `indefinida` se nenhum dos dois ocorre até T |
| Passo de chegada ao Recife | O primeiro t com frente(t) ≥ x_R, ou −1 se não houver até T |
| Ocupação final | ocupacao(T) |

### 6.2 Critério para estimar c\* (P1)

Para cada combinação (p, τ), com a grade de c da seção 5.2:
1. Calcula f(c), a fração de réplicas com desfecho `contida`.
2. **c\* é o ponto em que f cruza 0,5**, por interpolação linear entre os dois pontos vizinhos da grade, c_i < c_{i+1}, com f(c_i) < 0,5 ≤ f(c_{i+1}). Usa-se o primeiro cruzamento.
3. O intervalo relatado é [c_i, c_{i+1}].
4. Se f nunca chega a 0,5 na grade, c\* é registrado como "> 1" e o fato vai para o artigo.
5. **Controle de qualidade:**
   - a fração de `indefinida` no intervalo de c\* precisa ser ≤ 0,25. Se passar disso, T é pequeno demais e aumenta para 2000 antes de concluir;
   - a velocidade média em c\* precisa ser menor que 10% da velocidade em c = 0. É só uma checagem de coerência, não entra no critério.

O valor de c\* não é comparado numericamente com o limiar teórico do processo de contato [D4]. O artigo cita a teoria apenas para a existência do limiar.

### 6.3 Experimentos

| ID | Pergunta | Varredura | Réplicas | Saída |
|---|---|---|---|---|
| E0 | Ilustração (F1, F4) | p = 0,3, τ = 3, três taxas: sem captura; uniforme com E = 200; faixa com B = 20 e E = 200. `instantes = (0, 150, 300, 600)` | R = 1 para os instantâneos e R = 20 para F4 | `e0_instantaneos.npz`, `e0_frente.csv` |
| E1 | P1 | `COMBINACOES` × `GRADE_C`, captura uniforme, com `parar_decidido=True` | 20 | `e1_replicas.csv`, `e1_resumo.csv`, `e1_c_estrela.csv` |
| E2 | P2 | `COMBINACOES` × `GRADE_E` × {uniforme, faixa com B ∈ `LARGURAS_B`}, só as combinações válidas | 20 | `e2_replicas.csv`, `e2_resumo.csv` |

Em E2, a faixa com B = 5 vale para E ≤ 50, com B = 20 para E ≤ 200 e com B = 80 para E ≤ 800. Acima de 800 só roda a captura uniforme. Ela vai de c = 0,005 a 0,8. No total são 100 pontos de E2 e 164 de E1.

**Ajustes aprovados depois do teste rápido (05/12/2026):**
- E1 usa T = 10.000. A regra da §6.2 foi acionada: logo abaixo de c\*, 100% das réplicas ficaram indefinidas com T = 1000 e até 62% com T = 2000. Com T = 10.000, no máximo 2,5% ficam indefinidas e c\* não muda.
- `GRADE_E` ganhou 600, 1200 e 1600, para a curva da captura uniforme alcançar c\* em todas as combinações.

## 7. Formato dos arquivos de resultado

Todos ficam em `codigos/resultados/`. Os CSVs usam UTF-8, vírgula como separador, ponto decimal e uma linha de cabeçalho. Os floats têm 6 casas, e os valores ausentes ficam vazios.

**`e0_frente.csv`**: uma linha por (estratégia, réplica, t).

| Coluna | Tipo | Conteúdo |
|---|---|---|
| estrategia | str | `sem_captura`, `uniforme` ou `faixa` |
| replica | int | 0 a R−1 |
| t | int | 0 a T |
| frente | int | −1 a L−1 |
| ocupacao | float | 0 a 1 |

**`e0_instantaneos.npz`**: as chaves são `"{estrategia}_t{t}"` e cada valor é um array (W, L) `int8` com as classes 0, 1 e 2.

**`e1_replicas.csv`**: uma linha por (p, τ, c, réplica).

| Coluna | Tipo | Conteúdo |
|---|---|---|
| p, tau, c | float, int, float | Parâmetros do ponto |
| replica, semente | int, int | Índice da réplica e semente do lote |
| desfecho | str | `contida`, `invadiu` ou `indefinida` |
| velocidade | float | Colunas por passo |
| avanco_max | int | M no último passo |
| passo_fim | int | Passo de extinção ou de chegada a L−1; vazio se indefinida |
| ocupacao_final | float | Ocupação no último passo simulado |

**`e1_resumo.csv`**: uma linha por (p, τ, c), com as colunas `p, tau, c, n, frac_contida, frac_invadiu, frac_indefinida, vel_media, vel_dp`.

**`e1_c_estrela.csv`**: uma linha por (p, τ), com as colunas `p, tau, c_estrela, c_inf, c_sup, frac_indefinida_no_intervalo`. Quando f não cruza 0,5, `c_estrela` fica vazio.

**`e2_replicas.csv`**: uma linha por (p, τ, E, estratégia, B, réplica).

| Coluna | Tipo | Conteúdo |
|---|---|---|
| p, tau, E | float, int, float | Parâmetros |
| estrategia | str | `uniforme` ou `faixa` |
| B | int | Largura da faixa; 0 na uniforme |
| c_celula | float | Taxa por célula manejada |
| replica, semente | int, int | Índice da réplica e semente do lote |
| chegou_recife | int | 1 se frente ≥ x_R em algum t ≤ T, e 0 caso contrário |
| passo_recife | int | O primeiro t com frente ≥ x_R; vazio se não chegou |
| ocupacao_final | float | ocupacao(T) |
| extinta | int | 1 se extinta em T |

**`e2_resumo.csv`**: uma linha por (p, τ, E, estratégia, B), com as colunas `p, tau, E, estrategia, B, n, prob_protecao, passo_recife_mediano, ocupacao_final_media, ocupacao_final_dp, frac_extinta`.
- `prob_protecao` = 1 − a média de `chegou_recife`.
- A mediana considera só as réplicas que chegaram; fica vazia se nenhuma chegou.

**`parametros.json`**: o conteúdo de `Parametros`, as grades, `SEMENTE_BASE`, as versões do Python, do NumPy e do Matplotlib, a data e hora e a duração de cada experimento.

**Figuras** (`codigos/resultados/figuras/`):
- `F1_instantaneos.png`: 3 estratégias (linhas) × 2 instantes, t = 300 e t = 600 (colunas), com as classes em 3 cores e a coluna x_R marcada. Todas as figuras têm 8 polegadas de largura e letras de 11 a 12 pt, para ficarem com cerca de 8 pt impressas a 15 cm. Não há título dentro das figuras: ele fica só na legenda do artigo.
- `F2_captura_uniforme.png`: dois painéis lado a lado. À esquerda, a velocidade média ± dp em função de c; à direita, frac_contida em função de c. Uma curva por (p, τ), com c\* marcado. O formato lado a lado cabe na largura da página do artigo.
- `F3_estrategias.png`: dois painéis. prob_protecao em função de E e ocupacao_final_media em função de E, com o eixo de E em escala log. As curvas são a uniforme e as faixas B = 5, 20 e 80, com p = 0,3 e τ = 3. As outras combinações vão para um painel pequeno ou para o texto, caso o resultado mude.
- `F4_frente_tempo.png`: frente(t) média ± dp nas três estratégias de E0.

## 8. Verificações (critério de pronto do código)

Todas rodam com `python codigos/verificacoes.py` em menos de 30 s. Salvo indicação, usam L = 40, W = 6, T = 60 e x_R = 30.

| ID | Montagem | Resultado esperado (exato, salvo em V10) |
|---|---|---|
| V1 | p = 0, c = 0, τ = 3, R = 3 | frente(t) = x_inicial − 1 = 4 em todo t ≤ T; nenhuma célula com x ≥ 5 é ocupada |
| V2 | p = 0,3, τ = 3, taxa uniforme com c = 1 (E = W·L), R = 3 | Depois de 1 passo, a ocupação é 0 e a frente é −1 em todas as réplicas, e `passos` = 1 (parada por extinção) |
| V3 | p = 1, c = 0, τ ∈ {1, 2, 3}, R = 2 | frente(t) = min(4 + ⌈t/τ⌉, L−1) em todo t ≤ T; toda coluna x ≤ frente(t) está totalmente ocupada |
| V4 | p = 1, c = 0, τ = 3; um único bloco de jovens (a = 1) no meio da grade e nenhum adulto | Depois de 1 passo não surge nenhuma célula nova: as ocupadas são as mesmas, e as idades valem 2 |
| V5 | p = 0,3, τ = 3, sem captura, R = 4, duas vezes com a semente 7 e uma com a semente 8 | Mesma semente: `frente`, `ocupacao` e `idade_final` idênticos (`array_equal`). Semente diferente: `idade_final` diferente |
| V6 | Padrão (L = 200, W = 10, x_R = 150): `taxa_uniforme(E)` e `taxa_faixa(E, B)` para E ∈ {10, 50, 200} e B ∈ {5, 20, 80}, onde válidas | Σ taxa = E (`isclose`, rtol = 1e−12); a faixa é > 0 só nas colunas [x_R − B, x_R); `taxa_faixa(60, 5)` levanta `ValueError` (60 > 50); `taxa_faixa(10, 150)` também levanta (cobre a área inicial) |
| V7 | Grade toda adulta (a = τ), p = 0, faixa com B = 10 e c = 1 (E = W·B), R = 2 | Depois de 1 passo, as colunas [x_R − 10, x_R) estão livres e todas as outras continuam ocupadas (com a = τ) |
| V8 | p = 1, c = 0, τ = 2, faixa com B = 5 e c = 1 (E = W·B) | frente(t) ≤ x_R − 5 em todo t ≤ T, porque a faixa com c = 1 é uma barreira perfeita; nenhuma célula com x ≥ x_R é ocupada |
| V9 | p = 0,3, τ = 3, uniforme com c = 0,1, R = 4 | Em todo passo, a idade fica em {0, …, τ} e a forma e o tipo (`int8`) não mudam |
| V10 | Uma célula livre cercada por exatamente k adultos, k ∈ {1, 3, 8}, p = 0,3, c = 0, R = 20.000 (lote), 1 passo | A frequência de colonização da célula central fica a menos de 4 erros-padrão de π(k) = 1 − 0,7^k (0,3; 0,657; 0,9424). É a única verificação estatística; a semente é fixa, então o resultado é determinístico |

**Pronto do código:**
- V1 a V10 passam.
- `experimentos.py --rapido` termina sem erro em menos de 30 s.
- O `experimentos.py` completo termina em menos de 5 min (seção 10).
- `figuras.py` gera F1 a F4 a partir dos CSVs.
- Um clone limpo reproduz tudo com os comandos do README.

## 9. Artigo: texto, formatação e geração

### 9.1 Conteúdo e limites (*Scientific Reports*)

- Em português, com 2 a 6 páginas contando a capa.
- Título com até 20 palavras, sem trocadilho.
- Resumo de até 200 palavras, sem referências nem subtítulos, e até 6 palavras-chave.
- Seções numeradas na ordem da revista:
  1. Introdução;
  2. Resultados, com subtítulos para P1 e P2;
  3. Discussão, sem subtítulos e com as limitações;
  4. Métodos: o modelo da seção 3, as estratégias, as medidas e a reprodutibilidade.
- Depois das seções vêm "Disponibilidade de dados e código" (com o link do GitHub), "Contribuições do autor" e "Conflito de interesses", em parágrafos com título em negrito na mesma linha, e por fim "Referências".
- As referências seguem o estilo Nature: numéricas, entre colchetes e na ordem de citação. Com seis ou mais autores, entra só o primeiro, seguido de "et al.". A revista vai em itálico, o volume em negrito e o DOI fica no fim.
- No máximo 4 figuras, sem notas de rodapé.
- Nenhuma menção a IA.
- Todo número do texto vem de um CSV de `codigos/resultados/` ou de `referencias.md`.

### 9.2 Formatação visual copiada de `Artigo - RecPat.docx`

Medidas extraídas do XML do arquivo em 05/12/2026. O arquivo serve só de modelo; nenhum conteúdo é copiado.

| Elemento | Formatação |
|---|---|
| Página | A4 (11906 × 16838 twips), retrato; margens de 2,5 cm em cima e embaixo e de 3,0 cm nas laterais; número de página no rodapé |
| Capa (início da pág. 1) | Linhas centralizadas em Times New Roman 14, negrito, com espaçamento simples: "Universidade Federal Rural de Pernambuco", "Departamento de Estatística e Informática", "Bacharelado em Sistemas de Informação". Depois, o título em MAIÚSCULAS, Times 16, negrito, centralizado; o autor em Times 16, centralizado; "Recife" em Times 14 negrito; a data em "12/2026" |
| "Resumo" | Times 26, negrito. O texto em Times 12, justificado, espaçamento de 1,15 e 6 pt depois. "Palavras-chave:" em negrito |
| Título de seção (nível 1) | Times, negrito, 20 pt, numerado ("1 Introdução") |
| Subtítulo (nível 2) | Times, negrito, 18 pt ("2.1 …") |
| Corpo | Times New Roman 12, justificado, espaçamento de 1,15, 0 pt antes e 6 pt depois. É o espaçamento do Resumo do RecPat; com o de 12 pt antes e depois o PDF chegava a 8 páginas |
| Figuras | PNG centralizado, com 13 a 15 cm de largura. Legenda logo abaixo: "Figura N." em negrito e o texto em Times 10, justificado |
| Referências | Título de nível 1, sem número; entradas em Times 10, espaçamento simples, numeradas [1], [2], … (Times 12 não cabia em 6 páginas) |

A capa do RecPat ocupa uma página inteira por causa de vários parágrafos vazios. Aqui ela fica compacta, sem esses parágrafos, para caber no limite de 6 páginas. Essa diferença, o espaçamento do corpo e o tamanho das referências (tabela acima) são os únicos desvios em relação ao modelo.

### 9.3 Geração

- **Texto-fonte:** `artigos/artigo.md`, num subconjunto simples de Markdown: `#` e `##`, parágrafos, `**negrito**`, `*itálico*`, `![legenda](caminho)` e citações `[n]`. Equações vão em linha, em texto (por exemplo "π(k) = 1 − (1 − p)^k"), sem editor de equações.
- **Montagem:** `python artigos/gerar_artigo.py` usa o `python-docx` para criar `artigos/artigo.docx`, aplicando a tabela 9.2 por formatação direta. Ele não lê nem altera o arquivo RecPat.
- **PDF:** precisa de conversor. Não há Word nem LibreOffice instalados nesta máquina (verificado em 05/12/2026). Ver a decisão pendente na seção 12.

## 10. Desempenho e teste rápido de parâmetros

- **Meta:** o `experimentos.py` completo em menos de 5 min. O custo estimado é de cerca de 250 pontos × até 1.000 passos × um lote de 20 × 2.000 células, com parada antecipada.
- **Teste rápido**, depois que V1 a V10 passarem e antes dos experimentos completos: rodar E0 e uma linha de E1 com a grade grossa. Ajustes possíveis, todos registrados em `parametros.json` e na seção 11:
  - aumentar T, se a frente com c = 0 não chegar a L−1 em τ = 3;
  - estender ou refinar a grade de c, se c\* cair fora de [0, 1] ou se o cruzamento ficar entre dois pontos muito distantes;
  - redistribuir `GRADE_E`, se E2 não mostrar a transição em nenhuma estratégia.
- As perguntas, a regra e as medidas não mudam.

## 11. Ajustes em relação ao PRD

| PRD | SPEC | Motivo |
|---|---|---|
| Estados 0, 1 e 2 | Estado = idade a ∈ {0..τ}, de onde se derivam as três classes | A maturação em τ passos exige saber há quanto tempo a célula foi colonizada. Com a idade limitada a τ, o autômato continua com estados finitos |
| E1: c de 0 a 0,5 | c de 0 a 1, em passos de 0,025 | Com p = 0,6 e τ = 1, c\* pode passar de 0,5 |
| E1s separado | Incluído em E1 pelas `COMBINACOES` | Os mesmos runs; um experimento a menos |
| E2: B ∈ {5, 10, 20} | B ∈ {5, 20, 80} e E de 10 a 800 | Com B ≤ 20, a faixa só aceita E ≤ 200 e a comparação nunca chegaria aos esforços em que a captura uniforme começa a agir |
| Medida de P2 | Também a ocupação final da costa | Sem ela, a faixa venceria por construção. A ocupação mostra o custo da faixa: o norte fica todo ocupado |
| Ferramenta do artigo: LaTeX no Overleaf | Word, com a formatação do RecPat, e PDF | Decisão 2 aprovada |
| Uso de IA declarado em Métodos | Sem menção a IA no artigo nem no código; `PROMPTS.md` no repositório | Decisão 5 aprovada |

## 12. Complementos aprovados com a SPEC (05/12/2026)

### 12.1 PDF

O LibreOffice é instalado com `winget install TheDocumentFoundation.LibreOffice`. O `gerar_artigo.py` gera o `artigo.docx` e depois converte com `soffice --headless --convert-to pdf --outdir artigos artigos/artigo.docx`. A contagem de páginas do critério de 2 a 6 é feita **no PDF**: o script lê o número de páginas e falha se ele ficar fora de [2, 6].

### 12.2 Visualização: `codigos/visualizar.py`

```text
def main() -> int
```

- **Comando:** `python codigos/visualizar.py`. Gera um único arquivo, `codigos/resultados/visualizacao.html`.
- **O que simula:** as três estratégias do E0 (sem captura, uniforme com E = 200, faixa com B = 20 e E = 200), com p = 0,3, τ = 3, R = 1 e as sementes de E0. Usa `modelo.simular` com todos os passos em `instantes`, ou, se a simulação parar antes de T por extinção, os passos até a parada.
- **Arquivo HTML:**
  - estático, autocontido, abre direto no navegador (`file://`), sem servidor, sem internet e sem framework;
  - só HTML, CSS e JavaScript simples dentro do arquivo.
- **Dados:** as classes (0, 1, 2) de cada passo, empacotadas em 2 bits por célula e codificadas em base64 num `<script>`. O arquivo deve ficar com menos de 5 MB.
- **Tela:**
  - três grades `<canvas>` empilhadas, uma por estratégia, com as colunas alinhadas e o nome da estratégia e o E em cada uma. A grade de 200 × 10 lado a lado ficaria fina demais para ler. Cada célula é desenhada com 4 × 12 px;
  - um controle deslizante do passo, de 0 a T, e um botão play/pause;
  - um seletor de velocidade (1×, 4×, 16× passos por quadro);
  - o passo atual e, para cada estratégia, a frente e a ocupação naquele passo;
  - uma legenda das cores.
- **Marcações:** a faixa de contenção destacada na grade da estratégia faixa, e a coluna x_R marcada nas três.

### 12.3 Paleta de cores (figuras e HTML)

As cores são definidas uma vez só, em `figuras.PALETA`. O `visualizar.py` importa essa constante, então figuras e HTML usam exatamente as mesmas. Nada de preto para célula invadida.

| Elemento | Cor |
|---|---|
| Recife livre | areia `#EFE3C4` |
| Jovem | laranja `#F4A259` |
| Adulto (estabelecido) | vermelho-escuro `#9B1B30` |
| Faixa de contenção | fundo verde-água `#BFE6DF` nas células livres da faixa, com contorno tracejado `#1B7F79` |
| Coluna do Recife (x_R) | linha azul `#2C6FB7` |
| Séries nos gráficos | sem captura `#9B1B30`, uniforme `#E07B39`, faixa `#1B7F79`. As combinações (p, τ) se distinguem por marcadores |
