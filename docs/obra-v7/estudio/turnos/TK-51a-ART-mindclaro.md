# TK-51a · ART · importar MindClaro (turno 02:06-02:20)

- Origen: las copias EN CM de ART (`ObraV7/import_cm/MindClaro/{Claro,Ameba}/`, de las 00:43-00:44, más nuevas que las de ParaImportar). Los FBX originales venían en metros.
- Un `execute_tool_script` por asset (< 60 s, idempotentes, PIE comprobado: False). Sin lightmap UV, Import Normals, sin colisión (`bAutoGenerateCollision` ✗ + `remove_collisions`). Valores por defecto del FBX restaurados y leídos de vuelta. Guardado SOLO cada asset nuevo por su ruta. Sin materiales (son de MAT, TK-51c).
- Margen de bounds en el asset (Positive/NegativeBoundsExtension): 30 cm en las 7 del claro (oleaje) y 50 cm en la ameba y las motas (brazos ±75 cm). El LEEME pide además Bounds Scale 1,2 / 3 en el componente: queda para quien coloca.
- `/Game/SoulCharger/ObraV7/Modelos/MindClaro/`: 9 SM, sin duplicados. Medidas reales (bounds − margen), en cm de UE, contra el LEEME:

| SM | X | Y | Z | Tris | LEEME |
|---|---|---|---|---|---|
| Near | −32…1045 | −827…934 | −524…815 | 66.881 | ✓ |
| NearBack | −878…187 | −663…844 | −662…754 | 25.657 | ✓ |
| Floor | −2089…4828 | −1467…1111 | −1568…−157 | 34.937 | ✓ |
| Mid | 640…2137 | −1252…1231 | −736…927 | 33.852 | ✓ |
| Drops | 813…3156 | −1099…1721 | −1711…1162 | 16.442 | ✓ |
| Far | 1087…6701 | −3519…3853 | −3841…3978 | 21.205 | ✓ |
| Shell | −4130…2682 | −4690…4235 | −4761…4188 | 28.184 | ✓ |
| Ameba | −30…30 | −30…30 | −30…30 | 54.816 | bola de 60 cm ✓ (29.126 vértices en UE; 27.544 en el FBX: UE parte vértices en las costuras) |
| AmebaMotes | −30…30 | −31…31 | −31…31 | 4.000 (2.000 quads) | ✓ |

- Nivel abierto Test_V7Objetos: no se cambió ni se tocaron sus actores. PIE no arrancado. Full Precision UVs: para QA.
