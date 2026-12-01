---
name: commit
description: Commitear y pushear el proyecto Soul Charger a GitHub. Usar cuando el usuario quiera guardar una versión / respaldar / commitear / pushear (p.ej. "/commit", "guardá una versión", "subí esto").
---

# Commit Soul Charger → GitHub (mínimo de tokens)

Repo privado `beltranlihn/VR_DigitalSanctuary` (`origin`), rama de trabajo **`core/esqueleto`** (la actual; no `main`).
Root: la raíz del repo (`git rev-parse --show-toplevel`; en el PC de Beltrán, `D:\Studio\02_Proyectos\06_VR Development\VR Unreal`).
Desde 2026-12-01 Beltrán trabaja en **un solo PC** (el del Escritorio se retiró). La memoria igual se respalda en `.claude/memoria/` con este commit.

**Ejecutá directo, sin explorar estado. No corras `git status`/`log`/`diff` salvo que algo falle.**

## Pasos
1. **Guardar en Unreal primero** (git ve el `.uasset` en disco, no lo sin-guardar):
   - Si el MCP `unreal` está conectado → `call_tool(editor_toolset.toolsets.asset.AssetTools, save_assets, {"asset_paths": []})`.
     ⚠ Re-guarda también BPs de plugin "sucios" solo por haberlos leído (quedan como M en git sin cambio real): es ruido, no rompe.
   - Si no está conectado → recordá en UNA línea: "hacé Save All en el editor (Ctrl+Shift+S)".
2. **Respaldar las fuentes de los BPs escritos por script** (viven en `VR_Test/Saved/ClaudeScripts`, que git ignora):
   `python tools/unreal/respaldar_fuentes_bp.py` → las espeja en `tools/bp_fuentes/`.
   **Y la memoria de Claude** (vive en `~/.claude/projects/<clave>/memory`, fuera del repo):
   `python tools/pc_nuevo/sincronizar_memoria.py` → la copia a `.claude/memoria/` (gana el archivo más nuevo; nunca borra).
   Así viaja a los otros PC con el push.
3. **Mensaje de commit:** usá el que dé el usuario; si no dio, inferí un hito corto de la sesión (no "cambios varios"). Si no hay contexto, preguntá en una línea.
4. **Un solo comando Bash** (add + commit + push a la rama actual):
   ```bash
   ROOT="$(git rev-parse --show-toplevel)"
   python "$ROOT/tools/unreal/respaldar_fuentes_bp.py" && python "$ROOT/tools/pc_nuevo/sincronizar_memoria.py" && git -C "$ROOT" add -A && git -C "$ROOT" commit -q -m "MENSAJE" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git -C "$ROOT" push -q 2>&1 | tail -5
   ```
   🔴 Lo pesado no va al repo: builds (`Packaging/`, `Recursos/Inner Canvas/APK…`) ya están en `.gitignore`. Si `git add` va a meter
   algo de más de 50 MB que no sea un asset de Content, parar y avisar.
5. Confirmá en 1-2 líneas (que commiteó y subió). Listo.

## Si falla (solo entonces investigá)
- **"nothing to commit, working tree clean"** → no había cambios guardados. ¿Hiciste Save All en Unreal?
- **push rejected / remote ahead** → `git -C "$ROOT" pull --rebase && git -C "$ROOT" push`.
- **pide login/credenciales** → las maneja el usuario (yo no ingreso contraseñas). Normalmente están cacheadas.

## Recordatorios
- `.uasset`/`.umap` son **binarios**: commitear **hitos** (mecánica lista, etapa terminada), no cada micro-cambio.
- Lo regenerable (Binaries/Intermediate/Saved/DDC/Build) ya está en `.gitignore` de la raíz — no tocar.
