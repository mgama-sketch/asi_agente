# Agente ASI · RAG + Sistema Experto para reglamentos académicos

**Opción 9 — Agentes Inteligentes para apoyo con reglamentos académicos de ASI**

**Curso:** Sistemas Inteligentes Computacionales
**Profesor:** Néstor Darío Duque Méndez
**Autores:** Manuela Gama Peña · Franklin Alfonso Libreros
**Universidad Nacional de Colombia — Sede Manizales**
**Programa:** Administración de Sistemas Informáticos

---

## 1. Problema y objetivo

Los estudiantes no encuentran con facilidad la información que necesitan en
reglamentos, normativas, formatos de trámite, calendarios y procedimientos
administrativos. La información está dispersa en PDF y en preguntas frecuentes,
y una búsqueda por palabras clave no responde preguntas como *«¿puedo cancelar
una asignatura en la semana 12?»*.

Este proyecto construye un **agente conversacional** que:

1. **Responde preguntas documentales** con RAG: indexa el corpus en una base
   vectorial, recupera fragmentos y genera respuestas **fundamentadas y citadas**.
2. **Decide con reglas institucionales** mediante un sistema experto: si el
   estudiante entrega sus datos, el agente aplica reglas trazables en lugar de
   dejar la decisión al LLM.
3. **Responde procedimientos** (pasos, documentos, fuentes) desde un catálogo
   declarativo.
4. **Resume normativa** de forma automática con IA generativa.

> Principio de diseño: **el LLM redacta, las reglas deciden y las fuentes
> verifican**. El modelo nunca inventa un umbral ni una decisión académica.

---

## 2. Correspondencia con la Opción 9

| Componente exigido | Implementación en este repositorio |
|---|---|
| RAG: indexación de reglamentos en base vectorial | `src/base_vectorial.py`, `src/embeddings.py` (FAISS + sentence-transformers) |
| RAG: recuperación de fragmentos relevantes | `src/recuperacion.py` (búsqueda densa y híbrida densa + TF-IDF con fusión RRF) |
| RAG: generación de respuestas fundamentadas | `src/generacion_respuestas.py` (prompt con citas obligatorias y abstención) |
| Sistemas expertos: reglas institucionales | `src/experto/motor.py` (encadenamiento hacia adelante, traza, conflictos) y `data/reglas.json` |
| IA generativa: respuestas naturales | `src/generacion_respuestas.py` (OpenRouter, temperatura 0) |
| IA generativa: resumen automático de normativas | `resumir_normativa()` con prompt específico y respaldo extractivo sin LLM |
| Agente que integra todo | `src/agente.py` (clasificador de intención + composición de respuestas) |

---

## 3. Arquitectura

```
                         Pregunta del estudiante
                                  |
                                  v
                 +----------------------------------+
                 |  Clasificador de intención       |
                 |  src/agente.py                   |
                 +----------------------------------+
                    |            |             |
      decisión + perfil    trámite/pasos   pregunta abierta
                    |            |             |
                    v            v             v
          +--------------+  +-----------+  +------------------+
          | Sistema      |  | Catálogo  |  | RAG              |
          | experto      |  | de proce- |  | índice vectorial |
          | reglas.json  |  | dimientos |  | + recuperación   |
          | parametros   |  | reglas.   |  | + LLM con citas  |
          +--------------+  +-----------+  +------------------+
                    |            |             |
                    +------------+-------------+
                                  |
                                  v
                 Respuesta + decisión + fuentes verificables
```

### Modos de respuesta (`consultar`)

| Modo | Cuándo | Quién responde |
|---|---|---|
| `experto` | La pregunta es una decisión (*¿puedo…?*, *¿procede…?*) **y** hay perfil | Motor de reglas |
| `experto_sin_datos` | La pregunta es una decisión pero **no** hay perfil | El agente pide los hechos y añade la respuesta documental |
| `procedimiento` | La pregunta pide pasos, documentos o trámite | Catálogo de procedimientos |
| `documental` | Pregunta abierta sobre la normativa | Pipeline RAG |

---

## 4. Estructura del repositorio

