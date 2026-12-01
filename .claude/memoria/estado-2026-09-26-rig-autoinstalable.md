---
name: estado-2026-09-26-rig-autoinstalable
description: "BP_TBDrawRig, la mecanica de dibujo como actor que se coloca en el nivel: VALIDADA EN VISOR el 2026-09-26 tras cuatro bugs distintos"
metadata:
  node_type: memory
  type: project
---

**La arquitectura que pidio Beltran**: en Soul Charger **no se toca el event graph del VRPawn**;
cada mecanica es un BP aparte. Para el dibujo eso es **`BP_TBDrawRig`**: se coloca en el nivel,
busca los mandos por su `MotionSource`, hostea sus propios eventos de Enhanced Input con
`EnableInput`, monta la paleta **y trae sus propios meshes de mando**. Descartados antes: cablear
el pawn, y duplicar el VRPawn. Contrato: *"colocar el actor en el nivel, nada mas"*.

🟢 **VALIDADO EN VISOR el 2026-09-26**: dibuja, el trazo corta limpio al soltar, paleta y mandos
a la vista. Siguiente frente de trabajo: **seguir afinando los pinceles**.

**Cuatro bugs, cuatro causas distintas** (detalle en gotchas 394-396 y en el tracker
`blueprints/BP_TBStroke.md`):
1. `EnableInput` con el PlayerController en el pin **`self`** y el parametro vacio → compilo
   limpio y no hizo nada.
2. Los componentes de malla con `staticMesh = None` **en la instancia del nivel**.
3. El corte del trazo colgado de `IA_Hand_IndexCurl` (curvatura capacitiva del dedo, nunca baja
   de 0,08 con el mando en la mano) en vez del gatillo.
4. Mandos colgados con `SnapToTarget`, que **borra el offset**, y con material lit que reventaba.

🔴 **Las dos lecciones de metodo que mas caro salieron hoy:**
- **Una sonda de ejecucion no es una sonda de efecto.** Mi `PrintString` decia que `InstallInput`
  corria, y corria — sobre el objeto equivocado. Para verificar una llamada hay que mirar **quien
  alimenta cada pin** (`get_node_infos`), no que la linea se ejecute.
- **Lo que corre es la INSTANCIA.** Tres veces en un dia el Blueprint estaba bien y la instancia
  no. Y una instancia desfasada puede **rechazar escrituras devolviendo `true`**: de seis
  propiedades entro una. Ahi la salida es reemplazar el actor, no insistir.

⬜ **Sigue sin respaldo**: el backup manual de Neural Canvas es del 2026-09-24 y todo
`Drawing/TB/` es posterior (git en NC: decision tomada, no replantear —
[[estado-2026-09-25-tubo-cerrado-y-git-nc]]).

Relacionado: [[estado-2026-09-25-7a-nueve-pinceles-y-paleta]], [[estado-2026-09-25-4a-pincel-tiltbrush]],
[[soul-charger-declarado-no-aplicado]], [[instance-editable-nace-en-cero]],
[[verificar-estado-estable-no-spawn]], [[mecanicas-exportables-mandato]].
