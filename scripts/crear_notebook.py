"""Genera Agente_ASI.ipynb sin depender de nbformat.

Ejecute desde la raíz del proyecto:
    python scripts/crear_notebook.py
"""

from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "Agente_ASI.ipynb"


def md(texto: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": texto.strip("\n").splitlines(keepends=True),
    }


def codigo(texto: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": texto.strip("\n").splitlines(keepends=True),
    }


CELDAS = [
    md(
        """
# Agente ASI · RAG + Sistema Experto para reglamentos académicos

**Opción 9 — Agentes Inteligentes para apoyo con reglamentos académicos de ASI**

**Curso:** Sistemas Inteligentes Computacionales
**Profesor:** Néstor Darío Duque Méndez
**Autores:** Manuela Gama Peña · Franklin Alfonso Libreros
**Universidad Nacional de Colombia — Sede Manizales**
**Programa:** Administración de Sistemas Informáticos

---

Este notebook demuestra el agente completo:

1. **RAG:** carga el corpus, lo fragmenta, construye índices vectoriales, recupera fragmentos con localizador y genera respuestas citadas.
2. **Sistema experto:** aplica reglas institucionales trazables y se abstiene cuando falta un umbral o un dato.
3. **IA generativa:** redacta respuestas naturales y resume normativa.

> **Seguridad:** la clave de OpenRouter se solicita en tiempo de ejecución. No está escrita en el notebook, en el código ni en el repositorio.
"""
    ),
    md(
        """
## 0. Preparación del entorno

En Google Colab, cambie `REPO_URL` por la dirección de **su** repositorio y ejecute la celda. En local, si ya está dentro de la carpeta del proyecto, la celda no clona nada.
"""
    ),
    codigo(
        """
import os
from pathlib import Path

# CAMBIE "USUARIO" por su usuario de GitHub antes de ejecutar en Colab.
REPO_URL = "https://github.com/USUARIO/asi_agente.git"
RAIZ = Path("/content/asi_agente")

if "USUARIO" not in REPO_URL:
    if not RAIZ.exists():
        !git clone -q {REPO_URL} {RAIZ}
    else:
        !git -C {RAIZ} pull -q

if not (RAIZ / "src").exists():
    RAIZ = Path.cwd()

os.chdir(RAIZ)
print("Proyecto:", RAIZ)
assert (RAIZ / "src" / "main.py").exists(), "No se encontró src/main.py"
"""
    ),
    codigo(
        """
# En Colab instala las dependencias. En local puede omitirlo si ya ejecutó
# pip install -r requirements.txt
!pip install -q -r requirements.txt
"""
    ),
    md(
        """
## 1. Clave API y ruta de importación

La clave se lee del entorno, de los secretos de Colab (`OPENROUTER_API_KEY`) o se pide con `getpass`. Si no hay clave, el notebook sigue funcionando: solo se omiten las llamadas al LLM.
"""
    ),
    codigo(
        """
import sys

sys.path.insert(0, str(RAIZ))

if not os.getenv("OPENROUTER_API_KEY"):
    try:
        from google.colab import userdata

        os.environ["OPENROUTER_API_KEY"] = userdata.get("OPENROUTER_API_KEY")
    except Exception:
        from getpass import getpass

        os.environ["OPENROUTER_API_KEY"] = getpass(
            "OpenRouter API key (Enter para trabajar sin LLM): "
        )

print("Clave configurada:", bool(os.getenv("OPENROUTER_API_KEY")))
"""
    ),
    md(
        """
## 2. Corpus documental

Se cargan los seis documentos de `data/documentos_fuente/`: cinco PDF y un DOCX de preguntas frecuentes (guardado con extensión `.md`; el cargador detecta el formato por los bytes de cabecera, no por la extensión). La carga conserva página o sección para poder citar.
"""
    ),
    codigo(
        """
import json

from src.carga_documentos import cargar_documentos, resumen_corpus

documentos = cargar_documentos()
resumen = resumen_corpus(documentos)
print(json.dumps(resumen, ensure_ascii=False, indent=2))
print("\\nDocumentos cargados:", len(documentos))
"""
    ),
    md(
        """
## 3. Fragmentación

Se comparan dos configuraciones: **400/60** (R0 y R2) y **200/30** (R1). El solapamiento es el 15 % en ambos casos. La tabla muestra los fragmentos efectivos, no solo los nominales.
"""
    ),
    codigo(
        """
from src.procesamiento_texto import estadisticas_fragmentos, fragmentar_documentos

for max_tokens, overlap in [(400, 60), (200, 30)]:
    fragmentos = fragmentar_documentos(documentos, max_tokens=max_tokens, overlap=overlap)
    est = estadisticas_fragmentos(fragmentos)
    print(
        f"{max_tokens}/{overlap}: {est['fragmentos']} fragmentos · "
        f"mediana {est['tokens_mediana']} tokens · máx {est['tokens_max']} · "
        f"localizadores únicos {est['localizadores_unicos']}"
    )
"""
    ),
    md(
        """
## 4. Índices vectoriales

Cada configuración con recuperación construye (o reutiliza desde caché) su índice FAISS. La primera ejecución descarga el modelo de embeddings y puede tardar unos minutos.
"""
    ),
    codigo(
        """
from src.config import CONFIGURACIONES
from src.recuperacion import Recuperador

for config_id in ["R0", "R1", "R2"]:
    recuperador = Recuperador(CONFIGURACIONES[config_id])
    meta = recuperador.indice.meta
    print(
        f"[{config_id}] {meta['fragmentos']} fragmentos · "
        f"{meta['dimension']} dimensiones · {meta['modelo_embeddings']}"
    )
"""
    ),
    md(
        """
## 5. Recuperación: densa frente a híbrida

La misma pregunta se busca en R0 (densa, 400/60), R1 (densa, 200/30) y R2 (híbrida densa + TF-IDF con fusión RRF). Observe que R2 combina dos rankings y que sus puntajes **no son comparables** con la similitud coseno de R0/R1.
"""
    ),
    codigo(
        """
PREGUNTA_RECUPERACION = "¿Cuál es la nota mínima para aprobar una asignatura?"

for config_id in ["R0", "R1", "R2"]:
    recuperador = Recuperador(CONFIGURACIONES[config_id])
    print(f"\\n=== {config_id} ===")
    for resultado in recuperador.buscar(PREGUNTA_RECUPERACION, k=4):
        fragmento = resultado.fragmento
        print(
            f"[F{resultado.rank}] {fragmento['archivo']} · "
            f"{fragmento['localizador']} · score={resultado.score:.4f}"
        )
"""
    ),
    md(
        """
## 6. Sistema experto: reglas y fuentes

Cada regla es declarativa y cita el documento y el localizador que la sustenta. El motor valida las reglas al cargarlas.
"""
    ),
    codigo(
        """
from src.experto import construir_motor, listar_reglas, parametros_pendientes

for regla in listar_reglas():
    fuente = regla["fuente"] or {}
    print(f"[{regla['id']}] {regla['nombre']}")
    print(f"    Fuente: {fuente.get('archivo')}, {fuente.get('localizador')}")

motor_real = construir_motor()
print("\\nUmbrales sin configurar:", parametros_pendientes(motor_real.parametros))
"""
    ),
    md(
        """
## 7. Demostración sin API: dos regímenes de parámetros

- Con `parametros.json`, las reglas con umbral documentado deciden; la práctica queda en `null` porque el perfil no distingue créditos por componente, y el motor **no decide** y lo informa.
- Con `parametros_ejemplo.json`, se fija un porcentaje hipotético de práctica para demostrar que el motor decide cuando el umbral existe.

Esta diferencia es deliberada: el sistema no inventa normas.
"""
    ),
    codigo(
        """
from src.config import DIR_DATOS
from src.experto import cargar_perfiles, preparar_hechos

perfiles = cargar_perfiles()
juegos = [
    ("parametros.json (sin configurar)", DIR_DATOS / "parametros.json"),
    ("parametros_ejemplo.json (ejemplo)", DIR_DATOS / "parametros_ejemplo.json"),
]

for titulo, ruta in juegos:
    motor = construir_motor(parametros=ruta)
    print(f"\\n=== {titulo} ===")
    print("Sin configurar:", parametros_pendientes(motor.parametros) or "ninguno")
    for nombre, datos in perfiles.items():
        resultado = motor.evaluar(preparar_hechos(datos["hechos"]))
        veredictos = [
            f"{r.conclusion['campo']}={r.conclusion['valor']}"
            for r in resultado.reglas
            if r.estado in {"aplicada", "alternativa"} and r.conclusion
        ]
        no_evaluables = [r.id for r in resultado.reglas if r.estado == "no_configurada"]
        linea = f"  {nombre:30} -> {', '.join(veredictos) or 'sin decisión'}"
        if no_evaluables:
            linea += f" · no evaluable: {', '.join(no_evaluables)}"
        print(linea)
"""
    ),
    md(
        """
## 8. Trazabilidad de una decisión

Para el perfil `cancelacion_post50`, el motor muestra cada condición con su valor actual, el valor esperado y el resultado. Así se puede auditar por qué decidió lo que decidió.
"""
    ),
    codigo(
        """
motor_ejemplo = construir_motor(parametros=DIR_DATOS / "parametros_ejemplo.json")
hechos = preparar_hechos(perfiles["cancelacion_post50"]["hechos"])
resultado = motor_ejemplo.evaluar(hechos)

print("Hechos:", json.dumps(hechos, ensure_ascii=False))
for regla in resultado.reglas:
    print(f"\\n[{regla.id}] {regla.nombre} -> {regla.estado}")
    for condicion in regla.condiciones:
        print(
            f"    {condicion.campo} {condicion.operador} {condicion.esperado!r} | "
            f"actual={condicion.actual!r} | resultado={condicion.resultado} "
            f"({condicion.origen})"
        )
"""
    ),
    md(
        """
## 9. El agente: decisión sin perfil

La pregunta es una decisión, pero no hay datos del estudiante. El agente **no supone** hechos: dice qué necesita y ofrece la vía documental.
"""
    ),
    codigo(
        """
from src.agente import responder_agente
from src.experto import construir_motor

respuesta = responder_agente(
    "¿Puedo inscribir la práctica?",
    motor=construir_motor(),
    incluir_rag=False,
)
print("Modo:", respuesta.modo)
print(respuesta.respuesta)
"""
    ),
    md(
        """
## 10. El agente: decisión con perfil

Ahora el estudiante entrega sus datos. El motor de reglas decide; el LLM no participa en la decisión.
"""
    ),
    codigo(
        """
respuesta = responder_agente(
    "¿Puedo inscribir la práctica?",
    perfil=perfiles["practica_ok"]["hechos"],
    motor=motor_ejemplo,
    incluir_rag=False,
)
print("Modo:", respuesta.modo)
print(respuesta.respuesta)
print("\\nParámetros pendientes:", respuesta.parametros_pendientes)
"""
    ),
    md(
        """
## 11. El agente: procedimiento administrativo

Cuando la pregunta pide pasos o documentos, responde el catálogo de procedimientos, con la fuente de cada paso.
"""
    ),
    codigo(
        """
respuesta = responder_agente(
    "¿Cómo hago la cancelación de una asignatura?",
    incluir_rag=False,
)
print("Modo:", respuesta.modo)
print(respuesta.respuesta)
"""
    ),
    md(
        """
## 12. RAG documental con citas

Pregunta abierta sobre la normativa. El pipeline recupera fragmentos, arma el contexto y pide al LLM una respuesta **solo** con esa evidencia. Si no hay clave, esta celda lo informa y no falla.
"""
    ),
    codigo(
        """
from src.config import CONFIGURACIONES, validar_configuracion
from src.generacion_respuestas import ClienteOpenRouter, responder
from src.recuperacion import Recuperador

if os.getenv("OPENROUTER_API_KEY"):
    validar_configuracion()
    config_rag = CONFIGURACIONES["R2"]
    corrida = responder(
        "¿Cuáles son los requisitos para la matrícula inicial?",
        config_rag,
        ClienteOpenRouter(),
        Recuperador(config_rag),
    )
    print(corrida["respuesta_con_fuentes"])
    print(
        f"\\nRecuperación: {corrida['tiempo_recuperacion_s']} s · "
        f"Generación: {corrida['tiempo_generacion_s']} s · "
        f"¿Se abstuvo?: {corrida['abstencion_detectada']}"
    )
else:
    print("Sin clave: se omite la llamada al LLM. Ejecute la celda 1 para configurarla.")
"""
    ),
    md(
        """
## 13. Resumen automático de normativa

La IA generativa resume los fragmentos recuperados. Cada viñeta debe citar su fragmento `[F#]`. Sin clave, se usa un resumen extractivo local.
"""
    ),
    codigo(
        """
from src.generacion_respuestas import resumir_normativa

resumen = resumir_normativa(
    "cancelación de asignaturas y mínimo de créditos",
    CONFIGURACIONES["R2"],
    cliente=ClienteOpenRouter() if os.getenv("OPENROUTER_API_KEY") else None,
)
print("Modo:", resumen["modo"])
print(resumen["resumen"])
"""
    ),
    md(
        """
## 14. Pruebas automáticas

El sistema experto se prueba sin API: operadores, datos faltantes, encadenamiento, conflictos y umbrales no configurados.
"""
    ),
    codigo(
        """
!python -m unittest discover -s tests -t . -q
"""
    ),
    md(
        """
## 15. Evaluación del RAG (opcional y con costo)

El protocolo tiene 9 preguntas: 3 documentales, 3 multicriterio y 3 sin respuesta. Por defecto **no** se ejecuta para no gastar llamadas API durante la sustentación. Cambie `EJECUTAR_EVALUACION = True` cuando quiera regenerar las 36 corridas de R0, R1, R2 y C0.
"""
    ),
    codigo(
        """
EJECUTAR_EVALUACION = False

if EJECUTAR_EVALUACION:
    from src.config import validar_configuracion
    from src.evaluacion import ejecutar_evaluacion, guardar_resultados

    validar_configuracion()
    ejecutar_evaluacion(configuraciones=["R0", "R1", "R2", "C0"], reanudar=True)
    guardar_resultados()
else:
    print("Evaluación omitida. Ponga EJECUTAR_EVALUACION = True para correr 36 llamadas.")
"""
    ),
    md(
        """
## 16. Métricas y figuras

Si ya existen corridas en `resultados/`, se recalculan las tablas y se generan las figuras. Si no, el notebook lo indica sin fallar.
"""
    ),
    codigo(
        """
from src.config import DIR_RESULTADOS

ruta_resumen = DIR_RESULTADOS / "resumen_configuraciones.csv"
if ruta_resumen.exists():
    from src.evaluacion import guardar_resultados

    tabla, resumen_config = guardar_resultados()
    print(resumen_config.to_string(index=False))
else:
    print("Aún no hay resultados. Ejecute la evaluación (celda 15) para generarlos.")
"""
    ),
    codigo(
        """
if ruta_resumen.exists():
    from IPython.display import Image, display

    from src.figuras import generar_todas

    for ruta in generar_todas():
        print(ruta.name)
        display(Image(filename=str(ruta)))
else:
    print("No hay figuras: primero genere los resultados de la evaluación.")
"""
    ),
    md(
        """
## 17. Cierre

**Qué quedó demostrado**

- El RAG recupera fragmentos con archivo y página/sección, y el LLM responde con citas o se abstiene.
- El sistema experto decide con reglas trazables, resuelve conflictos por prioridad y **no inventa** umbrales ausentes.
- El agente elige entre reglas, procedimientos y RAG según la intención de la pregunta.
- La IA generativa redacta respuestas y resume normativa.

**Resultado honesto de la evaluación de referencia:** R2 (híbrida) es la mejor configuración en cobertura y citas (5/6 de evidencia y 6/6 de citas respaldadas), pero el sistema todavía falla en 2 de 6 preguntas corregibles. Las limitaciones y los umbrales no configurados están documentados en el `README.md`.

**Para defender:** cada decisión del agente se puede explicar con tres preguntas: *¿qué fuente lo dice?*, *¿qué regla lo decide?* y *¿qué dato falta?*.
"""
    ),
]


def main() -> None:
    notebook = {
        "cells": CELDAS,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.10"},
            "colab": {"provenance": []},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    DESTINO.write_text(
        json.dumps(notebook, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"Notebook escrito en {DESTINO} ({len(CELDAS)} celdas)")


if __name__ == "__main__":
    main()