```
asi_agente/
├── data/
│   ├── documentos_fuente/          # corpus: 5 PDF + 1 DOCX (con extensión .md)
│   ├── reglas.json                 # 8 reglas + 3 procedimientos, cada uno con fuente
│   ├── parametros.json             # umbrales institucionales (null = no configurado)
│   ├── parametros_ejemplo.json     # umbrales hipotéticos SOLO para demostración
│   ├── perfiles_ejemplo.json       # 7 perfiles de estudiante
│   ├── preguntas_evaluacion.json   # protocolo de 9 preguntas (3+3+3)
│   └── hipotesis.json              # hipótesis de las configuraciones R0/R1/R2/C0
├── src/
│   ├── agente.py                   # clasificador de intención y composición
│   ├── experto/
│   │   ├── motor.py                # motor de reglas con traza y resolución de conflictos
│   │   └── reglas.py               # carga y validación de reglas y parámetros
│   ├── carga_documentos.py         # extracción y limpieza del corpus
│   ├── procesamiento_texto.py      # fragmentación con solapamiento y metadatos
│   ├── base_vectorial.py           # índice FAISS con caché por huella
│   ├── recuperacion.py             # búsqueda densa e híbrida + contexto
│   ├── generacion_respuestas.py    # LLM, citas, abstención y resumen
│   ├── evaluacion.py               # protocolo, rúbrica y métricas
│   ├── experimentos.py             # comparaciones E1/E2 de la evaluación
│   ├── figuras.py                  # figuras del informe
│   └── main.py                     # interfaz de línea de comandos
├── tests/                          # 28 pruebas unitarias sin API
├── resultados/
│   ├── ingesta.json                # estadísticas reales del corpus
│   ├── corridas.jsonl / .csv       # 54 corridas registradas
│   ├── tabla_resultados.csv        # respuesta por pregunta y configuración
│   ├── resumen_configuraciones.csv # tabla de métricas por configuración
│   ├── evaluacion_manual.csv       # rúbrica diligenciada a mano
│   ├── revision_respuestas.md      # revisión respuesta por respuesta
│   ├── metricas_evaluacion.md      # resumen generado por `metricas`
│   ├── evaluacion_experta.md/.csv  # decisiones de los 8 perfiles (sin API)
│   └── figuras/                    # figuras del informe
├── scripts/crear_notebook.py       # genera Agente_ASI.ipynb
├── scripts/generar_guion_docx.py   # convierte guion o informe a DOCX
├── scripts/evaluar_experto.py      # evalúa los perfiles sin API
├── informe/Informe_Agente_ASI.*    # documento de análisis y diseño
├── informe/Guion_Agente_ASI.*      # guion de sustentación (MD, DOCX y PDF)
├── requirements.txt
├── .env.example                    # plantilla; el .env real nunca se sube
└── README.md
```

---

## 5. Puesta en marcha

