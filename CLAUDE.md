# Proyecto: Especialización Penal — banco de casos, doctrina y pipeline de PDFs

Base de conocimiento para el **Trabajo Final** de la Carrera de Especialización en
Derecho Penal (UBA): almacena los **casos** que suelen tomarse, **cómo se resuelven**
(trabajos-modelo aprobados + síntesis de doctrina) y la **doctrina** de los autores de
referencia, todo procesado una sola vez con un pipeline eficiente en tokens.

## Regla de lectura de PDFs (importante, ahorro de tokens)

**Nunca leas archivos `.pdf` directamente para trabajo de texto completo.**

Para cada PDF debe existir, al lado, un `.txt` pre-extraído (texto plano) y, cuando se
necesite reutilizar el contenido entre sesiones, un `*_synthesis.json` (síntesis
estructurada).

Cómo trabajar:
- Para **análisis o lectura de contenido** → lee el `.txt`.
- Para **reutilizar** lo ya procesado (resúmenes, posturas de autor, conceptos) → lee el
  `*_synthesis.json` si existe. Es casi gratis en tokens y debe ser la primera fuente.
- Solo usa el **MCP `pdf-reader`** para lecturas puntuales de páginas o búsquedas.

Si falta un `.txt` para un PDF con texto, genéralo (no cuesta tokens de API):

```
python3 scripts/extract_pdf.py "<archivo>.pdf"
```

Si el PDF es un **escaneo de imágenes** (pypdf devuelve 0 páginas con texto), usa OCR
(requiere Tesseract + datos de idioma `spa`; en este entorno están instalados):

```
python3 scripts/ocr_pdf.py "<archivo>.pdf" --lang spa --dpi 300
```

> Los libros de doctrina se aportaron por Google Drive. Como son PDFs muy grandes
> (17–62 MB), su texto se obtuvo con el MCP de Drive (`read_file_content`, que hace la
> extracción del lado del servidor y guarda el resultado en un archivo) y se copió al
> `.txt` de cada autor. No hace falta el PDF binario en el repo. Si `read_file_content`
> devuelve vacío o falla por tamaño (pasó con Otto, 62 MB): en Drive, clic derecho
> sobre el PDF → *Abrir con* → *Documentos de Google* (convierte y hace OCR del lado
> de Google si es un escaneo); luego leer ese Google Doc con `read_file_content`, que
> no tiene el límite de tamaño del PDF binario. El texto resultante puede tener ruido
> de OCR (columnas mezcladas, palabras cortadas) — avisar en la síntesis si la calidad
> es desigual por estamento.

Para sintetizar un `.txt` largo: trocearlo con `python3 scripts/chunk_txt.py "<archivo>.txt"`
y ejecutar un pase map-reduce (subagentes Haiku por chunk → pase final que escribe
`<archivo>_synthesis.json`). Para convertir una síntesis a Markdown/PDF legible, usar
`scripts/synthesis_to_md.py` + `scripts/md_to_pdf.py`.

## Pipeline / herramientas

- MCP de PDF: `@sylphx/pdf-reader-mcp` (`.mcp.json`, se lanza con `npx`; requiere Node).
- Extracción local: `scripts/extract_pdf.py` (`pypdf`).
- OCR de escaneos: `scripts/ocr_pdf.py` (PyMuPDF + pytesseract).
- Troceado para síntesis: `scripts/chunk_txt.py`.
- Síntesis legible: `scripts/synthesis_to_md.py` (un `_synthesis.json` → `.md`).
- Markdown → PDF: `scripts/md_to_pdf.py` (`markdown` + `xhtml2pdf`, sin deps de sistema).
- Índice del banco de casos: `scripts/build_casos_index.py` (cero tokens; lee los
  `casos/*/caso.json` y escribe `casos/_INDEX.json`).

Dependencias de Python en `requirements.txt` (`python3 -m pip install -r requirements.txt`).
En este entorno Linux los scripts se corren con `python3` (el `py` de la doc es el
launcher de Windows).

