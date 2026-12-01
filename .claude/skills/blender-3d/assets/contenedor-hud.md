# Contenedor de la proto ameba + HUD nuevo: `CT_*` / `HUD_*` (PROPUESTA 2026-11-22)

**Pedido de Beltrán (2026-11-22)** (bocetos: HUD de frente y de arriba, contenedor de frente y de perfil con la ameba hundiéndose; refes: escultura de pared con hueco hondo, cuenco):
- *"No es un anillo, es un contenedor donde va la proto ameba... casi el mismo tamaño de la ameba"*, con los 5 espacios de luz de carga.
- *"Que se sienta el peso de la proto ameba sobre el contenedor, como hundiendo su membrana... cada zona de luz de carga es un sobre relieve iluminado en esta membrana."*
- *"El HUD tiene contenedores a ambos lados: en uno la proto ameba, en el otro distinta data dependiendo de la etapa."*
- El contenedor se arma de 0 como el panel (y luego el HUD). Se comporta como el anillo: se desprende, aparece grande al frente mientras carga, sube la luz y vuelve al HUD.
- *"Piensa las cosas en piezas para que aparezcan de manera cool. El tipo de aparición del panel de instrucciones funciona bien."*

Estado: 🟡 v9 enviada (forma) · ⬜ armado animado · ⬜ paquete Quest/Unreal.

## Vueltas
- **v1-v4** (`gen_contenedor.py`): cúpula + aro + membrana + cintas, como piezas separadas.
  - Cintas en **GOTA**. Beltrán: *"las barras de carga son como una gota que inicia delgada y termina gruesa"*. Van de cola fina (0,04) a cabeza gruesa (0,10) en sentido horario, y la cabeza ~4 % más afuera (medido en su dibujo).
- Beltrán sobre la v4: *"lo hiciste muy literal de dos medias esferas y lo otro plano. Se sienten tres piezas distintas... un solo objeto, ergonómico, orgánico, elegante"* + *"una pequeña curvatura para la Quest"*.
- **v5** (`gen_contenedor2.py`, SDF): todo fundido, con una cintura angosta. → *"parece un hueso de caricatura"*.
- **v6**: píldora con el centro del mismo alto que los extremos. → *"los bordes con un poco más de canto, vuelve a mirar los otros objetos (sensor, paleta)... que parezca un objeto de diseño"*.
- **v7-v8: "piedra en capas"**, el lenguaje del sensor v4 y la paleta:
  - **cara** blanca, apenas abombada, con las cunas y la ventana;
  - **canto** blanco recto, con cantos redondeados r 0,075;
  - **junta** oscura fina, apenas inclinada (estrato);
  - **espalda** celeste pálido #B9CBE6, retirada 0,06 (línea de sombra). Detrás de cada contenedor es un DISCO de paredes rectas y fondo plano, fundido con la placa delgada del centro: nada de medias esferas.

- **v9** (Beltrán: *"el curvado es para el otro lado... el cuadro del EEG lo más grande posible, translúcido, el gráfico desde Unreal... líneas que marquen la geometría como los otros objetos, que se note que son piezas armadas... analiza la curvatura del HUD que ya existe"*):
  - **Curvatura = la del HUD vivo.** `BP_SoulHUD3D_SC.HudCurve` vale **+56** cm locales, con `HudScale` 0,44 en `Test_Hall` y la demo. En `HUDBendVS`, + = extremos HACIA EL USUARIO.
    - La píldora vieja mide 25,6 cm locales y el HUD nuevo tiene el mismo largo (7,5 RC) → **R = 16,4 RC**, signo +1 (≈ ±13°).
    - 🔴 El "−30" que decía `hud.md` estaba desactualizado: yo lo tomé y la curva salió al revés.
  - **Ventana del EEG**: abertura PASANTE con la lámina translúcida a media profundidad.
    - Alto ±0,80 RC.
    - Los extremos son arcos concéntricos a cada contenedor (R 1,14); las esquinas se suavizan (k 0,10).
  - **Juntas de piezas** (surco suave + línea en el shader):
    - un círculo de cada **membrana** (r 0,955: la cuna es su propia pieza);
    - el **marco de la ventana**;
    - la junta inclinada cara/canto;
    - el escalón de la espalda.
    - Son los cortes que va a usar el armado por piezas.

