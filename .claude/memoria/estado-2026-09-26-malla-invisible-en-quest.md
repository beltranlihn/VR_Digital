---
name: estado-2026-09-26-malla-invisible-en-quest
description: "RESUELTO: el tubo no se veia en la Quest por arreglos con indice dinamico en el vertex shader del Adreno; reescrito con topes constantes y peso 0/1, se ve en los dos ojos"
metadata:
  node_type: memory
  type: project
  originSessionId: 7da94bc3-eb24-4d52-87d3-8670b6f92aec
  modified: 2026-09-26T20:06:39.372Z
---

# Estado 2026-09-26: `M_BlobMesh_SC` invisible en la Quest — ✅ RESUELTO

Continua [[estado-2026-09-25-7a-enfoque-c-malla]]. El tubo de gotas por vertices esta
terminado y aprobado a ojo en PC, pero **en el visor no dibuja nada**, sin error de
compilacion ni advertencia en el log del device.

## 🔴 Dato que cambia el encuadre: Beltran trabaja SIEMPRE en Vulkan Mobile Preview
Asi que el viewport del editor **ya compila y dibuja el shader movil** y ahi se ve bien.
Lo que queda distinto contra la Quest es el **driver (Adreno)** y el **multi-view**, no el
codigo del shader. Deja de tener sentido "probemoslo en preview movil": ya esta probado.

## Lo descartado sin visor (3 llamadas MCP, vale la pena hacerlo primero)
Opacidad (`ChainTransparency` default 0), el `BenchGate` del banco (apaga solo en PerfMode
3 o 5, y el MPC arranca en 0), la malla y el cook.

## 🔴 La tanda de CUBOS fue un test invalido — gotcha 397
Un cubo tiene **8 vertices**: el WPO los manda a la superficie de la cadena y queda una lasca
degenerada. Con el material **a una cara**, se ve desde un ojo y se descarta por backface
culling desde el otro → el "se ve solo por el ojo derecho" que parecia multi-view exotico.
**Un control de WPO va sobre la MALLA REAL.** Lo unico firme de esa tanda: el setup del
material y `Custom_1` con el `VertexInterpolator` dibujan bien en la Quest.

## Escalera 1, medida en visor (sobre el tubo real) — 🟢🟢🟢🔴🔴
T1 plano sin WPO ✅ · T2 WPO **constante** ✅ · T3 WPO desde un Custom que usa
`TransformPosition(WorldPosition→Local)` ✅ · T4 el material real ❌ · T5 el real con nodo
`LocalPosition` y sin el MPC en el vertex shader ❌.
👉 **El WPO funciona en el visor. El ida y vuelta por coordenadas de mundo NO es el problema
(T3 lo usa y anda). El MPC en el vertex shader tampoco.** Queda el **cuerpo del Custom grande**.
💡 Los controles que **suben 300 uu** se autodemuestran: si aparecen levantados, el WPO llego.

## Escalera 2 — 🏆 EL RESULTADO
Fila a la derecha del secuenciador, despues del cubito gris, todas con color plano salvo T4:
rosa = ancla · **naranja** = `Custom_0` SOLO (sin `Custom_1` en el mismo vertex shader) ·
**violeta** = idem con `Tt = 0.0` (cierra la familia ResolvedView/multi-view) ·
**verde cadena** = el real (control) · **cyan** = el cuerpo **reescrito**.

🔴 **Las tres nuevas llevan tope FISICO al desplazamiento (400 uu).** El guardia viejo era
`dot(off,off) < 1e12`, o sea un millon de uu: dejaba pasar cualquier basura finita y la malla
se iba fuera de cuadro. El sintoma "no se ve" era en realidad "calcula mal". Con el tope,
"no se ve" y "se ve deforme" son dos cosas distintas. Ver [[verificar-recorte-del-elemento]].

