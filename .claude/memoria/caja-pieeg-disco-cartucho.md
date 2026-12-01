---
name: caja-pieeg-disco-cartucho
description: "Caja propia de la placa PiEEG para GITEX (11-24): diseño Fable 'disco con cartucho' en EEG Alma Center/hardware/pieeg-box (DISENO.md + spec.json SDF) + lab WebGPU en lab/ (puerto 8769); falta que Beltrán la mire y medir la placa"
metadata:
  node_type: memory
  type: project
  originSessionId: 8c537e4f-24db-40f3-80fc-e9d29b0be118
  modified: 2026-11-24T16:47:12.145Z
---

El 2026-11-24 Beltrán pidió rehacer la caja de la placa PiEEG (la del prototipo es una lata gris Ø80 × 40 con rosca, fea, sin clip para su strap halo). Decidido: máscara = funda de silicona comprada; caja nueva propia. Datos suyos: interior Ø75 × 30, brazo del strap 35 × 4 mm, power bank Intenso XS5000 (90 × 63 × 12,6 mm) fuera de la caja entre caja y clip, estética blanca lisa como el puck de PiEEG XR.

- **Diseño (Fable 5.2, esfuerzo alto):** `EEG Alma Center/hardware/pieeg-box/DISENO.md` + `spec.json` (21 piezas como SDF, explode, params). Disco blanco Ø80 (cuenco + tapa de bayoneta 4 lugs / 25° con retén) sobre zócalo negro que guarda el power bank como cartucho (asoma 24 mm atrás) + clip de gancho con lengüeta. 107 × 80 × 53,8 mm, ~242 g. Scripts que generan el JSON en `tools/`.
- **Lab:** `pieeg-box/lab/` (WebGPU, compila spec.json a WGSL). Se abre con el servidor `alma-lab` ya corriendo en 8769: `http://localhost:8769/EEG%20Alma%20Center/hardware/pieeg-box/lab/`. Ojo: `preview_start alma-lab` en otro puerto se queda "starting" porque `serve_nocache.py` recibe el 8769 fijo.
- **v0.2 (11-24 tarde, vigente):** reutiliza el PG7 (negro nuevo, ≥9 mm de rosca) al frente y el USB-C roscado del prototipo atrás (agujero 14, tuercas 5 mm, roscas PG7 9 / USB 12). Tuercas cautivas en repisa, asientos planos Ø22-24, inner_h 33,5, espesor 57,3, ~260 g. v0.1 en spec_v01.json/DISENO_v01.md. Video de armado: botón en el lab o `__lab.recordAssembly` con `frame_sink.py` (POST a ffmpeg, puerto 8791).
- **v1.1 "integrada" (11-29, vigente):** `hardware/pieeg-box-v11/gen_v11.py` (yo, sin Fable): cuerpo único = cuenco + túnel del power bank (cartucho, asoma atrás) + túneles de velcro; tapa con 3 M2,5. 2 piezas, STL en `stl/`. Ver en el lab con `?spec=../../pieeg-box-v11/spec.json`. Beltrán quiere el power bank ENCAJADO en la caja (rechazó llevarlo suelto atrás) y pocas piezas. Revisión independiente previa en pieeg-box/REVISION.md. Falta: Ø real de la placa.
- **v2.0 "puck" (11-29 noche, la que pidió tras ver el render de PiEEG):** `hardware/pieeg-box-v20/gen_v20.py`: Ø64 × 33, LiPo 500 mAh + Adafruit PowerBoost 500C dentro, interruptor SS12D00, hilos SOLDADOS (aceptó soldar), carcasa lisa + tapa trasera con velcro y 2 M2,5 por detrás. Supuestos sin medir: placa Ø56, componente más alto 9 mm. Lab `?spec=../../pieeg-box-v20/spec.json`.
- **v3 "mínima" (11-29, VIGENTE, decisión de Beltrán):** SIN soldar; power bank colgado con velcro al OTRO lado del strap + cable USB-A->USB-C pegado al strap. `hardware/pieeg-box-v30/gen_v30.py`: canto rodado 88,5 × 62 × 40, envolvente placa+conectores MEDIDA por él 70 × 50 × 30 (70 = lado de los cables), USB-C del prototipo atrás, boquilla impresa adelante (sin PG7), tapa trasera con velcro y 4 M2,5. STL en `stl/`. v1.1 y v2.0 (puck con LiPo, soldar) descartadas por enredadas.
- **v3.1 "gota" (11-29, VIGENTE):** placa REDONDA Ø50 (foto de Beltrán); los Dupont asoman ~17 mm por el borde E1–E8/Bias/Ref (sus "70" = 50 + conectores); alto 30 con hilos doblados. `hardware/pieeg-box-v31/gen_v31.py`: gota (círculo + nariz con los conectores; cable sale por la punta), 76 × 57 × 40, USB-C atrás en faceta, 3 M2,5 por detrás, velcro. Primitiva `drop` (unión suave EN PLANTA; la smooth_union 3D de cilindros hinchaba las caras 2,5 mm). Reemplaza a v3.
- **v3.2 (11-30, VIGENTE):** `hardware/pieeg-box-v32/gen_v32.py`: huevo CONVEXO (cápsula desigual; la gota con fusión suave quedaba con cintura de maní y "rara"), 81 × 62 × 41; PG7 CON TUERCA en cara plana de la punta (el cable también es con tuerca), USB-C atrás; agujeros redondos (la gota de 45° no le gustó); SIN TORNILLOS: 4 pares de imanes Ø5 × 2; holgura de prototipo 2,5–4 mm (pidió no ajustar como si fuera perfecto).
- Repo oficial PiEEG: la caja oficial no tiene 3D publicado; se monta apretando sus pestañas en la bisagra del strap.

**Why:** GITEX Dubái (3–12 dic) es la vitrina para vender; el sensor tiene que verse profesional.
**How to apply:** iterar sobre spec.json (o pedir cambios a Fable) y recargar el lab; antes de STL, medir placa, power bank y posición en el brazo con auriculares. Relacionado: [[mascara-eeg-quest3]], [[estado-2026-11-07-pieeg-xr]].
