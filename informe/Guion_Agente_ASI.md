# Guion de sustentación · Cuaderno `Agente_ASI.ipynb`

**Curso:** Sistemas Inteligentes Computacionales

**Profesor:** Néstor Darío Duque Méndez

**Autores:** Manuela Gama Peña · Franklin Alfonso Libreros

**Universidad Nacional de Colombia — Sede Manizales**

**Proyecto:** Opción 9 — Agente inteligente para reglamentos académicos de ASI (RAG + sistema experto)

---

## Regla de oro

**No improvises números.** Todo lo que digas debe salir de la pantalla, de
`resultados/corridas.jsonl` o de este documento. Si un dato no está, di «no lo
medimos» en lugar de inventarlo.

---

## 1. Cómo usar este documento

- **Diez minutos antes:** lee las secciones 2, 3 y 6. Ejecuta el checklist.
- **Durante la demo:** sigue la sección 4 en orden. Cada bloque trae «qué digo»
  en una o dos frases.
- **Si preguntan:** ve a la sección 7 (banco de preguntas).
- **Si algo falla:** sección 8 (plan B).

---

## 2. Antes de empezar (checklist de 8 puntos)

1. El repositorio de GitHub tiene el proyecto y el notebook `Agente_ASI.ipynb`.
2. En Colab, el secreto `OPENROUTER_API_KEY` está cargado y habilitado para el
   notebook (icono del candado → Secretos).
3. Ejecuta la **celda 0** (clonar). Debe imprimir `Proyecto: /content/asi_agente`.
4. Ejecuta la **celda 1** (dependencias). La primera vez tarda 1–2 minutos.
5. Ejecuta la **celda 2** (clave). Debe imprimir `Clave configurada: True`.
6. Ejecuta la **celda 3** (corpus): deben aparecer **6 archivos**, **68 unidades**
   y **74.163 caracteres**.
7. Ejecuta la **celda 4** (fragmentación): **80** fragmentos con 400/60 y **126**
   con 200/30.
8. Ejecuta la **celda 5** (índices) **antes** de la demo. La primera vez descarga
   el modelo de embeddings y tarda varios minutos. No lo hagas delante del
   profesor.

> Si el profesor pide «corre todo desde cero», adviértele que la descarga del
> modelo y la instalación pueden tardar. Es mejor tener los índices ya creados.

---

## 3. Mapa del notebook (38 celdas, 19 de código)

| Sección | Celdas | Qué demuestra |
|---|---|---|
| Portada | 0 | Título, autores y correspondencia con la Opción 9 |
| 0. Entorno | 1–3 | Clonar, instalar, cargar la clave |
| 2. Corpus | 4 | Carga y estadísticas reales del corpus |
| 3. Fragmentación | 5 | 400/60 frente a 200/30 |
| 4. Índices | 6 | FAISS + embeddings multilingües |
| 5. Recuperación | 7 | Densa frente a híbrida |
| 6. Reglas | 8 | 8 reglas con fuente y umbrales pendientes |
| 7. Demo sin API | 9 | Dos regímenes de parámetros |
| 8. Traza | 10 | Por qué decidió cada regla |
| 9. Sin perfil | 11 | El agente pide los datos que faltan |
| 10. Con perfil | 12 | El motor decide, no el LLM |
| 11. Procedimiento | 13 | Pasos con fuente |
| 12. RAG | 14 | Respuesta documental citada |
| 13. Resumen | 15 | Resumen automático de normativa |
| 14. Pruebas | 16 | 28 pruebas sin API |
| 15. Evaluación | 17 | 36 corridas opcionales |
| 16. Métricas | 18–19 | Tablas y figuras |
| Cierre | 20 | Conclusiones honestas |

---

## 4. Guion celda por celda

### Portada (celda 0)

**Qué digo:** «Este es un agente que combina tres cosas: RAG para encontrar y
citar la norma, un sistema experto para aplicar reglas institucionales y un LLM
para redactar y resumir. La diferencia con un chatbot es que **las decisiones las toma el motor de reglas**, no el modelo.»

**Si preguntan por la Opción 9:** señala la tabla del `README.md`: indexación
vectorial, recuperación, generación fundamentada, reglas institucionales,
respuestas naturales y resumen automático.