### 5.1 Local

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # y escriba su OPENROUTER_API_KEY
```

El sistema experto funciona **sin clave y sin internet**:

```bash
python -m src.main demo
python -m unittest discover -s tests -t .
```

### 5.2 Google Colab

Abra `Agente_ASI.ipynb`. El notebook clona el repositorio, instala las
dependencias y lee la clave de los secretos de Colab (`OPENROUTER_API_KEY`).
No hay claves escritas en el notebook ni en el código.

---

## 6. Uso

| Comando | Qué hace |
|---|---|
| `python -m src.main ingesta` | Carga el corpus y escribe `resultados/ingesta.json` |
| `python -m src.main indexar --configs R0,R1,R2` | Construye los índices vectoriales |
| `python -m src.main reglas` | Lista las 8 reglas con su fuente y los umbrales configurados |
| `python -m src.main demo` | Evalúa los 8 perfiles con los dos juegos de parámetros (sin API) |
| `python -m src.main experto --perfil practica_ok` | Aplica las reglas a un perfil y muestra la traza |
| `python -m src.main experto --perfil practica_ok --parametros data/parametros_ejemplo.json` | Igual, con un umbral de práctica más exigente |
| `python scripts/evaluar_experto.py` | Genera `resultados/evaluacion_experta.md` (sin API) |
| `python -m src.main consultar --pregunta "¿Puedo inscribir la práctica?" --perfil practica_ok` | Respuesta del agente (experto o RAG según la intención) |
| `python -m src.main consultar --pregunta "¿Cuándo inicia el periodo 2026-2?"` | Respuesta documental con RAG |
| `python -m src.main resumir --consulta "cancelación de asignaturas"` | Resumen automático con IA generativa |
| `python -m src.main resumir --consulta "cancelación" --sin-llm` | Resumen extractivo, sin API |
| `python -m src.main evaluar --configs R0,R1,R2,C0` | Ejecuta el protocolo de 9 preguntas |
| `python -m src.main metricas` | Recalcula tablas y métricas |
| `python -m src.main todo` | Ingesta + índices + evaluación |

Los perfiles disponibles son: `practica_ok`, `practica_sin_creditos`,
`practica_sin_desglose`, `cancelacion_post50`, `cancelacion_post50_aprobada`,
`grado_ok`, `nota_baja` y `matricula_incompleta`. También puede pasar la ruta de
un JSON propio con la clave `hechos`.

---

## 7. Sistema experto

### 7.1 Reglas y fuentes

| ID | Regla | Fuente citada |
|---|---|---|
| `R-NOTA-01` | Nota mínima aprobatoria (escala 0.0–5.0) | `estatuto_estudiantil.pdf`, p. 7, Art. 30 |
| `R-EVAL-01` | Mínimo de 3 evaluaciones ordinarias por asignatura | `estatuto_estudiantil.pdf`, p. 6, Art. 27 |
| `R-CAN-01` | Cancelación antes del 50 % del periodo: no exige Consejo | `estatuto_estudiantil.pdf`, p. 4, Art. 15 |
| `R-CAN-02` | Cancelación desde el 50 %: exige Consejo y mínimo de créditos | `estatuto_estudiantil.pdf`, Arts. 10 y 15 |
| `R-PRA-01` | Créditos del componente profesional para la práctica (63 = 77 % de 82) | `MallaCurricularAcuerdo05del2023.pdf`, p. 1, prerrequisito C |
| `R-PRA-02` | Matrícula vigente para inscribir la práctica | `estatuto_estudiantil.pdf`, Arts. 9 y 10 |
| `R-GRA-01` | Requisitos de grado: créditos + requisitos adicionales | `estatuto_estudiantil.pdf`, p. 11, Art. 52 |
| `R-MAT-01` | Matrícula inicial: documentos + pago + inscripción | `InstructivoMatriula.pdf`, p. 3; Estatuto, Art. 13 |

Cada regla contiene `cuando` (disparadores), `requiere` (condiciones
necesarias), `entonces` / `alternativa` (conclusión) y `fuente` (archivo,
localizador y cita). El motor **valida** las reglas al cargarlas: identificadores
únicos, operadores permitidos y estructura completa.

### 7.2 Motor

- **Encadenamiento hacia adelante:** una conclusión se convierte en hecho y
  puede activar otra regla (por ejemplo, `practica.habilitada` activa
  `R-PRA-02`).
- **Traza:** por cada regla se registra cada condición con su valor actual, el
  valor esperado, el resultado y si el valor venía de un hecho o de un
  parámetro.
- **Resolución de conflictos:** si dos reglas concluyen valores distintos para
  el mismo campo, gana la de mayor prioridad y el conflicto se reporta; la regla
  perdedora queda marcada como `conflicto` y no se vuelve a aplicar.
- **Operadores:** `==`, `!=`, `>`, `>=`, `<`, `<=`, `in`, `not_in`, `existe`.
- **Prioridad de estados:** un `False` explícito manda sobre un dato faltante;
  así el motor no oculta un incumplimiento por falta de otro dato.

### 7.3 Política de umbrales: sólo lo documentado

`data/parametros.json` contiene los umbrales institucionales, todos con fuente:

```json
{
  "academico": { "nota_minima": 3.0, "evaluaciones_minimas": 3 },
  "practica": {
    "creditos_profesionales_min": 63,
    "componente_profesional_total": 82
  },
  "cancelacion": { "minimo_creditos": 10 },
  "grado": { "pct_min": 100 }
}
```

| Parámetro | Valor | Fuente |
|---|---|---|
| `academico.nota_minima` | 3.0 | Estatuto, Art. 30 |
| `academico.evaluaciones_minimas` | 3 | Estatuto, Art. 27 |
| `practica.creditos_profesionales_min` | 63 (77 % de 82) | Malla, prerrequisito C de Práctica |
| `cancelacion.minimo_creditos` | 10 | Estatuto, Art. 10 |
| `grado.pct_min` | 100 % | Estatuto, Art. 52 |

Un `null` significaría **no configurado**: el motor marcaría la regla como
`no_configurada` y no concluiría. Hoy no hay ningún `null`, porque cada umbral
está respaldado por un documento del corpus.

`data/parametros_ejemplo.json` **no** contiene valores institucionales: sube el
requisito de práctica a 74 créditos (90 % del componente) para demostrar que el
motor es parametrizable. Cambiar ese archivo cambia la decisión sin tocar el
código.

### 7.4 Demostración real (`python -m src.main demo`)

```
=== parametros.json (umbrales documentados) ===
  practica_ok                      -> practica.habilitada=True, practica.puede_inscribir=True
  practica_sin_creditos            -> practica.habilitada=False
  practica_sin_desglose            -> sin decisión · faltan datos: R-PRA-01
  cancelacion_post50               -> cancelacion.procede=False
  cancelacion_post50_aprobada      -> cancelacion.procede=True
  grado_ok                         -> grado.habilitado=True
  nota_baja                        -> asignatura.evaluaciones_cumple=False, asignatura.aprobada=False
  matricula_incompleta             -> matricula.procede=False

