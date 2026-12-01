---
name: captura-marketing-unreal
description: How to capture photos and video FROM UNREAL with the screen locked (BP_MarketingCam_SC + HighResShot); NEVER StartMovieCapture (it breaks the PIE gamma until a restart). The marketing material only comes from Unreal.
metadata:
  node_type: memory
  type: feedback
  originSessionId: de0f035b-a9ce-4b9b-8f21-0e01555624fa
  modified: 2026-11-25T05:38:33.745Z
---

**Beltrán's request (2026-11-25):** a folder on the Desktop, `Soul Charger - Material de comunicación`, with ~10 photos and 2–3 videos of 30 s per stage.
**The marketing material ONLY comes from Unreal, never from the web labs** (he said so after I filled it with charge-lab/hang-lab).

**How to capture (works even with the screen locked, where gdigrab/CopyFromScreen fail):**
- `BP_MarketingCam_SC` (`/Game/SoulCharger/ObraV7/Blueprints/Lab`), placed in the level without saving it:
  - takes the view (SetViewTarget) and runs `CmdA` at BeginPlay;
  - Mode 1 = stills: the array `Shots` (location/rotation/scale), `Gap` and `ShotCmd` (`HighResShot 3840x2160`);
  - Mode 3 = video (`VideoStep3`): freezes time (dilation 0.0001) and advances one exact frame per shot (`AdvDil` 4 + fixed 120 fps = 1/30 s);
    lerp of `MoveOffset`/`MoveYaw`/`MovePitch` over `VidDur`. ~10 min per 900 frames. (Mode 2, one shot per tick, came out time-lapsed.)
  - `bPawnView` true = doesn't take the view (records what the pawn sees, e.g. the arrival at the Hall).
  For video, set `/Engine/Transient.UnrealEdEngine_0.bUseFixedFrameRate`=true, 120 (and back to false afterwards).
- Don't collect until there are 900 PNGs (an early collection left 51 behind). Empty `Saved/Screenshots/WindowsEditor` before each take.
- The pawn's black headset shows up in shots looking back at the seat: after StartPIE, `bVisible` false on
  `UEDPIE_0_<level>...:PersistentLevel.BP_VRPawn_SC_C_0.HeadMountedDisplayMesh` (and HandLeft/Right).
- In `Test_V7Objetos` the gallery objects are placed by `BP_ObjetosLab_SC` on `TargetPoint_0/1/2/6-10` (side −Y): move them away without saving.
- 2026-11-25: folder done (Hall, Entering, Recognizing, Loving, Attracting with Hang2, Surrounding); 07 empty (only in labs).
- PIE floating at 1920x1080 (`LevelEditorPlaySettings` NewWindow*). Files land in `Saved/Screenshots/WindowsEditor`; `scratchpad/mk_collect.py` moves them and builds the mp4.

**Why:** 🔴 `StartMovieCapture` (the engine's movie capture) left PIE rendering WITHOUT gamma (3× darker) until Unreal was restarted. While trying to close it, the editor got stuck on an invisible save dialog (screen locked), and it had to be killed with Beltrán's authorization.
**How to apply:** don't touch StartMovieCapture. If PIE comes out dark while the editor viewport looks fine, it's that: restart Unreal (move `Saved/Autosaves/PackageRestoreData.json` aside if it lists packages).
