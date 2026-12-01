# TK-28 · MAT · las 5 almas del Hall con el material V7 (hija `BP_ProtoSoulV7_SC`)

> Plan antes del turno; acta al devolver. Origen: acta de INT en TK-26, parte A. El override de instancia no queda: la relectura muestra `MID_M_ProtoSoul_0` con padre `M_ProtoSoul`.

## Plan
- **Objetivo:**
  1. Una hija `BP_ProtoSoulV7_SC` cuyo Construction Script pone `M_ProtoSoulV7_SC` en `Body` **antes** de llamar al del padre. Así el MID que arma el padre ya nace del material V7, con todos sus parámetros.
  2. Las 5 almas `soul_pick` de `V7_Hall` se reemplazan por esa hija con los mismos valores de instancia.
- **Tareas:** V7-206 (parte de INT de TK-26 A, que pasa a MAT).
- **Riesgo:** **A** (5 actores nuevos con los valores de autor de Beltrán + 5 viejos ocultos). **Revisión previa de REV:** **APROBADO** TK-28 y M11 (12:51) con 3 condiciones, cubiertas en los pasos 6-8.

### Qué hace el CS del padre (leído en TK-15, `out/mat/protosoul_grafos.txt`)
`ApplyMesh` (`SetStaticMesh(Body, Mesh)`) → `SetRelativeScale3D(Body, Size)` → **`CreateDynamicMaterialInstance(Body)` sin material fuente** → `SetMID` → ~20 `SetScalar/VectorParameterValue(MID, …)` con las variables de la instancia (colores del alma, wobble, flotar, borde…).
- El hover y el resto escriben en esa misma `MID` en runtime.
- Nadie más crea un MID: `ApplyOnTop` existe pero no la llama nadie.

### Por qué el SetMaterial va ANTES del Parent (al revés que en las 3 hijas de la parte B)
- REV pidió para las amebas del HUD/pez `Parent → SetMaterial`. Allí el padre tenía el CS **vacío**, así que el orden daba igual.
- Acá el padre **crea el MID y le pone los parámetros**. Un `SetMaterial` después pisaría ese MID: se perderían el color del alma y el hover. Es el riesgo que marcó el director.
- Puesto **antes**, el `CreateDynamicMaterialInstance(Body)` del padre toma como fuente el material actual del componente, que ya es `M_ProtoSoulV7_SC`. Copia los parámetros sin una línea más: es el camino 1 del director ("sobreescribir el material de origen que usa el padre").
- `M_ProtoSoulV7_SC` es un duplicado de `M_ProtoSoul`: tiene todos los nombres de parámetro.
- El CS de la hija queda: `entrada → SetMaterial(Body, 0, M_ProtoSoulV7_SC) → Parent: ConstructionScript`. En las 3 hijas de la parte B el nodo `Parent` venía solo y se respetó; acá se rompe el enlace `entrada → Parent` y se intercala el `SetMaterial`.
- **Control dentro del turno** (por si el `CreateDynamicMaterialInstance` del padre tuviera un material fuente escondido, que explicaría lo que vio INT): antes de tocar `V7_Hall`, una instancia suelta de la hija en `Test_V7Modelos` y lectura del **padre del MID** del `Body`.
  - Si es `M_ProtoSoulV7_SC`: se sigue.
  - Si es `M_ProtoSoul`: **se para**, no se toca `V7_Hall` y se pasa al camino 2: recrear el MID desde la MI V7 y volver a poner los parámetros. Eso es más grande; va con otro ticket.

### Assets
- **Se CREA:** `/Game/SoulCharger/ObraV7/Blueprints/BP_ProtoSoulV7_SC` (padre `BP_ProtoSoul_SC`) + su tracker `.claude/skills/unreal-vr/blueprints/BP_ProtoSoulV7_SC.md`.
- **Se MODIFICA:** `/Game/SoulCharger/ObraV7/Maps/V7_Hall`: **+5** `BP_ProtoSoulV7_SC` con los datos de las 5 `BP_ProtoSoul_SC` (`soul_pick`). Las 5 viejas **NO se quitan** (director, 12:50: sacar actores se pregunta). Se **ocultan** con la receta de la cáscara vieja del Hall (TK-13): sin los tags `soul_pick`/`soul_idx_N`, con tag `V7Off`, `bHidden`, sin colisión y `Body`/`HoverGizmo` en `bVisible` false. `Test_V7Modelos`: +1 alma de prueba, que se deja como evidencia.
- **No se toca:** `BP_ProtoSoul_SC` (queda sucio por crear la hija: NO guardar), ningún otro actor de `V7_Hall`, los directores.
- Los directores encuentran las almas **por tag** (`HallPickStart`: `soul_idx_0..4`; el selector: `soul_pick`), no por referencia al actor. Por eso el reemplazo conserva los tags tal cual. Tracker `BP_HallDirector_SC` T2.

