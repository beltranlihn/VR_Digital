---
name: dibujo-nc-trampas-material-y-plantilla
description: "Cuatro trampas que costaron ~8 viajes al visor en un día — editar material sin recompilar, función podada por exec sin conectar, plantilla de componente que no propaga, y leer la fórmula recién al cuarto intento"
metadata:
  node_type: memory
  type: feedback
  originSessionId: fcd33757-7487-4097-a5d2-26c86f53db0d
  modified: 2026-09-24T14:48:26.373Z
---

El 2026-09-24, construyendo el dibujo portable de Neural Canvas, **cuatro fallas distintas** hicieron que Beltrán probara en gafas ~8 veces de más. Las cuatro comparten la misma firma: **"no cambió NADA"** — ni bien ni mal.

1. **`MaterialTools.recompile` hay que llamarla a mano.** `add_expression` + `connect_expressions` + `set_properties` + `save_assets` dejan el asset con el grafo nuevo y **los shaders viejos**. Se ve perfecto en el grafo y no pasa nada en pantalla. Cuatro pruebas en visor perdidas, incluyendo un WPO forzado a una constante de 30 cm que tampoco se movió.
2. **Función de Blueprint con pin de exec sin conectar → PODADA.** Conectar solo su *salida* no alcanza: Unreal la elimina y lee el valor como **default (0)**. `StrokeWidth = 0` → cinta invisible → "no dibuja". El log lo decía textual (`was pruned because its Exec pin is not connected`), y **`compile_blueprint` con `warnings_as_errors` venía fallando con `Compile Errors: []` desde varios pasos antes** — se interpretó como ruido.
3. **La plantilla del componente dentro del pawn (`<Nombre>_GEN_VARIABLE`) es lo que hereda la instancia, no el CDO de la clase.** Variables agregadas después quedan en cero ahí aunque el CDO esté bien. Y **una instancia ya colocada no recoge cambios posteriores**: hay que **re-colocar el actor**.
4. **Leer la fórmula ANTES.** El ancho por velocidad falló tres veces seguidas porque nunca leí la matemática del taper del material. Al leerla, las tres fallas se explicaban solas en un minuto: `ShrinkAmount` es un valor único por trazo, así que variar el ancho punto a punto **invierte la cinta**.

**Why:** cada una es barata de prevenir y carísima de descubrir por síntoma. Y el patrón que las une es diagnosticable: **"no cambió absolutamente nada, ni para bien ni para mal" apunta al instrumento o al canal, no al contenido**. Es la misma familia que [[debugging-instrumento-sin-validar]] y [[soul-charger-declarado-no-aplicado]], en variantes nuevas.

**How to apply:**
- **Toda tanda de edición de material termina en `MaterialTools.recompile`**, igual que una de Blueprint termina en `compile_blueprint`.
- **Antes de construir N nodos sobre un canal, validá el canal con una constante brutal.** Un WPO de 30 cm, un color fucsia. Si eso no se ve, no sigas construyendo.
- **Un compile estricto que falla con `Compile Errors: []` NO es ruido: andá al log.** Ahí está el warning con el nombre del nodo.
- **Al tocar un sistema existente (material, geometría), leé su fórmula/grafo antes del primer cambio**, no después del tercer fracaso.
- Al cambiar defaults de un componente: escribirlos en la **plantilla del pawn** y **re-colocar el actor**; verificar leyendo **la instancia**.
