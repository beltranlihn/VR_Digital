# TK-60b · INT · El túnel de tramos repetibles en el claro de Mind (BP_MindClaro_SC)

- **Pedido (director):** Beltrán eligió el túnel en tramos repetibles, con Near incluida: el claro pasa a ser un corredor que se desliza.
  - **Mallas** (ART, TK-56): `ObraV7/Modelos/MindClaroRep/SM_MindClaroRep_{Near,Floor,Mid,Far,Drops}_SC`. L = 2400 cm, 5 copias horneadas en cada malla (k = −1..3, x ∈ [−24, 72] m), Bounds Extension 2500.
  - **Material** (MAT, TK-60, en `M_MindClaro_SC`): `SlideMix` 0/1, `SlideK` por Custom Primitive Data 0 (1 por defecto), `SlideLCm` 2400, niebla delantera y trasera (solo con `SlideMix`), `FlowMix` 0 por defecto, `FlowSize` borrado.
- **Estado:** plan sin editor. El turno llega después de QA (12:45) y de MAT (TK-60 aplicado). **Precondición:** MAT devolvió TK-60 compilado y guardado.

## Cómo funciona (sin mover componentes)
El deslizamiento lo hace el WPO del material: q0 = p0 − (fmod(`AdvanceCm` · `SlideK`, `SlideLCm`) · `SlideMix`, 0, 0).
- Las mallas ya traen 5 períodos, así que la vuelta del fmod cae sobre una geometría idéntica: no hay salto si la malla es periódica en L.
- El BP **no mueve nada**: solo pone `SlideMix` 1 y `SlideK` en los 5 componentes Rep, y sigue escribiendo `AdvanceCm` (que ya integra `AdvanceSpeed` · (1 + `ActAdvance`·ca)).
- **`AdvanceSpeed` es la velocidad del túnel** (y de las motas por `MotasFactor`, TK-55).
- La cabeza común (`HeadCm` / `UseHeadCm`, TK-58b) es lo que mantiene la luz fija en el mundo mientras los tramos pasan. Las 5 Rep entran en `MCHead` igual que las capas de hoy.

## Cambios en BP_MindClaro_SC (con `Test_QuestCtrl` abierto; scripts < 60 s, idempotentes, una fase por llamada)
1. **Componentes** `RepNear`, `RepFloor`, `RepMid`, `RepFar` y `RepDrops` (prefijo `Rep`: no chocan con variables).
   - Malla Rep de su capa. Material `M_MindClaro_SC` en el slot 0, y sus parámetros por OnMaterials como las capas de hoy.
   - Bounds Scale 1,2 (como las capas de hoy; el asset ya trae +2500 de extensión), Cast Shadow ✗, sin colisión, rotación 0, escala 1, en el origen del actor (la cabeza).
   - **Visibles: false en el CDO.** El interruptor decide en BeginPlay; así el viewport del editor sigue mostrando el claro de hoy.
2. **Variables:**
   - `TunelRepetible` (bool, **true**, categoría **5-Avance**, editable).
   - `SlideK` (float, 1,0, 5-Avance, editable): **uno solo para las 5**, igual por construcción: un único escritor lo pone en las 5 Rep.
   - Estado (Z-Estado, no editables): `CapasViejas` y `CapasRep` (arreglos de MeshComponent) y `TunelAplicado` (int: −1 = sin aplicar, 0 = off, 1 = on), para detectar el cambio en caliente.
   - **`FlowMix` default 1 → 0** (MAT lo apagó en el material, y el BP lo escribe cada cuadro: con 1 lo volvería a prender).
   - **`FlowSize`**: se quita su escritura en `MCWriteMasas` (el parámetro ya no existe). La variable queda sin uso, marcada en el tracker; no se borra en este turno.
3. **`MCCapas`:** arma `CapasViejas` (las 7 de hoy) y `CapasRep` (las 5). `Capas` (el arreglo que recorren `MCHead` y `MCWriteMasas`) = el conjunto **activo**: así no se escriben parámetros a componentes ocultos.
4. **`MCTunel`** (nueva; desde `MCBoot` después de `MCCapas`, y desde `MCTick` antes de `MCWrite`). Solo actúa si `TunelRepetible` ≠ `TunelAplicado`:
   - `SetVisibility` de las 7 viejas = no `TunelRepetible`, y de las 5 Rep = `TunelRepetible`. Las viejas se ocultan, **no se borran**: Near, NearBack, Floor, Mid, Drops, Far y Shell (NearBack y Shell no tienen versión Rep; MAT puso la niebla trasera de −1200 a −1800 cm para tapar detrás).
   - `Capas` = `CapasRep` o `CapasViejas`.
   - En las Rep: `SetScalarParameterValueOnMaterials "SlideMix"` = 1 y `SetCustomPrimitiveDataFloat(0, SlideK)`.
   - `MCHead` (`HeadCm` + `UseHeadCm` en el conjunto activo).
   - `TunelAplicado` = el valor nuevo.
   - **Resultado:** conmutar en PIE funciona en caliente, y el costo por cuadro es una comparación.
