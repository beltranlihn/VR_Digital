# El estudio de la V7 · equipo, comunicación, memoria y control de calidad

> Diseñado el 2026-11-23 para la noche de la V7. Qué se construye: [`../PLAN-V7.md`](../PLAN-V7.md). Tareas: [`TABLERO.md`](TABLERO.md). Arranque de cada rol: [`BRIEFS.md`](BRIEFS.md).
> **Beltrán manda sobre todo. El DIRECTOR (la sesión principal) organiza y da los turnos. Nadie más reparte trabajo.**

---

## 0. La idea en cinco líneas
1. **Un solo editor de Unreal y un solo Blender.** El recurso escaso es el turno, no las manos. Por eso casi todo se prepara **fuera** del editor (fichas, fuentes, scripts) y el turno solo ejecuta y verifica.
2. **La información no pasa por el director.** Vive en archivos. Al director le llegan mensajes de 10 líneas con la ruta del detalle.
3. **Cada tema tiene un dueño** que decide dentro de su campo y deja la decisión escrita.
4. **Nada está hecho hasta que lo revisa REV y lo prueba QA.** Quien construye no se aprueba a sí mismo.
5. **Lo que funciona se porta.** Cambiar algo que la Obra ya resolvió exige una decisión escrita.

---

## 1. Equipo (8 roles, todos Opus 5.5 en esfuerzo alto)

| Sigla | Rol | Responsabilidad | Decide | NO toca | Herramientas |
|---|---|---|---|---|---|
| **NAR** | Narrativa y dirección de experiencia (incluye el audio) | El guion de la V7 como diferencias sobre la Obra: Hall nuevo, portal, final. Los valores de la Partitura V7. Los textos del panel (en inglés). El inventario de voces y sonidos que se reutilizan. Los créditos oficiales | Qué pasa, en qué orden y cuánto dura; qué dice cada panel; qué voz o sonido va en cada momento | Unreal, Blender, ningún asset | Sin MCP. Lee documentos y fuentes |
| **ART** | Arte 3D | El portal (diseño, modelo, paquete). El paquete de importación del panel. Arreglos de un paquete si la importación falla | Forma, piezas, armado y presupuesto de cada modelo nuevo | Unreal. Los paquetes aprobados por Beltrán no se rediseñan: solo se corrige lo que impida importar | **MCP `blender`** (único usuario) |
| **MAT** | Materiales y shaders | Los materiales de todos los modelos nuevos (según cada LEEME), los de Hall2, el del portal, el del panel y el shader de Alma Lab para la protoameba | Cómo se construye cada material y qué parámetros expone, **respetando los nombres que el BP existente ya empuja** | Grafos de Blueprints, niveles, mecánicas | Prepara sin editor (HLSL, fichas, scripts). **MCP `unreal` por turno** para construir |
| **ANI** | Animación y Alma | El componente de armado y desarmado, común a todos los modelos. Las curvas de la puerta, la ola de luz, el portal y el fundido a blanco. La integración de Alma Lab como Alma de la obra (piel) y los rasgos de voz de todas las voces | Curvas, duraciones dentro del margen de la Partitura, y la técnica de Alma (piel o hija) | El director, las mecánicas, los materiales | Prepara sin editor. **MCP `unreal` por turno** |
| **INT** | Integración: director, Hall y flujo | La carpeta `ObraV7`, las copias de los niveles, el director duplicado y sus grafos nuevos (`V7Flow`), el Hall nuevo, el portal en el flujo, el final directo, la Partitura V7 en el editor | La arquitectura de Blueprints del flujo, dentro de la escalera de intervención del plan | Las mecánicas por dentro. Los assets fuera de `ObraV7/` | Prepara sin editor (las fuentes del Hall están en `.dsl`). **MCP `unreal` por turno** |
| **MEC** | Mecánicas y objetos | Importar los paquetes. Reemplazar sensor, mando, paleta, contenedor y HUD manteniendo la mecánica. El panel en cada etapa. Verificar el metaball | Qué peldaño de la escalera usa cada objeto y cómo se vuelve atrás | El flujo del director (pide los ganchos a INT). La lógica de detección de cada mecánica | Prepara sin editor (fichas por objeto). **MCP `unreal` por turno** |
| **QA** | Testeo, herramientas y rendimiento | Las herramientas (humo V7, variante de APK, medición, prueba de cabeza). Las líneas de base. Las pruebas de cada tarea y la verificación final. El presupuesto de rendimiento medido | Si una tarea **pasa o no pasa** la prueba. Su veredicto no se negocia | Arreglar lo que falla (lo devuelve al dueño) | Procesos `-game` (no usan el editor). **MCP `unreal` por turno** para pruebas en PIE. `adb` y APK solo con permiso |
| **REV** | Revisión | Revisa los planes antes del turno y los resultados después, contra la Obra, las reglas del proyecto y los errores de la V6. Lleva la consolidación de trampas nuevas y la coherencia de los documentos | Si una tarea está **aprobada, aprobada con notas o devuelta** | Construir o corregir. No escribe assets | Sin MCP por defecto (lee fuentes, volcados y capturas). Turno de **solo lectura** si lo justifica |

