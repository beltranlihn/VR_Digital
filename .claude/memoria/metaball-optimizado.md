---
name: metaball-optimizado
description: "22-11: el metaball raymarch de Breath (7,09 ms GPU) se puede rehacer como malla deformada en el VS (~0,25-0,65 ms estimado) conservando la unión y el desprendimiento: veredicto offline SÍ con condiciones"
metadata:
  type: project
---
**El pedido de Beltrán (22-11).** Quiere optimizar el metaball de Breath, un raymarch que cuesta 7,09 ms de GPU (75 % de la etapa), con el enfoque del entorno y de Alma Lab: una malla deformada en el VS.
- Condición suya: "lo más hermoso es cuando se unen y desprenden cada blob; si eso no es lograble, lo dejamos fuera".
- No quiere el metaball en el entorno elegante todavía.

**El veredicto offline: SÍ, con condiciones.** Lo hizo un agente en `docs/metaball-optimizado/`: ANALISIS.md + hojas, y el código en `tools/metaball_opt/` (MB_BlobMesh.hlsl, el borrador del VS).
- El método: una icoesfera por gota; cada vértice se desliza desde el centro de su gota hasta la isosuperficie del mismo campo (6 esferas smooth-min + curl + mapeo de la respiración), con la normal analítica.
- Lo medido en 50 cuadros de uniones y cortes:
  - la silueta difiere ≤ 1 px en el p99;
  - el número de piezas es idéntico al del raymarch;
  - grietas: 2 px en total.
- Las condiciones:
  - ~10.000 vértices por gota;
  - cada vértice se detiene en el borde de la zona de su gota, en vez de descartar píxeles por gota dominante;
  - el paso de Newton va acotado.
- Riesgos:
  - al pasar a opaco se pierde el truco de sort sobre el pacer;
  - hay que agrandar los BoundsScale;
  - el borde pasa a suavizarse con el MSAA y la perilla EdgeAA deja de existir.
- Valores reales de la instancia en Test_Breath: Brightness 1,12, ColorShadow (0,05, 0,06, 0,29), FlowAmt 0. El tracker decía otros.

**Siguiente paso, si lo aprueba:** construir en Unreal, en un nivel de prueba aparte, lado a lado con el original, para su VR Preview; después, un APK para medir solo con su orden. No tocar SC_Breath.

**La prueba de sombreado (22-11, a pedido: "si no se ve así de rico, no me funciona").** Usó el sombreado completo de M_BreathBlob_SC con los valores de la instancia.
- En el cuerpo, la malla contra el raymarch difiere p50 0,2-0,3 y p99 1-3,9 sobre 255: indistinguible, también en los cuellos.
- La reproducción offline del raymarch contra la captura real del editor: p99 2,7.
- No hay fresnel, rim ni wrap.
- La única diferencia es el BORDE: el raymarch tiene un halo suave de ~2 px (EdgeAA); la malla con MSAA queda nítida, a 0,7 px. Alternativa sin probar: Masked + alpha-to-coverage.
- La malla dibuja mejor los contornos donde un lóbulo tapa a otro (el raymarch tiene escalera).
- Hoja: `docs/metaball-optimizado/hoja_sombreado.png`.

**CONSTRUIDO (23-11, madrugada), en `/Game/SoulCharger/MetaballMesh/` + el nivel `Maps/Test_MetaballMesh` (11 actores; un duplicado vaciado de Test_Breath).**
- Malla `SM_BreathBlobMesh_SC`: 6 icoesferas L5 = 61k vértices, 1 draw call.
- Material `M_BreathBlobMesh_SC`: opaco unlit. El VS desliza cada vértice a la isosuperficie; la normal se calcula por diferencias en cada píxel (PS 431, VS 405).
- Material `M_BreathBlobMesh_A2C_SC`: Masked + A2C, para el halo. Solo se nota con MSAA, o sea en el Quest.
- `BP_BreathBlobMesh_SC`: copia del blob con la perilla `BlobMaterial`.
- En la instancia: bAutoAppear y bStartActive del rig en true. Simulación en el material: SimEnable 0.
- Costo estimado 0,4-0,6 ms; sin medir. Riesgo: colisión del fondo.
- Espera su VR Preview. Test_Breath quedó intacto.