## La hipotesis viva: indexado dinamico en el vertex shader de Adreno
El cuerpo original tiene los topes de bucle en variables (`ND`/`NP`/`NA`, derivadas de
`NBlobs`) y lee `P[]`/`R[]`/`TG[]`/`ACC[]` con indice dinamico → no desenrolla → *indexable
temp*. El reescrito (`M_T7_reescrito`) deja **todos** los topes constantes y decide quien
participa con un **peso `A[j]` de 0 o 1**; el blend del smin con peso 0 es la identidad
exacta, asi que el resultado no cambia (silueta verificada contra el original en viewport).

## Operativa que costo round-trips
- `mcp__unreal__call_tool` usa **`arguments`**, no `parameters` (ya estaba en toolsets.md).
- En el sandbox de `execute_tool_script` **no existen los toolsets por nombre**: todo va por
  `execute_tool('<path.completo.Tool>', json.dumps({...}))`, y el retorno suele ser un **string
  JSON** que hay que `json.loads`. El dict que devuelve **no acepta `.get(k, default)`**.
- Un `refPath` inexistente **aborta el script entero** aunque este dentro de un `try`.
- Para sacar una entrada de un `Custom` sin romperlo (UE exige que TODAS esten conectadas),
  lo barato es alimentarla con un `Constant`.
- Empaquetar el nivel de prueba: `PackageName=com.almadigital.TESTMESHES` en `DefaultEngine.ini`
  (el commit tiene CALIBRATION), `-map=/Game/TestMeshes`, y **`git checkout` del ini al terminar**.

## Deuda
Actores de prueba en `/Game/TestMeshes` (T1..T7, `ControlCubo`, `BlobTubeTest`) y
`BP_SlotChain_SC_C_0` sacado de la escena — **preguntar antes de sacar nada**.
🔴 Sin commitear desde `bc46527`.


---

# ✅ CAUSA RAIZ Y ARREGLO

**Escalera 2, medida en visor:** T1 plano 🟢 los dos ojos · **naranja** (`Custom_0` solo)
🟡 **UN SOLO OJO** · **violeta** (idem con `Tt = 0`) 🟡 un solo ojo → el reloj queda
descartado · **verde** (el real, los dos Custom en el mismo VS) 🔴 ningun ojo ·
**cyan** (reescrito) 🟢 **los dos ojos, sin problemas**.

🔴🔴🔴 **La causa: arreglos locales con INDICE DINAMICO en el vertex shader
del Adreno** (gotcha 399). Topes de bucle en variables (`ND`/`NP`/`NA`, derivadas de `NBlobs`)
→ el compilador no desenrolla → `P[]`/`R[]`/`TG[]`/`ACC[]` caen en *indexable temp*. El Vulkan
de escritorio lo resuelve, el Adreno no. Y como el vertex shader corre **por vista** bajo
multi-view, la corrupcion toca una vista y la otra no → **el sintoma es UN OJO**.
📈 **La gravedad escala con el tamaño del shader**: un Custom = un ojo, dos = los dos.
O sea que "se ve en un ojo" era la version leve del mismo bug, no otra cosa.

✅ **El arreglo, aplicado a `Custom_0` y `Custom_1` de `M_BlobMesh_SC`:** tope de bucle
**constante** (8 o 9) y un **peso `A[j]` de 0/1** que decide quien participa, en vez de recortar
el bucle. Para un smooth-min el peso 0 es la identidad **exacta**. Las lecturas tipo `P[N-1]` van
por seleccion desenrollada. Silueta verificada contra el original en el viewport (mismo instante,
misma camara relativa). Empaquetado e instalado 22:12; ⬜ falta que Beltran confirme el LOOK
y ⬜ falta **medir** (presupuesto < 5,88 ms).

⚠ **Dos explicaciones mias que sonaban bien y eran falsas** en el camino: (1) que el "solo un
ojo" del cubo era una lasca degenerada vista desde dos angulos — no, era el sintoma real;
(2) que el ida y vuelta `TransformPosition(World→Local)` a 3,6 km del origen rompia la precision
— el control T3 lo usa y anda. Ver [[control-negativo-que-no-rompe-no-es-control]].