---

### 0. Preparación (celdas 1–3)

**Celda 1 (clonar).**
- Qué hace: clona el repositorio en `/content/asi_agente` o reutiliza la carpeta.
- Qué digo: «El notebook es reproducible: clona el repositorio y trabaja sobre
  el código versionado, no sobre una copia suelta.»
- Salida esperada: `Proyecto: /content/asi_agente`.

**Celda 2 (dependencias).**
- Qué hace: `pip install -r requirements.txt`.
- Qué digo: «Las dependencias están fijadas en `requirements.txt`; no hay
  instalaciones mágicas dentro de las celdas.»
- Salida esperada: termina sin errores; puede tardar.

**Celda 3 (clave).**
- Qué hace: lee `OPENROUTER_API_KEY` del entorno, de los secretos de Colab o la
  pide con `getpass`.
- Qué digo: «La clave no está en el notebook ni en el repositorio. Si no hay
  clave, el notebook sigue funcionando y omite solo las llamadas al LLM.»
- Salida esperada: `Clave configurada: True`.

---

### 2. Corpus (celda 4)

**Qué hace:** `cargar_documentos()` recorre `data/documentos_fuente/`, detecta el
formato por los **bytes de cabecera** (no por la extensión), extrae texto y
conserva página o sección.

**Salida esperada (real):**

```
archivos: 6
formatos: ["DOCX", "PDF"]
paginas_pdf: 38
unidades: 68
caracteres: 74163
```

**Qué digo:** «Seis documentos, 38 páginas de PDF y 74.163 caracteres. El
archivo de preguntas frecuentes se llama `.md` pero por dentro es un DOCX; por
eso el resumen dice `DOCX`. El cargador no se fía de la extensión: mira la
cabecera del archivo. Eso evita errores cuando alguien renombra un documento.»

**Si preguntan por la limpieza:** se eliminan líneas repetidas de encabezado y
pie de página, se normalizan espacios y se conserva el localizador (página o
sección) para poder citar.

---

### 3. Fragmentación (celda 5)

**Qué hace:** compara 400/60 (R0 y R2) con 200/30 (R1). El solapamiento es 15 %
en ambos.

**Salida esperada (real):**

```
400/60: 80 fragmentos · mediana 331 tokens · máx 400 · localizadores únicos 75
200/30: 126 fragmentos · mediana 173 tokens · máx 200 · localizadores únicos 83
```

**Qué digo:** «La mediana no es 400 porque los fragmentos se cortan en límites
de oración: no partimos una idea a la mitad solo para llenar el cupo. Con 200
tokens hay más fragmentos y más precisión local, pero también más riesgo de
cortar un artículo.»

**Si preguntan por el solapamiento:** «60 y 30 tokens son el 15 % del tamaño.
El solapamiento evita que una frase clave quede partida entre dos fragmentos.»

---

### 4. Índices (celda 6)

**Qué hace:** construye o carga el índice FAISS de R0, R1 y R2. Usa
`paraphrase-multilingual-MiniLM-L12-v2`.

**Salida esperada:** una línea por configuración con número de fragmentos,
dimensión (384) y nombre del modelo.

**Qué digo:** «El índice se guarda en caché con una huella que combina tamaño de
fragmento, solapamiento y modelo de embeddings. Si cambia cualquiera de los
tres, se reconstruye; si no, se reutiliza. Eso hace reproducible la
experimentación y evita recalcular.»

**Si preguntan por FAISS:** «Es una librería de búsqueda por similitud; para
este corpus pequeño la búsqueda es exacta, no aproximada.»

---

### 5. Recuperación (celda 7)

**Qué hace:** busca la misma pregunta en R0, R1 y R2 y muestra los 4 primeros
fragmentos con archivo, localizador y puntaje.

**Qué digo:** «R0 y R1 usan similitud coseno. R2 usa búsqueda híbrida: suma el
ranking denso y un ranking léxico TF-IDF con fusión por rangos recíprocos
(RRF). Los puntajes de R2 **no se comparan** con los de R0: RRF produce valores
alrededor de 1/61, no similitudes.»

