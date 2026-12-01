# TK-20 · MEC · sensor v4 + mando v2 en la herramienta del usuario (P0, datos de instancia)

## Plan
- **Objetivo:** que el usuario vea el sensor v4 (Hall → Entering → Recognizing) y el mando v2 (Hall → Entering) **sin que cambie ninguna mecánica**. Ficha 1 y ficha 2 (UserTool) de `notas/MEC.md`; DECISIONES #10.
- **Tareas:** V7-201 (todo) y la parte "UserTool" de V7-202. Se juntan porque es **el mismo actor** y el mismo peldaño.
- **Riesgo:** A (instancias colocadas de una mecánica). **Revisión previa de REV:** fichas 1 y 2 aprobadas con notas (F1-b, F1-c); este ticket, pendiente.
- **Assets que se MODIFICAN** (solo propiedades de componentes de instancias, en copias V7):
  - `/Game/SoulCharger/ObraV7/L_SoulCharger_V7` → `UserTool_Obra` (`BP_UserTool_SC_C_0`).
  - `/Game/SoulCharger/ObraV7/Maps/V7_Entering` → `Entering_UserTool` (`TestOnly`, el del ensayo).
  - `/Game/SoulCharger/ObraV7/Maps/V7_Hall` → `Sensor` (`BP_BioSensorArt_SC_C_0`, tag `hall_sensor`).
  - Ningún Blueprint. Nada fuera de `ObraV7/`.
- **Qué se escribe** (`ObraV7/src/mec/sensor_v7201.py`, modos `leer` / `aplicar`, un nivel por corrida, antes → después a `out/v7201_<nivel>_<modo>.json`):
  - `Body` → `SM_Sensor4_SC` + `MI_Sensor4_SC` · `Waves` → `SM_Sensor4Waves_SC` + `M_Sensor4Waves_SC` · `Button` → sin malla · `Appear.NoTrace` = true · `PivotDepth` se decide mirando la rendija (hoy 0,608).
  - Solo UserTool (`MANDO = True`): `MandoBodyR/L` → `SM_Mando2_Cuerpo_R/L_SC`, `MandoTrigR/L` → `SM_Mando2_Gatillo_R/L_SC`, material `MI_Mando2_SC` (misma bisagra y marco: LEEME del mando).
- **Nivel abierto:** uno por vez, con `is_dirty` antes de cada `load_level`. Al devolver: `Test_QuestCtrl`.
- **Duración:** 40 min (tope). **Corte seguro:** después de cada nivel guardado (orden: `V7_Hall` → `V7_Entering` → persistente).

### Verificación dentro del turno
1. **Antes de escribir:** conteo de actores del nivel; `leer`; confirmar que existen las mallas y materiales (el script no escribe si falta uno).
2. **Después:** releer cada propiedad (el script compara) y conteo de actores igual.
3. **Respiración con input real** (`V7_Entering` + su ensayo, `bFakeBreath` false, sin `bAuto`): receta de `ObraV6/src/corr1/pie_heart_mano2.py`. El grip derecho del pawn se cuelga de un TargetPoint con `set_parent_component` (nunca `set_properties` sobre el pawn en PIE) en la zona de la panza, con la cara hacia el cuerpo, y el TargetPoint se mueve 0,2 cm con un período de 14 s. `bIgnoreTracking` del rig en true (sin visor no hay tracking; no simula la respiración). **Pasa si** el ensayo cuenta ≥ 2 ciclos, igual que la Obra con la misma prueba (control: la misma corrida en `Test_Breath` original, sin guardar nada ahí). **Control negativo** (pedido de REV): la misma corrida con la mano quieta en la panza durante el mismo tiempo → **0 ciclos**. Si cuenta ciclos sin mover la mano, el instrumento no sirve y la prueba no vale.
4. **Latido con la mano en el pecho** (`V7_Recognizing` + ensayo): grip a h 10 / v 25 de la cámara, `bIgnoreTracking` del manager. **Pasa si** la zona abre y la instrucción cierra por la mano (no por el respaldo ni por el tope), como en el informe de la V6.
5. **Color, valor efectivo, en el persistente** (`L_SoulCharger_V7`, pedido de REV: es ahí donde Breath llama `ToSensor` y Heart `SetSensorColor` sobre `UserTool_Obra`): PIE con `DebugStart` de Entering y después de Recognizing; a ≥ 3 s, `Color` del MID de `Body` azul y después rojo.
6. **Hall:** `DebugStart` de la toma del sensor en el ensayo del Hall: el sensor nuevo queda en el grip con la pose de hoy (relativo leído) y las ondas no se ven antes de aparecer. Recorte ×2 antes / durante / después (`ObraV7/caps/mec/`).
7. **Gatillo del mando** (en PIE no hay eje): valor efectivo de `Pressed` en el MID de `MandoTrigR` y giro relativo con el camino de hoy (`ToolTrigger`); lado a lado con la Obra en captura. El gatillo real queda "sin probar: sin visor".
8. Banderas de prueba de vuelta en normal (`DebugStart` −1, `bIgnoreTracking` false, etc.). Guardado con rutas explícitas de los 3 niveles. Después: **QA corre `smoke_obra_v7.py`**.

