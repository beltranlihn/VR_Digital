---
name: hall-lab-versiones
description: "Hall redesign (23-11) in web/hall-lab — 4 versions A Plates / B Bowl skyspace / C Layers / D Rings of light, white and cool, with the base and the new portal; waiting for Beltrán to choose"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-24T13:42:20.815Z
---

Hall redesign in `web/hall-lab/` (served by alma-lab, `http://localhost:8769/web/hall-lab/`), started 2026-11-23 after Beltrán said the old Hall "quedó feo, muy amarillo".

His brief: white and cool room; the oculus with a light beam stays; joint lines like the objects (rings + meridians, the original Hall's plate system), leaving the door free; the base is a separate object that appears and leaves; the portal (from `web/portal-lab`, Ø 2.5 m, concave bowl, fade to white) assembles by pieces at the end.

Four versions, each with its own stored values (`hallLab.v5`), switchable in the top bar:
- **A Plates:** the original plate system.
- **B Bowl:** a seamless skyspace dome with a bench all around.
- **C Layers:** white bands with pale-blue set-in reveals, terraced ceiling and floor.
- **D Rings of light:** a lower room with luminous rings in the ceiling and a slot of light on the wall.

Comparison sheet: `web/hall-lab/shots/hall_versiones.jpg`.

**23-11, later: Beltrán chose B (Bowl).** He asked for a plate system on the surroundings and the floor, like the first Hall (Sept 29, `blender-3d/assets/hall-portal.md`: rings + 5 meridians + 5 stage tiles with rounded corners). He said: "no tiene que ser exactamente igual, pero es una refe buena".
- Built as `plateMode`: rounded plates per band between rings — a center disc, 5 around it (one per stage), then ×2 as they widen (10 on the floor, 20 low on the dome, 10 near the oculus).
- The gap between plates shows the pale-blue set-in color; the plate edge is a fine line; the band around the door stays free.
- Sheet: `shots/hall_B_placas.jpg`.
- **His values (read from his Chrome, `hallLab.v7`), now the B defaults:** 3 plates around the center, plateW 4.7 m, gap 0.5 cm, corners 0 — big plain plates, hairline joints.
- **Ambience added (all versions):** dust motes (2200 in the room, 900 in the beam; 1 cm; they rise, drift, are born and die, catch the light in the beam ×3; close ones out of focus) plus a haze with distance. In Unreal this would be Niagara (the old Hall had `NS_HallDust_SC`, ×2: room + beam).

**23-11, later: the entrance outside redone** (`web/hall-lab/entrance.js`), from the Hall2 "switch" pill.
- **The pill:** in layered stone — white face, rounded edge, side joint, pale-blue back set in; 6 pieces in the door ring; one plain body.
- **The title:** "SOUL CHARGER / CENTER" in Microgramma (user-installed font), gray ink.
- **The door:** the frosted leaf in a 30 cm throat, sliding right behind the face.
- **The building:** black and invisible (the room's back faces + grazing edges painted with the background).
- **The ground:** the color of the void, with a pool of light from the door.
- Views Outside / Entrance / Entrance 3/4 / Threshold, plus the Arrive button.
- Photos were sent to his phone (`shots/entrada_*.jpg`).

**24-11 00:00: packaged** — `ParaImportar/Hall3` (7 static meshes) and `ParaImportar/Portal2` (SK: 8 bones, 2 animations), cm, unlit, color in UVs.
- Tracker: `.claude/skills/blender-3d/assets/hall3.md`.
- The Director asked for it (Beltrán told him) and waits for my message with the folder. Then the **hang** (web/hang-lab, version A) — Beltrán confirmed through the Director that I do it next.

**24-11 ~00:40: the portal became a HOLLOW you go into** — at his request: *"un espacio cóncavo hundido en el fondo… que alcance a entrar"*.
- Half an ellipsoid, 1.35 m deep plus a 12 cm throat.
- In portal-lab: `bowlShape: 'hollow'`.
- Portal2 was re-exported (24.7k tris).

**24-11 morning, in the lab only (NOT yet in the Hall3 package):**
- **Unreal-style fly camera:** W A S D / arrows, Q E down/up, right drag to look, right button + wheel = speed, Shift ×3.
- **Vault fit:** if the vault is set lower than the door needs, `room.js fitApex` raises it (the info line says so). Beltrán's B values had `apex` 3.5 (unclear who set it): the door was cutting a black trench into the ceiling.
- **Entrance ramp: REMOVED for good (24-11).** After five versions he said *"Tampoco me gusta jaja. Mejor quita la rampa por completo"*. The bench runs whole under the door again. Code backups: `scratchpad/bak_panel` (panel), `bak_field`, `bak_sector`. Don't propose a ramp again unless he asks. History:
- (history) **Entrance ramp** (*"en la entrada… podría ser una rampa… orgánico y con bordes según el diseño general de la sala"*).
  - A separate crisp piece was REJECTED: *"está ordinaria, debiera ser parte del mismo modelo, no una pieza extra"*. It also left a black hole at the sill.
  - A soft deformed version was also rejected: *"parece una lengua"*.
  - A crisp sector with clean cuts was also rejected: *"se ve como una geometría puesta encima… cortando duro sin diseño"*.
  - He asked for *"una arquitectura paramétrica… orgánica, como Zaha Hadid"*.
  - **FINAL direction (his hand sketch, 24-11):** *"No me gustó. Tiene demasiadas líneas… tiene que sentirse como un panel, tal como los otros paneles… terminar justo donde parte el panel circular de piso. Enmarcando la línea de llegada a piso"*.
    - A flat inclined plate between two meridians, 2.4 m wide at the bench.
    - From the back of the bench's seat (under the door, at seat height) down to the floor ring at 3.725 (the floor's circular panel).
    - It cuts the bench cleanly (crisp side columns); the bench's ends and the thin side triangles are real faces.
    - Only its own outline joint and the ring at its foot; no other lines.
    - Backups of the previous tries: `scratchpad/bak_sector`, `bak_field`.
  - (superseded) **A parametric field.** The lathe is deformed in y with dense columns.
    - In plan a funnel: 4.6 m wide at its foot, 2 m at the door.
    - The height rises along the radius with eased ends. Across it there is a flat middle of 40% and smootherstep shoulders.
    - The floor rises into it and the bench bends down into it.
  - The shader draws **flow lines** (constant x/halfwidth): they gather into the door and spread out at the foot, dissolving into the floor. The room's joints fade out on the ramp.
- **The void at the sill** came from `radiusAt` skipping piece 0 (the cove's lower half), so the reveal started outside the wall. Fixed.
- **Outside is all black but the entrance:** `throughDoor(p)` in fs_main. Interior pieces (< 30) seen from outside are painted with the background unless the ray passes through the door's opening.
- **Door frame:** a thin ring 7 cm wide, 2.2 cm proud of the wall, with rounded edges and a pale line behind; it sinks into the sill. Params `frameW`/`frameH`.
- **The door frame lands on the step** (*"que llegue hasta el escalón"*):
  - A full ring, offset along the shell (constant width in 3D).
  - I lowered B's door to 1.92 and he rejected it: *"no era necesario bajar el acceso. Ahí es donde se enredó todo"*. It is back at 2.10. By "el escalón" he only meant that the frame should not be cut at the bottom.
  - Lesson: don't move a part he didn't ask about to satisfy a reading of his words.
  - Side fix that stays: the door's discard also cuts piece 0 (the cove's lower half) above the floor.
  - The door ring joint never runs down the bench's front (`room3.x` = seat height).
- **The bench's step is a canto** (*"haría la esquina con bevel, y agregaría una línea… que se sienta que es un canto"*):
  - The seat's front edge is a quarter-round bevel of 3.5 cm, one smooth strip from the face into the seat.
  - A fine joint line runs on the seat 3 cm in from it (`room3.y` = its s).
  - Params `benchBevel`, `benchLine`.
- **Free placement:** Alma up to 4 m; portal `pX`/`pDist`/`pY`/`pYaw` (the walk follows its axis); platform `scanX`/`scanD`/`scanY`/`scanYaw`/`scanTilt`.
- **WebXR works in the Quest's own browser.** PC Chrome + Link hung at `requestSession`, maybe because the Unreal editor holds OpenXR.
  - Route that works: Quest by USB, `adb reverse tcp:8769 tcp:8769`, then `am start -a VIEW -d http://localhost:8769/web/hall-lab/ com.oculus.browser`.
  - I closed Link with `am force-stop com.oculus.xrstreamingclient` (he asked).
  - Quest Browser 150 has WebGPU; the resolution drops to ≤0.55 on Quest.
- **Only the Bowl now (24-11):** version buttons and the C/D/A-only knobs are gone; `store.ver` is forced to 'B'.
- **Your eyes knob (`eyeH`, 1.2):** the seat/up views use it. In VR the eyes are put at that height whatever the posture (`XR.headY0` is measured on the first frame).
- **24-11: his Chrome values = B defaults** (identical to his preset "NewTest"): `VERSION_DEFAULTS.B` in schema.js holds all of them.
  - Notable: roomR 6.7, cove 0.56, bench 0.19 × 0.49, doorR 1.45, doorY 1.8, eyes 1.8 (standing), Alma 1.24 m at 1.8, portal 0.75 m from the center at 1.8, scan at 1.38, xrScale 1.2.
- **24-11 later: his values in the Quest's browser are the B defaults:** roomR 9.35, wallTop 3.6, rimH 0.35, cove 0.65, eyes 1.57, spawn 5.39, Alma 1.5 m, scan at 1.13, portal hidden.
  - How to read them: `?dump` makes the page send its saved B values to the server log in numbered `/__log?dump i/n` pieces.
  - In the Quest (or with `?log`) the page logs `start`/`ready`/errors/fps as `/__log?...`. Read it in `scratchpad/serve8769.log`.
  - `?fresh` drops the saved values. It and `?dump` are stripped from the URL at once (a reload never wipes his changes).
  - Lesson: when a knob is removed, its render reads need fallbacks; a fresh device (no saved values) went black on `P.cGlowLine`.
- **24-11 14:41: PACKAGED Hall4 + Portal3** (*"Deja todo listo para que el director pueda cargar…"*). The Director (local_2d4471f3, ListAgents "Director [3125bc]") was notified.
  - `ParaImportar/Hall4`: Sala 60k with frame and canto line, Exterior, Entrada, SueloLuz, Hoja, Haz, plus `SK_Hall4_Base_SC` (root/anillo/plato; Bucle 24 s + Aparece/Desaparece 1.4 s).
  - `ParaImportar/Portal3`: grows from its center; bones at the center.
  - Tracker: `blender-3d/assets/hall4.md`.
- **Portal values → defaults (24-11):** pDist 2.1, frame width 0.095 m, thickness 0.22 m.
- **The portal's assembly grows from its center** (*"más elegante, partiendo desde el centro hasta crecer y formarse"*):
  - The ring scales out of a point (back 1.1) and turns open like an iris (0.55 rad).
  - Its pieces breathe 3 cm apart while growing and close at the end; each starts 6%·k/N later.
  - The bowl grows from the same center 10% later and deepens at the end. Its depth never goes below 0.3: when flat, bowl and shell z-fought in a starburst.
- **New knobs:**
  - `seatZ` (the spawn, from the center toward the door; VR starts there).
  - The head marker is a gizmo object (Y = eye height, Z = spawn).
  - `pFrameW`/`pFrameT` drive the portal's frame (PP.width; depthBack with depthFront keeping its share) in `rebuildPortal`.
- **Gizmo** (`GZ` in main.js), for Alma, the hand sensor and the portal:
  - Click to select. Drag the body to slide it on the floor; drag an arrow (X red, Y green, Z blue) to move along that axis; the amber ring turns the sensor and the portal. Esc lets go.
  - It is a 2D overlay canvas; the values are written to the panel's params (Alma got `almaX`/`almaZ`).
- **WebXR "Enter VR"** (dock card "Headset"). Each eye is rendered with WebGPU (`render(xv)`) into a canvas; WebGL `texImage2D(canvas)` passes it to the XRWebGLLayer.
  - You stand at the lab camera's xz, facing its heading.
  - Controls: left stick walks, right stick snap-turns 30°, `xrScale`.
  - `isSessionSupported` said yes on his PC, but it is NOT tested with a headset yet.
  - 1st try (24-11): *"There is already an active, immersive XRSession"*. An earlier setup had failed after `requestSession` and left an orphan session.
  - Now any failure ends the session and shows why (`xrFail`, plus `[XR]`/`[GPU]` logs in the console). A busy session tells him to reload (F5).
- **Everything in the room** (group "In the room"; he asked to see the space with everything):
  - Alma over the base: a sphere with her skin waves and the matte model, from his preset of 21-11.
  - The hand-scan platform 45 cm in front of the seat, at 0.78 m, tilted 18.5°. Its mesh comes from the FBX (`tools/scan_to_bin.py` → `scan.bin` + `scan_hands.png`, material at rest).
  - The portal, assembled.
- **Dotted silhouettes inside** came from the black back-face trick; inside now only below −0.3. The door reveal starts 4 mm behind the wall.
- **Base v2 "Layers"** (*"que morphe o rote con una animación bakeada elegante… de la onda de los diseños"*), in `web/hall-lab/base.js`:
  - A disc with a rounded edge and a set-in foot.
  - Its top is a ring cut in 8 pieces by turning joints, around a pale nest.
  - A lens-plate floats tilted 5° in the nest.
  - Loop of 48 s: the tilt goes around once (no spin), the ring turns back one piece, the plate breathes 6 times (≤5 mm).
  - Group "The base"; "Classic" keeps the old base.bin.

**Why:** the Hall must dialogue with the approved objects ([[direccion-de-arte-objetos-2026-11-21]], [[hud3-reconstruccion]]); the refs are in `C:\Users\beltr\Desktop\Ref`.

**How to apply:**
- Wait for his choice, then refine only that version.
- The beam only reads where the room is dimmer (white on white disappears).
- When the portal is loaded in the hall, triangles spanning two moving groups are re-split in `main.js rebuildPortal`.
- No Blender or Unreal package until he asks for it.
