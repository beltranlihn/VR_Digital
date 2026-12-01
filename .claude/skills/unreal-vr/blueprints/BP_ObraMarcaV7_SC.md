# BP_ObraMarcaV7_SC — marca inerte "aquí hay una Obra" para los ensayos (V7)

- **refPath**: `/Game/SoulCharger/ObraV7/Blueprints/BP_ObraMarcaV7_SC.BP_ObraMarcaV7_SC` · **hija de `BP_Obra_SC`** · creada 2026-11-23 (INT, TK-01).
- **Para qué**: los ensayos (`BP_StageRunner_SC.RBoot`, `BP_HallRunner_SC.HRBoot`) deciden `IsObra` con `GetAllActorsOfClass(BP_Obra_SC) > 0`. El director V7 es un duplicado, no una hija, así que sin esta marca los 6 ensayos corrían dentro de la V7 (Alma de ensayo, voces, `RWake`, velo propio, `HallIntro` antes que el director). La marca es de la clase que buscan y no hace nada.
- **Grafo**: `EventGraph` = `EventBeginPlay` → `PrintString "V7 MARCA: hija inerte de BP_Obra_SC (BeginPlay sobreescrito, no carga celdas)"` (solo log). Se borró el `Parent: BeginPlay` que el editor crea solo: así no corre `Begin` del padre (no carga celdas, no arranca el reloj, no toca el velo). La Obra no tiene `EventTick` (el reloj sale de `Begin`). Quedan los `EventTick`/`ActorBeginOverlap` vacíos de fábrica.
- **Instancia**: una sola, en `L_SoulCharger_V7`, label `ObraMarcaV7`, z −5000, `bHidden` true, componentes `Veil` y `Title` con `bVisible` false, **sin tags** (se le quitó el `TOUR` que hereda del CDO). `bActorEnableCollision` y `PrimaryActorTick` no se pueden escribir por MCP en la instancia.
- 🔴 No colocar en las celdas: fuera de la V7 los ensayos tienen que correr.
- No escribe nada que no sea su propio log. Si un día `BP_Obra_SC` agrega otro evento del motor (p. ej. `EventTick`), hay que sobreescribirlo también aquí.