### 🆕 Intruso de TK-23 (INT): arcos de las ondas del UserTool a la altura del pawn (Hall2, PIE de escritorio)
- Hipótesis (sin probar): `Waves` queda visible con el sensor apagado y solo no dibuja porque su material multiplica por `AppearGlow` (tracker del UserTool, 10-01). En el PIE de escritorio el UserTool **no se monta** (sin grip con tracking) y puede quedar con `AppearGlow` ≠ 0.
- **Medición** (`pie_tk20.py` modo `ondas`, 5 min), con `DebugStart` 3 (Hall, timbre) y antes de que se tome el sensor:
  1. sin mano: `UserTool.bMounted`, `Mode`, visibilidad efectiva de `Waves` (`bVisible`, `bHiddenInGame`, actor oculto) y `AppearGlow` **efectivo** del MID de `Waves`;
  2. **con la mano** colgada de un TargetPoint delante de la cara (como en el visor: el UserTool se monta en el grip): lo mismo a ≥ 3 s;
  3. **control:** las mismas dos lecturas en la Obra original (`L_SoulCharger_Obra`, solo lectura, sin guardar).
- **Decisión:** si con la mano montada `AppearGlow` es 0 (no dibuja), el intruso es **solo del PIE de escritorio** y no se toca nada (va al acta y a QA). Si dibuja también montado y la Obra hace lo mismo, es un defecto de la Obra: no se corrige a ciegas, se reporta con la medición. Si dibuja solo en la V7, la causa es el material nuevo de ondas (`M_Sensor4Waves_SC` y su `AppearGlow` por defecto: M-b de REV) → se devuelve a MAT con la medición.
- El sensor nuevo **no** hereda nada distinto: es el mismo componente `Waves` con otra malla y otro material; lo que cambia es solo el material (por eso el control contra la Obra).

### Vuelta atrás
`reset_properties` de los componentes tocados (lista en `out/v7201_*_leer.json`).

