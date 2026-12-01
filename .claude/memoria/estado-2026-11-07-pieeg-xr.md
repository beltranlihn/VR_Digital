---
name: estado-2026-11-07-pieeg-xr
description: "PiEEG XR (máscara EEG para Quest de Ildar Rakhmatulin) llegó el 2026-11-07; chat dedicado a hacerlo funcionar primero, integrar en Soul Charger después; guía en docs/PIEEG-XR-ARRANQUE.md; aún sin probar con el sensor"
metadata:
  node_type: memory
  type: project
  originSessionId: 8c537e4f-24db-40f3-80fc-e9d29b0be118
  modified: 2026-11-07T22:01:13.021Z
---

El 2026-11-07 llegó el **prototipo hecho a mano del PiEEG XR**: máscara con 8 canales frontales y de sien, más una caja BLE `PiEEG XR`. Lo mandó Ildar, que pide resolver todo por Discord.

Beltrán abrió un chat solo para esto. El orden es: **1) que funcione, ver y medir la señal, explorar qué se extrae; 2) recién después, integrarlo en Soul Charger.**

Lo investigado está en `docs/PIEEG-XR-ARRANQUE.md`:
- tres caminos: Cloud en el navegador, BodyPress en el Quest y pieeg-server en Python;
- el protocolo BLE;
- la checklist de señal;
- las preguntas para Ildar.

**Comprobado el 2026-11-07 (noche):**
- La caja **enciende enchufada al USB del PC**. Desde el Quest con USB-C a USB-C no encendió.
- Se anuncia como **`PiEEG_XR`** (guion bajo), en `00:80:E1:26:6F:C3`.
- `tools/pieeg/sonda_pieeg.py` (con bleak, en `$HOME\pieeg-venv`) conecta desde Windows y recibe paquetes de 120 bytes = 5 muestras, a 247 muestras/s. El protocolo es el documentado.
- Falta: la señal con la máscara puesta (con batería, NUNCA enchufada al PC).

**Después (11-07, misma noche):**
- **Funciona puesto**, alimentado desde el Quest con un adaptador o hub USB-C → USB-A. El C-C directo no da energía.
- Hay 15 s grabados: Ch5 y Ch7 limpios; Ch2, Ch4 y Ch6 con el contacto flojo.
- Beltrán dice que es **muy incómodo**: la máscara es para Quest 3S y él tiene Quest 3, y el cable es enorme. Queda pendiente hacerlo amigable.
- `tools/pieeg/analizar_pieeg.py` dibuja un PNG de cada CSV.
- PiEEG Server 0.52.0 quedó instalado en el venv.
- El mapa de datos y herramientas está en `docs/PIEEG-XR-DATOS.md`. Conclusión: lo fuerte del sensor son los parpadeos, la mirada por EOG y la tensión facial. La "calma" EEG pura es débil (sin occipital) y `useFocus` mide músculo.

**¿Armar uno propio? (11-07):**
- La caja es casi seguro una placa **IronBCI**: US$299 el kit según PiEEG, US$420 en Elecrow.
- PiEEG publica el software y el protocolo (MIT), no los planos de la placa ni el código del firmware.
- Camino propuesto: placa IronBCI + máscara propia para Quest 3 hecha en Blender + nuestro software, conversándolo con Ildar.
- Detalle en `docs/PIEEG-XR-DATOS.md` §5.

**Riesgos abiertos:**
- pieeg-server con BLE en Windows no está confirmado (el README dice que solo `--mock`). La salida es un script propio con bleak.
- La alimentación del prototipo: Ildar recomienda sacarla del Quest con un cable USB solo de carga.
- Solo admite una conexión BLE a la vez.

**Why:** que la próxima sesión arranque desde la guía y no vuelva a investigar.

**How to apply:**
- Preguntar qué camino ya probó Beltrán y qué vio.
- Lo siguiente natural es armar el venv, probar pieeg-server en Windows y, si falla, escribir el lector bleak.
- La integración con [[BP_BioHub]] (OSC UDP 10000) va después, sin apuro.

Relacionado: [[mind-sin-sensor-tres-caminos]].
