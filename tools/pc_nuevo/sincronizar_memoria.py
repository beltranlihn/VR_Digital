"""Syncs Claude Code's local memory for this project with the copy versioned in the repo (.claude/memoria/).

Claude's memory lives outside the repo, in ~/.claude/projects/<key>/memory, where <key> is the project path with every
non-alphanumeric character replaced by '-'. This script copies in BOTH directions and the newer file wins
(by modification time). It never deletes anything.

  python tools/pc_nuevo/sincronizar_memoria.py          # sync both ways (run before /commit and after git pull)
  python tools/pc_nuevo/sincronizar_memoria.py --dry    # show what would be copied
"""
import os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO_MEM = os.path.join(ROOT, '.claude', 'memoria')
KEY = re.sub(r'[^A-Za-z0-9]', '-', ROOT)
LOCAL_MEM = os.path.join(os.path.expanduser('~'), '.claude', 'projects', KEY, 'memory')
DRY = '--dry' in sys.argv


def files(d):
    out = {}
    if os.path.isdir(d):
        for base, _, names in os.walk(d):
            for n in names:
                p = os.path.join(base, n)
                out[os.path.relpath(p, d)] = os.path.getmtime(p)
    return out


def copy(src_dir, dst_dir, rel):
    if DRY:
        return
    dst = os.path.join(dst_dir, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(src_dir, rel), dst)


repo, local = files(REPO_MEM), files(LOCAL_MEM)
to_repo = [r for r, t in local.items() if r not in repo or t > repo[r] + 2]
to_local = [r for r, t in repo.items() if r not in local or t > local[r] + 2]
for r in to_repo:
    copy(LOCAL_MEM, REPO_MEM, r)
for r in to_local:
    copy(REPO_MEM, LOCAL_MEM, r)
print(f"memory: local={LOCAL_MEM}")
print(f"  -> repo {len(to_repo)} | -> local {len(to_local)} | total {len(set(repo) | set(local))}{' (dry)' if DRY else ''}")
for r in (to_repo + to_local)[:15]:
    print('   ', r)
