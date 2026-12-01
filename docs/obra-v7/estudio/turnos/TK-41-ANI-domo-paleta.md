# TK-41 · ANI · domo del comienzo de la paleta (plan B2) en BPC_ArmadoV7_SC

## Plan
- **Objetivo:** que de 0 a 0,5 s del armado de la paleta se vea la malla estática del domo, deformada por su material con `ArmadoT` (ART + MAT), y que desde 0,5 s se vea el SK como hoy. Pedido de Beltrán (plan B2), 11-23 ~20:30. Lo demás no cambia: con `DomoHasta` = 0 el componente se comporta igual que hoy.
- **Tareas del tablero:** V7-302 (armados P1), paleta.
- **Riesgo:** A: el componente está en todos los objetos V7. Pide revisión de REV.
- **Revisión previa de REV:** **aprobado con 2 notas** (director, ~20:45):
  - **(1)** Antes de colgar el domo, `get_bone_names` de `SK_PaletteTerr4_SC` tiene que confirmar el hueso `root` (si no, se usa el nombre real en `DomoSocket`). Además, en el grafo: si `DoesSocketExist(SK, DomoSocket)` es falso, no se cuelga, `DomoHasta` pasa a 0 (sin domo, el SK como hoy) y se avisa por log. Así nunca queda un domo en el origen sin aviso.
  - **(2)** El domo lleva solo el tag `ArmadoDomo`. La prueba de que el mando y el sensor no cambiaron es la regresión de QA, después de aplicar.
- **Assets que se MODIFICAN:**
  - `/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC`: 5 variables y 1 función nuevas, y cambios en 4 funciones.
  - El dueño de la paleta (`BP_DrawPaletteV7_SC` y `Lab/BP_ObjPaletaV7_SC`; lo pone MEC o lo hago yo con su visto bueno): un `StaticMeshComponent` con la malla del domo y la etiqueta `ArmadoDomo`, y en su `BPC_ArmadoV7_SC` `DomoHasta` = 0,5.
- **Nivel abierto que necesito:** `Shared/QuestController/Test_QuestCtrl` para la estructura del componente. Para probar, `ObraV7/Maps/Test_V7Morph`.
- **Fuentes ya escritas** (en `VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/`):
  - `armadov7_src.dsl` y `build_armadov7.py`, ya con B2.
  - Versiones de antes: `armadov7_src_preB2.dsl` y `build_armadov7_preB2.py`.
  - Generado: `out/ani/armadov7_dsl.json` y `armadov7_spec.json` (37 variables, 20 funciones). Se aplica con `bp_builder_v7_mcp.py` (variables) y `writer_v7_mcp.py` (grafos).
- **Duración estimada:** 25 min.
- **Punto seguro de corte:** antes de escribir los grafos. Las variables nuevas, solas, no cambian nada.

### Diseño
- **Contrato nuevo**, igual que los otros tags:
  - `ArmadoDomo` = la malla estática del domo.
  - Perillas por instancia:
    - `DomoHasta`: segundos de la toma de armado, la misma unidad que `ArmadoT`. 0 = sin domo.
    - `bDomoEnDesarme`: false por defecto.
    - `DomoSocket`: "root" por defecto.
- **Escala:** el componente cuelga el domo del hueso `DomoSocket` del SK en `ArmSK` (SnapToTarget ×3). Así la escala de la raíz (`0,25 + 0,75·back(t/0,32)`, que pone la toma) la hereda el domo sin copiar la curva. El SK ya anima oculto (`AlwaysTickPoseAndRefreshBones`), tickea después del componente y el domo, colgado de él, se mueve en el mismo cuadro.
- **Un escritor:** `ArmApply` → `ArmDomoApply` → `ArmSKApply`, en el mismo cuadro y desde el mismo `P`/`ArmadoT`.
  - `DomoVis` = hay domo y `DomoHasta` > 0, no es el cuadro de preparación, y además (armando y `P < DomoHasta`) o (`bDomoEnDesarme`, desarmando y `ArmadoT < DomoHasta`).
  - Domo: `bHiddenInGame = !DomoVis`, y `ArmadoT` en su material, que es el mismo parámetro que el SK.
  - SK: oculto si `DomoVis`, o por lo de hoy.
- **Desarmado:** por defecto solo SK, porque la toma de desarmado (1,2 s) no es el armado al revés y la pose del domo no coincidiría. `bDomoEnDesarme` = true solo si el LEEME de ART dice que se puede.
- **Cuadro de preparación:** domo y SK ocultos. La raíz todavía no tiene la pose, y el domo se vería un cuadro a tamaño 1.
- **Lo que pido a MAT:** el material del domo lee el parámetro escalar `ArmadoT`, en segundos de la toma, y calcula `w(t)` con él.
- **Lo que pido a ART:** que el domo tenga su origen y orientación en la raíz del SK (escala 1) y que su pose a `DomoHasta` sea la del SK en ese instante.

### Cómo se verifica dentro del turno
0. `SkeletalMeshTools.get_bone_names(SK_PaletteTerr4_SC)` contiene `root` (nota 1 de REV).
1. `ids_check`: que existan `Transformation|AttachComponentToComponent` con sus pines (SocketName, las tres reglas, bWeld) y `Rendering|Components|DoesSocketExist`. Si algún id es otro, se corrige en `armadov7_src.dsl` y se regenera.
2. Compilar sin errores. La regresión del sensor y el mando (con `DomoHasta` = 0) la hace QA después de aplicar (nota 2 de REV).
3. Con el instrumento validado (`Test_V7Morph`, toma pausada), paleta con domo a 0,1 / 0,3 / 0,49 / 0,51 / 1,0 s:
   - 0,49 contra 0,51: el corte no se nota (pocos px).
   - 0,1: plato liso.
   - Recortes ×2 contra el video.