**Salida esperada:** para «nota mínima para aprobar», el primer fragmento debe
venir del `estatuto_estudiantil.pdf` (Art. 30, escala 0.0–5.0 y nota mínima
3.0). Si el orden exacto cambia, no importa: lo que se evalúa es si el
fragmento correcto está en el contexto.

**Si preguntan «¿por qué R2 mejora?»:** «Porque rescata códigos, fechas y
frases exactas que el embedding diluye. En cambio, en preguntas puramente
conceptuales puede meter ruido léxico; por eso reportamos las tres
configuraciones y no solo la mejor.»

---

### 6. Reglas (celda 8)

**Qué hace:** lista las 8 reglas con su fuente y muestra los umbrales que están
en `null`.

**Salida esperada:** 8 reglas; al final,
`Umbrales sin configurar: practica.pct_min`.

**Qué digo:** «Cada regla cita archivo y localizador. La única regla que queda
pendiente es la de práctica: el corpus fija 63 créditos del componente
profesional en la malla, pero el perfil actual no distingue créditos por
componente, así que el sistema no supone ese dato. Las demás reglas sí deciden
con umbrales documentados.»

**Tabla de reglas (por si piden detalle):**

| ID | Regla | Fuente |
|---|---|---|
| R-NOTA-01 | Nota mínima aprobatoria | Estatuto, p. 7, Art. 30 |
| R-EVAL-01 | Mínimo 3 evaluaciones ordinarias | Estatuto, p. 6, Art. 27 |
| R-CAN-01 | Cancelación antes del 50 % | Estatuto, p. 4, Art. 15 |
| R-CAN-02 | Cancelación desde el 50 % | Estatuto, Arts. 10 y 15 |
| R-PRA-01 | % de créditos para práctica | Malla, prerrequisito C (63 créditos profesionales); el perfil no desglosa |
| R-PRA-02 | Matrícula vigente para práctica | Estatuto, Arts. 9 y 10 |
| R-GRA-01 | Requisitos de grado | Estatuto, p. 11, Art. 52 |
| R-MAT-01 | Matrícula inicial | Instructivo, p. 3; Estatuto, Art. 13 |

---

### 7. Demo sin API (celda 9)

**Qué hace:** evalúa los 7 perfiles con los dos juegos de parámetros.

**Salida esperada (real):**

```
=== parametros.json (sin configurar) ===
Sin configurar: practica.pct_min
  practica_ok                      -> sin decisión · no evaluable: R-PRA-01
  practica_sin_creditos            -> sin decisión · no evaluable: R-PRA-01
  cancelacion_post50               -> cancelacion.procede=False
  cancelacion_post50_aprobada      -> cancelacion.procede=True
  grado_ok                         -> grado.habilitado=True
  nota_baja                        -> asignatura.evaluaciones_cumple=False, asignatura.aprobada=False
  matricula_incompleta             -> matricula.procede=False

=== parametros_ejemplo.json (ejemplo) ===
  practica_ok                      -> practica.habilitada=True, practica.puede_inscribir=True
  practica_sin_creditos            -> practica.habilitada=False
  cancelacion_post50               -> cancelacion.procede=False
  cancelacion_post50_aprobada      -> cancelacion.procede=True
  grado_ok                         -> grado.habilitado=True
  nota_baja                        -> asignatura.evaluaciones_cumple=False, asignatura.aprobada=False
  matricula_incompleta             -> matricula.procede=False
```

**Qué digo:** «Este es el corazón del sistema experto y no usa el LLM. Con los
umbrales documentados, las reglas de cancelación, nota, grado y matrícula
deciden; la práctica se abstiene porque el perfil no distingue créditos por
componente. Con el umbral hipotético de práctica, también decide. El único valor
hipotético está marcado en `data/parametros_ejemplo.json`.»

**Si preguntan «¿por qué no pusiste 70 %?»:** «Porque el corpus no fija un 70 %
del total. La malla fija 63 créditos del componente profesional (77 %) como
prerrequisito de Práctica Profesional; el perfil actual no trae ese desglose, así
que el sistema no lo supone. Si se agrega el dato, se configura el umbral.»

---

### 8. Traza (celda 10)

