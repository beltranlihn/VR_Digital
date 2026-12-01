---
name: v6-errores-de-verificacion
description: "Por qué la V6 (21-11) salió peor que la Obra: se rehizo lo que ya funcionaba y se verificó sin cabeza; cosas pegadas a la cámara, bAuto que tapa gestos reales, niveles duplicados con sus sistemas viejos"
metadata:
  type: feedback
---
La V6 pasó todas mis pruebas (humo, PIE, 72 fps) y Beltrán la encontró peor que la Obra original (2026-11-21).

**Why:**
1. **Se rediseñó lo que ya funcionaba** en vez de portarlo: el velo de transición, el tamaño del anillo del Hall y el viaje final.
2. **Cosas pegadas a la cámara** (el velo de 30 cm, el título que sigue el yaw, el cometa y el polvo del viaje): en el PIE sin visor la cámara no se mueve, así que se ven idénticas a las fijas en el mundo; en el visor marean.
3. **`bAuto` simula los gestos**: Heart "pasó" sin que nadie probara la mano real en el pecho.
4. **Los niveles duplicados traen sus sistemas**: el tutorial de IC y la maqueta del panel corrieron los dos.

**How to apply:**
- Antes de cambiar algo que en la Obra ya andaba, portar su código y sus valores (ver [[no-inventar-lo-que-la-obra-ya-resolvio]], [[funcion-nueva-no-degrada-aprobada]]).
- Nada que el usuario vea va pegado a la cabeza, salvo el HUD. La prueba: girar y mover la cámara en el PIE y comprobar que la pose de mundo no cambie.
- Velocidades del viaje: medir el máximo y la aceleración ([[movimiento-frenada-fisica-no-exponencial]]).
- Un gesto se da por probado solo con input real.
- Comparar cada momento con la Obra original, en captura lado a lado.
