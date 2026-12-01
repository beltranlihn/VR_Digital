---
name: linea-de-base-son-dos-pasadas
description: "Una linea de base de una metrica ruidosa son AL MENOS dos pasadas: su separacion es la resolucion del instrumento y define que cambios se pueden detectar"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c1bc374b-cad3-4a58-b100-e69f0ac28d32
  modified: 2026-09-25T10:28:18.848Z
---

**Nunca tratar UNA sola captura como linea de base.** Correr al menos **dos** pasadas de la config
sin cambiar, y **su separacion es la resolucion real del instrumento**: si la mejora que se busca es
menor que esa separacion, no se va a ver por mas que se mida.

**Why:** el 2026-09-25, midiendo la estacion Attracting en la Quest, el **mismo build sin optimizar**
dio **21,65 ms** y **24,85 ms** en dos pasadas — **~15 % de dispersion**, no el "~4 %" que decia la
nota vieja. La medicion del build optimizado (24,30 ms) cayo dentro de ese rango, asi que no pudo
decir nada. Se gastaron un empaquetado, una instalacion y una sesion de visor de Beltran para
producir un numero no concluyente. Un unico numero de base no tiene barras de error y **invita a leer
cualquier diferencia posterior como senal**.

**How to apply:**
- Antes de optimizar, medir la base **dos veces**. Anotar las dos, no el promedio.
- Si la separacion es mayor que la ganancia esperada, **arreglar el instrumento primero** — medir mas
  veces no alcanza.
- En escenas fill-rate bound, el protocolo de *juego libre* es la fuente de ruido: el coste lo manda
  **cuanta pantalla cubren los objetos caros**, o sea hacia donde se mira. Sumale el estado termico.
- ✅ La forma que si sirve: **A/B dentro de UNA sesion**, alternando configuraciones cada ~20 s
  (comparten escena, pose y temperatura). Para alternar un cambio de shader en runtime: parametro
  **escalar** (`if (FastPath > 0.5)`), **nunca static switch** (es de tiempo de compilacion), un BP
  que lea una cvar con `GetConsoleVariableFloatValue`, y `quest_phases.ps1` alternandola por adb.
- ⚠ `read_csv_perf.py` comparando dos archivos imprime **"VEREDICTO: CPU BOUND"** asumiendo que el
  segundo es la fase B de baja resolucion. Con dos capturas de resolucion normal ese veredicto es
  basura.

Relacionado: [[filtro-de-medicion-tambien-es-hipotesis]] · [[debugging-instrumento-sin-validar]] ·
[[verificar-recorte-del-elemento]] · [[estado-2026-09-24-6a-cirugia-shader-attracting]]
