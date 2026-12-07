#!/usr/bin/env python3
"""Convierte un guion de estudio en Markdown a MP3 con voz argentina (edge-tts, gratis).

Cero tokens de API: usa el servicio de voz de Microsoft Edge. Necesita internet.

Uso:
    python3 scripts/md_to_audio.py "estudio/episodios/01-dolo.md" [--voz es-AR-TomasNeural]
                                   [--rate +5%] [--pausa 6]

- Quita la sintaxis Markdown (#, **, listas, enlaces) para que no se lea en voz alta.
- Una línea que sea solo `[PAUSA]` inserta un silencio de --pausa segundos
  (para pensar la respuesta antes de escucharla). Requiere ffmpeg; sin ffmpeg
  la pausa se ignora y el audio sale igual.
- Escribe el MP3 al lado del .md (mismo nombre).

Voces útiles: es-AR-TomasNeural (hombre), es-AR-ElenaNeural (mujer).
Dependencia: python3 -m pip install edge-tts
"""
import argparse
import asyncio
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
from pathlib import Path

import edge_tts
import edge_tts.communicate as _comm

# Si hay un CA propio (proxy corporativo/cloud), edge-tts lo ignora porque usa certifi.
if os.environ.get("SSL_CERT_FILE"):
    _comm.SSL_CTX = ssl.create_default_context(cafile=os.environ["SSL_CERT_FILE"])

PAUSE_RE = re.compile(r"^\s*\[PAUSA\]\s*$", re.IGNORECASE)


def md_to_plain(md: str) -> str:
    t = md
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)           # comentarios
    t = re.sub(r"^---\s*$", "", t, flags=re.M)              # separadores
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)              # imágenes
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)          # enlaces
    t = re.sub(r"^#{1,6}\s*(.+)$", r"\1.", t, flags=re.M)   # títulos -> frase
    t = re.sub(r"^\s*[-*+]\s+", "", t, flags=re.M)          # viñetas
    t = re.sub(r"^\s*>\s?", "", t, flags=re.M)              # citas
    t = re.sub(r"[*_`]", "", t)                             # énfasis / código
    t = re.sub(r"\.\.+", ".", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def split_segments(md: str):
    """Divide el guion en tramos de texto separados por [PAUSA]."""
    segs, cur = [], []
    for line in md.splitlines():
        if PAUSE_RE.match(line):
            segs.append("\n".join(cur)); cur = []
        else:
            cur.append(line)
    segs.append("\n".join(cur))
    return [md_to_plain(s) for s in segs]


async def tts(text: str, out: Path, voz: str, rate: str):
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    com = edge_tts.Communicate(text, voz, rate=rate, proxy=proxy)
    await com.save(str(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("--voz", default="es-AR-TomasNeural")
    ap.add_argument("--rate", default="+0%")
    ap.add_argument("--pausa", type=float, default=6.0)
    ap.add_argument("--out")
    a = ap.parse_args()

    src = Path(a.md)
    out = Path(a.out) if a.out else src.with_suffix(".mp3")
    segs = split_segments(src.read_text(encoding="utf-8"))
    ffmpeg = shutil.which("ffmpeg")

    if not ffmpeg or len(segs) == 1:
        asyncio.run(tts("\n\n".join(s for s in segs if s), out, a.voz, a.rate))
        print(f"OK -> {out}")
        return

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        silence = td / "silence.mp3"
        subprocess.run([ffmpeg, "-loglevel", "error", "-f", "lavfi", "-i",
                        "anullsrc=r=24000:cl=mono", "-t", str(a.pausa),
                        "-c:a", "libmp3lame", "-b:a", "48k", str(silence)], check=True)
        parts = []
        for i, s in enumerate(segs):
            if s:
                p = td / f"seg_{i:03d}.mp3"
                asyncio.run(tts(s, p, a.voz, a.rate))
                parts.append(p)
            if i < len(segs) - 1:
                parts.append(silence)
        lst = td / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts), encoding="utf-8")
        subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                        "-i", str(lst), "-c:a", "libmp3lame", "-b:a", "48k", str(out)],
                       check=True)
    print(f"OK -> {out}")


if __name__ == "__main__":
    sys.exit(main())