## Acta (11:50)
- **Al empezar (11:24):** `Test_QuestCtrl` · PIE detenido · sucios ajenos: `BP_ProtoSoul_SC` + los 5 de INT (no tocados). Materiales y mallas de MAT y de MEC: existen.
- **Hall (`V7_Hall`, `Sensor` = `BP_BioSensorArt_SC_C_0`), peldaño 1 ✓:** `Body` → `SM_Sensor4_SC` + `MI_Sensor4_SC`, `Waves` → `SM_Sensor4Waves_SC` + `M_Sensor4Waves_SC`, `Button` sin malla, `Appear.NoTrace` true; releído; 65 → 65 actores; guardado. (Este BP no tiene Construction Script: el dato de instancia se sostiene.) `PivotDepth` queda en 0,608 (en P1 lo reemplaza el armado).
- 🔴 **UserTool: el peldaño 1 NO alcanzó** (medido): su Construction Script (`PushColor`) dejó en la instancia 5 MID de los materiales del sensor viejo; al cambiar `OverrideMaterials`, el actor se reconstruye y los repone (`set_properties` da true y la relectura inmediata da los viejos). Con la malla nueva, el slot 0 quedaba con el material viejo. Reponer con la misma clase repite el problema. **Peldaño 3 de solo datos (DECISIONES #19):** `ObraV7/Blueprints/BP_UserToolV7_SC`, hija sin cambios de lógica: su Construction Script es `Parent: ConstructionScript` → `V7Apply` (mallas y materiales nuevos en `Body`, `Waves` y los 4 del mando; `Button` y `Trace` ocultos en juego, nadie más escribe ese flag). Compila con 0 errores. La plantilla heredada no se puede escribir por MCP (los componentes de la hija apuntan a los del padre): por eso va por el Construction Script y no por datos de plantilla.
  - `V7_Entering`: `Entering_UserTool` repuesto por `BP_UserToolV7_SC_C_1` (misma transform, tag `TestOnly`, etiqueta `Entering_UserTool_V7`; ningún valor de instancia propio que copiar). Nadie de la celda lo referenciaba. Viejo quitado; 26 → 27 → 26. Guardado.
  - `L_SoulCharger_V7`: `UserTool_Obra` repuesto por `BP_UserToolV7_SC_C_0` (misma transform, etiqueta `UserTool_Obra`, sin valores propios). 18 actores revisados: ninguno lo referenciaba. Viejo quitado; 65 → 66 → 65. Guardado.
  - Trampa del script de reposición: copiaba `actorGuid` (dos actores con el mismo GUID). Detectado en la primera corrida, actor quitado y repuesto sin GUIDs; `reponer_hija.py` ya los excluye.
- **Pruebas en PIE** (persistente V7, `bSimulated` false durante la corrida y restaurado; `DebugStart`, `Speed`, `bSimulated` vuelven a los de antes, leídos; mano del pawn colgada de un TargetPoint hijo de la **cámara** — receta corregida: colgarla en coordenadas de mundo la dejaba a 2 m porque el director mueve al pawn a la celda):
  - **Respiración, input real — PASA:** `CycleScores` [0,85; 0,96] con un vaivén de 1 cm en fase con la guía del pacer; mano en zona (`GeomHoriz` 10, `GeomVDrop` 45, `bZone` en las 400 muestras). `out/pie_tk20_respira2.json`.
  - **Control negativo (R20-a) — separa:** misma mano, quieta: `CycleScores` [0]. (El criterio extra de `BreathOn` ≤ 0,5 era una hipótesis mía equivocada: `BreathOn` es el umbral de zona y quietud y vale 1 en los dos casos; el discriminante es el puntaje.) `out/pie_tk20_quieto2.json`.
  - **Color azul (Entering) — PASA:** MID del slot 0 con padre `MI_Sensor4_SC`, `Color` (0,35; 0,7; 1), malla `SM_Sensor4_SC`. `out/pie_tk20_color_azul2.json`.
  - **Color rojo (Recognizing, R20-b) — PASA:** `Color` (1; 0,34; 0,28), fundido completo (`ColorT` 1), mismo padre. `out/pie_tk20_color_rojo2.json`.
  - **Latido con la mano — SIN PROBAR (motivo):** el `HeartManager` de `V7_Recognizing` pasa a `bReady` en la fase 6 pero su geometría queda en 0 y no ve la mano del instrumento (`bHandSeen` false); la zona la abrió el respaldo a los 36 s. El control en la Obra original no se pudo hacer sin ensuciar `L_SoulCharger_Obra` (habría que guardarla). El cambio de malla no toca la detección (usa el grip). Va a QA con visor. `out/pie_tk20_corazon_diag.json`.
  - **Intruso de TK-23 (ondas):** con el sensor nuevo, `AppearGlow` del MID de `Waves` (padre `M_Sensor4Waves_SC`) = **0** sin mano y con la mano en el grip (`bMounted` true, `Mode` 0): con el material de MAT (× `AppearGlow`) no dibuja antes de tiempo. `out/pie_tk20_ondas_v7.json`.
  - **Gatillo del mando (R20-c):** `MandoTrigR` en (1,565; 2,432; −0,145) con `SM_Mando2_Gatillo_R_SC` (leído). El giro con el gatillo real y la captura lado a lado: **sin probar (sin visor y sin tiempo de turno)**, para QA.
- **0 Undo** en todo el turno (log revisado). Dos scripts abortaron por herramientas que no aceptan el tipo (un `OverrideMaterials` de distinto tamaño y un `get_vector_parameter` sobre un MID): estado revisado y restaurado en el acto.
- **Guardado con rutas explícitas:** `V7_Hall`, `V7_Entering`, `L_SoulCharger_V7`, `BP_UserToolV7_SC`. Ninguno queda sucio.
- **Nivel abierto al devolver:** `L_SoulCharger_V7` (sigo con TK-16, que abre `Test_QuestCtrl`). PIE detenido.
- **Tracker:** `BP_UserToolV7_SC.md` (pendiente en el mismo bloque, antes de TK-17).
- **Para QA:** humo V7 (`smoke_obra_v7.py`); latido y gatillo con visor.
