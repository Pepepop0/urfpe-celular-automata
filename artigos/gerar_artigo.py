"""Monta artigos/artigo.docx a partir de artigos/artigo.md e converte para PDF.

Formatação visual do modelo RecPat (SPEC §9.2). Uso: python artigos/gerar_artigo.py
Requer python-docx e o LibreOffice (soffice) instalado.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Twips

PASTA = Path(__file__).resolve().parent
FONTE = "Times New Roman"
SOFFICE = [shutil.which("soffice"), r"C:\Program Files\LibreOffice\program\soffice.exe"]


def fonte(run, tamanho: float, negrito: bool = False, italico: bool = False) -> None:
    run.font.name, run.font.size = FONTE, Pt(tamanho)
    run.font.bold, run.font.italic = negrito, italico
    run.font.color.rgb = RGBColor(0, 0, 0)
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONTE)


def paragrafo(doc, texto: str = "", tamanho: float = 12, alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY,
              antes: float = 12, depois: float = 12, linha: float = 1.15, negrito=False):
    """Parágrafo com **negrito**, *itálico* e \\* para um asterisco literal."""
    p = doc.add_paragraph()
    f = p.paragraph_format
    f.alignment, f.space_before, f.space_after, f.line_spacing = (alinhamento, Pt(antes),
                                                                  Pt(depois), linha)
    for parte in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", texto.replace("\\*", "\0")):
        parte = parte.replace("\0", "*")
        if parte.startswith("**"):
            fonte(p.add_run(parte[2:-2]), tamanho, negrito=True)
        elif parte.startswith("*") and len(parte) > 1:
            fonte(p.add_run(parte[1:-1]), tamanho, negrito=negrito, italico=True)
        elif parte:
            fonte(p.add_run(parte), tamanho, negrito=negrito)
    return p


def titulo(doc, texto: str, tamanho: float) -> None:
    p = paragrafo(doc, texto, tamanho, WD_ALIGN_PARAGRAPH.LEFT, antes=18, depois=6, linha=1.0,
                  negrito=True)
    p.paragraph_format.keep_with_next = True


def numero_de_pagina(secao) -> None:
    p = secao.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    campo = OxmlElement("w:fldSimple")
    campo.set(qn("w:instr"), "PAGE")
    p._p.append(campo)


def capa(doc, meta: dict) -> None:
    centro = WD_ALIGN_PARAGRAPH.CENTER
    for linha in ("Universidade Federal Rural de Pernambuco", "Departamento de Estatística e Informática",
                  "Bacharelado em Sistemas de Informação"):
        paragrafo(doc, linha, 14, centro, 0, 0, 1.0, negrito=True)
    paragrafo(doc, meta["titulo"].upper(), 16, centro, 24, 12, 1.0, negrito=True)
    paragrafo(doc, meta["autor"], 16, centro, 0, 12, 1.0)
    paragrafo(doc, "Recife", 14, centro, 0, 0, 1.0, negrito=True)
    paragrafo(doc, meta["data"], 12, centro, 0, 12, 1.0)


def montar(md: str, destino: Path) -> None:
    doc = Document()
    secao = doc.sections[0]
    secao.orientation = WD_ORIENT.PORTRAIT
    secao.page_width, secao.page_height = Twips(11906), Twips(16838)
    secao.top_margin = secao.bottom_margin = Cm(2.5)
    secao.left_margin = secao.right_margin = Cm(3.0)
    numero_de_pagina(secao)

    meta = dict(re.findall(r"^%\s*(\w+):\s*(.+)$", md, re.M))
    capa(doc, meta)
    blocos = [b.strip() for b in re.split(r"\n\s*\n", re.sub(r"^%.*$", "", md, flags=re.M)) if b.strip()]
    em_resumo = False
    for bloco in blocos:
        texto = " ".join(bloco.split())
        if bloco.startswith("## "):
            titulo(doc, texto[3:], 18)
        elif bloco.startswith("# "):
            em_resumo = texto[2:] == "Resumo"
            titulo(doc, texto[2:], 26 if em_resumo else 20)
        elif imagem := re.match(r"!\[(.+)\]\((.+?)\)\{largura=([\d.]+)\}", texto):
            legenda, caminho, largura = imagem.groups()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(6)
            p.add_run().add_picture(str((PASTA / caminho).resolve()), width=Cm(float(largura)))
            paragrafo(doc, legenda, 10, antes=2, depois=10, linha=1.0)
        elif bloco.startswith("["):  # referências: uma por linha
            for ref in bloco.splitlines():
                paragrafo(doc, ref.strip(), 10, WD_ALIGN_PARAGRAPH.LEFT, 0, 2, 1.0)
        elif em_resumo:
            paragrafo(doc, texto, 12, antes=0, depois=6)
        else:
            paragrafo(doc, texto, antes=0, depois=6)
    doc.save(destino)


def paginas(pdf: Path) -> int:
    return len(re.findall(rb"/Type\s*/Page(?!s)", pdf.read_bytes()))


def main() -> int:
    docx = PASTA / "artigo.docx"
    montar((PASTA / "artigo.md").read_text(encoding="utf-8"), docx)
    soffice = next(s for s in SOFFICE if s and Path(s).exists())
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(PASTA), str(docx)],
                   check=True, capture_output=True)
    n = paginas(PASTA / "artigo.pdf")
    print(f"{docx.name} e artigo.pdf gerados: {n} páginas")
    if not 2 <= n <= 6:
        print("ERRO: o artigo precisa ter de 2 a 6 páginas")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
