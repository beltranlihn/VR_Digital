---
name: mascara-eeg-quest3
description: "Máscara EEG propia para Quest 3 (v2, 2026-11-14): sobre escaneo real + plantilla real del asiento (Printables); gen_mask_v2.py headless en EEG Alma Center/hardware/mask-quest3; electrodos de broche en torres TPU, sin conector; falta probar la base impresa"
metadata:
  node_type: memory
  type: project
  originSessionId: 8c537e4f-24db-40f3-80fc-e9d29b0be118
  modified: 2026-11-14T22:00:49.462Z
---

El 2026-11-14 Beltrán pidió una interfaz facial propia para usar la placa PiEEG XR con su Quest 3 (el prototipo prestado es para 3S, incómodo, cables a la vista). La v1 usaba una Quest inventada y Beltrán la rechazó ("tienen cualquier forma"); pidió además algo barato (sin resortes ni conector magnético).

- **v2:** `EEG Alma Center/hardware/mask-quest3/gen_mask_v2.py` + `ref_align.py` + `annotate.py` + README (piezas, costo ~30–50 USD sin placa). Renders en `renders_v2/`. Sin commit.
- **Referencias reales en `ref/`**, bajadas por la API GraphQL de Printables (`getDownloadLink`, sin cuenta; Thingiverse da 403): escaneo Quest 3 (868010, CC BY-SA), plantilla del asiento con pestañas (876696, CC BY-NC-SA → no vender así), interfaz abierta "Sleeker" (618749).
- Alineación: escaneo girado 180° en Z (cara en −Y), centro del asiento a z = 0; plantilla tx→−X, ty→−Z, tz→−Y. Contorno = superelipse ajustada (158 × 89, n = 3): el tubo de la plantilla tiene rieles que rompen los booleanos si se usa crudo.
- Trampas: `to_track_quat('-Z','Z')` es degenerado (vistas giradas) → usar up 'Y'. Booleano EXACT sobre barrido con picos devuelve malla vacía sin error → comparar polígonos y dejar la pieza sin agujeros.

- **v3 barata (vigente):** `gen_mask_v3.py`, renders en `renders_v3/`. Beltrán reclamó "te dije que lo hiciéramos más barato" (la v2 costaba 30–50 USD por electrodos Ag/AgCl, batería y espuma). Cambios: sin batería (USB-C de la Quest), sin funda, botones de presión de acero, burlete adhesivo, caja en el brazo IZQUIERDO (se espeja todo ese lado). Unos 8–10 USD sin placa. Lección: cuando pide barato, recortar desde la primera versión, no solo cambiar el mecanismo.

- **v4 (vía fácil, la que Beltrán propuso):** `gen_mask_v4.py`, renders en `renders_v4/`: interfaz comercial genérica (marco con clips + cojín PU con velcro) con los electrodos de clip, cables grises, caja Ø72 y cable trenzado DEL PROTOTIPO. El broche hembra queda dentro de un agujero del cojín. Beltrán quiere algo profesional y duradero, una sola unidad y sin impresora propia; valora los cables escondidos. Desarmar el prototipo necesita el permiso de Ildar.

**Why:** PiEEG tardará en sacar su producto final; Beltrán quiere un sistema propio, cómodo y barato.
**How to apply:** iterar sobre el script (parámetros arriba). Siguiente paso real: exportar la base a STL e imprimirla para probar el calce. Relacionado: [[eeg-alma-center-plan]], [[estado-2026-11-07-pieeg-xr]].
