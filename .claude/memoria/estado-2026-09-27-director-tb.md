---
name: estado-2026-09-27-director-tb
description: "El sistema de dibujo TB pasa a tener director: el rig renombrado a BP_TBDirector_NC es el unico actor que se arrastra, y el director EMPUJA la config porque sus variables no son legibles desde otros Blueprints"
metadata:
  node_type: memory
  type: project
  originSessionId: fcd33757-7487-4097-a5d2-26c86f53db0d
  modified: 2026-09-27T01:42:31.552Z
---

**Neural Canvas, `/Game/Drawing/TB/`, tanda nocturna del 2026-09-27.** Pedido de Beltran: un
director con todas las perillas, y que el sistema sea **autoportante**: arrastrarlo a cualquier
nivel con un VR pawn y que funcione.

## La decision de fondo: el director NO es un actor nuevo
`BP_TBDrawRig` ya era el actor autoinstalable validado en visor (input, paleta, mallas de mando,
punta, herramienta adentro). Un director aparte habria dado **dos cosas que arrastrar**, lo
contrario de lo pedido. Se **renombro a `BP_TBDirector_NC`** (solo `L_TBTest` lo referenciaba;
verificado que la instancia colocada sigue resolviendo sus valores) y se le colgaron 28 perillas en
6 categorias, todas instance-editable.

🔑 **Y la portabilidad ya estaba resuelta mejor de lo que yo creia**: `FindControllers` hace
`GetComponentsByClass(GetPlayerPawn(0), MotionControllerComponent)` — **usa los del pawn poseido**,
sin clase hardcodeada. Eso ES "reconoce el pawn con el que trabajo", y esquiva la gotcha de que un
MotionController en un actor sin Owner no trackea. Sin controllers, `bReady` queda false y se
reintenta: degrada, no explota.

## 🔴 El hallazgo que definio la arquitectura de datos
**Las variables de una clase recien renombrada NO aparecen como nodos desde otros Blueprints**
(`find_node_types` devuelve `[]`), mientras las del director viejo si. Es cache del node database,
no una regla del motor, pero hay que convivir con eso.
✅ **Por eso el director EMPUJA y nadie lo lee**: `Class|BPCTBToolNC|Set*` y `Class|BPTBStroke|Set*`
si estan registrados. Cadena: `DoInstall -> PushConfig` (9 `Set*` al componente `TBTool`) y
`Tool.Release -> CloseStroke(S) -> S.SwayConfig(9) -> S.EndStroke()`.
🔑 Apagar la animacion no necesito una rama: `SwayConfig` escribe `select(Enabled, Strength, 0)`.

## Verificado con control negativo
El primer PIE mostro `CfgWave = 0.18`… que es **tambien** el default del componente, o sea que no
probaba nada ([[control-negativo-que-no-rompe-no-es-control]]). Con el default en **99**, PIE dio
**0.18** → el empuje ocurre de verdad. Restaurado despues.

## MPC descartado, con razon explicita
`MaterialExpressionCollectionParameter` resuelve por **`ParameterId`, y el MCP no puede leer ni
escribir ese campo**. Compilar no tira error, pero **un 0 silencioso tampoco**, y el vaiven ya
estaba aprobado en visor. No se deja una funcion validada apoyada en algo no verificable. El MPC es
la opcion limpia cuando se pueda comprobar en visor.

## Hecho tambien
- **Clear Sketch**: `ClearAll()` en la herramienta + boton en la seccion n+5 de la paleta
  (`M_TB_Clear`, X rojiza), en `(0, 6.5, 4.6)`. PIE: 10 secciones, la 9 con su material.
- **Zumbido haptico** al dibujar: `DrawHaptic(Held)` por flanco en el Tick del director, que ya
  tenia el estado del gatillo. El type_id real del input es
  `Input|EnhancedActionValues|IA_Shoot_Right`, **sin** el `Get` que imprime el read.

## 2026-09-27 (mañana): lo que faltaba, CONSTRUIDO (PIE ok, ⬜ sin visor)
Beltrán esperaba todo listo ("Pensé que dejarías lista toda la instrucción") → retomado y terminado.
- **Un dato por vértice** destrabó todo: `EmitExtras` (pasada aparte, emisores intactos) escribe arco en UV1.x y el
  offset al centro del nudo en UV1.y/UV2. Degradado = `MF_TB_Grad` (tinte al final del emisivo, neutro en blanco).
- **Save Sketch** = colapso por WPO en `MF_TB_Sway` (`Reveal`, neutro en 1): funciona en el material OPACO y deja
  punta afilada. `StrokeLen` default 10000, no 0 (con 0 escondía todo).
- **Target Point** (pedido a mitad de tanda): `SketchTarget` en el director; el dibujo se normaliza (centro del bbox,
  frente a +X, escala 1) y se compone con el transform del target → mover/rotar/escalar el target lo afecta; la
  flecha +X es hacia donde mira el frente. Colocado en `L_TBTest` (-195,0,150) Yaw 180.
- 4 colores (instancia quedó en `ColorMode 1`), botón Save, loops por pincel con fade, clic con sonido + háptica.
- 🔴 La instancia del director tenía sonidos en `None` y `BrushLoop` vacío: otra vez la instancia le gana al BP.
- Gotchas 420-424. Detalle: tracker `BP_TBStroke.md` sección 5b.
Relacionado: [[vaiven-portado-al-pincel-tb]], [[estado-2026-09-27-paleta-tb-completa]],
[[estado-2026-09-26-rig-autoinstalable]], [[instance-editable-nace-en-cero]].