## Reglas del Trabajo Final (`pautas/`)

`pautas/PAUTAS_TRABAJO_FINAL.md` es el **checklist rector** (transcripción de la pauta
estricta de la cátedra). Reglas duras: estructura fija (Sumario · Introducción · Planteo
del problema · Solución dogmática · Conclusiones · Bibliografía), **una sola línea
doctrinal sin mezclar autores**, sin jurisprudencia / derecho comparado / tratados /
discusión procesal / discusión constitucional / códigos de otros países / criminología;
no estipular pena; no elaborar sentencia ni defensa; **no modificar los hechos**; notas
al pie solo bibliográficas; ~10 páginas.

`pautas/_SEÑALES_INSTITUTOS.json` es una checklist de patrones narrativos → institutos
dogmáticos típicos (desajuste dolo/resultado, dolus generalis, legítima defensa y sus
patologías, tentativa inidónea/supersticiosa, imputabilidad/emoción violenta, aportes
de terceros, consentimiento), extraída de los 14 casos ya cargados. Apoya la detección
de institutos al leer un enunciado nuevo (Paso 1 del skill); no reemplaza la lectura
del caso concreto.

## Banco de casos (`casos/`)

Un caso por carpeta `casos/<slug>/`:
- `caso.json` — enunciado **literal** + sujetos + `institutos_dogmaticos` +
  `problema_central` + `lineas_solucion` (por autor, se completan de a poco).
- `resoluciones/` — trabajos-modelo aprobados de ese caso (`<alumno>.txt`) +
  `_modelos.json` (autores usados, tesis, estructura, resultado). Los modelos sirven
  como referencia de **estructura y razonamiento**; ojo: algunos comparan autores, cosa
  que la pauta vigente prohíbe (usar solo como modelo estructural).
- Índice maestro `casos/_INDEX.json` (regenerar con `build_casos_index.py`): lista
  liviana + índice invertido `por_instituto` (instituto dogmático → casos).

`casos/_RECOMENDACIONES_AUTOR.json` guarda, por caso, la recomendación de autor
con su justificación puntual (no la lectura mecánica del criterio general, sino
aplicada al instituto concreto de cada caso). El campo `autor`/`justificacion` de
cada entrada se redacta a mano tras analizar el caso. Se renderiza como Parte 5
de `doctrina/GUIA_AUTORES_INSTITUTOS.md/.pdf` (no como archivo aparte): ahí se
cruza con cada `caso.json` para mostrar el enunciado en un recuadro justo arriba
de la recomendación. Regenerar la guía tras agregar un caso nuevo o cambiar una
recomendación.

Esquema completo de `caso.json` y flujo de resolución: skill `resolver-caso-penal`.

## Doctrina (`doctrina/`)

Una carpeta por autor (`frister`, `otto`, `roxin`, `jakobs`, `wessels`, `hilgendorf`),
con el `.txt` del libro y su `<archivo>_synthesis.json` (+ render `.md`/`.pdf`). La
síntesis está orientada a la teoría del delito: `estructura_delito` (postura del autor
en cada estamento: acción, tipicidad objetiva, imputación objetiva, tipo subjetivo/dolo,
error de tipo, antijuridicidad, culpabilidad, error de prohibición, tentativa, autoría y
participación), `posturas_debates`, `glosario` y `capitulos`.

`doctrina/_COMPARATIVA_teoria_del_delito.json` (+ render) contrasta a los 6 autores por
etapa de la teoría del delito — **material de referencia rápida para estudiar y para
elegir la línea**; NO se copia al trabajo (que exige una sola línea).

`doctrina/_CRITERIO_SELECCION_AUTOR.json` recomienda, por etapa de la teoría del
delito y por instituto específico, qué autor conviene usar como línea única —
combina la comparativa teórica con evidencia empírica (qué autor usaron los
modelos aprobados para institutos similares). Es un default razonado, no una regla
rígida: el skill lo consulta y **siempre se lo muestra al usuario para confirmar**
antes de redactar.

