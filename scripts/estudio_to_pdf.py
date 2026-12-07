#!/usr/bin/env python3
"""Junta los guiones de estudio de un autor en un solo Markdown/PDF para leer.

Cero tokens: toma estudio/<autor>/NN-*.md, saca comentarios y marcas [PAUSA],
baja un nivel los títulos, arma un índice y lo pasa a PDF con md_to_pdf.py.

Uso:
    python3 scripts/estudio_to_pdf.py roxin ["Claus Roxin — La teoría del delito en la discusión actual"]

Escribe estudio/<autor>/RESUMEN_<AUTOR>.md y .pdf
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def clean(md: str) -> tuple[str, str]:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    md = re.sub(r"^\s*\[PAUSA\]\s*$\n?", "", md, flags=re.M | re.I)
    m = re.search(r"^# (.+)$", md, flags=re.M)
    title = m.group(1).strip() if m else "Episodio"
    md = re.sub(r"^(#{1,5}) ", lambda x: "#" + x.group(1) + " ", md, flags=re.M)
    # Preguntas de repaso: "Respuesta." en negrita para ubicarla rápido.
    md = re.sub(r"^Respuesta\.", "**Respuesta.**", md, flags=re.M)
    md = re.sub(r"^(Pregunta [a-zA-Záéíóú]+\.)", r"**\1**", md, flags=re.M)
    return title, md.strip()


def main():
    autor = sys.argv[1]
    titulo = sys.argv[2] if len(sys.argv) > 2 else autor.capitalize()
    d = ROOT / "estudio" / autor
    eps = sorted(p for p in d.glob("[0-9][0-9]-*.md"))
    if not eps:
        sys.exit(f"No hay guiones en {d}")
    partes, indice = [], []
    for p in eps:
        t, body = clean(p.read_text(encoding="utf-8"))
        indice.append(f"{len(indice) + 1}. {t}")
        partes.append(body)
    out = d / f"RESUMEN_{autor.upper()}.md"
    doc = [f"# {titulo}", "",
           "Resumen de estudio por temas de la teoría del delito. Solo este autor, "
           "sin mezclar con otros. Cada tema cierra con tres ideas clave y preguntas de repaso.",
           "", "## Índice", "", *indice, ""]
    for b in partes:
        doc += ['<div style="page-break-before: always"></div>', "", b, ""]
    out.write_text("\n".join(doc), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "md_to_pdf.py"), str(out)], check=True)
    print(f"OK -> {out.with_suffix('.pdf')}")


if __name__ == "__main__":
    main()