**Qué hace:** evalúa `cancelacion_post50` y muestra cada condición con valor
actual, esperado y resultado.

**Salida esperada:** R-CAN-02 en estado `alternativa`, con
`solicitud.aprobacion_consejo == True` en `False` y
`creditos.resultantes >= 10` en `False`.

**Qué digo:** «El sistema no dice solo “no”: dice **por qué**. Esta traza es la
que un estudiante o un funcionario puede auditar. Si mañana cambia el mínimo de
créditos, se cambia el parámetro y la traza lo refleja.»

**Si preguntan por el encadenamiento:** `practica.habilitada` se convierte en
hecho y activa `R-PRA-02`; por eso el motor itera hasta que no hay cambios.

---

### 9. Decisión sin perfil (celda 11)

**Qué hace:** pregunta «¿Puedo inscribir la práctica?» sin datos.

**Salida esperada:** modo `experto_sin_datos`; lista los hechos necesarios
(`creditos.aprobados`, `creditos.totales`, `estudiante.matriculado`,
`solicitud.tipo='practica'`) y no inventa una respuesta.

**Qué digo:** «El agente distingue entre **no sé** y **no puedo**. Aquí no sabe,
porque el estudiante no dio sus créditos. Pedirlos es más honesto que suponer
que los cumple.»

---

### 10. Decisión con perfil (celda 12)

**Qué hace:** evalúa `practica_ok` con los parámetros de ejemplo.

**Salida esperada:** modo `experto`; dos decisiones:
`practica.habilitada=True` y `practica.puede_inscribir=True`; base normativa
con dos fuentes.

**Qué digo:** «El LLM no participa en esta decisión. El motor aplicó R-PRA-01
(120 de 167 = 71.9 % de créditos con el umbral hipotético de 70 %) y R-PRA-02
(matrícula vigente). La respuesta incluye la fuente de cada regla.»

**Si preguntan «¿y si el estudiante miente?»:** «El sistema decide con los
datos que recibe; la verificación contra el sistema académico es un paso
posterior. Lo que sí garantiza es que la regla se aplica igual para todos y que
la decisión es reproducible.»

---

### 11. Procedimiento (celda 13)

**Qué hace:** responde «¿Cómo hago la cancelación de una asignatura?» desde el
catálogo de procedimientos.

**Salida esperada:** modo `procedimiento`; 4 pasos con fuente: verificar el
momento del periodo, solicitud justificada, conservar el mínimo de créditos y
respetar la fecha límite (24 de julio en el primer periodo de 2026).

**Qué digo:** «Para un trámite no hace falta que el LLM improvise pasos: el
catálogo los tiene escritos y citados. Si el corpus no detalla formatos o
montos, el procedimiento lo dice explícitamente.»

---

### 12. RAG documental (celda 14)

**Qué hace:** pipeline completo sobre «¿Cuáles son los requisitos para la
matrícula inicial?» con R2.

**Salida esperada con clave:** una respuesta breve con citas `[F#]` y la lista
de fuentes citadas; además, tiempos de recuperación y generación.

**Salida esperada sin clave:** un mensaje que indica que se omite la llamada.

**Qué digo:** «El prompt obliga a usar solo los fragmentos, citar cada
afirmación y abstenerse con una frase exacta si la evidencia no alcanza. La
respuesta no es “lo que el modelo cree”, es “lo que los documentos dicen”.»

**Si preguntan por la abstención:** «Se detecta con patrones lingüísticos, pero
la evaluación final es manual. El detector es una ayuda reproducible, no un
jurado.»

---

### 13. Resumen (celda 15)

**Qué hace:** `resumir_normativa()` recupera fragmentos sobre cancelación y
pide un resumen de 5–8 viñetas, cada una con su `[F#]`.

**Salida esperada con clave:** modo `llm` y viñetas citadas. Sin clave: modo
`extractivo`, con las primeras oraciones de cada fragmento.

**Qué digo:** «Este es el componente de IA generativa para resumen automático
de normativas que pide la Opción 9. El respaldo extractivo permite enseñar el
flujo aunque falle la API.»

---

### 14. Pruebas (celda 16)

**Qué hace:** `python -m unittest discover -s tests -t . -q`.