## 2026-09-27 (tarde): pulido en visor + integracion Soul Charger (todo en PIE; visor solo lo que Beltran probo)
- Paleta: FIJA en la mano (se saco `FacePlayer`) -> se ve **volteada 180 en su Y local** (adelantado salia hacia atras,
  slider arriba). Se parcho (Lift con signo invertido en `PlacePalette`, slider a z+4.6); enderezarla entera quedo ofrecido.
- Zona sin dibujo (`NoDrawRadius` 14, mide en local de la paleta), muestra de color oculta en modo 4 colores,
  `SelectLift` 0.5, slider con sonido propio, `StartSize` 0.45, grosor SOLO por slider (`bSizeByStick` false).
- **Mano habil**: `bLeftHanded` + `SetHandedness()`; vars por ROL (RightAim/RightGrip = mano que dibuja, LeftGrip =
  paleta). 🔴 Zurdo pintaba puntitos: `IA_Shoot_Left` del VRTemplate traia trigger **Pressed** (el Right tiene
  HoldAndRelease) -> vaciado. Gotcha 425. El sistema depende de esos IA **modificados**.
- Save Sketch: gira (`SpinSpeed`), exhibe `HoldTime` 5 s, se des-dibuja y dispara **`OnStageFinished`** (+ "Stage finished").
- **Mesa de dibujo `BP_TBTable`** = ancla: el dibujo llega al Target Point tal como estaba respecto de la mesa; la mesa
  se funde, viaja al target (con su escala) y vuelve al terminar. Al terminar la etapa el dibujo se archiva (oculto,
  fuera del undo).
- Nivel como Soul Charger: `GM_TBTest` + PlayerStart (el director NO crea ni referencia pawns).
- Tracker `BP_TBStroke.md` secciones 5b-5n.

## 2026-09-27 (noche): MIGRADO a Soul Charger — `/Game/NeuralCanvas/` (compila, ⬜ sin nivel de prueba ni visor)
- Metodo: en NC se MOVIO todo a una carpeta raiz unica (`AssetTools.move` arregla refs), grep de que nada apunte fuera,
  y recien ahi se COPIO la carpeta a `VR_Test/Content/NeuralCanvas` (no existia). SC tiene su propio `/Game/Drawing`
  con White/Yellow/sonidos de igual nombre: por eso nada quedo bajo `/Game/Drawing`.
- Input propio `IA_TB_Draw_R/L` + `IA_TB_Pressure_R/L` + `IMC_TB_Draw_R/L` (bConsumeInput false): ya no depende del VRTemplate.
- 🔴 **Beltran: NO abrir niveles en SC** mientras otro agente trabaja en `Test_Sequencer` — y por lo mismo **nunca
  `save_assets([])` en SC** (guardaria el nivel sucio del otro agente): siempre rutas explicitas.
- No migrados: `L_TBTest` (refs a `/Game/OSC/BP_OSCRECIEVER`, choca por nombre con la OSC de SC), `GM_TBTest`, `BP_TBPawn`.
- Receta de instalacion: tracker `BP_TBStroke.md` §5o. CDO del director trae sonidos; `ColorMode` 0 en CDO (NC tenia 1).
- ✅ Nivel de prueba en SC `/Game/NeuralCanvas/Maps/L_TBTest_SC` (replica exacta, armada de cero; GameMode `BP_XRGameMode` → `BP_VRPawn_SC`).
  PIE limpio: el director encuentra los controllers del pawn de SC, crea paleta, empuja target/mesa. ⬜ falta visor.
  Duplicar `/Engine/Maps/Entry` NO guarda (Model privado) → usar `Template_Default` y vaciarlo.
- 🔴 En visor en SC NO dibujaba: los `IA_TB_*`/`IMC_TB_*` propios no llegan en SC (misma falla que Touch, regla ya escrita en
  `input-vr-receta`). Arreglado en la copia de SC: eventos → `IA_Shoot_Right/Left` + `IA_Hand_IndexCurl_*` (presion),
  y `TB_PressFrom/TB_ReleaseFrom(FromLeft)` filtran la mano de la paleta. Compila, PIE limpio, ⬜ visor. Gotcha 426.
  La copia de NC sigue con `IA_TB_*` (divergen).
- Guardar SOSTENIDO 3 s (`TestSaveHold` + `Progress` radial en `M_TB_Save`), cierre animado (`OutroStep`: encoge paleta/
  mando/punta, apaga Tick de la paleta, `bCanDraw` false) y manos del pawn ocultas (`HandsStep`, perilla `bHidePawnHands`).
  PIE ok; ⬜ el cierre solo se prueba en visor. Tracker §5p. Instancia volvio a nacer en 0 → corregida.
- Boton Guardar: se levanta como los pinceles (Lift en `M_TB_Save`), clic en hover entrar/salir (`SaveHoverStep` → ClickCount),
  sonido de carga `VR_shep_scale_up_01` con pitch = duracion/SaveHoldTime (`ChargeStep`). Beltran: "con eso quedamos listos
  con esta etapa". Tracker §5q. ⬜ visor.
