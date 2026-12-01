# TK-44 · MEC · importar la plataforma de escaneo de manos y verla en Test_V7Objetos (Beltrán)

## Pedido
Importar el paquete `ParaImportar/PlataformaEscaneo/` (`SK_ScanPlat_SC` con 7 huesos, 37 morphs `plano_*` y 2 tomas; `SM_ScanPlat_SC`; `SM_ScanPlatAros_SC`; `T_ScanPlat_Manos`) en `ObraV7/Modelos/PlataformaEscaneo/`, renombrar las tomas a `A_ScanPlat_Armado_SC`/`A_ScanPlat_Desarmado_SC` y verla en `Test_V7Objetos` con un BP mínimo de visor (`BP_ScanPlatVisor_SC`): delante del usuario sentado y a la altura de las manos, inclinada 18,5° hacia la persona (el borde de atrás sube), en bucle (armado 0,9 s → 3 s quieta → desarmado 0,72 s → 1 s), con `ManosDibujadas` y `LuzEncendida` subiendo de 0 a 1 durante el armado. Sin interacción.

## Paso 1 · unidades (02:40) → BLOQUEADO
- Medido fuera del editor con `src/mec/fbx_shapes.py`: **los 3 FBX están en METROS** (UnitScaleFactor 100; coordenada máxima 0,29 = 29 cm de medio ancho escrito en metros; morph `plano_00` con deltas de hasta 0,27 m). Es el mismo caso que TK-02. En TK-02b se resolvió con la copia en cm de ART (`import_cm/`); las variantes de la paleta (en cm) importaron bien.
- **Pedido a ART (por el director):** la copia en cm del paquete en `ObraV7/import_cm/PlataformaEscaneo/` (con `fbx_unidad.py`, como los otros). Alternativa, que hay que probar: importar desde metros con `ImportUniformScale` = 100 en los defaults del FBX, con el riesgo de que las traslaciones de las tomas no escalen igual.

## Paso 3 · Full Precision UVs (a mano, el director)
`SK_ScanPlat_SC` (Build Settings del **LOD 0** → Use Full Precision UVs ✓), `SM_ScanPlat_SC` y `SM_ScanPlatAros_SC` (Build Settings → Use Full Precision UVs ✓). La textura no lo necesita.