5. **`SlideK` en caliente:** `MCTunel` también reescribe el CPD si `SlideK` cambió (se guarda `SlideKAplicado`). Es un escritor, las 5 a la vez.
6. **`SlideLCm`:** no lo escribe el BP. Queda el default del material, 2400, que tiene que coincidir con el período de ART. Así no hay dos fuentes del mismo número.
7. **No cambia:** la ameba, el cielo (`Sky`), las motas (`MCMotes`) y el fluido. La niebla delantera y trasera es del material (MAT).

## Banco (BP_MindPerf_SC, para la medición del director con `-MBPerf`)
- Hoy `MPApply` prende y apaga **por nombre** Near, NearBack, Floor, Mid, Drops, Far y Shell. Con el túnel encendido, eso volvería a mostrar las capas viejas.
- Cambio: si `Mind.TunelRepetible`, las fases usan `RepNear`, `RepFloor`, `RepMid`, `RepDrops` y `RepFar`, y NearBack y Shell quedan ocultas. La misma tabla de fases, para comparar contra la medición anterior.
- **Costo a tener en cuenta:** las 5 Rep suman **201k triángulos** (ART). Del claro de hoy solo tengo la cifra de Floor + Mid + Drops: 85k (TK-56); no tengo medidos Near, Far ni Shell. Además, con bounds de ±25 m casi nunca se descartan por frustum. El director lo mide en el Quest.

## PIE (Test_V7Mind; 17 actores antes y después; is_dirty antes de cada load_level)
1. **Lectura:** las 7 viejas ocultas y las 5 Rep visibles. En el MID de `RepFloor`: `SlideMix` 1, `UseHeadCm` 1, `HeadCm` (0, 0, 122), `FlowMix` 0. CPD[0] = 1 en las 5.
2. **Dos momentos** (frente desde la cabeza): dos capturas separadas ~2-3 s. Las masas tienen que acercarse (90 cm/s ≈ 2,5 m entre una y otra).
3. **De costado:** un segundo PIE con `startTransform` yaw 90 (mirando a +Y). Captura y otra a ~2 s: las masas pasan de derecha a izquierda.
4. **La vuelta del fmod.** En PIE congelo lo que respira, para que solo cambie el deslizamiento: `AdvanceSpeed` 0, `SwellSpeed` 0, `SwaySpeed` 0, `RandomSignal` false. Después:
   - `AdvanceCm` = 2390 → captura; `AdvanceCm` = 2410 → captura. Tiene que haber un corrimiento de 20 cm, no un salto de 24 m.
   - **Control de periodicidad:** `AdvanceCm` = 600 contra `AdvanceCm` = 3000 (600 + L). Las capturas tienen que ser **iguales** (diferencia de píxeles ≈ 0, salvo la ameba y las motas, que siguen vivas). Si salen distintas, la malla no es periódica o `SlideLCm` ≠ L.
   - **Control negativo** (que el instrumento detecta un cambio): `AdvanceCm` 600 contra 1800 (media vuelta) tiene que dar **distinto**.
5. **Interruptor en caliente:** `TunelRepetible` false → vuelven las 7 viejas (captura). Después true otra vez.
6. 0 `Accessed None`. StopPIE en una llamada aparte. Los valores de PIE no se guardan.

## Riesgos
1. **El costo** (201k triángulos, bounds grandes): si no da 72 fps, las palancas son de ART (menos triángulos en Near/Mid) o de MAT (niebla delantera más cerca). El BP no tiene palanca más allá de apagar el túnel.
2. **Sin NearBack ni Shell** detrás: lo cubre la copia k = −1 (−24 m) y la niebla trasera de MAT. Mirando hacia atrás en el visor se ve el final de la malla a −24 m si la niebla no llega.
3. **`FlowMix`:** si el BP siguiera en 1, prendería el flujo que MAT apagó. Se corrige en el paso 2.
4. **El editor sin PIE** muestra el claro de hoy (Rep ocultas en el CDO). Para ajustar el túnel mirando, se mira en PIE.

