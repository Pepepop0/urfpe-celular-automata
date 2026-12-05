# Autômato celular da invasão do peixe-leão com manejo por captura

Trabalho final de **Fundamentos de Autômatos Celulares** (BSI-UFRPE 14028, 2026.2). Autor: Pedro Henrique Alves Antunes.

O peixe-leão (*Pterois volitans*) é um predador invasor que avança pelo litoral brasileiro e, em novembro de 2026, foi capturado em praias do Recife e de Jaboatão dos Guararapes. Este projeto é um autômato celular pequeno e reproduzível que serve de laboratório para comparar estratégias de captura numa costa idealizada. Ele responde a duas perguntas:

1. **Quanta captura detém a invasão?** Com a captura espalhada pela costa, existe uma taxa crítica c\* acima da qual a invasão se extingue.
2. **Com o mesmo esforço, vale mais espalhar ou concentrar?** Uma faixa de contenção protege um ponto da costa com muito menos esforço, mas deixa invadido o trecho anterior a ela.

O modelo **não foi calibrado** com dados de Pernambuco. Os resultados são qualitativos e não preveem o litoral real.

## O modelo em uma frase

Numa grade de 200 × 10 células de recife, cada célula guarda a idade dos peixes (0 = livre, jovem até τ − 1, adulto em τ). A cada passo acontecem duas coisas, nesta ordem:

1. cada célula ocupada perde seus peixes por captura com probabilidade c;
2. cada célula livre com k vizinhos adultos (vizinhança de Moore) é colonizada com probabilidade 1 − (1 − p)ᵏ.

A regra exata está em [`artigos/SPEC.md`](artigos/SPEC.md) §3.

## Como rodar

É preciso ter o Python 3.12. No Windows:

```bash
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r codigos/requirements.txt

.venv\Scripts\python codigos/verificacoes.py     # 10 verificações exatas (< 1 s)
.venv\Scripts\python codigos/experimentos.py     # E0, E1 e E2 (~2,5 min); --rapido para um teste de 5 s
.venv\Scripts\python codigos/figuras.py          # figuras F1-F4
.venv\Scripts\python codigos/visualizar.py       # codigos/resultados/visualizacao.html
```

Para ver a simulação rodando, abra `codigos/resultados/visualizacao.html` no navegador. A página funciona sem servidor e sem internet e tem play/pause e um controle deslizante dos passos.

Para gerar o artigo (`artigos/artigo.docx` e `artigos/artigo.pdf`), também são necessários o LibreOffice e o `python-docx`:

```bash
.venv\Scripts\python -m pip install -r artigos/requirements.txt
.venv\Scripts\python artigos/gerar_artigo.py     # confere que o PDF tem de 2 a 6 páginas
```

## Arquivos

| Caminho | Conteúdo |
|---|---|
| `codigos/modelo.py` | Regra de transição, estado e medidas |
| `codigos/verificacoes.py` | Testes com resultado exato (V1–V10) |
| `codigos/experimentos.py` | Experimentos E0 (ilustração), E1 (P1) e E2 (P2) |
| `codigos/figuras.py` | Figuras F1–F4 a partir dos CSVs |
| `codigos/visualizar.py` | Página HTML animada das três estratégias |
| `codigos/resultados/` | CSVs, `parametros.json`, figuras e `visualizacao.html` |
| `artigos/artigo.md`, `.docx`, `.pdf` | Artigo, no formato *Scientific Reports* |
| `artigos/referencias.md` | Fontes verificadas, com DOI, e o que cada uma sustenta |
| `artigos/PRD.md`, `artigos/SPEC.md` | Requisitos e especificação técnica |
| `PROMPTS.md` | Registro dos prompts usados no projeto |
