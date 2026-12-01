---
name: estado-2026-09-24-esferas-material-blob
description: "2026-09-24: las esferas de sonido de GAL_12 pasan a usar EL MISMO material del metaball (MI_OrbBlob_SC), se funden con la gota vecina, dejan de respirar en sincronia, se dibujan por delante (OrbSort), la mano que sostiene una no puede hoverear otras, y giran sobre un eje al azar que acelera al agarrarlas. Todo aprobado en el momento y COMMITEADO."
metadata:
  node_type: memory
  type: project
  originSessionId: 07978b97-38fa-41ef-8c17-798f89f083c9
  modified: 2026-09-24T12:12:08.263Z
---

Continuacion directa de [[estado-2026-09-23-secuenciador-metaball]]. Otra jornada entera de iteracion en vivo
sobre la estacion **`GAL_12`** de `/Game/TestMeshes` — el secuenciador Attracting. Beltran probaba en gafas y
aprobaba paso a paso (*"Va super"*, *"Funciona excelente"*, *"Cul va bien"*).

Detalle canonico en el repo: trackers `BP_OrbDirector_SC.md`, `BP_SlotChain_SC.md`, `BP_Sequencer_SC.md`,
`BP_Sensor_Soul.md`; perillas en `docs/historia/AJUSTES-ESTETICOS-ATTRACTING.md`; gotchas **363-369**.

## El cambio grande: la esfera usa EL MISMO material que la gota
Pedido textual: *"¿y si hacemos el mismo material que tienen los blobs del metaball? Sin wobble, sino con la
deformacion del metaball y dos colores. El low y el high. Donde el high quedara determinado por la eleccion
de las 4 paletas"*. Salio **`MI_OrbBlob_SC`** (instancia de `M_SlotChain_SC` con `BlobCount` 1), y el color
propio de cada esfera va a `ChainColorHigh`, el compartido a `ChainColorLow`. El material viejo de ameba
(`M_SoundOrb_SC`) quedo huerfano salvo por `M_BlobCore_SC`, su duplicado translucido.

- 🟢 **Se funden con la gota vecina**: el shader del chain raymarchea una gota extra en `COrb`/`ROrb` que la
  esfera agarrada empuja por tick (`SetFuseOrb` → `PushOrbFuse`, con `OrbFuse` y `FuseFade`). `SnapSpeed`
  bajo de 16 a **5** para que el efecto se alcance a ver.
- 🟢 **Nucleos blancos**: una esferita translucida al centro de cada gota (`BuildCores`/`PushCores`,
  `CoreScale`/`CoreColor`/`CoreOpacity`), porque las gotas del medio quedaban muy chicas.
- 🟢 **Deformacion sin respiracion sincronizada** y **flotacion por esfera**: el wobble se partio en una
  parte **estatica** (la forma, nunca esfera perfecta) y una **onda viajera multiplicativa** (media ~0 sobre
  la esfera, asi que no late el volumen). La semilla por esfera es **`SeedSpread`** (antes `LobeOffset`).
- 🟢 **`OrbSort` 20** — se dibujan por delante del metaball. Pila: cadena 0 · nucleos 10 · esferas 20.
- 🟢 **Giro propio**: eje unitario al azar por esfera (`LookSpinAxis`), `SpinSlow` **22** °/s en reposo y
  `SpinFast` **150** °/s mientras se sostiene, con `SpinAccel` 4. `UpdateSpin` gira el componente **`Body`**,
  no el actor.
- 🟢 **La mano que sostiene una esfera ya no puede hoverear las demas** (ni el boton SAVE MELODY):
  `HeldEndR`/`HeldEndL` del sensor clavan `BeamHitActor` en `HeldOrb`.

## Los dos errores mios que costaron pasadas
1. 🔴 **Mi hipotesis de por que solo se veian de cerca era falsa** (dije "cobertura de la SDF dentro del
   proxy"). **Beltran la refuto en un paso** subiendo el radio "a infinito" sin que cambiara nada. La causa
   real: el rayo nace en `CameraPositionWS` transformada a local, asi que **`MaxT` mide desde la camara en
   unidades LOCALES** y con la malla a escala 0,4 los 140 eran 57 cm (gotcha 367).
2. 🔴 **Le pise un valor que el habia ajustado a mano** (`MinScale` 0,8 sobre su 1,51). Su valor manda.
   [[no-pisar-los-valores-del-editor]] sigue siendo la regla y ya van varias.

**Why:** las dos veces el atajo fue el mismo — opinar antes de medir. Y las dos veces la correccion vino de
el en una sola prueba, porque **el tiene el visor puesto y yo no**.

**How to apply:** ante *"no se ve"* en algo raymarcheado, **mirar el origen del rayo antes de teorizar**
(`get_expression_inputs` sobre lo que alimenta `RayOrigin`, una llamada). Ante *"se ve muy poco"* entre dos
translucidos, el lever es **`TranslucencySortPriority`, no la opacidad** — bajarle la opacidad al de atras
cuesta el look autorado y encima no arregla el orden (gotcha 368). Y antes de escribir cualquier perilla,
**leerla primero**: si el numero no es el que yo deje, lo movio el.

## Estado al cerrar
🟢 **Nivel guardado y TODO COMMITEADO** (rama `core/esqueleto`) — se corto la racha de ~5 jornadas sin commit.
⬜ **Sin medir en device**: 20 esferas raymarcheadas + la cadena + 8 nucleos translucidos, en el renderer
movil de Quest que es fill-rate bound. Es el riesgo grande abierto de la estacion.
⬜ `ApplyLook` todavia empuja ~10 parametros muertos del material de ameba (CoreColor, Grad*, Edge*, Wobble*,
Relief, Fresnel) que `MI_OrbBlob_SC` no tiene. Limpiarlos cuando el look se de por cerrado.
⬜ Sigue abierto de antes: la previa del director indexa por **posicion del ancla** y la esfera real por
**`ClipId`** (nunca se verifico que coincidan), y la **guarda anti-doble-grab** (la otra mano puede robar
una esfera ya agarrada).

Relacionado: [[beltran-autora-mirando]] · [[instance-editable-nace-en-cero]] ·
[[iterar-en-vivo-con-beltran-en-visor]] · [[no-pisar-los-valores-del-editor]] ·
[[verificar-estado-estable-no-spawn]]
