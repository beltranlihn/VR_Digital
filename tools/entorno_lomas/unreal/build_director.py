# -*- coding: utf-8 -*-
"""build_director.py - expande director_src.dsl (macros G/S/AR/MLC) con los ids reales de las variables (categoria del spec; los bool
pierden la b) -> Saved/ClaudeScripts/EntornoLomas/director_dsl.json {grafo: codigo} y g_<grafo>.dsl. Plantilla: build_almalab.py."""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import build_bps  # noqa: E402

SAL = os.path.join(build_bps.SAL)
CAT = {n: c for n, t, c, ed, arr in build_bps.DIRECTOR["vars"]}


def vid(n, pre):
    key = n[1:] if (n.startswith("b") and n[1:2].isupper()) else n
    return "Variables|%s|%s%s" % (CAT[n], pre, key)


def tok(s):
    s = re.sub(r";[^\n]*", "", s)
    return re.findall(r':?"[^"]*"|[^\s()"]+\([^\s()]*\)|\(|\)|[^\s()"]+', s)


def parse(ts):
    st = [[]]
    for t in ts:
        if t == "(":
            st.append([])
        elif t == ")":
            x = st.pop()
            st[-1].append(x)
        else:
            st[-1].append(t)
    return st[0]


def ser(x):
    return x if isinstance(x, str) else "(" + " ".join(ser(e) for e in x) + ")"


def expand(x):
    if isinstance(x, str) or not x:
        return x
    h = x[0]
    a = [expand(e) for e in x[1:]]
    if h == "G":
        return [vid(a[0], "Get")]
    if h == "S":
        return [vid(a[0], "Set")] + a[1:]
    if h == "AR":
        return ["Utilities|Array|Get(acopy)", [vid(a[0], "Get")]] + a[1:]
    if h == "MLC":
        return ["Utilities|Struct|MakeLinearColor"] + a
    return [h] + a


if __name__ == "__main__":
    src = open(os.path.join(AQUI, "director_src.dsl"), encoding="utf-8").read()
    blocks, cur = {}, None
    for line in src.splitlines():
        m = re.match(r";;@\s*(\S+)", line)
        if m:
            cur = m.group(1)
            blocks[cur] = []
            continue
        if cur is not None:
            blocks[cur].append(line)
    out = {}
    for name, lines in blocks.items():
        forms = parse(tok("\n".join(lines)))
        code = "\n".join(ser(expand(f)) for f in forms)
        for bad in ("(G ", "(S ", "(AR ", "(MLC "):
            if bad in code:
                sys.exit("sin expandir %s en %s" % (bad, name))
        out[name] = code
        open(os.path.join(SAL, "g_dir_" + name + ".dsl"), "w", encoding="utf-8").write(code)
    json.dump(out, open(os.path.join(SAL, "director_dsl.json"), "w", encoding="utf-8"), indent=1)
    print({k: len(v) for k, v in out.items()})
