# Trabajar Soul Charger desde un PC nuevo

Guía para dejar un PC nuevo listo, y para que el Claude de ese PC arranque con todo: contexto, biblia, memoria, herramientas y
versiones entregadas. Escrita el 2026-12-01, al mudar el trabajo a un PC nuevo. Para un compañero que se suma al proyecto (no
Beltrán), la guía es [`ONBOARDING.md`](ONBOARDING.md).

> **Estado (2026-12-01):** la mudanza se hizo y **el PC viejo se retiró**. El único PC es el nuevo, con el clon en
> `D:\Studio\02_Proyectos\06_VR Development\VR Unreal`. Las rutas del Escritorio que aparecen abajo describen el PC viejo; la guía queda
> para un próximo cambio de PC.

## Qué viaja por git y qué no

| Viaja con `git pull` | Va en el disco duro (git no lo lleva) |
|---|---|
| El proyecto Unreal (`VR_Test/Content`, `Config`, `Plugins`) | `VR_Test/Saved/ClaudeScripts/` (9 GB): paquetes `ParaImportar/`, generadores, renders, `.blend` de trabajo |
| `CLAUDE.md`, `docs/`, la biblia (`.claude/skills/unreal-vr`, `blender-3d`, `commit`) | `Packagings/` (5 GB): las versiones entregadas (APK + Windows + LEEME) |
| **La memoria de Claude** (`.claude/memoria/`, ver abajo) | `C:\Users\<usuario>\.secrets\` (claves de ElevenLabs). **Solo en el disco, nunca en una nube** |
| Los labs WebGPU (`web/*-lab`) y `.claude/launch.json` | Los `.blend` originales: `Escritorio\Alma Digital Studio\Projects\Soul Charger VR\` |
| `tools/` (incluidas `tools/bp_fuentes/`, las fuentes de los BP escritos por script) | Opcional: `Recursos/Soul Charger - Escritorio 2026-10/` y los APK de `Recursos/Inner Canvas/` |

## 1. En el PC viejo (una vez)

1. Cierra Unreal con **Save All** y cierra Blender.
2. `/commit` (sincroniza la memoria, respalda las fuentes de los BP, commitea y sube).
3. Copia al disco (cambia `E:` por la letra del disco):
   ```powershell
   $P = "$env:USERPROFILE\Desktop\Alma Digital Studio\Projects"
   robocopy "$P\VR Unreal\VR_Test\Saved\ClaudeScripts" "E:\Traspaso\ClaudeScripts" /E /R:1 /W:1
   robocopy "$P\VR Unreal\Packagings" "E:\Traspaso\Packagings" /E /R:1 /W:1
   robocopy "$P\Soul Charger VR" "E:\Traspaso\Soul Charger VR" /E /R:1 /W:1
   robocopy "$env:USERPROFILE\.secrets" "E:\Traspaso\secrets" /E /R:1 /W:1
   ```

## 2. En el PC nuevo: instalar

| Programa | Detalle |
|---|---|
| **Unreal Engine 5.8** | La versión exacta: el `.uproject` dice `"EngineAssociation": "5.8"`. |
| **Git** + **GitHub CLI** | `gh auth login` con la cuenta de Beltrán (el repo es privado). |
| **Python 3** | Para `tools/unreal/*.py` (prueba de humo, empaquetado), los generadores y los servidores de los labs. |
| **ffmpeg** | En el PATH. Para armar videos de capturas. |
| **Android SDK (adb)** + **Meta Quest Developer Hub** | Para instalar APK y grabar el visor. El empaquetado usa el SDK que configura Unreal. |
| **Blender 5.2.1 LTS** + **MCP de Blender** | Ver §4. |
| **App de Claude** (escritorio) | Modelo Opus (contexto 1M), esfuerzo alto, modo de permisos *bypass*: así está en el PC viejo. Se elige en la app. |

## 3. Clonar y restaurar

```powershell
cd "$env:USERPROFILE\Desktop\Alma Digital Studio\Projects"
git clone -b core/esqueleto https://github.com/beltranlihn/VR_DigitalSanctuary.git "VR Unreal"
```

Usa **esa ruta exacta** (`Escritorio\Alma Digital Studio\Projects\VR Unreal`): hay scripts y documentos que la dan por hecho.

**Ubicaciones válidas del clon** (la carpeta del clon se llama siempre `VR Unreal`; adentro, `VR_Test\VR_Test.uproject`):

| PC | Ruta |
|---|---|
| PC viejo (retirado el 2026-12-01) | `%USERPROFILE%\Desktop\Alma Digital Studio\Projects\VR Unreal` |
| **PC actual** (desde 2026-12-01) | `D:\Studio\02_Proyectos\06_VR Development\VR Unreal` |

En el PC actual, cambia en los comandos de esta guía `$P = "$env:USERPROFILE\Desktop\Alma Digital Studio\Projects"` por
`$P = "D:\Studio\02_Proyectos\06_VR Development"`. Los scripts de uso diario (`tools/unreal/smoke_obra.py`, `empaquetar_obra.py`,
`instalar_quest.ps1`, `tools/pc_nuevo/sincronizar_memoria.py`) calculan la raíz solos. Los generadores que se pegan en
`execute_tool_script` (sin `__file__`: `tools/unreal/mcp/`, `tools/alma_lab/unreal/`, `tools/bp_fuentes/`, `.claude/skills/*/scripts/`)
llevan la ruta escrita a mano: el 2026-12-01 se pasaron todos a la ruta del PC actual (también los originales de `ClaudeScripts/`).
Si el clon cambia de lugar otra vez, hay que repetir ese reemplazo.

Claude se abre en `06_VR Development` (la carpeta de arriba del clon), que tiene su propio `CLAUDE.md` (importa el del repo),
`.mcp.json` (MCP `unreal`), `.claude/launch.json` (labs con rutas completas) y dos enlaces: `.claude/skills` → las del repo, y la
memoria de esa carpeta → la del repo.

Lo que llegó en disco, en el PC actual (2026-12-01):

| Qué | Dónde |
|---|---|
| `Packagings\` | `VR Unreal\Packagings` |
| `ClaudeScripts\` | `VR Unreal\VR_Test\Saved\ClaudeScripts` |
| `.secrets\` (ElevenLabs) | `C:\Users\beltr\.secrets` |
| Los `.blend` originales (`Soul Charger VR\`) | `06_VR Development\Soul Charger VR` |
| Videos, fotos y sonidos de los objetos nuevos | `06_VR Development\Soul Charger - Modelos nuevos` |
| Fuentes (las de `Rito Digital Visual\TypeWriter\fonts`) | `06_VR Development\Recursos\fonts` |

Siguen con rutas del PC viejo, porque esas carpetas no se trajeron: `Immersive Studio Pro`/VEATION
(`web/editor-obra/mockup/build.py`), `open-brush` y `Neural Canvas` (solo documentación).

**Trampas del PC nuevo** (vistas el 2026-12-01):
- Los binarios de `VR_Test/Plugins/Marketplace/PICOOpenXR/` (`Binaries/`, `Intermediate/`) **no viajan por git**. Sin ellos Unreal
  pide recompilar el plugin y, sin Visual Studio, falla. Cópialos por disco, o instala Visual Studio con C++ y deja que compile.
- `bAutoStartServer` vive en `VR_Test/Saved/Config` (no viaja). La primera vez, en la consola del editor:
  `ModelContextProtocol.StartServer 8000`.
- Si Python vino de python.org sin marcar *Add to PATH*, `python` abre la Microsoft Store: agrega
  `%LOCALAPPDATA%\Programs\Python\Python312` (y `\Scripts`) al PATH del usuario.

Pega lo del disco:

```powershell
$P = "$env:USERPROFILE\Desktop\Alma Digital Studio\Projects"
robocopy "E:\Traspaso\ClaudeScripts" "$P\VR Unreal\VR_Test\Saved\ClaudeScripts" /E /R:1 /W:1
robocopy "E:\Traspaso\Packagings" "$P\VR Unreal\Packagings" /E /R:1 /W:1
robocopy "E:\Traspaso\Soul Charger VR" "$P\Soul Charger VR" /E /R:1 /W:1
robocopy "E:\Traspaso\secrets" "$env:USERPROFILE\.secrets" /E /R:1 /W:1
```

Restaura la memoria de Claude (la copia desde `.claude/memoria/` a donde Claude la busca en este PC; funciona con cualquier
nombre de usuario de Windows):

```powershell
cd "$env:USERPROFILE\Desktop\Alma Digital Studio\Projects\VR Unreal"
python tools/pc_nuevo/sincronizar_memoria.py
```

Tiene que decir `-> local 247` (o el número que haya).

## 4. Conectar las herramientas de Claude

- **MCP de Unreal:** ya viene en el repo (`.mcp.json` → `http://localhost:8000/mcp`). La primera vez, Claude pide aprobarlo. Abre
  Unreal **antes** que la sesión de Claude. Si el puerto 8000 no abre, revisa `bAutoStartServer=True` en
  `VR_Test/Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini` (o en la consola del editor: `ModelContextProtocol.StartServer 8000`).