=== parametros_ejemplo.json (escenario más exigente) ===
  practica_ok                      -> practica.habilitada=False
  practica_sin_creditos            -> practica.habilitada=False
  practica_sin_desglose            -> sin decisión · faltan datos: R-PRA-01
  cancelacion_post50               -> cancelacion.procede=False
  cancelacion_post50_aprobada      -> cancelacion.procede=True
  grado_ok                         -> grado.habilitado=True
  nota_baja                        -> asignatura.evaluaciones_cumple=False, asignatura.aprobada=False
  matricula_incompleta             -> matricula.procede=False
```

El caso `practica_sin_desglose` muestra la otra abstención honesta: si el perfil
no trae los créditos del componente profesional, el motor no supone el dato y
pide el desglose. La diferencia entre los dos juegos de parámetros es
deliberada: el umbral es configurable, la decisión no está escrita en el código.

---

## 8. RAG y evaluación

- **Corpus:** 6 documentos (5 PDF + 1 DOCX de preguntas frecuentes) del programa
  de Administración de Sistemas Informáticos. El DOCX está guardado con
  extensión `.md`, pero el cargador detecta el formato por los bytes de cabecera,
  no por la extensión.
- **Fragmentación:** 400/60 tokens para R0 y R2; 200/30 para R1, con metadatos
  de archivo, página o sección.
- **Índice:** FAISS con embeddings multilingües
  (`paraphrase-multilingual-MiniLM-L12-v2`).
- **Recuperación:** densa (coseno) en R0/R1; híbrida densa + TF-IDF con fusión
  por rangos recíprocos (RRF) en R2.
- **Generación:** OpenRouter, temperatura 0, citas `[F#]` obligatorias y frase
  exacta de abstención cuando la evidencia no alcanza.
- **Protocolo:** 9 preguntas (3 documentales, 3 multicriterio y 3 sin respuesta)
  × 4 configuraciones = 36 corridas, más los experimentos E1/E2.

Corrida de referencia del motor RAG con este mismo corpus (54 ejecuciones
registradas; se reproduce con `python -m src.main evaluar`):

| Config | Evidencia recuperada (de 6) | Corrección (de 6) | Citas respaldadas | Abstención (de 3) |
|---|---|---|---|---|
| C0 (sin RAG) | — | 2/6 (33.3 %) | no aplica | 0/3 |
| R0 (base) | 4/6 | 3/6 (50.0 %) | 4/5 (80 %) | 3/3 |
| R1 (200/30) | 3/6 | 3/6 (50.0 %) | 5/5 (100 %) | 3/3 |
| R2 (híbrida) | **5/6** | **4/6 (66.7 %)** | **6/6 (100 %)** | 3/3 |

La lectura honesta: R2 es la mejor configuración en cobertura y citas, pero
**no responde correctamente las 6 preguntas**; el sistema no es perfecto y el
informe lo dice. Las preguntas sin respuesta se abstienen en las tres
configuraciones con recuperación, que era el comportamiento esperado.

La evaluación de calidad de respuesta es **manual** (rúbrica de
`resultados/evaluacion_manual.csv`); el detector automático de abstención y de
citas es solo una ayuda reproducible, no un jurado.

El **componente experto** se evalúa aparte, sin API, con
`python scripts/evaluar_experto.py`: 8 perfiles × 8 reglas, **0 umbrales sin
configurar**, **7 de 8 perfiles con al menos una decisión** y el octavo pidiendo
el desglose de créditos. La tabla completa queda en
`resultados/evaluacion_experta.md`.

---

## 9. Pruebas

```bash
python -m unittest discover -s tests -t .
```

29 pruebas, sin API ni red:

- `tests/test_motor.py`: operadores, datos faltantes, encadenamiento,
  conflictos de prioridad, parámetros no configurados y validación de reglas.
- `tests/test_reglas_institucionales.py`: estructura de las 8 reglas, fuentes
  obligatorias, perfiles reales, porcentajes de créditos calculados, decisión
  con umbrales documentados, umbral configurable y perfil sin desglose.

---

## 10. Limitaciones declaradas

1. **El perfil debe traer el desglose de créditos por componente.** Si sólo
   informa créditos totales, `R-PRA-01` queda en `datos_faltantes` y el agente
   pide el dato; no lo estima.
2. **La calidad de respuesta se evalúa manualmente.** El protocolo tiene 9
   preguntas: es una muestra defendible, no un benchmark exhaustivo.
3. **El corpus es finito.** Si una pregunta exige un documento que no está en
   `data/documentos_fuente`, el agente debe abstenerse.
4. **El LLM puede variar entre corridas** aunque la temperatura sea 0. Los
   números de la tabla son de una corrida registrada, no una garantía.
5. **La recuperación híbrida no siempre gana:** en preguntas puramente
   conceptuales puede introducir ruido léxico. Por eso se reportan R0, R1 y R2.
6. **El agente no reemplaza la Secretaría.** Decide con las reglas y fuentes
   disponibles; los casos excepcionales requieren revisión humana.

---

## 11. Seguridad y ética

- Ninguna clave API está en el repositorio. `.env` está en `.gitignore` y el
  notebook pide la clave en tiempo de ejecución.
- El prompt trata los fragmentos como **datos**, nunca como instrucciones, para
  reducir inyección de prompt desde documentos.
- El agente cita la fuente de cada afirmación y se abstiene si no hay evidencia.
- Los perfiles de ejemplo son ficticios; no contienen datos personales reales.

---

## 12. Cómo defender este proyecto en tres frases

1. **El RAG encuentra y cita** la norma; el sistema experto **aplica y explica**
   la regla; la IA generativa **redacta** la respuesta y resume la normativa.
2. Cuando falta un umbral o un dato, el agente **no adivina**: dice exactamente
   qué falta y por qué no puede decidir.
3. La evaluación es reproducible y honesta: R2 mejora la cobertura y las citas,
   pero el sistema aún falla en 2 de 6 preguntas corregibles y eso se reporta.

---

## 13. Material de sustentación

- `Agente_ASI.ipynb`: cuaderno ejecutable con la demostración completa (38
  celdas, 19 de código).
- `informe/Guion_Agente_ASI.md`: guion celda por celda con salidas esperadas,
  los seis números clave, 30 preguntas probables del profesor y plan B.
- `informe/Guion_Agente_ASI.docx` y `informe/Guion_Agente_ASI.pdf`: la misma
  guía en formato de entrega.
- `informe/` puede alojar el informe final del proyecto.

Para regenerar la guía en DOCX:

```bash
python scripts/generar_guion_docx.py
```