`doctrina/GUIA_AUTORES_INSTITUTOS.md/.pdf` es el documento maestro de estudio,
compuesto sin tokens nuevos (`scripts/guia_autores_institutos.py`) a partir de
las síntesis + la comparativa + el criterio de selección + las recomendaciones
por caso: Parte 1 (perfil de cada autor), Parte 2 (postura por estamento de la
teoría del delito), Parte 3 (glosario combinado), Parte 4 (cómo elegir autor por
estamento) y Parte 5 (recomendación de autor por cada caso del banco, con el
enunciado en un recuadro junto a la justificación). Regenerar tras agregar o
editar una síntesis, el criterio, o un caso/recomendación nuevos.

`doctrina/_auxiliar/` guarda material complementario que no es la postura de un
autor de línea (ni un caso): p. ej. `esquema_general_cp_argentino.json` (+ render),
un mapa mnemotécnico de la teoría del delito referido a los artículos del Código
Penal argentino (art. 34 y ss.), útil como checklist estructural independiente de
la línea doctrinal elegida.
`doctrina/_auxiliar/feijoo/`: Feijoo, *Imputación objetiva en el Derecho penal económico y
empresarial* (InDret 2/2009) + resumen de la cátedra, material de la materia de imputación
objetiva que Pablo cursó en 2025 (ver `casos/caso-influencer-vegano/`); texto + síntesis corta.
No es autor de línea.

**Estado de fuentes:** los 6 autores de línea están sintetizados. Frister: el PDF es escaneo desde la p. 163; el texto de ahí en adelante se obtuvo por OCR local (Tesseract) sobre pedazos del PDF de menos de 10 MB bajados de Drive (el conector no baja archivos de más de 10 MB), y la síntesis se rehízo el 10-dic-2026 con ese texto. Antes, la síntesis de Frister desde el cap. 8 estaba armada sobre el índice, no sobre el texto. La entrada de Frister en `_COMPARATIVA_teoria_del_delito.json` y en `_CRITERIO_SELECCION_AUTOR.json` todavía es la vieja. Otto (62 MB, PDF
no descargable por tamaño) se resolvió convirtiendo el PDF a Google Doc desde Drive
("Abrir con → Documentos de Google", que dispara OCR del lado de Google) y leyendo
el documento resultante — método recomendado para cualquier libro grande futuro que
falle por tamaño. Su síntesis tiene calidad desigual por ruido de OCR (ver
`doctrina/otto/_PENDIENTE.md`): sólida en acción, tipicidad, imputación objetiva,
dolo, error de tipo, antijuridicidad, culpabilidad y error de prohibición; sin
síntesis confiable en tentativa y autoría/participación.

Rafecas — *Derecho penal sobre bases constitucionales* (Didot, 2021): extraído el
11-dic-2026. El PDF de 41 MB estaba compartido por enlace, así que se bajó directo
(`drive.usercontent.google.com/download?id=...&confirm=t`) y se le hizo OCR local; texto y
síntesis en `doctrina/_auxiliar/rafecas/`, serie de estudio de 14 episodios en
`estudio/rafecas/`. Es material de **base** para entender la estructura de la teoría del
delito con el CP argentino; su enfoque constitucional no puede ser la línea única del
trabajo final (la pauta prohíbe discusión constitucional), así que no es una 7ª línea de autor.

Jakobs: el `.txt` viejo solo tenía tapa, índice y el comienzo del apartado 1, y la síntesis vieja
estaba armada sobre el índice. El 12-dic-2026 se rehízo todo con OCR local del escaneo de la
**Parte I** en Drive (link compartido, 549 pp.; apartados 1-13, libro pp. 1-521; página del libro =
pdf − 31) y se sumó `jakobs-imputacion-objetiva.txt` (*La imputación objetiva en el Derecho penal*,
Ad-Hoc 1996). Falta la **Parte II** (apartados 14-33: culpabilidad, error de prohibición,
tentativa, autoría y participación, omisión): en Drive no está. Serie de 10 episodios en
`estudio/jakobs/`. Las entradas de Jakobs en `_COMPARATIVA_teoria_del_delito.json` y
`_CRITERIO_SELECCION_AUTOR.json` todavía son las viejas.

