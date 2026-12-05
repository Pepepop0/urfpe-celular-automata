"""Verificações exatas do modelo (SPEC §8). Uso: python codigos/verificacoes.py"""

from __future__ import annotations

import math
import sys
from dataclasses import replace

import numpy as np

import modelo as m

PEQUENO = m.Parametros(L=40, W=6, T=60, x_recife=30)


def v1_sem_colonizacao() -> None:
    par = replace(PEQUENO, p=0.0)
    tr = m.simular(par, m.taxa_sem_captura(par), R=3, semente=1)
    assert (tr.frente == par.x_inicial - 1).all()
    assert not (tr.idade_final[..., par.x_inicial :] > 0).any()


def v2_captura_total() -> None:
    par = PEQUENO
    taxa = m.taxa_uniforme(par, par.W * par.L)
    tr = m.simular(par, taxa, R=3, semente=2)
    assert tr.passos == 1
    assert (tr.ocupacao[:, 1:] == 0).all() and (tr.frente[:, 1:] == -1).all()


def v3_frente_deterministica() -> None:
    for tau in (1, 2, 3):
        par = replace(PEQUENO, p=1.0, tau=tau)
        tempos = tuple(range(par.T + 1))
        tr = m.simular(par, m.taxa_sem_captura(par), R=2, semente=3, instantes=tempos)
        for t in tempos:
            esperado = min(par.x_inicial - 1 + math.ceil(t / tau), par.L - 1)
            assert (tr.frente[:, t] == esperado).all(), (tau, t, tr.frente[:, t])
            assert (tr.instantaneos[t][..., : esperado + 1] > 0).all(), (tau, t)


def v4_sem_adulto_nao_coloniza() -> None:
    par = replace(PEQUENO, p=1.0, tau=3)
    idade = np.zeros((1, par.W, par.L), dtype=np.int8)
    idade[:, 2:4, 18:22] = 1
    nova = m.passo(idade, m.taxa_sem_captura(par), par, np.random.default_rng(4))
    assert ((nova > 0) == (idade > 0)).all()
    assert (nova[idade > 0] == 2).all()


def v5_reprodutibilidade() -> None:
    par = PEQUENO
    taxa = m.taxa_sem_captura(par)
    a = m.simular(par, taxa, R=4, semente=7)
    b = m.simular(par, taxa, R=4, semente=7)
    c = m.simular(par, taxa, R=4, semente=8)
    assert np.array_equal(a.frente, b.frente)
    assert np.array_equal(a.ocupacao, b.ocupacao)
    assert np.array_equal(a.idade_final, b.idade_final)
    assert not np.array_equal(a.idade_final, c.idade_final)


def v6_esforco() -> None:
    par = m.Parametros()
    for E in (10, 50, 200):
        assert math.isclose(m.taxa_uniforme(par, E).sum(), E, rel_tol=1e-12)
        for B in (5, 20, 80):
            if E > par.W * B:
                continue
            taxa = m.taxa_faixa(par, E, B)
            assert math.isclose(taxa.sum(), E, rel_tol=1e-12)
            colunas = np.flatnonzero((taxa > 0).any(axis=0))
            assert colunas.min() == par.x_recife - B and colunas.max() == par.x_recife - 1
    for E, B in ((60, 5), (10, 150)):
        try:
            m.taxa_faixa(par, E, B)
        except ValueError:
            continue
        raise AssertionError(f"taxa_faixa({E}, {B}) deveria falhar")


def v7_captura_so_na_faixa() -> None:
    par = replace(PEQUENO, p=0.0)
    B = 10
    idade = np.full((2, par.W, par.L), par.tau, dtype=np.int8)
    taxa = m.taxa_faixa(par, par.W * B, B)
    nova = m.passo(idade, taxa, par, np.random.default_rng(5))
    faixa = slice(par.x_recife - B, par.x_recife)
    assert (nova[..., faixa] == 0).all()
    fora = np.ones(par.L, dtype=bool)
    fora[faixa] = False
    assert (nova[..., fora] == par.tau).all()


def v8_faixa_barreira() -> None:
    par = replace(PEQUENO, p=1.0, tau=2)
    B = 5
    tempos = tuple(range(par.T + 1))
    tr = m.simular(par, m.taxa_faixa(par, par.W * B, B), R=2, semente=6, instantes=tempos)
    assert (tr.frente <= par.x_recife - B).all()
    assert tr.frente.max() == par.x_recife - B
    for t in tempos:
        assert not (tr.instantaneos[t][..., par.x_recife :] > 0).any()


def v9_estados_finitos() -> None:
    par = PEQUENO
    tempos = tuple(range(par.T + 1))
    tr = m.simular(par, m.taxa_uniforme(par, 0.1 * par.W * par.L), R=4, semente=9,
                   instantes=tempos)
    for t, idade in tr.instantaneos.items():
        assert idade.dtype == np.int8 and idade.shape == (4, par.W, par.L)
        assert idade.min() >= 0 and idade.max() <= par.tau, t


def v10_probabilidade_colonizacao() -> None:
    par = m.Parametros(L=3, W=3, p=0.3, tau=3, x_inicial=1, x_recife=3, T=1)
    R = 20_000
    vizinhos = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)]
    for k in (1, 3, 8):
        idade = np.zeros((R, 3, 3), dtype=np.int8)
        for y, x in vizinhos[:k]:
            idade[:, y, x] = par.tau
        nova = m.passo(idade, m.taxa_sem_captura(par), par, np.random.default_rng(10 + k))
        freq = (nova[:, 1, 1] == 1).mean()
        pi = 1 - (1 - par.p) ** k
        ep = math.sqrt(pi * (1 - pi) / R)
        assert abs(freq - pi) < 4 * ep, (k, freq, pi)


VERIFICACOES = [
    ("V1", "p = 0: nada se espalha", v1_sem_colonizacao),
    ("V2", "c = 1: população zera em 1 passo", v2_captura_total),
    ("V3", "p = 1: frente avança 1 coluna a cada tau passos", v3_frente_deterministica),
    ("V4", "sem vizinho adulto não há colonização", v4_sem_adulto_nao_coloniza),
    ("V5", "mesma semente, mesma trajetória", v5_reprodutibilidade),
    ("V6", "esforço total igual e faixa válida", v6_esforco),
    ("V7", "captura só dentro da faixa", v7_captura_so_na_faixa),
    ("V8", "faixa com c = 1 é barreira perfeita", v8_faixa_barreira),
    ("V9", "estados ficam em {0..tau}", v9_estados_finitos),
    ("V10", "probabilidade de colonização 1-(1-p)^k", v10_probabilidade_colonizacao),
]


def main() -> int:
    falhas = 0
    for nome, descricao, funcao in VERIFICACOES:
        try:
            funcao()
            print(f"OK      {nome}: {descricao}")
        except AssertionError as erro:
            falhas += 1
            print(f"FALHOU  {nome}: {descricao} -> {erro}")
    print(f"{len(VERIFICACOES) - falhas}/{len(VERIFICACOES)} verificações passaram")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
