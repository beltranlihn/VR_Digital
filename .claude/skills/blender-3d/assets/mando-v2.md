# Mando v2 "en capas": `MV2_*` (APROBADO 2026-11-22, paleta B)

**Pedido de Beltrán (2026-11-22):** una propuesta del motion controller en la línea de diseño actual (sensor v4 "piedra en capas", paleta "terrazas"). El mando de hoy (`SM_QuestCtrl_*`, [quest-controller.md](quest-controller.md)) está bien de forma y ya tiene el gatillo con su bisagra, pero:
- no está hecho de **piezas para armarse animado**;
- tiene una parte **negra**, que no tiene nada que ver con la estética actual;
- le **faltan líneas que definan la geometría**, porque no hay luz direccional.

Incluye **el gatillo** y **la punta desde donde sale el dibujo**, la pelotita que flota adelante (hoy `SM_Tip` en `RightAim` + (2,5, 0, 0) cm, con halo).

Correcciones del mismo día:
- *"Sácale el botón de Meta, solo se usa el trigger con este controller"*: se sacó la lente del pulgar, que se leía como botón. La tapa queda lisa.
- *"La división no debería pasar por el botón"*: la junta del costado cruzaba el hueco del gatillo. Ahora hay un **cuello** (ver Concepto).
- *"Que el trigger tenga la animación de cuando uno lo aprieta"*: hay un clip del gatillo al apretarse (ver Vistas).
- Sobre la versión con tapa azul grisáceo, lente y emisor dijo *"por acá va súper"*.
  - En otro mensaje del mismo rato: *"qué feo los colores; tonos blancos y divisiones más oscuras nomás"*. Las dos direcciones son opuestas, así que se renderizaron las dos paletas para que elija mirando. **Eligió la B**: solo blancos y divisiones gris oscuro (#4A4744), sin luz en la hendidura. Hoy es la paleta por defecto; la otra queda como `MV_PALETTE=familia`.
- Vio el armado de 1,5 s y el desarmado de 1,2 s: *"Perfe, estamos con este modelo"*.

Estado: 🟢 **APROBADO** (paleta B + armado) · 📦 **LISTO PARA IMPORTAR** en `ParaImportar/MandoV2/`, con el `LEEME.md` · ⬜ Unreal (al Director solo cuando Beltrán diga).

## Concepto
La forma es **la misma superficie calculada sobre el Touch Plus** (`QuestController/qc_cage_*_R_fit.obj` + Catmull-Clark nivel 3). Lo que cambia es el lenguaje de la familia:
- **Tapa** azul grisáceo (#9DAACB, "donde tocan los dedos"), separada del cuerpo por una hendidura de 2 × 1,4 mm con la **cinta de luz** en el fondo, como el agarre del sensor.
- **Cuello** blanco: la pieza que rodea el hueco del gatillo, entre la tapa y un **anillo inclinado 18°** (paralelo al pie, como dos estratos). El anillo pasa 9 mm por debajo del hueco.
- **Mango** blanco cálido (#EEEBE6) en **dos cáscaras**, adelante (lado de los dedos) y atrás (palma), con una junta fina de 0,7 mm a lo largo del costado, **del cuello al pie**. Esa es la línea que define el mango sin luz, y no toca el gatillo.
  - 🔴 Ningún plano largo esquiva el hueco del gatillo. El plano al medio del costado lo cruza. Para dejar todo el hueco de un lado hay que correrlo 8,4 mm del eje hacia los dedos (y la línea deja de verse de costado) o ~16 mm hacia la palma (queda casi fuera del mango).
  - Por eso: el cuello (anillo) y la junta del costado que nace en él (unión en T).
- **Pie** azul pálido (#B3C2E6) con junta inclinada 18°, como un estrato.
- **Gatillo** azul grisáceo, la misma pieza y bisagra de hoy.
- **Emisor**: una gota de luz engarzada en la hendidura, en la nariz. De ahí "sale" la punta.
- **Punta**: una perla-lente lechosa, achatada en el eje del rayo, con una banda de luz en el ecuador. Flota 28 mm adelante de la nariz. Se tiñe del color del pincel, igual que el emisor y la cinta de luz. La vista "dibujando" usa terracota.
- **Sin negro.** Las hendiduras tienen el `Gap` #2E3446 pintado, como en el sensor: en Quest, unlit, la profundidad se pinta.

## Construcción (`VR_Test/Saved/ClaudeScripts/MandoV2/scripts/gen_mando_v2.py` + `mv_fields.py`, headless)
- Uso: `blender --background --factory-startup --python gen_mando_v2.py -- <dir> <muestras> <vistas>`.
  - Variables de entorno: `MV_LEVEL` (3), `MV_RES`, `MV_FRONT` (color de la cáscara de adelante).
  - El cuerpo tarda ~90 s.
- **Juntas = planos** (en mm, marco del Touch Plus):
  - **Tapa**: el plano ajustado a la línea de la tapa del original. n = (0,059; 0,194; 0,979), c = (5,3; 2,4; −1,3), rms 1,4 mm.
  - **Adelante/atrás**: el plano que contiene el eje del mango (PCA de lo que está > 22 mm bajo la tapa), con normal = "adelante" ⟂ eje.
  - **Pie**: el eje girado 18° alrededor del costado, a 15 mm de la punta del mango.
- 🔴 **Hendidura sin dientes**:
  - `bisect_plane` a varias distancias de cada plano: 11 cortes en la tapa (incluido el borde de la luz) y 5 en las juntas finas. Después, desplazamiento hacia adentro con perfil en U.
  - Pieza y material salen del centro de cada cara en los campos sin desplazar, así que son exactos.
- 🔴 **Trampas pagadas**:
  - Los cortes dejan **triángulos astilla** con normales erráticas, y la hendidura salía "en esquirlas".
    - Arreglo: desplazar con las **normales de la superficie lisa ANTES de cortar**, interpoladas (KD-tree, 3 vecinos).
    - Además, `dist=2e-6` en el bisect y `dissolve_degenerate`.
  - El **Solidify** usa las normales de la malla cortada y **explota en picos** (con `use_even_offset` llegaban a metros).
    - Arreglo: la cáscara (1,2 mm, adentro y canto en `Gap`) se arma **a mano** con las mismas normales lisas.
  - Tras `bisect_plane`, `v.index` queda viejo: llamar a `index_update()` antes de usar índices.
  - Un `cygpath -w` de una ruta RELATIVA, pasado a Blender, la resuelve contra `C:\`. Pasar siempre rutas absolutas.
- Las 5 piezas del cuerpo son `MV2_Tapa`, `MV2_Cuello`, `MV2_CascaraAdelante`, `MV2_CascaraAtras` y `MV2_Pie`.
- El hueco del gatillo se calcula en el script: los vértices del cuerpo a menos de 7 mm del gatillo, suelto o apretado 16°. El cuello queda `MV_COLGAP` mm (9) por debajo. Además están `MV2_Gatillo`, `MV2_Emisor` y `MV2_Perla`.
- Render: ~270k tris en el cuerpo. **NO es la malla de Quest.** Para Quest sirve la misma cadena que el sensor y la paleta (`QuestExport/`): baja por pieza, horneado, huesos por pieza y armado/desarmado.

## Vistas (`renders/v1/mando_v2_<n>_*.png`)
1. vista del usuario
2. tres cuartos
3. perfil
4. frente
5. sin luz: colores planos, la prueba de lectura
6. despiece
7. dibujando: gatillo apretado 14°, luz y perla en terracota
8. atrás
9. detalle de la punta
10. detalle del gatillo (de frente): el anillo del cuello pasa por debajo del hueco
- `mando_v2_gatillo_apretar.mp4` (`MV_PRESS=66`, 30 fps, dos vueltas):
  - el gatillo entra 14° sobre su bisagra en 0,2 s (easeOut cúbico), se sostiene 0,8 s y vuelve en 0,25 s;
  - la perla crece 14 % y su luz sube (el pincel "carga").
  - En Unreal es el hueso del gatillo (o `SetTrigger` en `BP_QuestCtrl_SC`), más el parámetro de la perla.
- `mando_v2_blanco_{1,2,5}_*.png`: la comparación en tonos blancos con divisiones más oscuras (#4A4744), sin luz en la tapa.

## Armado (`mv_anim.py`, compartido por la vista previa y la exportación)
- Mismo lenguaje que el sensor v4: cada pieza nace (escala con `back` 1,25), llega desde afuera (`back` 0,55) girando (`back` 0,9) y encaja.
- Orden: pie 0–0,50 → cáscara de atrás 0,08–0,62 → de adelante 0,14–0,68 → cuello 0,28–0,82 → tapa 0,42–0,98 (baja girando −70°) → gatillo 0,66–1,14 (gira 60° sobre la bisagra) → emisor 1,00–1,18.
- La perla nace en el emisor y viaja a su lugar (1,08–1,50); la luz se enciende entre 1,10 y 1,45.
- Desarmado = armado al revés en 1,2 s.
- Vista previa: `MV_ASSEMBLY=1` → `renders/v2/mando_v2_armado_desarmado.mp4`.

## ✅ LISTO PARA IMPORTAR (2026-11-22): `VR_Test/Saved/ClaudeScripts/ParaImportar/MandoV2/`
**Todo lo que necesita el Director está en el `LEEME.md` de esa carpeta.** Fuente: `gen_mando_v2.py` con `MV_EXPORT=1` → `export_mando2.py`. Verificación: `QuestExport/verify_import.py -- mando`.

**Skeletal** — `SK_Mando2_R_SC.fbx` / `_L_` (L = espejo X de malla, reposo y tomas):
- 12.246 tris, 1 material (`M_Mando2_SC`).
- 9 huesos: `root` + 8 piezas.
- 3 tomas: armado 1,5 s, desarmado 1,2 s y **gatillo 0,2 s** (0 → 14°, lineal: tiempo = valor × 0,2 s).

**Estáticos**, mismo marco que `SM_QuestCtrl_*`, para usarlos directo en `BP_QuestCtrl_SC`:
- `SM_Mando2_Cuerpo_{R,L}_SC`;
- `SM_Mando2_Gatillo_{R,L}_SC`, con origen en la bisagra; pivote y eje idénticos a `HingePivotR` / `HingeAxisR`;
- `SM_Mando2Perla_SC`, con eje +X, para colgarla de `SM_Tip`.

**Texturas** — `T_Mando2_BC/N/M` de 2048: M.r = perla (se tiñe del pincel), M.g = luz, M.b = gatillo.

**Medida:** 6,7 × 10,7 × 8,2 cm sin la perla.

### 🔴 Trampas de la exportación (pagadas)
1. **Tapar el borde abierto de una pieza ya cortada falla si el borde no es plano.**
   - `holes_fill` proyecta con la normal promedio; la tapa asomaba por fuera, el horneado la tomaba y quedaban una "hoja negra" en el mango y un parche gris en el cuello.
   - El cuello se afina hasta cero atrás: su borde de arriba y el de abajo forman UN solo lazo no plano.
   - **Arreglo**:
     - las bajas del cuerpo se cortan del **cuerpo cerrado y liso** (la jaula + subdivisión 2, diezmado a 8.400), **plano por plano**, y cada corte se tapa en su plano (como `cut_piece` del sensor v4);
     - los altos para hornear quedan **abiertos**, solo la superficie de afuera;
     - las tapas se pintan después del horneado: Gap en BC, (0,5; 0,5; 1) en N y 0 en M.
2. **Las tapas de corte ocupaban casi la mitad del atlas.** Se achican al 15 % en el UV y se reempaqueta (`pack_islands`, scale), así lo visible gana resolución.
3. **Exportador FBX con "All Actions"**: toma TODAS las acciones cuyos canales encajan con los huesos. Con R y L de huesos iguales, hay que **borrar las tomas R antes de exportar la L**, y re-crearlas después para el `.blend`.
4. **Al unir objetos sin materiales se pierde `material_index`**: las tapas se reconocen solo por ser caras planas (`smooth` False).
5. **Una mancha se busca por capas**, no por hipótesis:
   - color, rasterizando las UV para separar lo cubierto del fondo del atlas;
   - después normal;
   - después geometría.
   La prueba A/B con y sin normal map dijo en un render que era el color.
