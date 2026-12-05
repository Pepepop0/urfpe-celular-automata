"""Autômato celular da invasão do peixe-leão em recifes com manejo por captura.

Estado de cada célula: idade a em {0, ..., tau}.
  a = 0        recife livre
  1 <= a < tau colonizado (jovem)
  a = tau      estabelecido (adulto, coloniza vizinhos)

Um passo tem duas fases, nesta ordem:
  1. captura: célula ocupada volta a livre com probabilidade taxa[y, x];
  2. colonização e maturação, síncronas, a partir do estado pós-captura:
     livre com k vizinhos adultos (Moore, bordas abertas) é colonizada com
     probabilidade 1 - (1 - p)^k; ocupada envelhece até tau.

Os arrays de estado têm forma (R, W, L): R réplicas independentes, W linhas
(largura do recife) e L colunas (ao longo da costa). A invasão entra pela
coluna 0.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class Parametros:
    L: int = 200
    W: int = 10
    p: float = 0.3
    tau: int = 3
    x_inicial: int = 5
    x_recife: int = 150
    T: int = 1000


@dataclass
class Trajetoria:
    frente: np.ndarray  # (R, T+1) int16
    ocupacao: np.ndarray  # (R, T+1) float32
    passos: int
    idade_final: np.ndarray  # (R, W, L) int8
    instantaneos: dict[int, np.ndarray] = field(default_factory=dict)


def estado_inicial(par: Parametros, R: int) -> np.ndarray:
    """Adultos nas colunas 0..x_inicial-1, recife livre no resto."""
    idade = np.zeros((R, par.W, par.L), dtype=np.int8)
    idade[:, :, : par.x_inicial] = par.tau
    return idade


def taxa_sem_captura(par: Parametros) -> np.ndarray:
    return np.zeros((par.W, par.L), dtype=np.float64)


def taxa_uniforme(par: Parametros, E: float) -> np.ndarray:
    """Esforço E espalhado igualmente por todas as células."""
    n = par.W * par.L
    if not 0 <= E <= n:
        raise ValueError(f"E={E} fora de [0, {n}]")
    return np.full((par.W, par.L), E / n, dtype=np.float64)


def taxa_faixa(par: Parametros, E: float, B: int) -> np.ndarray:
    """Esforço E concentrado nas B colunas imediatamente antes de x_recife."""
    inicio = par.x_recife - B
    if B < 1 or inicio < par.x_inicial:
        raise ValueError(f"faixa B={B} cobre a área inicial ou é vazia")
    n = par.W * B
    if not 0 <= E <= n:
        raise ValueError(f"E={E} exige taxa > 1 numa faixa de {n} células")
    taxa = np.zeros((par.W, par.L), dtype=np.float64)
    taxa[:, inicio : par.x_recife] = E / n
    return taxa


def classes(idade: np.ndarray, tau: int) -> np.ndarray:
    """Converte idade em classe: 0 livre, 1 jovem, 2 adulto."""
    c = (idade > 0).astype(np.int8)
    c[idade == tau] = 2
    return c


def vizinhos_adultos(idade: np.ndarray, tau: int) -> np.ndarray:
    """Número k de vizinhos adultos (Moore, 8 vizinhos); fora da grade conta 0."""
    adulto = (idade == tau).astype(np.int8)
    margem = [(0, 0)] * (idade.ndim - 2) + [(1, 1), (1, 1)]
    d = np.pad(adulto, margem)
    W, L = idade.shape[-2:]
    k = np.zeros_like(adulto)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            if dy != 1 or dx != 1:
                k += d[..., dy : dy + W, dx : dx + L]
    return k


def passo(
    idade: np.ndarray, taxa: np.ndarray, par: Parametros, rng: np.random.Generator
) -> np.ndarray:
    """Aplica um passo (captura, depois colonização e maturação). Não altera a entrada."""
    u1 = rng.random(idade.shape)
    u2 = rng.random(idade.shape)

    capturada = (idade > 0) & (u1 < taxa)
    pos = np.where(capturada, 0, idade).astype(np.int8)

    pi = 1.0 - (1.0 - par.p) ** np.arange(9)
    pi[0] = 0.0
    k = vizinhos_adultos(pos, par.tau)
    colonizada = (pos == 0) & (u2 < pi[k])

    nova = np.where(pos > 0, np.minimum(pos + 1, par.tau), 0).astype(np.int8)
    nova[colonizada] = 1
    return nova


def frente(idade: np.ndarray) -> np.ndarray:
    """Maior coluna com célula ocupada em cada réplica; -1 se extinta."""
    ocupada = (idade > 0).any(axis=-2)  # (R, L)
    L = ocupada.shape[-1]
    ultima = L - 1 - np.argmax(ocupada[..., ::-1], axis=-1)
    return np.where(ocupada.any(axis=-1), ultima, -1).astype(np.int16)


def ocupacao(idade: np.ndarray) -> np.ndarray:
    """Fração de células ocupadas em cada réplica."""
    return (idade > 0).mean(axis=(-2, -1)).astype(np.float32)


def simular(
    par: Parametros,
    taxa: np.ndarray,
    R: int,
    semente: int,
    *,
    parar_decidido: bool = False,
    instantes: tuple[int, ...] = (),
) -> Trajetoria:
    """Simula R réplicas por até T passos a partir do estado inicial.

    Para quando todas as réplicas se extinguem. Com parar_decidido, para também
    quando cada réplica já se extinguiu ou já levou a frente à coluna L-1.
    As séries após a parada repetem o último valor.
    """
    rng = np.random.default_rng(semente)
    idade = estado_inicial(par, R)
    pedidos = set(instantes)

    serie_frente = np.empty((R, par.T + 1), dtype=np.int16)
    serie_ocup = np.empty((R, par.T + 1), dtype=np.float32)
    serie_frente[:, 0] = frente(idade)
    serie_ocup[:, 0] = ocupacao(idade)
    maximo = serie_frente[:, 0].copy()
    fotos = {0: idade.copy()} if 0 in pedidos else {}

    t = 0
    while t < par.T:
        t += 1
        idade = passo(idade, taxa, par, rng)
        f = frente(idade)
        serie_frente[:, t] = f
        serie_ocup[:, t] = ocupacao(idade)
        np.maximum(maximo, f, out=maximo)
        if t in pedidos:
            fotos[t] = idade.copy()

        extinta = f < 0
        if extinta.all() or (
            parar_decidido and (extinta | (maximo == par.L - 1)).all()
        ):
            break

    serie_frente[:, t + 1 :] = serie_frente[:, t : t + 1]
    serie_ocup[:, t + 1 :] = serie_ocup[:, t : t + 1]
    return Trajetoria(serie_frente, serie_ocup, t, idade, fotos)