Hilgendorf / Valerius: el `.txt` viejo llegaba a la p. 137 (extracción de Drive) y la síntesis vieja
se apoyaba en el índice para los §§ 6-15. El 12-dic-2026 se completó el texto con OCR local
(pp. 138-357, marcas `[p. N]`) y se rehízo la síntesis con el libro entero. Serie de 15 episodios en
`estudio/hilgendorf/`. Sus entradas en `_COMPARATIVA_teoria_del_delito.json` y
`_CRITERIO_SELECCION_AUTOR.json` todavía son las viejas.

Wessels: el `.txt` viejo terminaba en la p. 131 del pdf (mitad del § 5). El 13-dic-2026 se sacó el texto
completo (626 pp., texto nativo, sin OCR) de una copia temporal del PDF en Drive compartida por enlace, que
después se mandó a la papelera; página del libro = pdf − 55. La síntesis se rehízo con el libro entero
(§§ 1-20). Serie de 20 episodios en `estudio/wessels/`. Sus entradas en `_COMPARATIVA_teoria_del_delito.json`
y `_CRITERIO_SELECCION_AUTOR.json` todavía son las viejas.

Libros escaneados en general: si el PDF de Drive pesa más de 10 MB y no está compartido
por enlace, pedir al usuario los pedazos de menos de 10 MB (así se hizo con Frister);
OCR con dos páginas por hoja: script de recorte por mitades + Tesseract `spa` con
`OMP_THREAD_LIMIT=1` para no trabar procesos en paralelo.

## Skill de resolución (`.claude/skills/resolver-caso-penal/`)

De un enunciado produce un borrador del trabajo final respetando `pautas/`: elige UNA
línea de autor, usa su `_synthesis.json` como fuente, se apoya en `casos/_INDEX.json`
para hallar precedentes de estructura, y entrega en Markdown/texto plano (no PDF, salvo
pedido) para pegar en Word con el formato exigido.

## Cómo contestarle a Pablo (igual en todos sus repos)

- **Ir al punto.** Por defecto, la respuesta corta es la correcta: el dato, el porqué en una línea y qué sigue.
- **Una próxima acción concreta por vez.** Nada de listas eternas. No anticipar la profundización: si Pablo quiere más, lo pide.
- **Lenguaje simple y directo**, sin muletillas de IA ("no es X, es Y", frases grandilocuentes). No recapitular lo ya dicho.
- **El detalle va al repo, no a la respuesta.**
- **Si Claude no coincide, lo discute** con argumentos y datos, aunque Pablo ya haya decidido. No le da la razón por cortesía (Pablo, 23-oct). Si Pablo decide igual, se respeta y queda anotado el desacuerdo.

## Git: todo termina en `main`, sin PR

Pablo trabaja solo: no hay quien revise un PR, y los PR que quedaban abiertos eran trabajo
perdido. Lo que no está en `main` no existe. Por eso:

1. Se trabaja en la rama de la sesión.
2. Al cerrar cada tema —y **siempre** antes de terminar la sesión— se lleva a `main`:
   ```bash
   git fetch origin main && git merge origin/main   # sólo si main avanzó
   git push origin HEAD:main                        # fast-forward; nunca --force
   git push -u origin HEAD                          # la rama queda igual a main
   ```
3. La respuesta dice qué quedó en `main`, para que sea revisable y reversible (`git revert`).
4. **No se abren PR** salvo que Pablo lo pida. **Nunca** force-push a `main`.
5. Si algo no está listo para `main`, se dice explícitamente y por qué. El silencio no es opción.