**Salida esperada:** `Ran 28 tests ... OK`.

**Qué digo:** «Las pruebas cubren el motor sin depender de la API: operadores,
datos faltantes, encadenamiento, conflictos de prioridad, umbrales no
configurados y los perfiles reales. Si el profesor quiere ver algo verificable
en vivo, esto es lo más rápido.»

---

### 15. Evaluación (celda 17)

**Qué hace:** por defecto **no** ejecuta nada (`EJECUTAR_EVALUACION = False`).
Si se pone en `True`, corre 9 preguntas × 4 configuraciones = 36 llamadas.

**Qué digo:** «La dejo apagada para no gastar API en la sustentación. Los
resultados de referencia ya están en `resultados/` y se pueden mostrar sin
volver a pagar. Si el profesor pide regenerarlos, se enciende y tarda unos
minutos; el costo es de menos de dos centavos de dólar.»

**Si preguntan por qué no se ejecuta siempre:** «Porque la evaluación depende
de un servicio externo y de la red. Un notebook que falla en vivo por un timeout
no es defendible. El interruptor deja explícito cuándo se gasta dinero.»

---

### 16. Métricas y figuras (celdas 18–19)

**Qué hace:** recalcula la tabla desde `resultados/corridas.jsonl` y genera las
figuras.

**Salida esperada (real):**

| Config | Evidencia | Corrección | Citas | Abstención | Falsas abstenciones |
|---|---|---|---|---|---|
| C0 | — | 2/6 (33.3 %) | no aplica | 0/3 | 0/6 |
| R0 | 4/6 | 3/6 (50.0 %) | 4/5 (80 %) | 3/3 | 3/6 |
| R1 | 3/6 | 3/6 (50.0 %) | 5/5 (100 %) | 3/3 | 3/6 |
| R2 | **5/6** | **4/6 (66.7 %)** | **6/6 (100 %)** | 3/3 | **1/6** |

**Qué digo:** «R2 es la mejor: recupera evidencia en 5 de 6 preguntas, acierta
4 de 6 y cita bien las 6. Pero no es perfecta: falla en 2 preguntas corregibles
y tiene 1 falsa abstención. Eso está en el informe; no lo escondo.»

**Si preguntan «¿4 de 6 es bueno?»:** «Para un prototipo con 9 preguntas y un
corpus pequeño, es un resultado honesto y mejora claramente a R0 y a C0. Con
más preguntas y un corpus más grande haría falta un benchmark; aquí lo
defendible es el protocolo y la trazabilidad, no afirmar que el sistema es
“casi perfecto”.»

**Si preguntan por C0:** «C0 no recibe documentos. Acierta 2 de 6 por
conocimiento general, pero no puede citar y no se abstiene con la misma
precisión: 0 de 3 abstenciones detectadas. Eso justifica el RAG.»

---

### Cierre (celda 20)

**Qué digo en una frase:** «El RAG encuentra y cita; el sistema experto decide y
explica; la IA generativa redacta y resume. Y cuando falta un dato, el agente lo
dice en lugar de inventarlo.»

---

## 5. Los seis números que debes saber

1. **6 documentos, 68 unidades, 74.163 caracteres, 38 páginas de PDF.**
2. **80 fragmentos** con 400/60 (mediana 331) y **126** con 200/30 (mediana 173).
3. **8 reglas** institucionales, todas con fuente; **1 umbral** sin configurar
   (el porcentaje de práctica).
4. **7 perfiles** de demostración; el motor decide sin API.
5. **28 pruebas** unitarias, todas pasan.
6. **54 corridas** registradas (6 configuraciones × 9 preguntas). R2: **5/6**
   evidencia, **4/6** corrección, **6/6** citas, **3/3** abstención.

---

## 6. Fundamentos en una frase (por si piden teoría)

- **RAG:** recuperar evidencia antes de generar reduce alucinaciones y permite
  citar. No elimina el error, pero lo hace verificable.
- **Embeddings:** representan texto en un espacio donde la proximidad mide
  similitud semántica. El modelo multilingüe importa porque el corpus está en
  español.
- **FAISS:** índice vectorial para búsqueda por similitud; aquí es exacto porque
  el corpus es pequeño.
