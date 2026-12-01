import re, sys, datetime
L = r"C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/Logs/VR_Test.log"
ds = sys.argv[1]; stop = sys.argv[2] if len(sys.argv) > 2 else None
lines = open(L, encoding='utf-8', errors='replace').read().splitlines()
st = max(i for i, l in enumerate(lines) if 'V6: arranque, DebugStage = %s' % ds in l)
seg = lines[st:]
def t(l):
    m = re.match(r'\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]', l)
    if not m: return None
    y, mo, d, h, mi, s, ms = map(int, m.groups()); return h * 3600 + mi * 60 + s + ms / 1000.0
t0 = t(seg[0]); say = None; voc = []; ov = 0; gaps = []; last_end = None; ev = []
errs = [l for l in seg if re.search(r'Script Msg:|Accessed None|Runtime Error|LogScript: Warning|Error:', l) and 'EnhancedInput' not in l]
for l in seg:
    tt = t(l)
    if tt is None: continue
    if stop and stop in l: break
    if 'ALMA: SayClip' in l:
        if say is not None: ov += 1
        say = tt
        if last_end is not None: gaps.append(round(tt - last_end, 1))
    elif 'ALMA: termino VO' in l and say is not None:
        voc.append((round(say - t0, 1), round(tt - say, 1))); last_end = tt; say = None
    elif re.search(r'V6 FASE|V6 Stage|PANEL6 (boot|closed)|bInstrReady|Instr_Tope|tope', l):
        ev.append('%5.1f %s' % (tt - t0, l.split('] ', 1)[-1][:90]))
print('voces (inicio, dur):', voc)
print('encimadas:', ov, '| silencios entre voces:', gaps)
print('errores/warnings:', len(errs)); [print('  ', e[-160:]) for e in errs[:6]]
print('\n'.join(ev[:40]))