### Fuentes (`VR_Test/Saved/ClaudeScripts/ObraV7/src/mat/`)
- `tk28_almas.py`:
  - `MODE=leer`: por alma, etiqueta, transform, tags y **las variables cuyo valor difiere del CDO**, más el transform relativo de `Body`/`HoverGizmo` si difiere → `out/mat/tk28_antes.json`.
  - `MODE=copiar`: tags, etiqueta (`…_V7`), valores y comps a la nueva emparejada en el mismo orden. Relee y compara. Lee el padre del MID efectivo → `out/mat/tk28_copia.json`. Se niega si la cuenta de viejas y nuevas no coincide.
  - `MODE=ocultar`: solo si la copia dio `todas_ok`. Oculta las 5 viejas como se describe arriba, relee y lista quién tiene `soul_pick` después (tienen que ser solo las 5 nuevas) → `out/mat/tk28_ocultas.json`.
- `dryrun_tk28.py`: **TODO OK**, contra un nivel simulado (5 almas + un actor ajeno):
  - solo lee las 5;
  - copia lo que difiere (y no lo igual al CDO);
  - tags, comps y valores releídos iguales;
  - se niega sin nuevas;
  - `ocultar`: las viejas quedan sin `soul_pick`/`soul_idx`, con `V7Off`, ocultas y sin colisión; `soul_pick` solo en las 5 nuevas; ningún actor quitado (+5); se niega si la copia no dio OK.
- Spawnear actores **no** va en script (gotcha 383): son llamadas directas. No se quita ningún actor.

## Guion del turno (15 min, hora del sistema)
1. `get_current_level` · `IsPIERunning` · `is_dirty` del nivel abierto (si está sucio por otros, no se carga otro nivel: se avisa).
2. Con `Test_QuestCtrl` (estructura):
   - `BlueprintTools.create` de la hija;
   - cirugía del CS: `break_pins` entrada→Parent, `create_node` `SetMaterial` + `GetBody`, `connect_pins` entrada→SetMaterial→Parent, `set_pin_value` del material;
   - `read_graph_dsl` debe dar `(SetMaterial …) (|Parent:ConstructionScript)` en ese orden;
   - `compile_blueprint` (warnings as errors) → guardar.
3. **Control:** `Test_V7Modelos` → `add_to_scene_from_class` (directo) de la hija → padre del MID del `Body` = `M_ProtoSoulV7_SC`. Si no, se corta acá (punto seguro: hija guardada y sin tocar el Hall). Guardar `Test_V7Modelos`.
4. `V7_Hall` (`is_dirty` antes) → conteo de actores → `tk28_almas.py MODE=leer`.
5. 5 × `add_to_scene_from_class` (directo, en el orden de `tk28_antes.json`, con el transform de cada una).
6. `tk28_almas.py MODE=copiar` → `todas_ok` true. Si no, **se para**: no se guarda `V7_Hall` y se avisa (las nuevas quedan sin tags útiles).
7. `tk28_almas.py MODE=ocultar` → `todas_ok` true y `soul_pick` solo en las 5 nuevas → conteo de actores = antes **+ 5**.
7b. **Condiciones de REV** (12:51, TK-28 y M11 aprobados):
   - el MID efectivo se mide en **las 5** almas, no solo en la de prueba: ya está en `copiar` (`mid_padre` por alma, y `todas_ok` lo exige);
   - **PIE** (regla del director, 12:58: un `execute_tool_script` dura < 60 s y nunca arranca PIE ni espera adentro): `StartPIE` **como llamada directa** (Simulate, `warmupSeconds` 3) → `IsPIERunning` → `tk28_almas.py MODE=pie`, un script corto **solo de lecturas** (sin esperas ni PIE): `Souls` = 5, todas `BP_ProtoSoulV7_SC`, y el padre del MID de las 5 en el mundo de PIE = `M_ProtoSoulV7_SC` → `StopPIE` **directo**. Ningún otro script del ticket toca PIE.
   - El control negativo está en la prueba en seco: con una vieja en `Souls`, da NO ok.
