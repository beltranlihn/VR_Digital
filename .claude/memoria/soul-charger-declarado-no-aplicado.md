---
name: soul-charger-declarado-no-aplicado
description: "El error recurrente del proyecto — la pieza existe y compila, pero nunca se aplicó a destino; verificar el valor efectivo"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 762af0de-ebc6-4dc0-be4b-a2749a94a879
  modified: 2026-08-03T14:34:47.357Z
---

El error que más tiempo cuesta en este proyecto: **la pieza existe, está declarada, compila — y nunca se aplicó al lugar donde tenía que llegar.** Siete ocurrencias entre Touch y Movement, ninguna con error de compilación: variable `PreviewSound` con el `AudioComponent.Sound` en `None`; actores en (0,0,0) mientras el tracker documentaba posiciones; eventos de input existentes pero sin cablear; default del CDO no propagado a instancias ya colocadas; función impura inline dejando el pin en 0.

**Why:** el usuario pierde horas en loops depurando construcción propia teniendo la solución probada a dos archivos de distancia, y lo señaló explícitamente como su mayor fuente de estrés.

**How to apply:** antes de construir cualquier interacción, revisar `references/assets-existentes.md` y `blueprints/_INDEX.md` **buscando por función** ("apuntar", "sostener", "guardar"), y copiar la **configuración** del que ya anda, no solo el asset — los defaults suelen ser justo lo que no funciona. Al verificar, leer el **valor efectivo en el objeto final** (`get_properties` del componente, `get_actor_transform` del actor, `connected_pins` del pin), nunca la declaración. **Que compile no prueba nada.** Y si algo no anda después de 2 intentos, parar de depurar y volver a buscar si ya existe. Protocolo completo en `SKILL.md`. Ver [[input-vr-receta]].

🆕 **Variante del 2026-09-01, y es la peor**: construir la pieza correcta **y dejarla en su valor
neutro**. Se agrego `TouchOffset` explicitamente para que la mano no se saliera de la zona al
empujar, se documento, y se dejo en (0,0,0) — asi que el bug que venia a resolver siguio ahi y
Beltran lo reporto desde el visor. **Una perilla nueva con default neutro NO es un arreglo: es un
arreglo disponible.** Si se agrega para resolver un sintoma concreto, hay que **darle el valor que lo
resuelve en las instancias** en la misma tanda, o decir explicitamente que queda pendiente.
