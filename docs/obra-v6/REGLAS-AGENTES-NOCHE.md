# Reglas comunes para los agentes de la noche V6 (2026-11-21)

> Las escribió el agente principal (desarrollo, Opus 5.5) y valen para todos los subagentes que ejecutan
> `PLAN-DESARROLLO-V6.md`. Ante una duda, manda el plan; ante un choque con este archivo, manda este archivo.

## Contexto
- Repo: `C:\Users\beltr\Desktop\Alma Digital Studio\Projects\VR Unreal` (Windows; Bash = Git Bash, PowerShell también).
- Proyecto Unreal: `VR_Test/` (UE 5.8). El target es Quest 3 standalone a 72 Hz, con renderer móvil.
- Beltrán duerme. No hay nadie a quien preguntar: **si una tarea se traba, aplica su plan B y sigue**.
- **Documentos de la V6**, en `docs/obra-v6/`:
  - `BRIEF-BELTRAN-2026-11-21.md`: el pedido;
  - `ANALISIS-V6.md`: los bugs (códigos B, C y R);
  - `GUION-V6.md`: qué tiene que pasar;
  - `PLAN-DESARROLLO-V6.md`: cómo se hace (tareas Txx y Px).
- La biblia técnica es la skill `.claude/skills/unreal-vr/`: empieza por `SKILL.md`, y los trackers de los BP están en `blueprints/`.
- **Respaldos ya hechos (T00)**, en `_Deprecated/respaldo-v6-2026-11-21/` (con `manifest.txt`): BP_Harp_SC, BP_AttractWorld_SC, BP_MindDirector_SC, Test_Attract_ContraluzV4, Test_Mind_Still, L_InnerCanvas, InnerCanvas/Blueprints, Plugins/SC_*/Content/Blueprints, empaquetar_obra.py, instalar_quest.ps1 y DefaultEngine.ini.
- **Carpeta de trabajo**: `VR_Test/Saved/ClaudeScripts/ObraV6/`, con `src/` (fuentes .py y .dsl), `out/` (json de resultados) y `caps/` (capturas).

## Reglas duras
1. **Solo el agente "Unreal" usa el MCP `unreal`.** Hay uno a la vez. Los demás agentes **no lo tocan** (ni para leer).
2. **El MCP solo se usa con las herramientas `mcp__unreal__*`, nunca por HTTP.** `toolset_name` lleva el path completo (`editor_toolset.toolsets.scene.SceneTools`, `editor_toolset.toolsets.asset.AssetTools`, etc.); las firmas están en `references/toolsets.md`.
3. **Tokens**: filtra siempre las salidas del MCP. Los volcados largos van a un archivo, y en el archivo se busca con Grep.
4. **Antes de cada `load_level`**: `AssetTools.is_dirty(<nivel actual>)`. Si está sucio y no lo ensuciaste tú, **no lo cargues**.
5. **Duplicar niveles y crear o editar materiales**: solo con llamadas directas `call_tool`, nunca dentro de `execute_tool_script` (gotcha 588).
6. **Cada `execute_tool_script`**:
   - va envuelto en `try/except BaseException`;
   - escribe su resultado a un json en `out/`;
   - lleva un canario.
7. **Cuenta los actores antes y después de cada tanda.** Guarda con rutas explícitas (`save_assets([rutas])`), **nunca `[]`**.
8. **StopPIE → compilar → guardar → StartPIE.** No compiles nunca con PIE corriendo.
9. **Los cambios de estructura de un BP** (variables, funciones, componentes) se hacen con `/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl` abierto.
10. **Grafo nuevo = `write_graph_dsl`. Grafo existente = cirugía de nodos.** Nunca re-escribas un grafo que ya existe.
11. **No modifiques assets fuera de `/Game/SoulCharger/ObraV6/`**, salvo la excepción del plan (`BP_Harp_SC.Release`, T24b). Los niveles de origen **nunca** se tocan: se duplican.
12. **Ningún tiempo narrativo como número en un grafo**: sale de la Partitura V6.
13. **Textos dentro del visor en inglés.** Documentos e informes en **español neutro** (no argentino: nada de voseo).
14. **Sin commits ni push.** No toques `DefaultEngine.ini` ni `DefaultGame.ini`.
15. **Si el editor crashea o el MCP deja de responder**:
    - para;
    - no intentes reabrirlo ni conectarte por otra vía;
    - escribe el estado en tu informe y termina.
16. **Voces de ElevenLabs sin procesar**: nada de normalizar, filtrar ni recortar silencios. La clave está en `~/.secrets/elevenlabs.txt`: no la imprimas ni la copies a ningún archivo.
17. **No instales nada en el visor** salvo que tu tarea lo diga (T41).

## El informe al terminar (lo que devuelves al agente principal)
Breve, máximo unas 40 líneas:
- qué tareas quedaron hechas y con qué criterio se verificaron;
- cuáles fueron por plan B y por qué;
- qué quedó pendiente;
- las rutas de las capturas que muestran el avance (en `caps/`, PNG; reducidas a ≤ 1600 px de ancho);
- los archivos y assets creados;
- el conteo de actores antes y después;
- el estado del editor al salir: nivel abierto, PIE detenido, todo guardado;
- cualquier trampa nueva que valga como gotcha.

Escribe además el mismo informe en `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_<tareas>.md`.
