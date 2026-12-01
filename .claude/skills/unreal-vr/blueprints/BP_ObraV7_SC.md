# BP_ObraV7_SC — el director de Soul Charger V7 (duplicado de BP_Obra_SC)

- **refPath**: `/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC` · duplicado de [[BP_Obra_SC]] el 2026-11-23 (INT, TK-01, hito M0). Todo lo que dice el tracker de `BP_Obra_SC` vale acá (fases, contrato de etapa, trampas 1-20): **leerlo primero**.
- **Nivel**: `/Game/SoulCharger/ObraV7/L_SoulCharger_V7`. Instancia `BP_ObraV7_SC_C_0`, label `Obra_V7`, tag `TOUR` (viene del CDO).
- **Celdas** (copias exactas de las de la Obra): `ObraV7/Maps/V7_Entering` · `V7_Recognizing` · `V7_Loving` · `V7_Attracting` · `V7_Surrounding` · `V7_Hall` (índices 0-5, mismo orden que la Obra).

## Diferencias con BP_Obra_SC (lista cerrada; cualquier otra pasa por REV)
| Dónde | Obra | V7 |
|---|---|---|
| CDO `LevelPaths` | `/Game/SoulCharger/Mechanics/*/Maps/Test_*`, `Hall/Maps/Test_Hall` | `/Game/SoulCharger/ObraV7/Maps/V7_*` |
| CDO `LevelNames` (clasifica las celdas por nombre de mundo, `ClassifyOne`) | `Test_Breath`… `Test_Hall` | `V7_Entering`… `V7_Hall` |
| CDO `Partitura` | `DA_Partitura_Obra` | `ObraV7/Partitura/DA_Partitura_V7` (duplicado, mismos 60 valores) |
| `RunObra`: 2 `OpenLevel(byName)` (fase 3 legado `K2Node_CallFunction_111`, fase 15 reinicio `_144`) | `L_SoulCharger_Obra` | `L_SoulCharger_V7` |
| `LoadPartitura`: textos de 2 `PrintString` | `(DA_Partitura_Obra)` | `(DA_Partitura_V7)` (solo log; el humo V7 lo exige) |
- 🔴 La instancia de la Obra tenía `LevelPaths/LevelNames/Partitura` **también en la instancia** (no solo en el CDO). La instancia V7 nueva los hereda del CDO V7: no se copiaron.
- Valores de instancia copiados del director de la Obra (diff instancia vs CDO, 297 propiedades): solo `AmbVolumes` = 0,38 ×9 (de Beltrán). Sin referencias a actores. `Veil`/`Title` sin overrides (mismos valores en vieja y nueva). Detalle: `VR_Test/Saved/ClaudeScripts/ObraV7/out/dir_obra_diff.json`, `tk01_reponer.json`.
- Árbol de componentes: `DefaultSceneRoot` → `Veil` (esfera ×100, `M_TourVeil_SC`) y `Title` (plano a +300, escala 4×1×1). `Title` NO cuelga de `Veil`; los dos cuelgan de la raíz (revisión del plan P3).

## Los ensayos dentro de la V7: la marca
`BP_StageRunner_SC.RBoot` y `BP_HallRunner_SC.HRBoot` se apagan si `GetAllActorsOfClass(BP_Obra_SC) > 0`. Este director es un duplicado (no es de esa clase), así que en el persistente V7 hay una **marca** [[BP_ObraMarcaV7_SC]] (hija inerte de `BP_Obra_SC`) que los ensayos cuentan. Decisión I1 de `docs/obra-v7/estudio/DECISIONES.md`.

## Estado
🟢 M0 (2026-11-23 ~03:00): construido. Censo de las 6 celdas copia = origen; persistente V7 = Obra con `BP_Obra_SC` −1, `BP_ObraV7_SC` +1, `BP_ObraMarcaV7_SC` +1 (`ObraV7/out/censo_obra.json`). Humo: ver acta de `docs/obra-v7/estudio/turnos/TK-01-INT-clon.md`.

## 🔴 Trampas de la copia
1. `L_SoulCharger_V7` hereda los 6 subniveles registrados de la Obra (Test_*). En el editor abre `Test_Hall` de la Obra junto con el V7 (51 actores ajenos en `find_actors`: filtrar por paquete). No cargan en juego. Quitarlos a mano en el panel Levels antes de cocinar la variante v7.
2. Cambios de estructura de este BP: con `Test_QuestCtrl` abierto (gotcha 402), nunca con `L_SoulCharger_V7`.
3. Los nombres de las celdas importan: `ClassifyOne` reconoce por `LevelNames[k]` o `SCTour<k>`.

## V7Flow (TK-11, 2026-11-23 05:17) — todo lo nuevo del flujo, en grafos nuevos
- **La cirugía (única):** en `TickAll`, rama `Booted`, `CallFunction|V7Flow` en el `then` del `FinalFlow` que sigue a `FinalRing`, con `Dt` = la misma fuente que el `Dt` de `RunObra` (Dt × Speed). `TickAll`: 76 → 77 nodos (islas huérfanas intactas). Lectura: `VR_Test/Saved/ClaudeScripts/ObraV7/out/tk11_tickall_despues.dsl.txt`.
- `V7Flow(Dt)` = `V7Cmd` (una vez, latch `bV7Cmd`) → `V7Veil` → `V7Final` → `V7Salida`. Más adelante se agregan aquí `V7Panel` (MEC) y `V7Objetos` (ANI).
- `V7Cmd`: `-ObraShare=N` en la línea de comandos → `DebugShare = N` + log `OBRA V7: SHARE elegido = N` (pedido de QA, aprobado por el director). Sin el parámetro no hace nada.
- `V7Veil`: el blanco, escrito SOLO dentro de dos ventanas (por estado, cada cuadro; corre después de `FinalFlow`/`RunObra`, así que gana ese cuadro). **A** = fase 9 y (hija `Mode` 1 y `Step` ≥ 28, o `bHallDone`): rampa con `WalkT` entre `Blanco_Ini` y `Blanco_Fin`, después pleno y en el paso 29 pasa de `BlancoV7` a `CTops[0]`/`CHors[0]`. **B** = fase 12-13 y hija `Mode` 3 con `Step` ≥ 1: rampa → pleno → baja a 0 en `SalidaP_BlancoANoche`. `Floor` 0 dentro de las ventanas. Fuera de ellas no escribe.
- `V7Final`: en el primer cuadro de la fase 11, `HallTeleport(StopCard)` de la hija (latch `bV7Salto`). Log `OBRA V7: final directo …`.
- `V7Salida`: `V7ElegidoAt` = PT cuando `ShareSt` ≥ 7 (`ShareChoose` → `ShareGo 7`, leído en TK-11); a `+ SalidaP_PortalA` → `V7PortalFinal` de la hija; `bV7Libre` (latch) = portal pedido + `Armado_Dur` y (DON'T SHARE o `ShFade`); en la fase 13, libre sí o sí. Escribe `bV7SalidaLibre` de la hija (único escritor).
- Variables nuevas (sin categoría): `PartituraV7` (= `DA_PartituraV7`), `BlancoV7` (1,0 / 0,92 / 0,82), `bV7Salto`, `bV7PortalPedido`, `bV7Libre`, `bV7Cmd`, `V7ElegidoAt` (−1). Leídas en la **instancia** del persistente después de compilar (REV T11-a): todas con su valor, no hubo que corregir nada.
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk11/dir_*.dsl`.