- **RRF:** fusiona dos rankings sin calibrar escalas; se suma
  `1/(60 + posición)` en cada lista. Por eso los puntajes de R2 no son cosenos.
- **Chunking:** fragmentos pequeños mejoran la precisión local pero pueden
  cortar el contexto; el solapamiento mitiga el corte.
- **Sistema experto:** separa el conocimiento (reglas declarativas) del motor
  (inferencia). Permite auditar, cambiar umbrales sin tocar código y explicar.
- **Encadenamiento hacia adelante:** los hechos nuevos activan reglas nuevas
  hasta alcanzar un punto fijo.
- **Resolución de conflictos:** si dos reglas concluyen distinto sobre el mismo
  campo, gana la prioridad y el conflicto se reporta; no se oculta.
- **Abstención:** es una salida válida. Un sistema que siempre responde no es
  más inteligente; es más peligroso.

---

## 7. Banco de preguntas del profesor (30)

1. **¿Por qué RAG y no solo un LLM?** Porque el LLM no conoce los documentos
   institucionales ni puede citarlos; el RAG le da evidencia verificable.
2. **¿Por qué un sistema experto y no solo RAG?** Porque una decisión
   académica necesita una regla explícita, no una probabilidad.
3. **¿Quién decide: el LLM o las reglas?** Las reglas. El LLM solo redacta.
4. **¿Qué pasa si falta un umbral?** La regla queda `no_configurada`; el
   sistema no concluye y dice qué parámetro falta.
5. **¿De dónde salen los umbrales?** Del Estatuto (nota 3.0, 3 evaluaciones,
   10 créditos mínimos de cancelación, 100 % de créditos para grado) y de la
   malla (63 créditos del componente profesional para práctica). El único `null`
   es el porcentaje de práctica sobre el total, porque el perfil no distingue
   créditos por componente.
6. **¿Por qué no inventaste el 70 %?** Porque el corpus no fija un 70 % del
   total. La malla fija 63 créditos del componente profesional (77 %); sin ese
   desglose en el perfil, el sistema no supone el dato.
7. **¿Qué es `parametros_ejemplo.json`?** Un juego de demostración que fija el
   porcentaje de práctica en 70 % para mostrar el motor cuando el umbral existe.
   El resto de valores son los documentados y el archivo lo advierte.
8. **¿Cómo se evita la alucinación?** Prompt restringido, citas obligatorias,
   frase exacta de abstención, temperatura 0 y evaluación manual.
9. **¿Cómo se comprueba una cita?** Cada `[F#]` se mapea a un fragmento con
   archivo y página/sección; la corrida guarda los fragmentos recuperados.
10. **¿Qué mide la evidencia recuperada?** Si el fragmento que contiene la
    respuesta esperada está entre los recuperados.
11. **¿Qué mide la corrección?** Si la respuesta final contiene la evidencia
    esperada; se revisa manualmente.
12. **¿Por qué 9 preguntas?** Es un protocolo equilibrado (3 documentales, 3
    multicriterio, 3 sin respuesta) y defendible; no es un benchmark exhaustivo.
13. **¿Por qué R2 gana?** La fusión léxica rescata códigos, fechas y frases
    exactas; la densa aporta semántica.
14. **¿Por qué R1 no gana si los fragmentos son más pequeños?** Porque corta
    artículos y pierde contexto; la precisión local no compensa.
15. **¿Por qué C0 acierta 2 de 6?** Porque el LLM tiene conocimiento general;
    pero no cita y no se abstiene bien.
16. **¿Qué es RRF?** Fusión por rangos recíprocos; combina rankings sin
    calibrar escalas.
17. **¿Por qué el modelo multilingüe?** El corpus está en español; un modelo
    entrenado en inglés rinde peor (experimento E1).
18. **¿Cómo se resuelve un conflicto entre reglas?** Gana la prioridad; el
    conflicto se reporta y la perdedora queda marcada.
19. **¿Qué pasa si el estudiante no da datos?** El agente pide los hechos y
    ofrece la respuesta documental; no supone.
20. **¿Cómo se distingue una decisión de una pregunta abierta?** Por palabras
    clave («puedo», «procede», «cumplo») y por la presencia de perfil.