- **MCP de Blender** (oficial de Blender Foundation): el detalle y las tres trampas están en
  `.claude/skills/blender-3d/references/gotchas.md`. Resumen:
  ```powershell
  git clone -c core.longpaths=true https://projects.blender.org/lab/blender_mcp.git "$env:USERPROFILE\.blender-mcp\src"
  python -m venv "$env:USERPROFILE\.blender-mcp\venv"
  & "$env:USERPROFILE\.blender-mcp\venv\Scripts\pip" install "mcp[cli]<2" -e "$env:USERPROFILE\.blender-mcp\src\mcp"
  claude mcp add --scope user blender "$env:USERPROFILE\.blender-mcp\venv\Scripts\blender-mcp.exe"
  ```
  En Blender, instala y activa la extensión de `src\addon\blender_mcp_addon` (*Edit → Preferences → Get Extensions → Install from Disk*,
  con esa carpeta comprimida en zip), activa **Online Access** en las preferencias y abre Blender **antes** que Claude.
  El servidor está en `src\mcp\` (`blmcp`); si el repo cambió de estructura, sigue su `readme.md`.
- **Higgsfield** (opcional, generación de imágenes y video): `claude mcp add --scope user --transport http higgsfield https://mcp.higgsfield.ai/mcp`.
- Las skills genéricas del PC viejo (`algorithmic-art`, `canvas-design`, `docx`…) se instalan desde los plugins de la app; no hacen falta
  para la obra.

