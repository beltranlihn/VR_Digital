---
name: vaiven-portado-al-pincel-tb
description: "El vaiven del pincel viejo portado al pincel Tilt Brush: MF_TB_Sway al WPO de los 4 maestros, mascara por distancia de mundo al nacimiento y MID creado por Set*ParameterValueOnMaterials"
metadata:
  type: project
---

**Neural Canvas, 2026-09-27.** Pedido: *"traer el sistema de animacion que teniamos en nuestro
pincel antiguo. Que hace que los trazos se muevan manteniendo fijo su punto de partida."*

La receta y los valores **aprobados en visor** el 2026-09-24 estaban escritos en
`blueprints/BPC_DrawTool_NC.md` (seccion "Trazo vivo: vaiven tipo vegetacion"). Se portaron tal
cual: `SwaySpan` 40 - `SwayStrength` 1.5 - `SwaySpeed` 0.5 - `SwayScale` 0.03 - `SwayDir`
(1, 0.6, 0.15) - `SwayFade` 1.2 s, y el **encendido con rampa** (poner `SwayOn=1` de golpe hace
que el trazo salte al soltarlo).

## Las dos cosas que NO se podian copiar
1. **La mascara ya no sale de la UV.** En la cinta vieja `UV.Y` era la distancia en cm desde el
   nacimiento. En el pincel TB la UV es de TB y **`K_U` cambia de significado segun `UVStyle`**
   (`NormalizeU`: acumula cm si es 1, normaliza 0..1 si no) - la misma cuenta daria distinto por
   pincel. Se usa **`distance(AbsoluteWorldPosition, SwayOrigin)`** con `SwayOrigin = K_Pos[0]`,
   que sirve porque el actor del trazo se spawnea en el origen y **sus vertices ya son mundo**.
   ⚠ Desviacion: no es longitud de arco (un trazo enroscado queda mas rigido al volver cerca de su
   nacimiento). Por arco habria que llenar **UV1** - el pin ya existe en el `CreateMeshSection` de
   `RebuildChunk` - y tocar `EmitPass` y `EmitTubeHard`, recien validadas.
2. **No hay MID por trazo** (el color va en los vertices, a proposito). 🔑 La salida es
   **`SetVectorParameterValueOnMaterials` / `SetScalarParameterValueOnMaterials` sobre el
   componente: crean el MID adentro**, cubren todas las secciones y esquivan las dos sobrecargas
   de `CreateDynamicMaterialInstance` (gotcha 406).

## La forma
`MF_TB_Sway` (funcion de material, 7 parametros) enchufada al `MP_WorldPositionOffset` de los
**cuatro maestros** (`M_TB_Solid`, `M_TB_Additive`, `M_TB_Masked`, `M_TB_Paint`) - una copia de la
cuenta, no cuatro. 🔴 **`SwayOn` nace en 0 = neutro**, asi el look aprobado no se mueve hasta que
el codigo enciende ([[funcion-nueva-no-degrada-aprobada]]). En `BP_TBStroke`: `EndStroke` ->
`SwayArm` (pone origen y arranca la rampa) y `EventTick` -> `SwayStep` (que estaba **vacio**).
🔑 `bSwayRamp = (SwayT < 1)` apaga la rampa sin `if` anidado, y el `Get` de `SwayT` despues del
`Set` lee el valor nuevo - [[bind-del-dsl-no-es-asignacion]] jugando a favor.

## Visor 1: salio rigido y todos iguales. Dos causas en la misma cuenta
*"Todos los trazos adoptan la misma oscilacion y velocidad... se movian completos, no un wobble."*
1. 🔑 **La fase casi no cambiaba A LO LARGO del trazo.** El unico termino espacial era
   `dot(WorldPos.xy,(1,0.7)) * SwayScale` con 0.03 = **0,03 rad/cm**: sobre 20 cm son 0,7 rad, o
   sea constante -> todos los vertices al mismo lado y la mascara solo escala -> **traslacion
   rigida**. Y al usar solo XY, un trazo **vertical** no variaba nada. Arreglo: sumar a la fase la
   **distancia al nacimiento, que ya estaba calculada** para la mascara -> `d * SwayWave` (0.18
   rad/cm = una onda cada 35 cm). Esa es la perilla del "cuanto ondula".
2. 🔑 **La velocidad era literalmente global** (`Time * SwaySpeed`). Arreglo: `SwaySeed` por trazo
   (un `RandomFloat` en `SwayArm`) modulando la velocidad
   `speed = SwaySpeed * (1 + (SwaySeed-0.5) * SwaySpeedVar)`, con `SwaySpeedVar` 0.6.
   💡 **No hace falta sumar tambien un desfase por semilla**: con `Time` en cientos de segundos,
   velocidades distintas ya descorrelacionan las fases. Dos expresiones menos en un shader de Quest.
⚠ Lo que sigue igual para todos es la **direccion** (todos se inclinan sobre el mismo eje). Si
todavia se ven emparentados, el paso siguiente es rotar `SwayDir` por la semilla en XY.

🔑 **La leccion de diseño:** para que una animacion se lea como *vida* y no como *movimiento*, el
parametro tiene que variar **dentro** del objeto (onda a lo largo) y **entre** objetos (semilla).
Sin esas dos cosas todo se mueve en bloque y al unisono, que es justo lo que no se nota.

## Para afinar
Para afinar: override en el `MI_TB_*` del pincel (sin recompilar). Para el default de todos:
editar `MF_TB_Sway` + `recompile` de la funcion **y** los maestros.
💡 `BP_DrawDirector_NC` ya tiene esas mismas perillas del pincel viejo, para cuando se conecte.

🟢 **APROBADO EN VISOR** el 2026-09-27 (*"se ve bastante bien"*), con los 8 valores que estan.
La direccion compartida entre trazos no hizo falta diferenciarla. 10 parametros en total.
Relacionado: [[estado-2026-09-27-paleta-tb-completa]], [[estado-2026-09-25-4a-pincel-tiltbrush]].
