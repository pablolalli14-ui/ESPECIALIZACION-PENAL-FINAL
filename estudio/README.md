# Estudio en audio — Teoría del delito, una serie por autor

Cada autor tiene su propia serie de ~10 episodios, **sin mezclar autores**: los de Roxin son solo
Roxin, los de Otto solo Otto, etc. (coincide con la pauta del trabajo final: una sola línea doctrinal).
Reglas de redacción y estructura de cada guion: `GUIA_GUIONES.md`.

Carpeta por autor: `estudio/<autor>/NN-tema.md` (guion) → `NN-tema.mp3` (audio, no va a git).

## Roxin — *La teoría del delito en la discusión actual* (`estudio/roxin/`)

El libro es una colección de ensayos, así que la serie sigue lo que el libro trata. No incluye
acción, omisión ni imprudencia como temas propios (el libro no les dedica ensayo).

| Nº | Tema | Páginas del .txt |
|----|------|------------------|
| 01 | El sistema de Roxin: política criminal, dogmática y fines de la pena | 38-66 |
| 02 | El injusto: bien jurídico, riesgo permitido y libertad | 67-75 |
| 03 | Imputación objetiva y prohibición de regreso | 76-91 |
| 04 | Imputación al dolo en cursos causales anticipados | 92-102 |
| 05 | El dolo eventual | 103-114 |
| 06 | El error: de tipo, de prohibición y sobre causas de justificación | 115-129 |
| 07 | Justificación, exculpación y consentimiento | 130-162 |
| 08 | Culpabilidad y estado de necesidad exculpante | 163-198 |
| 09 | Tentativa: fundamento, comienzo, desistimiento, tentativa inidónea | 199-246 |
| 10 | Autoría y participación: dominio del hecho, de la organización, complicidad | 247-297 |

## Próximas series
Otto, Wessels, Frister, Hilgendorf, Jakobs: misma mecánica, con los temas según el índice de cada libro.
Antes de armar una serie, verificar que el `.txt` del autor esté completo (el de Roxin estaba cortado
en la página ~120 y se reextrajo del PDF de Drive).

## Cómo generar los audios

```
python3 -m pip install edge-tts
for f in estudio/roxin/*.md; do python3 scripts/md_to_audio.py "$f"; done
```

Opciones: `--voz es-AR-ElenaNeural` (voz de mujer), `--rate +10%` (más rápido), `--pausa 8`
(segundos de silencio en cada `[PAUSA]`).
