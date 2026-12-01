# Hall 3 "Bowl" + Portal 2: `SM_Hall3_*`, `SK_Portal2_SC` (2026-11-23)

**Pedido de Beltrán:** rediseñar el Hall (*"quedó feo… muy amarillo"*) para que dialogue con los objetos nuevos, con el portal adentro (*"Era re feo ese portal"*).
- Elecciones:
  - sala blanca y fría;
  - el portal aparece al final, armándose por piezas;
  - la base como objeto aparte, que aparece y se va;
  - el óculo con su haz;
  - juntas como las de los objetos (anillos + meridianos), dejando libre la puerta.
- De 4 versiones del Hall Lab (A placas · B cuenco · C capas · D anillos de luz) **eligió B**. Le pidió las placas del primer Hall (*"no tiene que ser exactamente igual, pero es una refe buena"*).
- Sus valores, leídos de su Chrome:
  - 3 placas alrededor del centro;
  - placas de ~4,7 m;
  - junta de 0,5 cm;
  - esquinas rectas.
- Después pidió motas de polvo y la **entrada** rehecha (la cápsula "switch" del Hall2 en piedra en capas).
- Cierre: *"Perfecto, deja listo el modelo para incorporar"*.

## Dónde
**Labs:**
- `web/hall-lab/` (`?ver=B`): `room.js` (perfiles de las 4 versiones), `entrance.js`, `shaders.js`, `main.js`, `schema.js`.
- `web/portal-lab/`: la geometría del portal, `body.js`.

**Paquete:** `ParaImportar/Hall3/` y `ParaImportar/Portal2/` (con su LEEME y `piezas.json`). Generador `Hall3/scripts/gen_hall3.py` y prueba `verify_hall3.py`; copia en `tools/bp_fuentes/Hall3/`.

**Cómo se regenera:**
1. En el lab, `__hall.exportPackage()`. Escribe el JSON por el receptor local del puerto 8790.
2. `blender -b --factory-startup -P gen_hall3.py -- <json> web/hall-lab ParaImportar/Hall3 ParaImportar/Portal2`.
3. `verify_hall3.py`: reimporta y renderiza solo con los canales UV y culling de una cara.

## Contrato (igual que HUD3)
- **Unlit.** El color final por vértice va horneado en UV1 (R, G) y UV2 (B, extra), con V guardado como 1 − v.
- **Las juntas son cintas de 1 cm.**
- 🔴 **CENTÍMETROS:**
  - la escena en cm (`scale_length` 0,01) y las coordenadas en cm;
  - el FBX con `UnitScaleFactor` 1.
  - El Director pidió cm: la plataforma y el HUD3 habían llegado en metros.

## Trampas pagadas
- **El boolean EXACT de la puerta le agrega a la malla el UV `UVMap` del cilindro**, y eso corre los canales. Hay que borrarlo después del boolean.
- **Unreal es de una cara:** cada triángulo tiene que mirar a su normal. El generador da vuelta los triángulos contra la normal deseada.
  - Antes, en la prueba con culling, desaparecían la cara de la cápsula, el suelo y medias juntas.
- **La cáscara exterior negra:**
  - Copiar las placas sueltas dejaba rendijas entre bandas, y desde afuera se veía el interior. Hay que hacerla de UNA superficie continua del perfil.
  - Lleva zócalo: bajo el cove del banco no había cáscara y se veía el piso.
- **El portal armado por piezas:**
  - Los triángulos que cruzan entre dos grupos que se mueven se reasignan enteros a un grupo (`main.js rebuildPortal`).
  - La lente de atrás va con el cuenco.
- **En el verificador, la acción del armature importado pisa la posición del objeto:** hay que mover un padre vacío. Es la misma trampa del HUD3.
- **La línea punteada en la cara de la cápsula:** fwidth de una distancia que salta entre piezas. El AA se toma de fwidth de las coordenadas.
- **El haz blanco no se ve en una sala blanca:** hace falta luz más baja (amb 0,32).

## Números
| Pieza | Triángulos |
|---|---|
| Sala | 38.470 |
| Exterior | 13.195 |
| Base | 25.200 |
| Entrada | 17.798 |
| Suelo | 6.962 |
| Hoja | 1.152 |
| Haz | 1.536 |
| Portal | 23.212 |

**Total: ~128 k triángulos.**
- Usuario: (0, 260, 0) cm.
- Portal: (0, −440, 145).
- Puerta: (0, 840, 210).

Estado: 🟢 paquete listo (2026-11-24 00:00). **Al Director, cuando Beltrán lo diga.** El Director ya preguntó y lo espera.
