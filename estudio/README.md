# Estudio en audio — Teoría del delito

Un episodio por **gran tema**, en el orden del análisis del delito. Cada guion (`episodios/NN-tema.md`)
dura 10-15 min y sigue la misma estructura: dónde estamos en el mapa → concepto → subtemas →
casos del banco → qué autor conviene → resumen en 3 ideas → preguntas con pausa.

Voz principal de cada episodio: el autor que `doctrina/_CRITERIO_SELECCION_AUTOR.json` recomienda
para ese estamento (Roxin en imputación objetiva, Frister en dolo, etc.), con el contraste breve de
los demás. Se arma por tema y no por capítulo porque el libro de Roxin es una colección de ensayos
(no sigue el orden del delito) y la síntesis de Otto es floja en tentativa y autoría.

| Nº | Tema | Subtemas | Estado |
|----|------|----------|--------|
| 01 | Mapa del delito y acción | estructura analítica, art. 34 CP, conceptos de acción, ausencia de acción | pendiente |
| 02 | Tipicidad objetiva | tipo, causalidad, delitos de resultado y de mera actividad | pendiente |
| 03 | Imputación objetiva | riesgo no permitido, realización del riesgo, fin de protección, prohibición de regreso, autopuesta en peligro | pendiente |
| 04 | Dolo y error de tipo | clases de dolo, dolo eventual vs. culpa consciente, error in persona, aberratio ictus, curso causal | **hecho (piloto)** |
| 05 | Imprudencia | deber de cuidado, previsibilidad, culpa consciente/inconsciente | pendiente |
| 06 | Omisión | omisión propia e impropia, posición de garante, injerencia | pendiente |
| 07 | Antijuridicidad | legítima defensa (propia y de terceros), estado de necesidad, consentimiento, elemento subjetivo, exceso (art. 35) | pendiente |
| 08 | Culpabilidad | imputabilidad, emoción violenta, error de prohibición, necesidad exculpante | pendiente |
| 09 | Tentativa | comienzo de ejecución, tentativa inidónea, delito putativo, desistimiento | pendiente |
| 10 | Autoría y participación | dominio del hecho, autoría mediata, coautoría, instigación, complicidad | pendiente |

## Cómo generar un audio

```
python3 -m pip install edge-tts
python3 scripts/md_to_audio.py estudio/episodios/04-dolo-y-error-de-tipo.md
```

Opciones: `--voz es-AR-ElenaNeural` (voz de mujer), `--rate +10%` (más rápido), `--pausa 8`
(segundos de silencio en cada `[PAUSA]`). Los MP3 no se suben a git.

Fuentes de los guiones: `doctrina/*/_synthesis.json`, `doctrina/_COMPARATIVA_teoria_del_delito.json`,
`doctrina/_CRITERIO_SELECCION_AUTOR.json`, `casos/`.
