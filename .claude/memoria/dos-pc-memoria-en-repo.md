---
name: dos-pc-memoria-en-repo
description: Since 2026-12-01 Beltrán works on ONE PC (D:\Studio\02_Proyectos\06_VR Development); the old Desktop PC is retired. Memory still backed up in .claude/memoria/ by /commit
metadata:
  node_type: memory
  type: project
  originSessionId: 92aa61b3-5b1f-4aa8-ad92-8dc4980e6ef5
  modified: 2026-12-01T15:32:59.398Z
---

On 2026-12-01 Beltrán moved to a new PC. The same day he decided the old PC goes away: everything lives on the new one, "en el nuevo orden que tengo en esta compu".
- Clone: `D:\Studio\02_Proyectos\06_VR Development\VR Unreal` (branch `core/esqueleto`). Unreal opens `VR Unreal\VR_Test\VR_Test.uproject`.
- Beltrán opens Claude in `06_VR Development` (the folder ABOVE the repo) and does not want to change that. That folder has its own `CLAUDE.md` (imports the repo's), `.mcp.json` (unreal MCP), `.claude\launch.json` (labs with absolute paths), and two junctions: `.claude\skills` → repo skills, and this memory folder → the repo-key memory folder. Run git and `python tools/...` from `VR Unreal`.
- `06_VR Development\VR_Test` (no .git) is the manual copy from the old PC: backup only, never work there.
- All hard-coded `C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal` paths (scripts pasted into execute_tool_script, bp_fuentes, ClaudeScripts originals, skill scripts) were replaced by the new path on 12-01.
- Still pending from the old PC, coming on a hard drive: `Packagings\`, `.secrets\` (ElevenLabs), the original `.blend` files (`Soul Charger VR\`), and maybe the Michroma font / Immersive Studio Pro (VEATION) folders.
- `sincronizar_memoria.py` still works (syncs both ways, newest wins, never deletes); `/commit` runs it before `git add`.

**Why:** the old PC disappears; this PC is the only workplace.
**How to apply:**
- Any new path in a script uses `D:\Studio\02_Proyectos\06_VR Development\VR Unreal` (or computes the root from `__file__` when it runs outside the MCP).
- `/commit` still backs up the memory. If I delete or rename a memory, also delete it from `.claude/memoria/`, or the sync brings it back.
- Guide for a future PC move: `docs/PC-NUEVO.md`.
