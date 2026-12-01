---
name: estado-2026-09-04-haz-negro
description: "Jornada 2026-09-04 (2a parte): galeria de efectos navegable + el haz de luz NEGRO del estudio de sombra. Termino MAL - Beltran corto la sesion enojado por 4 defectos. Estado exacto de lo arreglado y lo que falta"
metadata:
  type: project
---

Jornada 2026-09-04, segunda parte (la primera fue luz/nubes/niebla, ver [[estado-2026-09-04-luz-y-nubes]]). **Termino con Beltran cortando la sesion molesto** ("PFF. ESTA RE MALO"). Vale la pena arrancar manana reconociendo eso y yendo derecho a los pendientes.

## Lo que se construyo (todo en el nivel `/Game/TestMeshes`, que quedo SIN GUARDAR)
- **Galeria navegable de efectos**: `BP_GalleryDirector_SC` con estaciones por TAG (`GALSTATION` + `GAL_0..GAL_6`), 7 anchors, dos botones next/back, teletransporte del pawn, una estacion visible a la vez.
- **Efecto 1.7 = el haz NEGRO** en la estacion `GAL_6`: `BP_ShadowShaft_SC` (duplicado de `BP_LightShaft_SC` con `M_ShaftDark_SC`) apuntado por `BP_ShadowStudy_SC`, que ahora tiene un **barrido conico sobre eje diagonal** (categoria H - Barrido, funciones `AimShaft` + `StepSweep`).
- Todo lo tecnico canonico quedo en el repo: `blueprints/BP_LightShaft_SC.md` (seccion 2026-09-04) y `gotchas.md` 295-299.

## 🔴 Los 4 defectos que dijo Beltran, y en que estado quedaron
1. **"Hay un suelo"** → ARREGLADO: los componentes `Ground` y `Cone` de la instancia de `BP_ShadowStudy_SC` quedaron invisibles.
2. **"Se ve gris y no negro"** → CAUSA HALLADA Y CORREGIDA: `DarkColor` de `M_ShaftDark_SC` estaba en (0.10, 0.10, 0.12), un gris azulado. Ahora lee (0,0,0,1). ⚠ **El material NO se recompilo ni se guardo despues de la correccion final** — primero de manana.
3. **"No rota"** → CAUSA HALLADA: `bSweep` estaba en **false en la instancia** (nace en cero aunque el CDO diga true) y `SweepSpeed` tenia 806. Se pusieron en true / 10. ⚠ **Sin verificar en PIE** — el Tick solo corre con Play, y yo solo mire capturas del editor.
4. **"Infinitas variables que no son de este BP"** → SIN HACER. Es el pendiente grande, ver abajo.

## 🔴 El pendiente de fondo: la variante por DUPLICADO deja basura
`BP_ShadowShaft_SC` es `BP_LightShaft_SC` duplicado, asi que arrastra las 7 categorias A-G del haz de luz (pozo de piso, fuente, laser, MPC, gradiente, wobble, autofloor) que para un cono negro no significan nada. Y `BP_ShadowStudy_SC` conserva las de la sombra falsa ya muerta (`ShadowStrength`, `Penumbra`, `Hard`, `Falloff`, `LightYaw`, `LightPitch`, `SpinSpeed`, `ConeLength`, `ConeWidth`, `ConeStrength`, `ConeColor`, `bShowCone`).
Yo elegi el duplicado para no tocar el asset compartido; el costo lo paga Beltran en el panel de detalles. Ver [[variante-por-duplicado-deja-basura]].

## APK EN EL VISOR (cierre de la jornada) 🟢
Beltran pidio packaging + instalacion. **Todo salio bien y quedo instalado en la Quest 3.**
- Paquete `com.almadigital.TESTMESHES`, Development, arranca directo en `/Game/TestMeshes` = **la galeria de efectos** (botones NEXT/BACK, 7 estaciones, el haz negro es `GAL_6`).
- Copia en `Escritorio\SoulCharger_Galeria_APK`.
- **Antes de empaquetar se hizo `save_assets([])`**, asi que el nivel `TestMeshes` y `M_ShaftDark_SC` SI quedaron guardados en disco (esto corrige lo que decia la nota anterior).
- Las dos trampas del deploy quedaron documentadas **en el repo** (`docs/WORKFLOW-EQUIPO.md`): el `Install_*.bat` de Epic falla al subir el OBB y hay que pushearlo a mano con adb; y RunUAT hay que lanzarlo con PowerShell + `--%` porque desde Bash muere por las rutas con espacios **saliendo con codigo 0** (parece exito).

🔴 **Lo primero de manana: preguntarle que vio en el visor.** Tres cosas quedaron sin verificar y solo el visor las contesta:
1. **Si el cono rota** (el Tick no corre en el viewport del editor; yo solo mire capturas).
2. **Si se ve negro** y no gris, ahora que `DarkColor` esta en (0,0,0).
3. El **`DepthFade`** del haz, la nube y la niebla en el renderer movil — el riesgo abierto de las tres jornadas.

## Estado de guardado
- **Guardado en disco**: todo (los BPs, el nivel `TestMeshes`, `M_ShaftDark_SC`, `gotchas.md`, el tracker del haz, `WORKFLOW-EQUIPO.md`).
- **Nada commiteado**, sigue la racha: son ya 4 jornadas sin commit en `core/esqueleto`.

## Config que hay que revertir antes de empaquetar la obra
`PackageName` sigue en `com.almadigital.leveltestmesh` y `TestMeshes` esta en `MapsToCook` (ambos comentados en el .ini).