### Por qué este reparto
- **Mecánicas sí, como rol propio (MEC):** el pedido central es "mantener las mecánicas". Tener a alguien cuyo único trabajo es que cada objeto nuevo entre sin romperlas es el seguro contra el error 1 de la V6.
- **Rendimiento no es un rol:** con un solo editor, otro rol que necesite turno no acelera nada. El presupuesto lo fija el plan, lo mide QA y lo exige REV.
- **Audio no es un rol:** la base es la Obra, que ya trae sus ambientes y voces (en la V6 faltaron porque el director era nuevo). Lo que queda es decidir qué sonido existente acompaña cada cosa nueva (NAR) y preparar los rasgos de voz para Alma (ANI).
- **Dos roles en el flujo de Unreal (INT y MEC):** mientras uno está en el editor, el otro prepara su siguiente turno. El editor no queda ocioso.

### Qué lee cada rol al arrancar
Todos: `CLAUDE.md` · `.claude/skills/unreal-vr/SKILL.md` · `docs/REGLAS-DE-ORO.md` · `docs/obra-v7/PLAN-V7.md` · este archivo · `docs/obra-v6/CORRECCIONES-1.md`. Lo específico de cada uno está en su brief.

---

## 2. Protocolo de comunicación

### 2.1 Archivos del estudio (`docs/obra-v7/estudio/`)
| Archivo | Qué es | Quién escribe |
|---|---|---|
| `TABLERO.md` | Todas las tareas: id, título, dueño, estado, dependencias, criterio de aceptación, notas | Cada rol edita **solo sus filas**, con reemplazos de una línea. Nunca se reescribe el archivo entero |
| `DECISIONES.md` | Registro corto: decisión, por qué, quién, cuándo | Quien decide, en el momento. Se agrega al final |
| `TURNO.md` | El testigo del editor: quién lo tiene, desde cuándo, la cola | **Solo el director** (y quien devuelve, su línea de devolución) |
| `turnos/TK-<nn>-<ROL>-<tema>.md` | Ticket de cada turno: el plan antes y el acta después | El rol que pide el turno |
| `notas/<rol>.md` | Cuaderno del rol: estado, hallazgos, traspasos | Solo ese rol |
| `../DUDAS-BELTRAN.md` | Dudas que necesitan a Beltrán, con su decisión por defecto | Cualquiera agrega; solo Beltrán o el director cierran |

### 2.2 Mensajes al director: 10 líneas como máximo
```
[ROL] V7-xxx · ESTADO   (hecho | pide turno | devuelve turno | bloqueado | duda | aviso)
Qué: una línea.
Evidencia: ruta del archivo (acta, ficha, captura).
Sigue: qué hago ahora sin esperar.
Necesito: turno de ~N min (ticket TK-nn) | decisión D-xx | nada.
```
- El detalle **nunca** va en el mensaje: va en el cuaderno o en el ticket.
- Un rol **no se queda esperando**: después de pedir algo, sigue con su siguiente tarea sin editor.
- Entre roles no se conversa. Un traspaso se escribe en el cuaderno propio, sección *Traspasos*, con el id de la tarea destino, y se pone la ruta en la fila del tablero. Si urge, se le avisa al director en una línea y él reanuda al otro rol.

### 2.3 Estados del tablero
`pendiente` → `en curso` → `construido` → `revisado` (lo pone REV) → `probado` (lo pone QA) → `cerrado` (lo pone el director).
Además: `bloqueado (por qué)` y `devuelto (por quién, por qué)`.
Una tarea de solo documentos pasa de `construido` a `revisado` y se cierra sin QA.