**MEDIDO en el Quest (23-11, 00:30), APK `metaballmesh` (com.almadigital.metaballmesh), A/B en la misma sesión, 2 pasadas, 72 fps.**
- Costo de la malla: 4,0-4,3 ms; del raymarch: 6,9-7,1 ms (exhalando 7,5-7,7). La malla es 42 % más barata, no los 0,4-0,6 ms estimados (8× corto).
- Beltrán: "a nivel estético la nueva versión se ve muchísimo mejor".
- Hipótesis del exceso, sin medir: dos caras + 6 icoesferas superpuestas (PS de 431 instrucciones repetido); 61k vértices × 2 ojos.
- Palancas: normal analítica, una cara, ~15k vértices, menos iteraciones. Medir una a la vez con `tools/metaball_opt/medir_mbperf.sh` (flag -MBPerf; BP_MBPerf_SC alterna fases).
- Visor restablecido el 23-11 (prox_open, automation_disable, guardian_pause 0, force-stop).
- Beltrán autorizó optimizar SOLO si visualmente no cambia nada; el agente lo hace midiendo de a una palanca.

**Optimización medida (23-11, 01 h):** una cara + 10 pasos, con look idéntico offline (0 píxeles distintos), da 2,85-3,21 ms. Antes: 4,15-4,41. Raymarch: 7,0.
- En el nivel quedó `M_BreathBlobMesh_Opt_SC` + `SM_BreathBlobMesh_Opt_SC`; la versión anterior sigue intacta.
- El costo dominante son los vértices (61k × 2 ojos): con 15k vértices baja a 1,5 ms, pero salen grietas de 4 px en los cuellos, así que fue DESCARTADO.
- También descartada la normal analítica: cambia el look (p99 2-8/255, picos de 50 en las uniones).
- Siguiente palanca sin probar: ~5-6k vértices por gota, o densidad solo en los cuellos.
- El visor quedó restablecido. Modo de medición: `BP_MBPerf2_SC`.

**La vio en el visor (23-11): "se ve bien"; el APK optimizado está aprobado a ojo.**
- Detalle pendiente: "se notan algunas uniones con una línea, pero es muy sutil". Arreglarlo más adelante.
- Sospecha, sin verificar: la costura donde cada gota se detiene en el borde de su zona; una grieta o diferencia de profundidad entre las dos mallas que se encuentran.
- Ideas: solapar un poco las zonas (que cada malla pase unos mm el borde, tapado por la vecina), o hacer coincidir los vértices en el borde.

**23-11, ~02 h. Beltrán: "deja guardado esto y reemplaza en el nivel de Breath el metaball por este nuevo; más adelante seguimos con las optimizaciones".**
- Test_Breath es una celda de la Obra. A BP_BreathBlob_SC lo buscan por clase BP_BreathStage_SC, BP_BreathValley_SC, BP_ValleyLife_SC y BP_PerfEntering_SC.
- Plan: modo malla por instancia dentro de BP_BreathBlob_SC (plugin), apagado por defecto, para que la demo y V6 no cambien. Los assets Opt/Opt2 van dentro del plugin (regla verificar_plugins). Prendido solo en Test_Breath. Después, smoke_obra.
- Ojo: con el blob opaco se pierde el truco de sort sobre el pacer.
- Pendientes que quedan para después: el PS del terreno, la base de 3,2 ms del cielo y la línea fina de las costuras ya arreglada (falta verla en el visor).

**HECHO (23-11, 02:15): Test_Breath usa la malla.**
- BP_BreathBlob_SC (plugin) tiene `bMeshMode` (por instancia, apagado por defecto) + `ApplyDrawMode`.
- Assets copiados en `/SC_Breath/Meshes/SM_BreathBlobMesh_Opt_SC` y `/SC_Breath/Materials/M_BreathBlobMesh_Opt2_SC`. Son DOS copias del Opt2 (plugin y MetaballMesh): un cambio en una no llega a la otra.
- `Entering_Blob` en Test_Breath tiene bMeshMode = true.
- verificar_plugins OK; smoke_obra OK.
- Ojo para Beltrán: con el material opaco, el aro del pacer (mismo centro, plano vertical) cruza las gotas al exhalar, y Alma se pinta delante del blob si se superponen. No se movió nada.
- Volver al raymarch = desmarcar bMeshMode.