## Preguntas al director
1. ¿`TunelRepetible` **true** por defecto ya en este turno (el nivel abre con el túnel), o false hasta que Beltrán lo vea?
2. ¿Adapto el banco (`MPApply`) en este turno? Hace falta para que MINDPERF mida el túnel y no las capas viejas.

## Respuestas del director (12:30)
1. `TunelRepetible` **true** por defecto (es lo que Beltrán prueba en el visor; off = comparar).
2. `MPApply` se adapta en el mismo turno, si cabe en el tope.
3. `FlowMix` 0 y quitar `FlowSize`: aprobado.

## Preparado (sin editor)
- Script `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk60b/tk60b_bp.py`, fases en orden: `sonda` (nodo CPD + leer el `MCTick` vivo y compararlo con la fuente) → `comps` → `vars` → `grafos` → `perf` (otro asset).
- DSL en `src/tk60b/dsl/`: `MCTunel` (nueva), `MCCapas`, `MCBoot` (MCTunel en vez de MCHead: MCTunel llama a MCHead), `MCTick` (+MCTunel antes de MCWrite), `MCWriteMasas` (sin FlowSize) y `MPApply` (nombres Rep si el túnel está prendido; NearBack y Shell apagadas).
- Si el `MCTick` vivo no coincide con `tk51/dsl/MCTick` + Ph fmod, no lo reescribo: hago cirugía (un CallFunction MCTunel antes de MCWrite).

## Acta (12:33–12:37)
- **Niveles:** `Test_Arbustos` estaba limpio (no se guardó nada). La estructura del BP se hizo en `Test_QuestCtrl` (neutro, quedó limpio) y el PIE en `Test_V7Mind`. **17 actores antes y después**, no sucio, PIE detenido.
- **`BP_MindClaro_SC`** (guardado):
  - componentes `RepNear`, `RepFloor`, `RepMid`, `RepFar` y `RepDrops` (malla Rep, `M_MindClaro_SC`, Bounds Scale 1,2, sin sombra, sin colisión, ocultos en el CDO): de 15 a 20 componentes;
  - variables `TunelRepetible` true y `SlideK` 1 (5-Avance), `TunelHecho`, `TunelEstado`, `SlideKAplicado`, `CapasViejas` y `CapasRep` (Z-Estado); `FlowMix` default 0;
  - funciones `MCTunel` (nueva), `MCCapas`, `MCBoot`, `MCTick` (+MCTunel; el vivo coincidía con la fuente) y `MCWriteMasas` (sin `FlowSize`).
- **`BP_MindPerf_SC.MPApply`** (guardado): con el túnel encendido, las fases usan las Rep, y NearBack y Shell quedan apagadas.
- **PIE, lectura:**
  - las 7 viejas ocultas y las 5 Rep visibles;
  - MID de `RepFloor`: `SlideMix` 1, `UseHeadCm` 1, `HeadCm` (0, 0, 122), `FlowMix` 0, `AdvanceCm` vivo;
  - `SlideKAplicado` 1: la rama del CPD corrió. El CPD no se puede leer por propiedades, pero se probó por efecto (abajo).
- **Frente en 2 momentos** (`tk60b_frente_ab.png`, ~2,5 s): las masas se acercan.
- **Costado** (`tk60b_costado_ab.png`, PIE con yaw 90): las masas pasan; en pantalla van de izquierda a derecha, que es −X, hacia atrás.
- **La vuelta del fmod.** Para estas pruebas congelé el avance (`AdvanceSpeed` 0, `SwellSpeed` 0, `SwaySpeed` 0) con A = 2713,6. `AdvanceCm` no se puede escribir desde afuera, así que el desplazamiento A·`SlideK` se llevó al objetivo cambiando `SlideK`. Eso además prueba que el CPD llega en caliente.
  - 2390 → 2410 (`tk60b_fmod_2390_2410.png`): corrimiento chico, diferencia media 4,5. **No hay salto** al cruzar 2400.
  - **Vuelta completa** 600 contra 3000 (`tk60b_vuelta_600_3000.png`): diferencia media **0,79**, y solo cambian la ameba y las motas, que siguen vivas: la malla es periódica.
  - **Control negativo** 600 contra 1800 (`tk60b_control_600_1800.png`): diferencia media **25,9**. El instrumento detecta el cambio.
- **Interruptor en caliente:** con false vuelven Near y Shell visibles y las Rep se ocultan (`tk60b_tunel_off_vp.png`); con true, al revés. `SlideK` vuelto a 1 (todo esto solo en PIE).
- 0 `Accessed None` y 0 errores de Blueprint en el log.
- Las capturas están en `VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/`.

