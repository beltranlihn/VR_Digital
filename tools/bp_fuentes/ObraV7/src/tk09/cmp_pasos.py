"""cmp_pasos.py (TK-10, INT): compara, caso por caso del switch, el read de HallEnterIntro del PADRE con el read de
V7EnterIntro de la HIJA (los dos pasan por el mismo lector, asi las omisiones del lector se cancelan).
Uso: python cmp_pasos.py <read_padre.txt> <read_hija.txt>
Pasos que deben ser IGUALES: 0-3 y 10-24 (en el 0 la hija agrega SetOlaHecha/SetPortalArmado, que se ignoran).
Sale 0 si todo coincide, 1 si no. Imprime el primer renglon distinto de cada caso."""
import re, sys, json
IGUALES = [0, 1, 2, 3] + list(range(10, 25))
EXTRA_HIJA = ('SetOlaHecha', 'SetPortalArmado')
def casos(txt):
    if txt.startswith('"'):
        txt = json.loads(txt)
    out = {}; cur = None; depth0 = None
    for line in txt.split('\n'):
        m = re.match(r'^\s*\(:(\d+)\b(.*)$', line)
        if m and (depth0 is None or len(line) - len(line.lstrip()) == depth0):
            depth0 = len(line) - len(line.lstrip())
            cur = int(m.group(1)); out[cur] = []
            rest = m.group(2).strip()
            if rest: out[cur].append(rest)
            continue
        if cur is not None:
            out[cur].append(line.strip())
    norm = {}
    for k, v in out.items():
        s = ' '.join(v)
        s = re.sub(r'\s+', ' ', s)
        s = s.replace('(', ' ( ').replace(')', ' ) ')
        toks = [t for t in s.split() if t]
        norm[k] = toks
    return norm
def limpiar(toks):
    # saca los parentesis de cierre sobrantes al final (cierre del switch/fn en el ultimo caso)
    while toks and toks[-1] == ')':
        toks = toks[:-1]
    return toks
def sin_extras(toks):
    s = ' '.join(toks)
    for e in EXTRA_HIJA:
        s = re.sub(r'\( Variables\|Default\|' + e + r' (false|true) \)', '', s)
        s = re.sub(r'\( \|Setb?' + e[3:] + r' (false|true) \)', '', s)
    return s.split()
def main(a, b):
    P = casos(open(a, encoding='utf-8').read()); H = casos(open(b, encoding='utf-8').read())
    bad = 0
    for k in IGUALES:
        p = limpiar(P.get(k, [])); h = limpiar(sin_extras(H.get(k, [])))
        if p != h:
            bad += 1
            i = next((j for j in range(min(len(p), len(h))) if p[j] != h[j]), min(len(p), len(h)))
            print('PASO %d DISTINTO en el token %d: padre=%s | hija=%s' % (k, i, ' '.join(p[max(0,i-6):i+6]), ' '.join(h[max(0,i-6):i+6])))
        else:
            print('paso %d igual (%d tokens)' % (k, len(p)))
    print('RESULTADO:', 'OK' if bad == 0 else 'FALLA (%d pasos distintos)' % bad)
    return 0 if bad == 0 else 1
if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