## Construcción (`VR_Test/Saved/ClaudeScripts/Contenedor/scripts/gen_contenedor2.py`)
- **El cuerpo es un SDF** que se malla con *surface nets* y después se proyecta 3 veces a la superficie exacta.
  - Unión neta cara/espalda: de ahí sale la línea de sombra.
  - **Cuna** = resta suave (k 0,24) de la esfera de la ameba (R 0,72 + 0,025 de aire, centro z 0,10). El borde blando es la membrana que cede.
  - Sin ameba: plato de 0,26 de hondura (esfera grande).
- 🔴 **La junta va por SHADER, no por material por cara.** Sobre la malla de surface nets el material por cara sale dentado (la misma trampa del sensor).
  - Atributos lineales por vértice, calculados ANTES de doblar: `jz` = z − junta, `bz` = z − fondo del canto, `m` = máscara (lejos de cunas y ventana, cerca del contorno).
  - El shader dibuja la banda con smoothstep, y la línea sale nítida.
- **Gotas**: estadio con ancho variable sobre la superficie (trazado bajando por −z sobre el SDF, desplazado por la normal). Atributo `t` = avance de la carga.
- **HUD**: centros de los contenedores a ±2,75 RC; ventana del EEG = rebaje en píldora con una lámina de vidrio.
  - **Curvatura**: doblez alrededor del eje vertical, R 16,4 RC, `CT_BEND` +1 (hacia el usuario, = `HudCurve` +56 del HUD vivo). Ver v9.
- Uso: `blender -b -P gen_contenedor2.py -- <dir> <muestras> <vistas>`, con `CT_RES`, `CT_H` (paso de la grilla; 0,010 para las finales) y `CT_BEND`.
- Respaldos: `gen_contenedor2_v5_hueso.py`, `_v6_pildora.py`, `_v7_capas.py` y `gen_contenedor_v1.py`.

## Aparición por piezas (2026-11-22, `scripts/anim_contenedor.py`)
Beltrán: *"pasa a la animación de aparición por piezas. Sin las esferas, porque esas entrarían por Unreal"*. Va al modo del panel: todo nace desde el centro y nada se estira.
- **Las piezas son SÓLIDAS**: cada una es la intersección del SDF del cuerpo con su región. Se mallan por cuadro con surface nets.
  - **Membrana**: la cáscara bajo la cuna (espesor 0,10), dentro del círculo de su junta.
  - **Cara**: lo que queda arriba de la junta inclinada, fuera de las membranas.
  - **Canto**: entre la junta y el fondo del canto.
  - **Espalda**: debajo del fondo del canto.
  - **Lámina** (solo el HUD): la ventana.
  - Los cortes de crecimiento van con **intersección suave** (k 0,014): con `max` neto salían dentados.
- **Contenedor** (1,6 s):
  1. membrana gota → disco (0-0,35);
  2. cara: hilo en el borde de la membrana que se expande y se levanta con *back* (0,15-0,60);
  3. canto que baja (0,40-0,80);
  4. espalda que crece hacia atrás (0,55-1,0);
  5. 5 gotas que se dibujan en horario, cada una 0,11 s después de la anterior (0,80-1,55).
  - En la vista previa sigue el **peso**: la membrana cede 0 → 1,06 → 1.
- **HUD** (1,6 s):
  1. lámina gota → disco → píldora con los extremos que ruedan, ∩ la ventana final (0-0,50);
  2. marco que crece desde la ventana hacia el contorno y se levanta (0,22-0,72);
  3. membranas gota → disco (0,45-0,80);
  4. canto (0,55-0,95);
  5. espalda (0,65-1,05);
  6. gotas (0,95-1,55).
- Para Unreal falta convertir esto a **topología fija** (malla final + morph targets proyectando sobre las formas intermedias, como el panel). Todavía no se hizo.
- `gen_contenedor2.py` quedó **importable** (el main va bajo `if __name__ == '__main__'`). `anim_contenedor.py` usa sus mismas funciones.

## 📦 Paquete para Unreal (2026-11-23): `ParaImportar/ContenedorHUD/`
Beltrán: *"guarda este modelo listo para que el director lo integre"*. **Al Director, solo cuando Beltrán lo diga.**
- **`export_contenedor.py`** (`-- ambos`) arma, por cada asset, un SK con malla baja diezmada desde las piezas SDF y texturas BC/N 2048 horneadas desde el alto.
  - Los **morph targets** son cuadros clave de la aparición, más `peso`.
  - Las animaciones son Armado 1,6 s, Desarmado 1,2 s y Peso 0,7 s.
  - Las gotas van aparte, con el contrato de UV.
  - El HUD sale PLANO: la curva la pone `HUDBendVS` con `HudCurve` +56.