## Acta
- **Al empezar:** `Test_V7Modelos` limpio, PIE detenido. Se cargó `Shared/QuestController/Test_QuestCtrl` para la estructura.
- **Hecho:**
  - `get_bone_names` confirma `root`.
  - Ids confirmados (`DoesSocketExist` es `Transformation|`: corregido en la fuente).
  - `BPC_ArmadoV7_SC`: +5 variables, +`ArmDomoApply`, reescritas 4 funciones, compila sin errores.
  - Componente `Domo` y `DomoHasta` 0,5 en `BP_DrawPaletteV7_SC` y `Lab/BP_ObjPaletaV7_SC`.
  - `DomoSocket` puesto a mano en los dos: la plantilla vieja lo traía en `None`.
- **No hecho:** la prueba en PIE (la hace QA) y el desarmado con domo (`bDomoEnDesarme` false).
- **Conteo de actores:** no se colocó nada (`Test_V7Objetos`: 21).
- **Guardado con rutas explícitas:** `ObraV7/Blueprints/BPC_ArmadoV7_SC`, `ObraV7/Blueprints/BP_DrawPaletteV7_SC`, `ObraV7/Blueprints/Lab/BP_ObjPaletaV7_SC`.
- **Paquetes que quedan sucios:** `Lab/BP_ObjMandoRV7_SC`, `Lab/BP_ObjMandoLV7_SC` y `Lab/BP_ObjSensorV7_SC`. Los dejó así el recompilado del componente; no tienen cambios míos.
- **Nivel abierto al devolver:** `ObraV7/Maps/Test_V7Objetos`.
- **Trackers:** `blueprints/BPC_ArmadoV7_SC.md`.
- **Lo que necesita el siguiente (QA):**
  - Hoja de la paleta a 0,1 / 0,3 / 0,49 / 0,51 / 1,0 s. Se espera el plato liso a 0,1 y el corte sin salto a 0,5.
  - Regresión del mando y el sensor.
  - En el log, que no aparezca "ARMADO: sin el hueso del domo".

---
## Plan v2 (planB v2 de ART: cúpula de 0 a 1,1 s; las teclas salen del SK) · para REV
- **Pedido (director, ~20:35):**
  - `DomoHasta` 1,1 en las dos paletas.
  - Componente `Domo` → `SM_PaletteTerr4_Cupula2_SC` (MAT).
  - El SK ya NO se oculta con el domo: de 0 a 1,1 s se ven los dos. El plato del SK lo colapsa su material mientras `ArmadoT < 1,1` (MAT), y las teclas del SK se ven desde 0,6 s.
- **Cambio en el componente** (riesgo A, toca `BPC_ArmadoV7_SC`):
  - 1 variable nueva, `bSKConDomo` (bool, editable, **false** por defecto). Con false se comporta como la v1 aplicada a las 21:00; mando y sensor no la usan.
  - 1 función reescrita, `ArmSKApply`: el SK se oculta con `(DomoVis y no bSKConDomo) o Prep o desarmado o (armado y con Usos)`. Es la única línea que cambia: 27 → 30 nodos.
  - `ArmDomoApply` no cambia: el domo se ve de 0 a `DomoHasta` y recibe `ArmadoT`. Sigue siendo un solo escritor de la visibilidad, en el mismo cuadro.
- **Cambio en los dueños:** `Domo.staticMesh` = v2 y, en `Armado`, `DomoHasta` 1,1, `bSKConDomo` true y `DomoSocket` root (releído).
- **Sin cambio:** el cuadro de preparación oculta los dos. Desarmado: solo SK (`bDomoEnDesarme` false); con `bSKConDomo` eso no cambia.
- **A verificar en la hoja de QA:**
  - Entre 0,6 y 1,1 s, las teclas del SK y el domo a la vez, sin pelea de profundidad entre la cúpula y el plato colapsado del SK. Si la hay, es de MAT/ART: el plato del SK tiene que quedar dentro de la cúpula.
  - 1,09 contra 1,11 s sin salto.
- **Fuentes** (`ObraV7/src/ani/`):
  - `armadov7_src.dsl` y `build_armadov7.py`, ya con v2 (38 variables). La v1 quedó como `*_B2v1.*`.
  - Scripts: `tk41/v2_componente_mcp.py` (con `Test_QuestCtrl`) y `tk41/v2_duenos_mcp.py` (un dueño por corrida; corta si no existe la SM v2).
- **Turno:** después de MAT (~20:40), unos 10 min.

## Acta v2 (21:20)
- **Hecho:**
  - `bSKConDomo` agregado y `ArmSKApply` reescrita (30 nodos). Compila y está guardado.
  - En las dos paletas: `Domo` apunta a la SM v2, con `DomoHasta` 1,1, `bSKConDomo` true y `DomoSocket` root (releídos y guardados).
- **Sucios sin guardar:** el mando R, el mando L y el sensor del lab. Los marcó el recompilado del componente; no tienen cambios míos.
- **Nivel abierto al devolver:** `Test_V7Objetos`, limpio y con 21 actores.
- **Sigue QA** con la hoja de la v2.
