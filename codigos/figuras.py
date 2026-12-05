"""Gera as figuras F1 a F4 a partir dos arquivos de resultado.

Uso: python codigos/figuras.py [pasta de resultados]
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch, Rectangle

PALETA = {
    "livre": "#EFE3C4",
    "jovem": "#F4A259",
    "adulto": "#9B1B30",
    "faixa_fundo": "#BFE6DF",
    "faixa_contorno": "#1B7F79",
    "recife": "#2C6FB7",
    "sem_captura": "#9B1B30",
    "uniforme": "#E07B39",
    "faixa": "#1B7F79",
}
MARCADORES = "os^D"


def ler(caminho: Path) -> dict[str, np.ndarray]:
    """CSV como dicionário de colunas (texto)."""
    with open(caminho, newline="", encoding="utf-8") as arq:
        linhas = list(csv.DictReader(arq))
    return {k: np.array([ln[k] for ln in linhas]) for k in linhas[0]}


def num(coluna: np.ndarray) -> np.ndarray:
    return np.array([float(v) if v else np.nan for v in coluna])


def rotulos(e0: dict) -> dict[str, str]:
    return {"sem_captura": "Sem captura", "uniforme": f"Uniforme (E = {e0['E']})",
            "faixa": f"Faixa B = {e0['B']} (E = {e0['E']})"}


def figura_instantaneos(info: dict, entrada: Path, saida: Path) -> None:
    """F1: classes das três estratégias em cada instante de E0."""
    L, W, xr = (info["parametros"][k] for k in ("L", "W", "x_recife"))
    B = info["e0"]["B"]
    fotos = np.load(entrada / "e0_instantaneos.npz")
    instantes = sorted({int(k.rsplit("_t", 1)[1]) for k in fotos.files})
    mapa = ListedColormap([PALETA[k] for k in ("livre", "jovem", "adulto", "faixa_fundo")])
    fig, eixos = plt.subplots(len(instantes), 3, figsize=(12, 1 + 0.75 * len(instantes)),
                              squeeze=False)
    for j, (nome, titulo) in enumerate(rotulos(info["e0"]).items()):
        for i, t in enumerate(instantes):
            ax, img = eixos[i, j], fotos[f"{nome}_t{t}"].copy()
            if nome == "faixa":
                faixa = img[:, xr - B:xr]
                faixa[faixa == 0] = 3
                ax.add_patch(Rectangle((xr - B - 0.5, -0.5), B, W, fill=False, ls="--",
                                       ec=PALETA["faixa_contorno"]))
            ax.imshow(img, cmap=mapa, vmin=0, vmax=3, aspect="auto", interpolation="nearest")
            ax.axvline(xr - 0.5, color=PALETA["recife"], lw=1.5)
            ax.set_yticks([])
            ax.set_xticks([0, 50, 100, 150, L - 1])
            ax.tick_params(labelsize=7)
            if i == 0:
                ax.set_title(titulo, fontsize=10)
            if j == 0:
                ax.set_ylabel(f"t = {t}", fontsize=9)
        eixos[-1, j].set_xlabel("coluna x (costa)", fontsize=8)
    legenda = [Patch(color=PALETA["livre"], label="Recife livre"),
               Patch(color=PALETA["jovem"], label="Jovem"),
               Patch(color=PALETA["adulto"], label="Adulto"),
               Patch(fc=PALETA["faixa_fundo"], ec=PALETA["faixa_contorno"], ls="--",
                     label="Faixa de contenção"),
               plt.Line2D([], [], color=PALETA["recife"], lw=1.5, label=f"Recife (x = {xr})")]
    fig.legend(handles=legenda, loc="lower center", ncol=5, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(saida / "F1_instantaneos.png", dpi=300)
    plt.close(fig)


def figura_captura_uniforme(info: dict, entrada: Path, saida: Path) -> None:
    """F2: velocidade da frente e fração de réplicas contidas em função de c."""
    res, est = ler(entrada / "e1_resumo.csv"), ler(entrada / "e1_c_estrela.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), sharex=True)
    for k, (p, tau) in enumerate(info["combinacoes"]):
        sel = (num(res["p"]) == p) & (num(res["tau"]) == tau)
        c = num(res["c"])[sel]
        cor, rot = plt.get_cmap("viridis")(0.85 * k / 3), f"p = {p:g}, τ = {tau}".replace(".", ",")
        estilo = dict(color=cor, marker=MARCADORES[k], ms=4, lw=1, label=rot)
        ax1.errorbar(c, num(res["vel_media"])[sel], yerr=num(res["vel_dp"])[sel], capsize=2,
                     **estilo)
        ax2.plot(c, num(res["frac_contida"])[sel], **estilo)
        c_est = num(est["c_estrela"])[k]
        if not np.isnan(c_est):
            ax2.axvline(c_est, color=cor, ls=":", lw=1)
            ax2.plot(c_est, 0.5, marker="*", color=cor, ms=11, mec="k", mew=0.5)
    ax2.axhline(0.5, color="0.5", lw=0.8, ls="--")
    ax1.set_ylabel("velocidade média (colunas/passo)")
    ax2.set_ylabel("fração de réplicas contidas")
    for ax in (ax1, ax2):
        ax.set_xlabel("probabilidade de captura por célula, c")
    ax1.legend(fontsize=8)
    fig.suptitle("Captura uniforme: velocidade e contenção (★ = c*)", fontsize=10)
    fig.tight_layout()
    fig.savefig(saida / "F2_captura_uniforme.png", dpi=300)
    plt.close(fig)


def figura_estrategias(info: dict, entrada: Path, saida: Path) -> None:
    """F3: proteção do Recife e ocupação final em função de E (p = 0,3, tau = 3)."""
    res = ler(entrada / "e2_resumo.csv")
    base = (num(res["p"]) == 0.3) & (num(res["tau"]) == 3)
    series = [("uniforme", 0, "Uniforme", PALETA["uniforme"], "-")]
    series += [("faixa", B, f"Faixa B = {B}", PALETA["faixa"], ls)
               for B, ls in zip(info["larguras_b"], (":", "-", "--"))]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    for k, (nome, B, rot, cor, ls) in enumerate(series):
        sel = base & (res["estrategia"] == nome) & (num(res["B"]) == B)
        E = num(res["E"])[sel]
        estilo = dict(color=cor, ls=ls, marker=MARCADORES[k], ms=5, label=rot)
        ax1.plot(E, num(res["prob_protecao"])[sel], **estilo)
        ax2.errorbar(E, num(res["ocupacao_final_media"])[sel],
                     yerr=num(res["ocupacao_final_dp"])[sel], capsize=2, **estilo)
    valores = sorted(set(num(res["E"])[base]))
    for ax in (ax1, ax2):
        ax.set_xscale("log")
        ax.set_xticks(valores, [f"{e:g}" for e in valores], rotation=45)
        ax.minorticks_off()
        ax.set_xlabel("esforço E (células inspecionadas por passo)")
    ax1.set_ylabel("probabilidade de proteger o Recife")
    ax2.set_ylabel("ocupação final da costa")
    ax1.set_ylim(-0.05, 1.05)
    ax1.legend(fontsize=8)
    fig.suptitle("Uniforme × faixa de contenção (p = 0,3, τ = 3)", fontsize=10)
    fig.tight_layout()
    fig.savefig(saida / "F3_estrategias.png", dpi=300)
    plt.close(fig)


def figura_frente_tempo(info: dict, entrada: Path, saida: Path) -> None:
    """F4: frente(t) média ± dp nas três estratégias de E0."""
    dados = ler(entrada / "e0_frente.csv")
    frente = num(dados["frente"])
    xr = info["parametros"]["x_recife"]
    fig, ax = plt.subplots(figsize=(7, 4))
    for k, (nome, rot) in enumerate(rotulos(info["e0"]).items()):
        serie = frente[dados["estrategia"] == nome].reshape(info["R"], -1)  # (réplica, t)
        media, dp = serie.mean(axis=0), serie.std(axis=0, ddof=1)
        t = np.arange(serie.shape[1])
        ax.plot(t, media, color=PALETA[nome], marker=MARCADORES[k], markevery=len(t) // 10,
                ms=5, label=rot)
        ax.fill_between(t, media - dp, media + dp, color=PALETA[nome], alpha=0.2, lw=0)
    ax.axhline(xr, color=PALETA["recife"], ls="--", lw=1, label=f"Recife (x = {xr})")
    ax.set_xlabel("passo t")
    ax.set_ylabel("frente (coluna mais avançada)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(saida / "F4_frente_tempo.png", dpi=300)
    plt.close(fig)


def main() -> int:
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "resultados"
    info = json.loads((entrada / "parametros.json").read_text(encoding="utf-8"))
    saida = entrada / "figuras"
    saida.mkdir(exist_ok=True)
    for figura in (figura_instantaneos, figura_captura_uniforme, figura_estrategias,
                   figura_frente_tempo):
        figura(info, entrada, saida)
    print(f"Figuras em {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
