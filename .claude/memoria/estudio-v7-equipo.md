---
name: estudio-v7-equipo
description: "Estudio de agentes de la V7 (23-11, 03 h): 8 roles Opus alto (NAR, ART, MAT, ANI, INT, MEC, QA, REV), protocolo en docs/obra-v7/estudio/; el director da los turnos de Unreal en TURNO.md"
metadata:
  type: reference
---
El estudio lo diseñó Fable el 23-11. Todo está en `docs/obra-v7/`:
- PLAN-V7.md: la base es la Obra, no la V6; M0 = un clon exacto con la prueba de humo en OK.
- DUDAS-BELTRAN.md: 18 dudas con su decisión por defecto.
- estudio/: ESTUDIO.md, TABLERO.md, BRIEFS.md, DECISIONES.md, TURNO.md, notas/<SIGLA>.md y turnos/TK-*.md.

**Los roles:**
- NAR: narrativa, Partitura y textos.
- ART: Blender, el portal y el panel; único usuario de Blender.
- MAT: materiales y shaders.
- ANI: armados y Alma Lab.
- INT: la carpeta ObraV7, el director, el Hall, el portal y el final.
- MEC: sensor, mando, paleta, contenedor, HUD y panel.
- QA: pruebas.
- REV: revisión.

**Mecánica de trabajo:**
- Cada agente se lanza con una línea: "Eres <SIGLA>… lee BRIEFS.md (BLOQUE COMÚN + tu sección)".
- Para reanudar: "Retoma: lee tu cuaderno notas/<SIGLA>.md y sigue".
- El turno de Unreal lo escribe SOLO el director en TURNO.md: uno a la vez, con ticket.
- Los mensajes al director son ≤ 10 líneas; el detalle va a los archivos.
- Primer turno: INT TK-01 (el clon), de 02:55 a 03:45. Blender quedó concedido a ART.