8. **Se guarda `V7_Hall` solo si** `copiar`, `ocultar` y `pie` dan OK (las 5 con `M_ProtoSoulV7_SC`). Si no, no se guarda y se avisa. Después: `Test_QuestCtrl` → devolución en TURNO.md + mensaje.
- **Punto seguro de corte:** después del paso 3.
- **Vuelta atrás:** las 5 viejas siguen en el nivel. Volver = devolverles los tags de `tk28_antes.json`, quitarles `V7Off`, `bHidden` false, colisión y visibilidad de vuelta, y a las nuevas quitarles `soul_pick`/`soul_idx` y ocultarlas. Si algo falla antes de guardar, **no se guarda** `V7_Hall` y se avisa: queda sucio para el director (`load_level` no carga sobre un nivel sucio, gotcha 384).

## Acta (13:55)
- **Al empezar:** `Test_QuestCtrl` · PIE detenido · nivel limpio.
- **Paso 2:** `BP_ProtoSoulV7_SC` creada con cirugía del CS: `entrada → SetMaterial(Body, 0, M_ProtoSoulV7_SC) → Parent: ConstructionScript`, releído con `read_graph_dsl`. Compila (`warnings_as_errors`). Guardada.
- **Paso 3, control:** en `Test_V7Modelos` (21 → 22), el `Body` da `MID_M_ProtoSoulV7_SC_0` con padre `M_ProtoSoulV7_SC`. Guardado.
- **Paso 4:** `V7_Hall` cargado fresco (después del guardado de ANI de las 13:53; `hall_alma_exit` no se tocó). 66 actores. Lectura: 5 almas, 7 valores de autor cada una (`CoreColor`, `EdgeColor`, `GradColorA/B`, `OpacityCore/Rim`, `Size`). Se salteó `MID` (estado). → `out/mat/tk28_antes.json`.
- **Paso 5:** 5 × `add_to_scene_from_asset` directo, en el transform de cada vieja.
- **Paso 6, copiar** (pareja por posición, no por orden): **5 de 5 OK**.
  - 7 de 7 valores, sin diferencias al releer, tags `soul_pick` + `soul_idx_N` iguales.
  - **MID de las 5 = `MID_M_ProtoSoulV7_SC_0` con padre `M_ProtoSoulV7_SC`** (condición 1 de REV).
  - → `out/mat/tk28_copia.json`.
- **Paso 7, ocultar las viejas:** `Tags` = `[V7Off]` (escrito en dos pasos: `[]` y después el arreglo nuevo), `bHidden` true, `Body`/`HoverGizmo` en `bVisible` false, releído en las 5.
  - Colisión: `bActorEnableCollision` y `CollisionProfileName` **no se pueden escribir** por MCP, pero el `Body` de las viejas ya es `NoCollision` (`BodyInstance` releído).
  - `soul_pick` lo tienen solo las 5 nuevas. Actores 66 → **71 (+5)**.
- **Paso 7b, PIE** (`StartPIE` Simulate directo, lectura corta aparte, `StopPIE` directo):
  - `BP_SoulPicker_SC_C_0.Souls` = **5, todas `BP_ProtoSoulV7_SC`**;
  - el MID de las 5 en el mundo de PIE nace de `M_ProtoSoulV7_SC` (condición 3 de REV) → `out/mat/tk28_pie.json`;
  - `StartPIE` devolvió `Accessed None … Pawn` de `BP_HallDirector_SC`: Simulate no tiene pawn, es del Hall de hoy y no de esta tarea.
- **Paso 8:** las tres condiciones se cumplieron → **`V7_Hall` guardado**.
- **Guardado con rutas:** `ObraV7/Blueprints/BP_ProtoSoulV7_SC`, `ObraV7/Maps/Test_V7Modelos`, `ObraV7/Maps/V7_Hall`. Ningún sucio mío. `BP_ProtoSoul_SC` no quedó sucio.
- **PIE:** detenido. **Nivel al devolver:** `Test_QuestCtrl`. **Tracker:** `.claude/skills/unreal-vr/blueprints/BP_ProtoSoulV7_SC.md`.
- **Sin probar:** en el visor (colores y hover de las 5 en la elección). Humo V7: lo corre QA.
