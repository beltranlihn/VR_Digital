# BP_PartituraV6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Partitura/BP_PartituraV6_SC.BP_PartituraV6_SC` · **parent**: PrimaryDataAsset · **en nivel**: no (asset de datos: `DA_Partitura_V6`)
- **Propósito**: la clase de la Partitura V6: todos los tiempos narrativos de la V6 (§1.7). No se agregan filas a `BP_Partitura_SC` de la Obra.
- **Estado**: 🟢 **construido (T11, 2026-11-21)**: clase compilada y guardada; `DA_Partitura_V6` creado con las 89 filas de §1.7; read-back del DA y del CDO = los valores de la definición (0 distintas). Todavía no lo lee nadie (el director y los guiones se construyen después).
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- (ninguno: es una clase de datos)

## Variables
- **89 floats, todas instance-editable**, en 14 categorías: `1 Inicio y Hall` · `2 Transicion` · `3 Alma` · `4 Cada etapa` · `5 Carga` · `6 Entering` · `7 Recognizing` · `8 Loving` · `9 Attracting` · `10 Surrounding` · `11 Final` · `12 Resultados` · `13 Compartir` · `14 Cierre`.
- **Arreglos de float** (el patrón de la Partitura de la Obra los admite; no hizo falta partir en filas por etapa): por etapa (5) `Instr_AyudaA`, `Instr_Tope`, `Etapa_Tope`, `Carga_Dur`; de otro largo `Loving_Tut` [2], `Surr_Tut` [5], `Res_Voz63_Cues` [5] (marcas de breath, heartbeat, focus, melody, what you carry en `V6_63`, de `tools/obra_v6/vo_v6.json`).
- `Entering_Ciclos` es un conteo (5), no segundos.
- Definición, valores y qué hace cada fila: `tools/unreal/partitura_v6_def.py` → `python tools/unreal/gen_partitura_v6_doc.py` → `docs/obra-v6/PARTITURA-V6.md`.
- Constructor: `VR_Test/Saved/ClaudeScripts/ObraV6/src/t11/gen_t11.py` genera `t11a.py` (clase + variables + categorías + compilar) y `t11b.py` (CDO + DA + valores + read-back a `out/t11_readback.json`). Idempotentes (no agregan una variable que ya existe). Se corrieron con `Test_QuestCtrl` abierto.

## API (según el plan)
- La leen el director (`LoadPartitura`) y los guiones de etapa al arrancar.

## Grafos
- (sin grafos)

## Hecho cuando (criterio del plan)
- `get_properties` de `DA_Partitura_V6` devuelve las filas.

## Plan B
- —

## Fuentes a cosechar
- `BP_Partitura_SC.md` (mismas opciones de clase), `tools/unreal/partitura_def.py`.

## Done ✅
- 2026-11-21 (T11): clase + DA + doc. Sin tooltips (como la de la Obra: la descripción vive en la definición y en el doc).

## TODO / next
- Entrada en `_INDEX.md` (T43). Si se agrega una fila: definición → `t11a`/`t11b` (regenerar con `gen_t11.py`) → doc.

## Open questions / risks
- El DSL quita los guiones bajos (`Carga_Dur` se lee `GetCargaDur`).

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal).
- 2026-11-21 (agente Unreal, T11): construido; ver Estado.

## CORRECCIONES-1 (2026-11-21)
- **Filas nuevas** (categoría `11 Final`), en el CDO y en el DA:
  - `Final_VeloAbreIni` 1,5 y `Final_VeloAbreFin` 6: apertura del velo durante el viaje, en segundos desde que empieza;
  - `Final_SigueRetardo` 0,8: cuánto después del alma arranca el pawn.
- `Final_Viaje`: de 9 a 12. Ahora es el tope del viaje; el viaje termina al llegar.

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **CORR1 (agente B + A)**: `Instr_Tope` [45, 20, 30, 22, 45]; `Attr_HangSeVa` 1,5; `Attr_HangSaleA` 0,5; `Attr_HangSaleTope` 20; `Attr_CodaCola` 2,5.
- Las filas `Final_*` se agregaron a `tools/unreal/partitura_v6_def.py`, y `PARTITURA-V6.md` se regeneró (96 filas).
