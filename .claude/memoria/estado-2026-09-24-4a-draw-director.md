---
name: estado-2026-09-24-4a-draw-director
description: "BP_DrawDirector_NC: un solo actor con 21 perillas que centraliza TODO el look del dibujo de Neural Canvas, para poder migrarlo colocando una pieza; y el degradado rehecho como rampa normalizada al trazo"
metadata:
  node_type: memory
  type: project
---

Segunda jornada del 2026-09-24 en **Neural Canvas**, continuando [[estado-2026-09-24-3a-dibujo-neural-canvas]]. Beltran: *"Lo bueno del director es que centralizaria todo para despues llevarlo a otros proyectos"*.

## `BP_DrawDirector_NC` — el mando unico
Actor en `/Game/Drawing/BP/`. **21 perillas en 6 categorias** (01 Color, 02 Ancho por velocidad, 03 Forma de la punta, 04 Vaiven, 05 Degradado, 06 Brillo). Antes estaban repartidas en **cuatro sitios**: el componente, `M_Emissive`, `M_Emissive_Inst` y `BP_Stroke` — y los colores estaban duplicados (array del componente + dos literales hardcodeados en el Construction Script de la paleta).

**Es una pieza de DATOS PURA: cero nodos.** Quien aplica es `BP_Stroke`, que es el dueno de los MIDs de los tres pinceles. Razon tecnica dura: **`add_function_param` NO acepta tipos objeto** (solo primitivos y structs basicos), asi que no hay forma de crear por MCP una funcion `ApplyLookTo(trazo)`. La referencia viaja por **setter de variable** (`add_object_variable` si acepta clases).

Flujo: `Setup` → `PullDirector` (`GetActorOfClass`, cachea, copia colores/anchos) → `EnsurePalette` → `RefreshColors`. Y en `Press`, tras spawnear: `stroke.Director` + `stroke.ColorIdx` + `stroke.ApplyLook()`.

🔴 **Riesgo asumido y mitigado**: `GetActorOfClass` + `IsValid` es la dependencia de nivel invisible de `gotchas.md` §274 — sin el director en el nivel el dibujo **se calla** y usa otros valores. `PullDirector` tiene rama `Is Not Valid` con `PrintString` explicito.

## El degradado, rehecho (4 pasadas hasta que funciono)
Termino siendo **una rampa normalizada al largo del propio trazo**, no una onda espacial:
```
t     = saturate( UV.Y / max(StrokeLength, 1) )   // 0 al nacer, 1 en la punta
t'    = saturate( t + sin(Time·GradSpeed)·GradTravel )
alpha = pow(t', GradSharp) · GradAmount
color = lerp(Colors[i], GradColors[i], alpha)
```
- **`Colors` y `GradColors` son arrays paralelos**: cada paleta lleva su color principal Y su color de degradado.
- No se repite nunca → imposible la "piel de tigre". Los dos colores salen **puros** en los extremos. Funciona igual en un trazo de 10 cm que en uno de 3 m.
- `max(StrokeLength, 1)` es obligatorio: el parametro **nace en 0** → division por cero en el primer frame.
- `GradFreq` se borro (era la causa del problema, ver [[degradado-frecuencia-contra-tamano]]).

Beltran: *"Super. Funciona."*

## Estado
- Todo guardado y verificado (`is_dirty` false, compiles con `warnings_as_errors`, log revisado).
- 🔴 **Neural Canvas NO tiene git** — sigue sin control de versiones. El tracker `blueprints/BP_DrawDirector_NC.md` del repo de Soul Charger tiene el detalle completo, **sin commitear**.
- ⬜ Sin visor: solo esta pasada de animacion quedo sin probar en gafas.
- ⬜ Migrar a Soul Charger. Al migrar, **colocar `BP_DrawDirector_NC` es el paso obligatorio** — es el unico actor que el paquete necesita en el nivel.
