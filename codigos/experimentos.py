"""Roda os experimentos E0, E1 e E2 e grava os resultados.

Uso: python codigos/experimentos.py [--rapido]
"""

from __future__ import annotations

import csv
import json
import platform
import sys
import time
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import matplotlib
import numpy as np

import modelo
from modelo import Parametros

COMBINACOES = [(0.3, 1), (0.3, 3), (0.6, 1), (0.6, 3)]  # (p, tau)
GRADE_C = [round(0.025 * i, 3) for i in range(41)]
GRADE_E = [10, 25, 50, 100, 200, 400, 600, 800, 1200, 1600]
LARGURAS_B = [5, 20, 80]
SEMENTE_BASE = 2026
INSTANTES_E0 = (0, 150, 300, 600)
E_E0, B_E0 = 200, 20
PASTA = Path(__file__).resolve().parent


def configuracao(rapido: bool) -> dict:
    """Tamanho das varreduras; o modo rápido é só um teste de fumaça."""
    if rapido:
        return dict(R=4, grade_c=[round(0.1 * i, 1) for i in range(11)], grade_e=[25, 200],
                    T=300, T_e1=300, saida=PASTA / "resultados_rapido")
    return dict(R=20, grade_c=GRADE_C, grade_e=GRADE_E, T=1000, T_e1=10000,
                saida=PASTA / "resultados")


def semente(i: int) -> int:
    return SEMENTE_BASE * 100_000 + i


def estrategias_e0(par: Parametros) -> list[tuple[str, np.ndarray, int]]:
    """(nome, taxa, semente) das três estratégias de E0, na ordem fixa."""
    taxas = [modelo.taxa_sem_captura(par), modelo.taxa_uniforme(par, E_E0),
             modelo.taxa_faixa(par, E_E0, B_E0)]
    return [(nome, taxa, semente(i))
            for i, (nome, taxa) in enumerate(zip(("sem_captura", "uniforme", "faixa"), taxas))]


def primeiro(mascara: np.ndarray) -> np.ndarray:
    """Primeiro índice True de cada linha, ou -1."""
    return np.where(mascara.any(axis=1), mascara.argmax(axis=1), -1)


def avanco_maximo(frente: np.ndarray) -> np.ndarray:
    """M(t) = max_{s<=t} frente(s)."""
    return np.maximum.accumulate(frente, axis=1)


def velocidade(frente: np.ndarray, L: int, t0: int = 100) -> np.ndarray:
    """(M(t1) - M(t0)) / (t1 - t0); t1 = chegada a L-1 ou o último passo."""
    m = avanco_maximo(frente).astype(np.float64)
    t1 = primeiro(m == L - 1)
    t1 = np.where(t1 < 0, m.shape[1] - 1, np.maximum(t1, t0 + 1))
    return (m[np.arange(len(m)), t1] - m[:, t0]) / (t1 - t0)


def desfecho_e1(frente: np.ndarray, L: int) -> tuple[np.ndarray, np.ndarray]:
    """Desfecho (contida, invadiu, indefinida) e o passo em que ele ocorreu (-1 se indefinida)."""
    t_inv, t_ext = primeiro(frente == L - 1), primeiro(frente == -1)
    invadiu = (t_inv >= 0) & ((t_ext < 0) | (t_inv < t_ext))
    desfecho = np.where(invadiu, "invadiu", np.where(t_ext >= 0, "contida", "indefinida"))
    return desfecho, np.where(invadiu, t_inv, t_ext)


def estimar_c_estrela(c: list[float], f: list[float]) -> tuple[float, float, float]:
    """Primeiro cruzamento de f = 0,5 por interpolação linear: (c*, c_inf, c_sup)."""
    if f[0] >= 0.5:
        return c[0], c[0], c[0]
    for i in range(len(c) - 1):
        if f[i] < 0.5 <= f[i + 1]:
            return c[i] + (0.5 - f[i]) * (c[i + 1] - c[i]) / (f[i + 1] - f[i]), c[i], c[i + 1]
    return np.nan, np.nan, np.nan


def gravar_csv(caminho: Path, cabecalho: str, linhas: list[tuple]) -> None:
    """Floats com 6 casas; None e NaN viram campo vazio."""
    def texto(v):
        if v is None or (isinstance(v, (float, np.floating)) and np.isnan(v)):
            return ""
        return f"{v:.6f}" if isinstance(v, (float, np.floating)) else str(v)

    with open(caminho, "w", newline="", encoding="utf-8") as arq:
        escritor = csv.writer(arq)
        escritor.writerow(cabecalho.split())
        escritor.writerows([texto(v) for v in linha] for linha in linhas)


def executar_e0(cfg: dict) -> None:
    par = Parametros(T=cfg["T"])
    instantes = tuple(t for t in INSTANTES_E0 if t <= par.T)
    fotos, linhas = {}, []
    for nome, taxa, sem in estrategias_e0(par):
        tr = modelo.simular(par, taxa, 1, sem, instantes=instantes)
        for t in instantes:  # após extinção total, o estado final vale para os passos seguintes
            fotos[f"{nome}_t{t}"] = modelo.classes(tr.instantaneos.get(t, tr.idade_final), par.tau)[0]
        tr = modelo.simular(par, taxa, cfg["R"], sem)
        linhas += [(nome, r, t, int(tr.frente[r, t]), float(tr.ocupacao[r, t]))
                   for r in range(cfg["R"]) for t in range(par.T + 1)]
    np.savez_compressed(cfg["saida"] / "e0_instantaneos.npz", **fotos)
    gravar_csv(cfg["saida"] / "e0_frente.csv", "estrategia replica t frente ocupacao", linhas)