### 2.4 Turnos del MCP de Unreal
**Pedir.** El rol escribe su ticket `turnos/TK-<nn>-<ROL>-<tema>.md` y manda el mensaje "pide turno". El ticket lleva:
1. objetivo y tareas del tablero que cubre;
2. assets que **crea** y que **modifica**, con rutas completas (todo dentro de `/Game/SoulCharger/ObraV7/`; una excepción necesita decisión escrita);
3. nivel que necesita abierto (estructura de un BP = nivel neutro `Shared/QuestController/Test_QuestCtrl`);
4. scripts y fuentes ya escritos, con su ruta;
5. duración estimada. **Tope: 40 minutos.** Si no alcanza, se corta en un punto seguro y se pide otro turno;
6. cómo se verifica dentro del turno;
7. clase de riesgo: **A** (director, Hall, mecánicas, un BP con instancias colocadas) o **B** (importar, materiales, niveles de prueba). Un ticket A necesita la revisión previa de REV.

**Recibir.** El director escribe en `TURNO.md` quién tiene el editor. Sin esa línea, nadie llama al MCP de Unreal. Al empezar, el rol:
- confirma la conexión con `SceneTools.get_current_level`;
- comprueba `IsPIERunning` (y lo repite **antes de cada tanda**);
- lista los paquetes sucios. Si el nivel abierto está sucio por cambios que no son suyos, **no carga otro nivel** y avisa al director.

**Durante.** Las reglas de siempre: `is_dirty` antes de cada `load_level`; nada de salidas gigantes al contexto (filtrar, o volcar a `ObraV7/out/` y buscar ahí); scripts con `try/except BaseException` que escriben su resultado a un json; contar actores antes y después de cada tanda; no compilar con PIE corriendo; con PIE corriendo, solo lecturas livianas.

**Devolver, guardado y limpio.** Antes del mensaje "devuelve turno":
1. PIE detenido.
2. Los BPs tocados compilan sin errores.
3. Guardado **con rutas explícitas** de los assets del ticket. **Nunca `save_assets([])`.** `BP_Obra_SC`, `BP_Harp_SC` y `BP_TBDirector_NC` quedan sucios solo por leerlos: no se guardan.
4. Banderas de prueba en su valor normal (`DebugStart` −1, `Speed` 1, `bPhotos` false, `bTest*` false, `bDemo` false).
5. El editor queda en el nivel neutro `Test_QuestCtrl`, salvo que el ticket diga otra cosa.
6. El **acta** al final del ticket: qué se hizo, qué no, conteo de actores por nivel tocado, paquetes que quedaron sucios y por qué, evidencia (rutas), y qué necesita el siguiente.
7. La línea de devolución en `TURNO.md` y las filas del tablero en `construido`.

Si algo sale mal a mitad de turno (un script que falla, un Undo inesperado, un actor que desaparece): **parar, no guardar, contar actores, escribir lo ocurrido y avisar.** No se arregla a ciegas.

**Si Unreal se cae:** nadie reintenta por su cuenta. Se avisa al director, que aplica el protocolo de la memoria `unreal-crash-protocolo` (restaurar, servidor en el puerto 8000, sin forzar el cierre).

### 2.5 Turnos de Blender
ART es el único usuario del MCP `blender`. Antes de la primera llamada confirma con el director que la sesión "Mesh 3D" de Beltrán no lo está usando. Trabaja en archivos `.blend` **nuevos** dentro de `VR_Test/Saved/ClaudeScripts/ObraV7/blender/`; los `.blend` aprobados se abren para leer o se copian, nunca se guardan encima.

### 2.6 Dudas para Beltrán, sin bloquear
1. Se agrega a `../DUDAS-BELTRAN.md`: id, la duda en una frase, opciones, **decisión por defecto**, qué assets dependen de ella y cómo se revierte.
2. Se sigue trabajando con la decisión por defecto, **de la manera más fácil de revertir** (una perilla, un TargetPoint, una instancia).
3. Se anota en `DECISIONES.md` que la tarea salió "por defecto D-xx".
4. El director decide si despierta la duda a Beltrán. Los roles no le escriben.

---

## 3. Orden de memoria y contexto