- **`verify_contenedor.py`** reimporta y reproduce las tomas importadas.
- 🔴 **Trampas pagadas:**
  - Con el peso, la cuna honda llegaba a −0,705 y **perforaba** la espalda (fondo −0,70). Se bajó el fondo a **−0,80**, y el hueco de aro, canto y espalda llega hasta la cuna honda.
  - Si un rayo de `trace_front` no choca, se dispara a −1e30 (el perfil del peso salía con basura). Se acota en −1,5.
  - **Lo que todavía no nació** se junta sobre el frente de crecimiento: caras de área 0.
    - No sirve aplanar sobre un plano: queda una lámina visible con pliegues "vidriosos".
    - Tampoco sirve llevarlo al CONTORNO: los vértices de adentro forman caras grandes de lado a lado.
    - Para canto y espalda se usan **huesos interruptor** (escala 0 hasta su turno).
  - El peso se desvanece hacia el borde de la membrana: si no, el borde baja y asoma un anillo oscuro.
  - **Las gotas tienen que terminar dentro de 1,6 s**: si no, el último cuadro del armado no es la pose armada.
  - Al reimportar, el FBX deja **una acción por malla** (`<Key>|<rig>|<toma>`, slot "KESlot"). Hay que asignarla por el nombre del Key, no por el slot.
  - El FBX trae normales fijas que no siguen a los morphs en Blender: para la prueba se borran.
- Resultado: contenedor 13.640 tris y 48 morphs; HUD 20.538 tris y 59 morphs.

## 📦 Paquete v2 (2026-11-23, `export_contenedor2.py`): reemplaza al v1
Veredicto de Beltrán sobre el v1: *"Los UV se ven horribles y las gotas te quedaron separadas"*. Después, en el v2: *"Olvidate de la membrana. Que simplemente tenga una forma cóncava donde encaje el proto soul"*. **No hay peso:** la cuna es fija (w = 1, esfera RA + GAP).

**Lo que se aprendió, en orden de costo:**
1. **No hornear texturas sobre una malla diezmada con smart UV** (manchas, costuras). Las juntas y la espalda las dibuja el material desde **canales UV lineales**: UV1 (jz, bz), UV2 (mj, wj), UV3 (m, cara). En Unreal hace falta Full Precision UVs.
2. **La malla:** surface nets a un paso MEDIO (0,026 en el contenedor, 0,032 en el HUD) + proyección exacta + diezmado suave. El diezmado fuerte (180k → 9k) dejaba triángulos deformes: rayas y bordes ondulados.
   - Quadriflow da CANCELLED en background: no sirve.
3. **Las piezas se cortan por las caras de la malla → bordes dentados durante el armado.** Arreglo: los vértices de cada costura se llevan a la línea EXACTA de su pieza. Junta: z = J y proyección en XY. Fondo: z = zb. Borde de la cuna: r = MEM_J y proyección en Z.
   - No re-proyectar después con Newton puro: despega las costuras.
4. **El frente de crecimiento del marco = la curva de nivel de `window2d`** (como la vista previa aprobada), no un radio desde el centro: no es estrellada cerca de las cunas.
5. **No subdividir aristas de borde de un parche:** quedan vértices en T y se abre una grieta con el vecino.
6. **El peso** (membrana que cede) **se abandonó** tras 4 intentos.
   - Lo que falló: proyección de un salto (arruga), en pasos con Newton (picos), con paso acotado (arruga). El mapeo por perfil radial quedó en `peso_map`, sin probar.
   - Si vuelve a pedirse: mejor un WPO radial en el material de Unreal.
7. **Las gotas se trazan sobre la MALLA real** (`trace_mesh` con BVH), no sobre la SDF: la malla queda apenas adentro y las gotas flotaban.

**Estado:**
- Contenedor 16.400 tris, HUD 32.600 tris.
- 45 morphs; 2 animaciones (Armado 1,6 s, Desarmado 1,2 s); huesos interruptor canto/espalda(/marco).
- Prueba reimportada OK: `preview/*_importado_armado.mp4`.
- Respaldos de cada vuelta: `export_contenedor2_v5_unifmesh.py` … `_v8_pesoperfil.py`.