def executar_e1(cfg: dict) -> None:
    R, grade, i = cfg["R"], cfg["grade_c"], 3  # sementes depois das de E0
    replicas, resumo, estrela = [], [], []
    for p, tau in COMBINACOES:
        par = Parametros(p=p, tau=tau, T=cfg["T_e1"])
        f_contida, f_indef = [], []
        for c in grade:
            sem, i = semente(i), i + 1
            tr = modelo.simular(par, modelo.taxa_uniforme(par, c * par.W * par.L), R, sem,
                                parar_decidido=True)
            desf, fim = desfecho_e1(tr.frente, par.L)
            vel = velocidade(tr.frente, par.L)
            m = avanco_maximo(tr.frente)[:, -1]
            ocup = tr.ocupacao[:, tr.passos]
            replicas += [(p, tau, c, r, sem, desf[r], vel[r], int(m[r]),
                          int(fim[r]) if fim[r] >= 0 else None, float(ocup[r])) for r in range(R)]
            f_contida.append(float(np.mean(desf == "contida")))
            f_indef.append(float(np.mean(desf == "indefinida")))
            resumo.append((p, tau, c, R, f_contida[-1], float(np.mean(desf == "invadiu")),
                           f_indef[-1], vel.mean(), vel.std(ddof=1)))
        c_est, c_inf, c_sup = estimar_c_estrela(grade, f_contida)
        indef = (np.nan if np.isnan(c_est)
                 else (f_indef[grade.index(c_inf)] + f_indef[grade.index(c_sup)]) / 2)
        estrela.append((p, tau, c_est, c_inf, c_sup, indef))
    s = cfg["saida"]
    gravar_csv(s / "e1_replicas.csv", "p tau c replica semente desfecho velocidade avanco_max "
               "passo_fim ocupacao_final", replicas)
    gravar_csv(s / "e1_resumo.csv", "p tau c n frac_contida frac_invadiu frac_indefinida "
               "vel_media vel_dp", resumo)
    gravar_csv(s / "e1_c_estrela.csv", "p tau c_estrela c_inf c_sup frac_indefinida_no_intervalo",
               estrela)


def executar_e2(cfg: dict) -> None:
    R = cfg["R"]
    i = 3 + len(COMBINACOES) * len(cfg["grade_c"])  # sementes depois das de E0 e E1
    replicas, resumo = [], []
    for p, tau in COMBINACOES:
        par = Parametros(p=p, tau=tau, T=cfg["T"])
        for E in cfg["grade_e"]:
            casos = [("uniforme", 0, modelo.taxa_uniforme(par, E), E / (par.W * par.L))]
            casos += [("faixa", B, modelo.taxa_faixa(par, E, B), E / (par.W * B))
                      for B in LARGURAS_B if E <= par.W * B]
            for nome, B, taxa, c_cel in casos:
                sem, i = semente(i), i + 1
                tr = modelo.simular(par, taxa, R, sem)
                t_rec = primeiro(tr.frente >= par.x_recife)
                ocup = tr.ocupacao[:, par.T].astype(np.float64)
                ext = tr.frente[:, par.T] == -1
                replicas += [(p, tau, float(E), nome, B, c_cel, r, sem, int(t_rec[r] >= 0),
                              int(t_rec[r]) if t_rec[r] >= 0 else None, float(ocup[r]), int(ext[r]))
                             for r in range(R)]
                chegou = t_rec[t_rec >= 0]
                resumo.append((p, tau, float(E), nome, B, R, 1.0 - float(np.mean(t_rec >= 0)),
                               float(np.median(chegou)) if chegou.size else None,
                               float(ocup.mean()), float(ocup.std(ddof=1)), float(ext.mean())))
    s = cfg["saida"]
    gravar_csv(s / "e2_replicas.csv", "p tau E estrategia B c_celula replica semente "
               "chegou_recife passo_recife ocupacao_final extinta", replicas)
    gravar_csv(s / "e2_resumo.csv", "p tau E estrategia B n prob_protecao passo_recife_mediano "
               "ocupacao_final_media ocupacao_final_dp frac_extinta", resumo)


def main(argv: list[str] | None = None) -> int:
    rapido = "--rapido" in (sys.argv[1:] if argv is None else argv)
    cfg = configuracao(rapido)
    cfg["saida"].mkdir(parents=True, exist_ok=True)
    duracao = {}
    for nome, executar in (("e0", executar_e0), ("e1", executar_e1), ("e2", executar_e2)):
        inicio = time.perf_counter()
        executar(cfg)
        duracao[nome] = round(time.perf_counter() - inicio, 2)
        print(f"{nome.upper()}: {duracao[nome]:.1f} s")
    info = {k: v for k, v in cfg.items() if k != "saida"}
    info |= dict(parametros=asdict(Parametros()), combinacoes=COMBINACOES, larguras_b=LARGURAS_B,
                 e0=dict(instantes=INSTANTES_E0, E=E_E0, B=B_E0), semente_base=SEMENTE_BASE,
                 versoes=dict(python=platform.python_version(), numpy=np.__version__,
                              matplotlib=matplotlib.__version__),
                 data_hora=datetime.now().isoformat(timespec="seconds"), duracao_s=duracao)
    (cfg["saida"] / "parametros.json").write_text(json.dumps(info, ensure_ascii=False, indent=2),
                                                  encoding="utf-8")
    print(f"Resultados em {cfg['saida']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
