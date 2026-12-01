// ui.js — builds the tweak panel from the schema (groups of ranges, colors, toggles, selects).
import { linToHex, hexToLin } from './schema.js';

const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
export { el };

function fmt(v, step) {
  const d = step >= 1 ? 0 : step >= 0.1 ? 1 : step >= 0.01 ? 2 : 3;
  return (+v).toFixed(d);
}

// groups: [{key,name,items,open}]; get(k) / set(k,v) access the right parameter set; visible(item) filters.
export function buildGroups(root, groups, get, set, { visible = () => true, openState = {} } = {}) {
  root.innerHTML = '';
  for (const g of groups) {
    const items = g.items.filter(visible);
    if (!items.length) continue;
    const det = el('details', 'grp');
    det.open = openState[g.key] ?? !!g.open;
    det.addEventListener('toggle', () => { openState[g.key] = det.open; });
    det.appendChild(el('summary', null, g.name));
    const body = el('div', 'grp-body');
    for (const it of items) body.appendChild(row(it, get, set));
    det.appendChild(body);
    root.appendChild(det);
  }
}

function row(it, get, set) {
  const r = el('div', 'row row-' + it.t);
  r.dataset.k = it.k;
  const lab = el('label', 'lab', it.l);
  if (it.ue) r.title = 'Unreal: ' + it.ue;
  const v = get(it.k);
  if (it.t === 'range') {
    const top = el('div', 'row-top');
    const val = el('input', 'val'); val.type = 'text'; val.value = fmt(v, it.step);
    top.append(lab, val);
    const s = el('input', 'slider'); s.type = 'range'; s.min = it.min; s.max = it.max; s.step = it.step; s.value = v;
    const paint = () => { const p = (s.value - it.min) / (it.max - it.min) * 100; s.style.setProperty('--p', p + '%'); };
    paint();
    s.addEventListener('input', () => { val.value = fmt(s.value, it.step); paint(); set(it.k, +s.value); });
    val.addEventListener('change', () => { const n = parseFloat(val.value); if (!isNaN(n)) { s.value = n; paint(); set(it.k, n); val.value = fmt(n, it.step); } });
    s.addEventListener('dblclick', () => { if (it.d != null) { s.value = it.d; val.value = fmt(it.d, it.step); paint(); set(it.k, it.d); } });
    r.append(top, s);
  } else if (it.t === 'color') {
    const c = el('input', 'swatch'); c.type = 'color'; c.value = linToHex(v);
    c.addEventListener('input', () => set(it.k, hexToLin(c.value)));
    r.append(lab, c);
  } else if (it.t === 'bool') {
    const c = el('input', 'tog'); c.type = 'checkbox'; c.checked = !!v;
    c.addEventListener('change', () => set(it.k, c.checked));
    lab.prepend(c);
    r.append(lab);
  } else if (it.t === 'select') {
    const s = el('select', 'sel');
    for (const [k, n] of it.opts) { const o = el('option', null, n); o.value = k; s.appendChild(o); }
    s.value = String(v);
    s.addEventListener('change', () => { const n = Number(s.value); set(it.k, isNaN(n) || s.value === '' ? s.value : n); });
    r.append(lab, s);
  }
  return r;
}

export function toast(msg) {
  let t = document.getElementById('toast');
  if (!t) { t = el('div'); t.id = 'toast'; document.body.appendChild(t); }
  t.textContent = msg; t.classList.add('on');
  clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('on'), 2200);
}
