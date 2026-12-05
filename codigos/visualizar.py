"""Gera codigos/resultados/visualizacao.html, uma página autocontida que anima E0.

Uso: python codigos/visualizar.py
"""

from __future__ import annotations

import base64
import json
import sys

import numpy as np

import modelo
from experimentos import B_E0, E_E0, PASTA, estrategias_e0
from figuras import PALETA

ROTULOS = {"sem_captura": "Sem captura", "uniforme": f"Uniforme (E = {E_E0})",
           "faixa": f"Faixa B = {B_E0} (E = {E_E0})"}

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Invasão do peixe-leão: estratégias de captura</title>
<style>
body { font-family: system-ui, sans-serif; max-width: 1200px; margin: 16px auto; padding: 0 16px;
  background: #fafaf7; color: #222; }
canvas { width: 100%; image-rendering: pixelated; border: 1px solid #ccc; }
h2 { font-size: 1em; margin: 14px 0 4px; }
#controles { display: flex; gap: 12px; align-items: center; }
#passo { flex: 1; }
.cor { display: inline-block; width: 14px; height: 14px; vertical-align: middle; margin: 0 4px 0 12px; }
</style></head><body>
<h1>Invasão do peixe-leão na costa: três estratégias de captura</h1>
<div id="controles">
  <button id="play">▶ play</button><input type="range" id="passo" min="0" value="0">
  <select id="vel"><option value="1">1×</option><option value="4">4×</option>
  <option value="16">16×</option></select><b>passo <span id="t">0</span></b>
</div>
<div id="grades"></div>
<p id="legenda"></p>
<script>
const D = __DADOS__, C = D.cores, ESC = 4, ALT = 12;  // pixels por célula
const cores = [C.livre, C.jovem, C.adulto];
const ini = D.xR - D.B, slider = document.getElementById("passo"), botao = document.getElementById("play");
slider.max = D.T;
const paineis = D.estrategias.map(e => {
  const bytes = Uint8Array.from(atob(e.dados), ch => ch.charCodeAt(0));
  document.getElementById("grades").insertAdjacentHTML("beforeend",
    `<h2>${e.rotulo}</h2><canvas width="${D.L * ESC}" height="${D.W * ALT}"></canvas><div></div>`);
  const cv = document.querySelectorAll("canvas"), info = document.querySelectorAll("#grades div");
  return {e, bytes, ctx: cv[cv.length - 1].getContext("2d"), info: info[info.length - 1]};
});
function desenhar(t) {
  document.getElementById("t").textContent = t;
  for (const {e, bytes, ctx, info} of paineis) {
    const q = Math.min(t, e.frente.length - 1), base = q * D.W * D.L, faixa = e.nome === "faixa";
    for (let y = 0; y < D.W; y++) for (let x = 0; x < D.L; x++) {
      const i = base + y * D.L + x, k = (bytes[i >> 2] >> ((i & 3) * 2)) & 3;
      ctx.fillStyle = k === 0 && faixa && x >= ini && x < D.xR ? C.faixa_fundo : cores[k];
      ctx.fillRect(x * ESC, y * ALT, ESC, ALT);
    }
    if (faixa) {
      ctx.setLineDash([4, 3]); ctx.strokeStyle = C.faixa_contorno; ctx.lineWidth = 2;
      ctx.strokeRect(ini * ESC + 1, 1, D.B * ESC - 2, D.W * ALT - 2);
    }
    ctx.fillStyle = C.recife; ctx.fillRect(D.xR * ESC - 1, 0, 2, D.W * ALT);
    const f = e.frente[q];
    info.textContent = `frente: ${f < 0 ? "extinta" : "coluna " + f}   ocupação: ${(100 * e.ocupacao[q]).toFixed(1)}%`;
  }
}
let tocando = false;
function quadro() {
  if (!tocando) return;
  const t = Math.min(+slider.value + +document.getElementById("vel").value, D.T);
  slider.value = t; desenhar(t);
  if (t >= D.T) { tocando = false; botao.textContent = "▶ play"; } else requestAnimationFrame(quadro);
}
slider.oninput = () => desenhar(+slider.value);
botao.onclick = () => {
  tocando = !tocando; botao.textContent = tocando ? "❚❚ pausa" : "▶ play";
  if (tocando && +slider.value >= D.T) slider.value = 0;
  requestAnimationFrame(quadro);
};
document.getElementById("legenda").innerHTML = [[C.livre, "Recife livre"], [C.jovem, "Jovem"],
  [C.adulto, "Adulto"], [C.faixa_fundo, "Faixa de contenção"], [C.recife, `Recife (x = ${D.xR})`]]
  .map(([cor, nome]) => `<span class="cor" style="background:${cor}"></span>${nome}`).join("")
  + `   p = ${D.p}, τ = ${D.tau}, L = ${D.L}, W = ${D.W}`;
desenhar(0);
</script></body></html>
"""


def empacotar(classes: np.ndarray) -> str:
    """Classes 0..2 em 2 bits por célula (4 por byte, a primeira nos bits baixos), em base64."""
    v = classes.astype(np.uint8).ravel()
    v = np.concatenate([v, np.zeros(-v.size % 4, np.uint8)]).reshape(-1, 4)
    return base64.b64encode((v << np.array([0, 2, 4, 6], np.uint8)).sum(axis=1, dtype=np.uint8)
                            .tobytes()).decode("ascii")


def main() -> int:
    par = modelo.Parametros()
    dados = dict(L=par.L, W=par.W, T=par.T, xR=par.x_recife, B=B_E0, p=par.p, tau=par.tau,
                 cores=PALETA, estrategias=[])
    for nome, taxa, sem in estrategias_e0(par):
        tr = modelo.simular(par, taxa, 1, sem, instantes=tuple(range(par.T + 1)))
        classes = np.stack([modelo.classes(tr.instantaneos[t], par.tau)[0]
                            for t in sorted(tr.instantaneos)])
        dados["estrategias"].append(dict(
            nome=nome, rotulo=ROTULOS[nome], frente=tr.frente[0, :len(classes)].tolist(),
            ocupacao=[round(float(x), 4) for x in tr.ocupacao[0, :len(classes)]],
            dados=empacotar(classes)))
    saida = PASTA / "resultados" / "visualizacao.html"
    saida.parent.mkdir(exist_ok=True)
    saida.write_text(PAGINA.replace("__DADOS__", json.dumps(dados)), encoding="utf-8")
    print(f"{saida} ({saida.stat().st_size / 1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
