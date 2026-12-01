---
name: web-labs-sin-git-mirar-antes-de-escribir
description: "web/*-lab folders are NOT in git; before creating a \"new\" lab folder, ls it — on 11-24 I overwrote web/hang-lab/index.html by accident"
metadata:
  node_type: memory
  type: feedback
  originSessionId: de0f035b-a9ce-4b9b-8f21-0e01555624fa
  modified: 2026-11-24T22:10:38.545Z
---

The labs in `web/` (hang-lab, scan-lab, hall-lab, charge-lab, alma-lab, proto-lab…) are **untracked**: git does not save them.
On 2026-11-24 I picked `web/hang-lab/` as the name for a NEW page and the Write overwrote the approved Hang Lab's
`index.html` (Hang2, packaged). I rebuilt it from the transcript of the session that created it (the generator
script + the `patch_hang_B` and `patch_hang_asm` patches in that session's scratchpad) and checked it against `main.js`.

**Why:** with no git, an overwrite is unrecoverable except by rebuilding from the history; it cost half an hour and
nearly lost approved work.

**How to apply:** before creating `web/<name>/`, run `ls web/` and choose a name that does not exist (e.g. `hang-visual`,
not `hang-lab`). Never use Write on a path in `web/` without first confirming that it does not exist or that I created it
in this session. Related: [[hang-lab-botones-alma]].

**Update 2026-12-01:** since commit `a91bb30` the labs in `web/` ARE in git. A mistaken overwrite can be undone with `git checkout -- <file>` as long as it was committed. The rule of looking before writing (`ls web/`, a new name) still applies.
