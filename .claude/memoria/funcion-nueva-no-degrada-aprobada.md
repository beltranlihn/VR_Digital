---
name: funcion-nueva-no-degrada-aprobada
description: "Una funcion nueva no puede degradar una ya aprobada: al compartir un asset, el DEFAULT del parametro nuevo debe ser el neutro, y hay que LEERLO, no suponerlo"
metadata:
  node_type: memory
  type: feedback
---

2026-09-25. Construyendo el pincel de tubo agregue `BeadAmp`, `ShadeAmount` y `FacetAmp` a **`M_Emissive`**, que **tambien lo usa la cinta ya aprobada en visor**. Tuve el cuidado de empujar esos parametros solo desde `Tube_StartStroke`... y aun asi la cinta salio con el ancho ondulado.

**El canal no era el push: era el DEFAULT.** `BeadAmp` nacio con `defaultValue = 0.6` en el material padre, asi que todo lo que usa ese material lo hereda. Beltran: *"lo mezclaste con el del tubo... un nuevo pincel no puede romper otro que ya estaba aprobado"*.

Lo mas caro: **yo habia escrito en el tracker "sus defaults en el material padre son 0, o sea que la cinta queda exactamente igual" — sin leerlos.** Al leerlos: `ShadeAmount` 0 ✅, `FacetAmp` 0 ✅, `BeadAmp` 0.6 ❌. Dos de tres correctos alcanzo para romper lo aprobado.

**Why:** lo aprobado en visor es capital ganado y caro — la cinta costo ocho viajes a las gafas. Degradarla mientras exploro algo nuevo no es un bug menor: destruye la referencia contra la cual comparo, y ademas le hace perder confianza a Beltran justo cuando le pido que pruebe.

**How to apply:**
- **Al agregar un parametro a un asset COMPARTIDO, su default tiene que ser el NEUTRO** — el valor que deja el aspecto anterior intacto. El valor artistico se empuja desde quien lo quiere. **El default es el contrato con todo lo que ya existia.**
- **Leer el default de CADA parametro nuevo despues de crearlo** (`get_properties` sobre la expresion). Tres llamadas. Nunca afirmarlo de memoria — es [[soul-charger-declarado-no-aplicado]] otra vez.
- Si el asset no admite un modo neutro, **el nuevo se lleva su propia copia**. En esta misma jornada eso se hizo BIEN con `M_Tube_Inst` (instancia propia para `TwoSided` y `Opaque`) y MAL con los parametros del padre: la tecnica correcta ya estaba a mano.
- **Antes de dar por cerrada una funcion nueva que toca algo compartido, volver a mirar la vieja.** El sintoma no aparece donde estas trabajando.
