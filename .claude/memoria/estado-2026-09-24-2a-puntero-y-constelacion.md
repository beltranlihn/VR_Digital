---
name: estado-2026-09-24-2a-puntero-y-constelacion
description: "2026-09-24 tarde/noche: el beam de Niagara se reemplaza por un PUNTERO estilo Quest hecho de mallas (huso de 60->40 cm + punto con Disable Depth Test y tamano compensado por distancia), el clip suena al AGARRAR y no al hover, las esferas giran sobre un eje al azar, y el director gana Spread/SpreadSeed/GroupOffset para romper la grilla en constelacion. Guardado, SIN COMMITEAR."
metadata:
  node_type: memory
  type: project
  originSessionId: 07978b97-38fa-41ef-8c17-798f89f083c9
  modified: 2026-09-24T14:42:04.989Z
---

Continuacion de [[estado-2026-09-24-esferas-material-blob]], mismo dia. Estacion **`GAL_12`** de
`/Game/TestMeshes`. Todo aprobado por Beltran en el momento ("Funciona", "Ahora si", "Super").
Canonico en el repo: trackers `BP_Sensor_Soul.md`, `BP_OrbDirector_SC.md`, `BP_SlotChain_SC.md`,
`BP_Sequencer_SC.md`; gotchas **368-371**.

## 🔦 El puntero: se fue Niagara, entraron mallas
Pedido con dibujo: *"una linea infinita siempre visible muy molesta"* → el puntero de Meta Quest, una linea
corta que nace a 10 cm de la mano, se ensancha y se desvanece en punta, mas **un punto aparte** que salta al
impacto solo sobre cosas apuntables.

- 🟢 El beam dejo de ser un beam: mide **40 cm fijos** y sale de la mano, ya no busca el impacto. Por eso una
  **malla** gana a Niagara: esquiva el bug de bounds del ribbon renderer y es mas barata en movil.
  Los dos componentes Niagara siguen en el BP, **apagados** por `ShowPointer` (revertir = sacar 4 llamadas).
- 🟢 **La forma de huso la hace la GEOMETRIA, no el material**: una esfera escalada (40 × 0,45 × 0,45 cm)
  *es* una lente, y se lee igual desde cualquier angulo sin billboarding. El material solo disuelve la punta.
- 🟢 El punto usa **su propio material** (`M_PointerDot_SC`) porque *Disable Depth Test* es un flag de
  material, no un parametro. Y ademas necesita **`TranslucencySortPriority` 100**, porque contra las esferas
  (translucidas) el flag no hace nada. Pila: cadena 0 · nucleos 10 · esferas 20 · puntero 100.
- 🟢 El huso **apunta a la esfera agarrada** (la direccion pasa a `normalize(BeamEnd - BeamStart)`), porque
  al imantarse a un slot la esfera se sale del eje del rayo.
- 🟢 El punto mantiene **tamano aparente** con `k = PtrDotSize × (d/PtrDotRef)^PtrDotPersp`; `PtrDotPersp`
  0,5 es el punto medio entre "constante en pantalla" (1) y "pegado a la superficie" (0).

## 🔊 y 🔄 Dos ajustes chicos de la esfera
- El clip **ya no suena al hover**: suena una vez **al agarrar** (`GrabStart`, volumen 0,5). `PulseOnBeat`
  devuelve el volumen a 1 cuando esta colocada, asi que el 0,5 no se queda pegado.
  ⬜ Quedaron huerfanos a proposito `PlayPreview`, `HoverAge`, `PreviewDone` y la perilla `PreviewDelay`.
- **Giro propio** por esfera sobre un eje unitario al azar, que acelera al agarrarla (22 → 150 °/s) y vuelve
  solo al anclarla.

## 🌟 Constelacion
`Spread` (vector, cm por eje) + `SpreadSeed` desordenan las esferas **sin mover las anclas**, y `GroupOffset`
mueve el conjunto en bloque. 🔴 **Mover el ACTOR del director no mueve nada**: la previa se planta sobre la
posicion del ancla, el director es un panel de control y su transformada no entra en ningun calculo.

## 🔴 El "breath" sincronizado era un parametro heredado
`MI_OrbBlob_SC` traia `SwellAmount` 0,3 del master. Esa onda reparte fase con `pn = indice/ultimo`, pero una
esfera suelta tiene **una sola gota** → `pn = 0` → funcion pura del tiempo, **identica en las 20**.
**La forma general, que ya aparecio dos veces aca:** un parametro que reparte fase *a lo largo de una fila*
**degenera a constante cuando la fila tiene un elemento**, y la variedad se vuelve sincronia perfecta.
Al reusar un shader de conjunto para un objeto solitario, revisar TODO lo que dependa del indice.

## Estado al cerrar
🟢 Todo guardado (BPs, materiales y el nivel).
🔴 **NADA commiteado desde `4df277e`** — el puntero entero, el sonido, el giro y la constelacion estan solo
en disco.
⬜ Sigue sin medirse en device.
⬜ Sigue sin verificarse que la previa (indexa por **posicion del ancla**) y la esfera de juego (indexa por
**`ClipId`**) coincidan. Con `Spread` alto esto ahora es **autodiagnostico**: si la constelacion del visor no
es la del viewport, ese es el problema, y afecta tambien color, tamano y giro.

Relacionado: [[medir-a-la-segunda-hipotesis]] · [[instance-editable-nace-en-cero]] ·
[[no-pisar-los-valores-del-editor]] · [[iterar-en-vivo-con-beltran-en-visor]] · [[beltran-autora-mirando]]