21. **¿Qué hace el modo `procedimiento`?** Devuelve pasos y documentos desde el
    catálogo, con fuente.
22. **¿El sistema reemplaza a la Secretaría?** No. Decide con las reglas y
    fuentes disponibles; los casos excepcionales requieren revisión humana.
23. **¿Cómo se protege la clave?** `.env` fuera del repo, secreto de Colab y
    `getpass`; nunca se imprime.
24. **¿Qué pasa si el documento cambia?** Se reemplaza en
    `data/documentos_fuente/`, se reconstruye el índice (la huella cambia) y se
    actualizan las reglas si cambia la norma.
25. **¿Cómo se escala?** Índices por configuración, caché por huella y
    recuperación híbrida; para un corpus grande habría que evaluar un índice
    aproximado y costos de embeddings.
26. **¿Cuánto cuesta una corrida?** La referencia completa costó menos de dos
    centavos de dólar; el sistema experto no cuesta nada.
27. **¿Por qué la latencia de R0 es mayor que la de R2 en la tabla?** Por
    variabilidad del servicio y de la red; no es una propiedad estable del
    método. La tabla reporta media, mediana y p95.
28. **¿Por qué el resumen puede fallar?** Porque depende del LLM; por eso hay
    respaldo extractivo y el modo se informa en la salida.
29. **¿Qué mejorarías?** Más preguntas de evaluación, un juez automático
    calibrado contra el juicio humano, un corpus más amplio y una interfaz web.
30. **¿Cuál es el aporte original?** Integrar RAG, reglas trazables y abstención
    explícita en un solo agente, con una política de «no inventar umbrales» y
    resultados reproducibles.

---

## 8. Plan B si algo falla en vivo

| Falla | Qué haces | Qué dices |
|---|---|---|
| No hay internet | Ejecuta celdas 4, 5, 8, 9, 10, 11, 12, 13 y 16 (todo sin API). Muestra `python -m src.main demo`. | «El sistema experto y las pruebas no dependen de la red; el RAG sí, y por eso está separado.» |
| No hay clave API | Salta las celdas 14 y 15; usa el resumen extractivo. | «El notebook está diseñado para degradar sin fallar: el RAG se omite y el resto se demuestra.» |
| El modelo de embeddings tarda | No ejecutes la celda 6 en vivo; muestra la salida esperada y las figuras ya generadas. | «La primera descarga tarda; los índices ya están construidos en la corrida de referencia.» |
| Colab se reinicia | Vuelve a ejecutar celdas 1–3 y luego salta a la demo del sistema experto. | «El sistema experto no necesita reconstruir índices; es la parte más rápida de recuperar.» |
| Una figura no aparece | Muestra el PNG desde `resultados/figuras/`. | «Las figuras se generan desde la tabla real; aquí está el archivo.» |
| El profesor pide «corre la evaluación» | Enciende `EJECUTAR_EVALUACION = True` y avisa que son 36 llamadas y unos minutos. | «La evaluación está separada de la demo para no gastar API ni depender de la red en vivo.» |

---

## 9. Frases que no debes decir

- «El sistema siempre acierta.» → Falso: R2 acierta 4 de 6.
- «El LLM decide.» → Falso: decide el motor de reglas.
- «El umbral de práctica es 70 %.» → Es un valor de ejemplo, no institucional.
- «La evaluación es automática.» → La calidad se evalúa manualmente; el
  detector solo ayuda.
- «Los resultados son de este notebook.» → Son de la corrida de referencia con
  el mismo corpus y motor; se reproducen con la celda 17.

---

## 10. Cierre de 30 segundos

«Construimos un agente para normativa académica que combina RAG, sistema experto
e IA generativa. El RAG recupera y cita; el sistema experto decide con 8 reglas
trazables y se abstiene cuando falta un umbral; la IA generativa redacta y
resume. Lo evaluamos con 9 preguntas y 4 configuraciones: la mejor, R2, recupera
5 de 6 evidencias, acierta 4 de 6 y cita 6 de 6. No es perfecto, y precisamente
por eso el sistema dice cuándo no sabe.»
