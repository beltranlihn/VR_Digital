---
name: dos-pc-memoria-en-repo
description: Since 2026-12-01 Beltrán works on two PCs; the memory travels in .claude/memoria/ (synced by /commit and by tools/pc_nuevo/sincronizar_memoria.py)
metadata:
  type: project
---

On 2026-12-01 Beltrán moved to a new PC and wants to keep working on both, with everything kept up to date.
- The repo was brought up to date (commit `a91bb30`): everything since 11-14 plus the labs in `web/`. The numpy caches in `tools/**/out/` are in `.gitignore`.
- The memory is copied to `.claude/memoria/` with `tools/pc_nuevo/sincronizar_memoria.py`:
  - it syncs in both directions and the newest file wins;
  - it never deletes;
  - it computes the local folder from the repo path, so it works with any Windows user.
- `/commit` runs it before `git add`.
- The full guide is `docs/PC-NUEVO.md`: what goes by git, what goes on the hard drive (`Saved/ClaudeScripts`, `Packagings`, `.secrets`, the original `.blend` files), installation, MCPs and the first message for the new Claude.

**Why:** "Quiero que el otro claude tenga todo listo para comenzar".
**How to apply:**
- When starting on a PC, with Unreal closed: `git pull` + sync the memory.
- When finishing: `/commit`.
- If I delete or rename a memory, also delete it from `.claude/memoria/`. The sync doesn't delete, so otherwise it comes back.
- Never the same `.uasset` on both PCs.
