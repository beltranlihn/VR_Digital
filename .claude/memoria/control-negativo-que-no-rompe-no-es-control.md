---
name: control-negativo-que-no-rompe-no-es-control
description: "Si el camino 'malo' de un A/B no degrada visiblemente, el instrumento está roto — no es que el cambio 'no se note'"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2cfa6a98-aa59-486a-906e-63a5c1a4cb2b
  modified: 2026-09-25T13:45:59.225Z
---

Al verificar un fix de **precisión** (o cualquier A/B donde una rama debería verse PEOR), lo primero
que hay que comprobar es que **la rama mala efectivamente rompe algo**. Si el camino "malo" se ve
igual que el bueno, la lectura correcta NO es "el fix funciona / la diferencia es sutil": es
**el instrumento no está aplicando lo que dice aplicar**.

**El caso (2026-09-25, Attracting):** para probar el fix del reloj fp16 monté dos modos que suman
+1024 s al reloj del shader, uno por `half` y otro por `float`. Beltrán no distinguió uno del otro y
yo estuve a punto de anotarlo como "fix OK". Pero la aritmética lo desmiente: **a T≈1024 el ulp de
un half IEEE-754 es exactamente 1,0 s**, o sea que esa rama tendría que haberse visto congelada a
saltos de un segundo — imposible de no ver. Conclusión real: **el `half` explícito en un Custom node
de UE no compila a fp16 real** en ese target, el control es inválido, **y de paso el diagnóstico
original (fp16) tampoco quedó probado**.

**Why:** un control negativo que no rompe nada convierte cualquier resultado en un falso positivo, y
además arrastra: si el mecanismo que asumí no se puede ni forzar a mano, mi explicación del síntoma
original también está sin evidencia. Es la misma familia que [[debugging-instrumento-sin-validar]] y
[[verificar-estado-estable-no-spawn]].

**How to apply:**
1. Antes de correr el A/B, **calcular qué magnitud de daño debería producir la rama mala** (acá:
   saltos de 1 s). Si el daño esperado es enorme y no aparece → instrumento roto, no fix probado.
2. Ante "no noté la diferencia", preguntarse **primero** si el control se aplicó, no si el efecto
   es sutil.
3. Cuando el instrumento rápido falla, **volver al test aburrido pero válido** (acá: usar el build
   15-20 min de verdad y ver si el síntoma vuelve) en vez de inventar otro atajo.
4. Y decirlo así en la documentación: "aplicado pero NO verificado" ≠ "resuelto".