### 3.1 Qué es canónico y qué es efímero
| Canónico (sobrevive a la noche) | Efímero (no confiar) |
|---|---|
| `docs/obra-v7/` (plan, guion, partitura, estudio) | El contexto de la conversación de cada agente |
| Trackers `.claude/skills/unreal-vr/blueprints/BP_*V7*.md` y `_INDEX.md` | Los mensajes entre agentes y director |
| Trackers de modelos `.claude/skills/blender-3d/assets/` | Salidas crudas en `ObraV7/out/` y capturas sin elegir |
| Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV7/src/` y, al cierre, `tools/bp_fuentes/ObraV7/` | "Me acuerdo de que…" |
| `tools/obra_v7/`, `tools/unreal/*v7*` | |
| Los assets guardados en `/Game/SoulCharger/ObraV7/` | |

Regla: **si no está escrito en un archivo canónico, no pasó.** Un hallazgo que solo vive en el contexto de un agente se pierde en la primera compactación.

### 3.2 El cuaderno de cada rol (`notas/<rol>.md`)
Arriba, siempre al día (se reescribe):
```
## Dónde quedé (hora)
- Tarea en curso: V7-xxx, paso N de M.
- Último hecho verificado: … (ruta de la evidencia)
- Siguiente paso exacto: …
- Bloqueos: …
- Turno: tengo / no tengo / pedido TK-nn
```
Abajo, solo se agrega: *Hallazgos* (con ruta y cómo se midió), *Decisiones tomadas* (resumen; la versión oficial va en `DECISIONES.md`), *Traspasos* (para quién, tarea destino, qué necesita saber), *Trampas nuevas* (candidatas a `gotchas.md`).

**Cuándo se actualiza "Dónde quedé":** antes de cada mensaje al director, antes y después de cada turno, y cada vez que se cierra un paso.

### 3.3 Cómo retoma un agente
En este orden, y nada más hasta terminar:
1. su brief en `BRIEFS.md`;
2. `notas/<rol>.md`, sección *Dónde quedé*;
3. sus filas en `TABLERO.md`;
4. `DECISIONES.md` (lo agregado desde su última nota);
5. `TURNO.md`.
Después verifica **en el mundo** el "último hecho verificado" antes de seguir (el archivo existe, el asset está guardado): declarado no es aplicado.

### 3.4 Trackers y trampas
- Cada BP nuevo de la V7 tiene su tracker **antes** de que termine el turno que lo crea. Lo escribe quien lo creó.
- Antes de tocar un BP existente (aunque sea solo para heredar de él) se lee su tracker **y** el grafo o su fuente.
- Las trampas nuevas se anotan en el cuaderno. **Solo REV** las pasa a `references/gotchas.md`, al cierre, para que ocho agentes no editen el mismo archivo.
- `docs/MAPA-DEL-PROYECTO.md`, `docs/CATALOGO.md` y `CLAUDE.md` los actualiza REV en la última ola.

### 3.5 La memoria del proyecto (la carpeta de memoria de Claude)
**Solo escribe el director**, en un único archivo de estado de la V7, en cada hito: qué hito está verde, dónde está el tablero y qué decidió Beltrán. Los agentes no escriben memoria: su memoria es el cuaderno.

### 3.6 Higiene de contexto
- Leer por partes: el índice o la sección que hace falta, no el archivo entero. `GUION-V5` pesa 90 KB, `PERILLAS` 39 KB, `gotchas.md` más de 2.000 líneas: se buscan con Grep.
- Pocas capturas y elegidas: una hoja de contactos por tarea, no veinte imágenes.
- Un agente no lanza subagentes.

---

## 4. Revisión y testeo

### 4.1 El recorrido de una tarea
```
dueño prepara ──► [REV: revisión previa, si es clase A] ──► turno ──► construido
      ──► REV: revisión del resultado ──► QA: prueba ──► director: cerrado
```
Si REV o QA devuelven la tarea, vuelve al dueño con el motivo en una línea y la evidencia en el cuaderno de quien la devolvió. A la **segunda** devolución de la misma tarea, el dueño para y mide en vez de probar otra hipótesis; si es una función que falla dos veces, propone recortarla o tomar otra vía.

### 4.2 Lo que mira REV (lista completa en su cuaderno)
1. **¿Se portó o se reinventó?** Cada cambio cita el BP y la función de la Obra de donde sale. Si se cambió algo que andaba, hay una decisión escrita.
2. **Peldaño de la escalera:** ¿es el más bajo que alcanzaba?
3. **Nada pegado a la cámara**, salvo el HUD. Se busca en las fuentes cualquier lectura de la cámara dentro de un Tick que mueva algo visible.
4. **Un dueño por función** en cada celda (instrucciones, velo, ambiente, mando, reloj). Sin sistemas dobles.
5. **Un escritor por estado:** quién más escribe esa variable o ese parámetro en el mismo cuadro.
6. **Tiempos en la Partitura**, no en literales.
7. **Contrato de etapa** intacto: `StageRequestEnd` siempre termina en `bStageDone`.
8. **Textos en inglés y como textura**, no `TextRender`. Créditos oficiales, sin inventar.
9. **Nada fuera de `ObraV7/`** modificado. Tracker escrito. Fuentes guardadas.
10. **Valores de instancia de Beltrán** conservados en las copias (lo de la instancia le gana al Blueprint).

### 4.3 Lo que prueba QA (contra cada error de la V6)
| Prueba | Contra qué error | Cómo |
|---|---|---|
| **Humo V7 y humo de la Obra** | Romper lo que andaba | `python tools/unreal/smoke_obra_v7.py` y `python tools/unreal/smoke_obra.py`. Los dos en OK. Corren en otro proceso: no usan el turno, pero leen lo **guardado** |
| **Prueba de cabeza** | Cosas pegadas a la cámara | En PIE se gira la cámara ±40° y se mueve ±20 cm. La pose de mundo del velo, los títulos, el panel, el portal, Alma, las partículas y los objetos no cambia. Solo el HUD sigue a la cabeza |
| **Input real** | `bAuto` tapando fallas | Los gestos se prueban sin `bAuto`, sin `bSimulated` y sin sintéticos: la mano llevada por script hasta la zona, el gatillo real, la punta real sobre la paleta. Un gesto "probado con simulación" no está probado |
| **Estado estable** | Verificar el arranque | La captura y el valor se toman ≥ 3 s después del evento (cuadro 200, no cuadro 1). Se lee el valor **efectivo** (el del material de la instancia), no el declarado |
| **Recorte del elemento** | Mirar la escena y no la pieza | Recorte ×2 del elemento en tres estados: antes, durante, después |
| **Lado a lado con la Obra** | Rediseñar sin darse cuenta | El mismo momento en la Obra y en la V7, misma cámara, mismo `DebugStart`. Para todo lo que existe en las dos |
| **Velocidades medidas** | Viajes que marean | Velocidad tope y aceleración del pawn en cada caminata y en el portal, en el log |
| **Medición en Quest** | Optimismo del editor | APK `v7`, dos pasadas, tabla por tramo contra el presupuesto del plan. Solo con permiso (duda D9) |
| **Cierre** | Ensuciar el proyecto | `python tools/unreal/verificar_plugins.py` · `git status` contra `out/git_antes.txt`: nada modificado fuera de `ObraV7/`, `docs/obra-v7/`, `tools/` y los trackers |

Un instrumento se valida antes de creerle: cada prueba nueva se corre primero sobre un caso que **tiene** que fallar (control positivo).

### 4.4 Qué significa "probado"
QA escribe en la fila: la prueba hecha, el resultado y la ruta de la evidencia. "Pasó" sin evidencia no cuenta. Si una prueba no se pudo hacer (sin visor, sin permiso de APK), se escribe **"sin probar: motivo"** y la tarea no se cierra como probada: se cierra como "construido, pendiente de visor" y va a la lista para Beltrán.

### 4.5 Reglas de comportamiento del estudio
- Decir lo que es: si algo no funciona o no se probó, se escribe así.
- Antes de construir una interacción, buscar si ya existe (`references/assets-existentes.md`, `blueprints/_INDEX.md`, `docs/MECANICAS-PORTABLES.md`).
- Sin commits. Sin empaquetar ni instalar sin la orden del director. Sin tocar `DefaultEngine.ini` ni `DefaultGame.ini`.
- No se revisa ni se relata el trabajo de otras sesiones de Beltrán. Mensajes solo dentro de este estudio.
- Español neutro en documentos. Inglés dentro del visor.