## 5. Primer mensaje al Claude del PC nuevo

> Estamos en un PC nuevo. Lee `docs/PC-NUEVO.md` y comprueba que todo esté listo: memoria restaurada, `git status` limpio, MCP de
> Unreal (`SceneTools.get_current_level`), MCP de Blender (`get_objects_summary`), `.secrets` presente, `ClaudeScripts/ParaImportar`
> y `Packagings` copiados. Después corre `python tools/unreal/smoke_obra.py` y dime qué falta.

## 6. Comprobar que llegó todo

- [ ] `git status` limpio y `git log -1` igual al último commit del PC viejo.
- [ ] La memoria: `python tools/pc_nuevo/sincronizar_memoria.py --dry` dice `-> repo 0 | -> local 0`.
- [ ] Unreal abre `L_SoulCharger_Obra`; la primera vez compila shaders (tarda).
- [ ] Claude ve el MCP de Unreal y el de Blender.
- [ ] `python tools/unreal/smoke_obra.py` da OK (~9 min, sin visor).
- [ ] Un lab abre: `preview_start` con `alma-lab` y `/web/alma-lab/`.
- [ ] `adb devices` ve el Quest.

## 7. Trabajar en dos PC

(No aplica desde el 2026-12-01: hay un solo PC. Queda por si vuelve a haber dos.)

- **Al terminar** en un PC: Save All en Unreal y `/commit` (sube también la memoria).
- **Al empezar** en el otro, con Unreal cerrado: `git pull` y después `python tools/pc_nuevo/sincronizar_memoria.py`.
- Lo que git no lleva (`ClaudeScripts/`, `Packagings/`) se mueve a mano cuando haga falta: lo nuevo de un paquete `ParaImportar/` o
  una versión entregada.
- **Nunca el mismo `.uasset` en los dos PC a la vez**: son binarios y no se mezclan. Mejor: un PC activo, el otro solo para mirar.
