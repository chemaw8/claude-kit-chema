// Lo que ojo.py corre dentro de la página: mide y devuelve hallazgos {regla, clase, que, donde, texto, mide, debe, caja}. No cambia nada que no deshaga.
globalThis.__ojo = (() => {
  const FALLA = 'FALLA', AVISO = 'aviso', MIRAR = 'mirar';
  const CONTROL = 'a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=checkbox],[role=radio],[role=switch],[role=tab],[role=menuitem],[role=option],[role=slider],[role=combobox]';
  const CODIGO = 'pre,code,kbd,samp,tt,var,textarea,script,style,.katex,math';
  const INF = { l: -1e9, t: -1e9, r: 1e9, b: 1e9 };
  let memo, salida, modo, es, textos, dueños = [];

  // ── lo básico ──
  /** Pone un estilo de paso y devuelve cómo quitarlo. Una hoja adoptada no choca con la CSP de la página, que contaría el choque como error suyo. */
  const pone = css => { const h = new CSSStyleSheet(); h.replaceSync(css); document.adoptedStyleSheets = [...document.adoptedStyleSheets, h]; return () => { document.adoptedStyleSheets = document.adoptedStyleSheets.filter(x => x !== h); }; };
  const cs = e => { let s = memo.cs.get(e); if (!s) memo.cs.set(e, s = getComputedStyle(e)); return s; };
  const padre = e => e.assignedSlot || e.parentElement || (e.getRootNode() instanceof ShadowRoot ? e.getRootNode().host : null);
  const dentro = (a, b) => { for (; b; b = padre(b)) if (a === b) return true; return false; };
  const red = (n, d = 1) => +n.toFixed(d), px = v => parseFloat(v) || 0, unicos = a => [...new Set(a)];
  const mediana = a => a.slice().sort((x, y) => x - y)[a.length >> 1];
  const todos = (raiz = document) => { const r = []; for (const e of raiz.querySelectorAll('*')) { r.push(e); if (e.shadowRoot) r.push(...todos(e.shadowRoot)); } return r; };
  const caja = e => { const r = e.getBoundingClientRect(); return { l: r.left + scrollX, t: r.top + scrollY, r: r.right + scrollX, b: r.bottom + scrollY, w: r.width, h: r.height }; };
  const cruza = (a, b) => ({ l: Math.max(a.l, b.l), t: Math.max(a.t, b.t), r: Math.min(a.r, b.r), b: Math.min(a.b, b.b) });
  const area = c => Math.max(0, c.r - c.l) * Math.max(0, c.b - c.t);
  const seVe = e => e.checkVisibility({ opacityProperty: true, visibilityProperty: true, contentVisibilityAuto: true });
  const limpio = t => t.replace(/\s+/g, ' ').trim();
  const corto = (t, n = 38) => { t = limpio(t || ''); return t.length > n ? t.slice(0, n - 1) + '…' : t; };
  const nombre = e => corto(e.innerText || e.value || e.getAttribute('aria-label') || e.placeholder || e.alt || e.title || '');
  const estable = c => c.length < 28 && !/\d{3,}|[:[\]/@!#%&()]|^(css|sc|jsx|svelte|astro)-|__\w*[A-Z0-9]\w{4,}$/.test(c);
  function pieza(e) {
    const t = e.localName;
    if (e.id && estable(e.id) && !/\d{2,}$/.test(e.id)) return '#' + CSS.escape(e.id);
    const p = e.getAttribute('data-testid'); if (p) return `[data-testid="${p}"]`;
    const c = [...e.classList].filter(estable).slice(0, 2).map(x => '.' + CSS.escape(x)).join('');
    if (c) return t + c;
    const k = ['name', 'type', 'role'].find(k => e.getAttribute(k)); return k ? `${t}[${k}="${e.getAttribute(k)}"]` : t;
  }
  function sel(e) {
    let s = pieza(e), n = 1;
    for (let p = padre(e); p && p !== document.body && p !== document.documentElement && n < 3 && !/^#/.test(s); p = padre(p)) {
      if (e.getRootNode().querySelectorAll(s).length === 1) break;
      const x = pieza(p); if (/^[a-z]+$/.test(x) && !/^(main|nav|header|footer|aside|table|form|dialog|li|p)$/.test(x)) continue;
      s = x + ' ' + s; n++;
    }
    return s;
  }
  function anota(clase, regla, que, e, mide, debe, extra = {}) {
    const c = e && caja(e);
    salida.push({ i: dueños.push(e) - 1, clase, regla, que, donde: e ? sel(e) : '', texto: e ? nombre(e) : '', mide: String(mide ?? ''), debe: String(debe ?? ''), ...(c && { caja: [c.l, c.t, c.w, c.h].map(Math.round) }), ...extra });
  }

  // ── color ──
  const lienzo = new OffscreenCanvas(1, 1).getContext('2d', { willReadFrequently: true });
  const tonos = new Map();
  function rgba(c) {
    let v = tonos.get(c); if (v) return v;
    const m = /^rgba?\(([\d.]+), ([\d.]+), ([\d.]+)(?:, ([\d.]+))?\)$/.exec(c);
    if (m) v = [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]];
    else { lienzo.clearRect(0, 0, 1, 1); lienzo.fillStyle = '#000'; lienzo.fillStyle = c; lienzo.fillRect(0, 0, 1, 1); const d = lienzo.getImageData(0, 0, 1, 1).data; v = [d[0], d[1], d[2], d[3] / 255]; }
    tonos.set(c, v); return v;
  }
  const sobre = (a, b, op = 1) => { const k = a[3] * op; return [0, 1, 2].map(i => a[i] * k + b[i] * (1 - k)).concat(1); };
  const hex = c => '#' + c.slice(0, 3).map(x => Math.round(x).toString(16).padStart(2, '0')).join('');
  const lineal = c => (c /= 255) <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
  const luz = c => .2126 * lineal(c[0]) + .7152 * lineal(c[1]) + .0722 * lineal(c[2]);
  const wcag = (a, b) => { const [x, y] = [luz(a), luz(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };
  function apca(t, b) {
    const y = c => { const v = .2126729 * (c[0] / 255) ** 2.4 + .7151522 * (c[1] / 255) ** 2.4 + .072175 * (c[2] / 255) ** 2.4; return v < .022 ? v + (.022 - v) ** 1.414 : v; };
    const T = y(t), B = y(b), s = B > T ? (B ** .56 - T ** .57) * 1.14 : (B ** .65 - T ** .62) * 1.14;
    return Math.abs(s) < .1 ? 0 : (Math.abs(s) - .027) * 100;
  }
  // Tabla de APCA de 2022-05: filas por px, columnas 400, 500, 600 y 700.
  const APCA = [[48, 43, 40, 38, 35], [36, 45, 43, 40, 38], [32, 50, 45, 43, 40], [28, 55, 50, 45, 43], [24, 60, 55, 50, 45], [21, 70, 60, 55, 50], [18, 75, 70, 60, 55], [16, 90, 75, 70, 60], [15, 100, 90, 75, 70], [0, 100, 100, 90, 75]];
  const pideApca = (tam, peso) => APCA.find(f => tam >= f[0])[Math.min(4, Math.max(1, Math.round(peso / 100) - 3))];
  function oklch(c) {
    const [r, g, b] = c.map(lineal), l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b);
    const A = 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, B = .0259040371 * l + .7827717662 * m - .808675766 * s;
    return [.2104542553 * l + .793617785 * m - .0040720468 * s, Math.hypot(A, B), (Math.atan2(B, A) * 180 / Math.PI + 360) % 360];
  }
  const colores = s => (s.match(/(?:rgba?|oklch|oklab|lab|lch|color)\([^()]*\)/g) || []).map(rgba);
  /** Los fondos que puede haber detrás de `e`, de lo que el navegador apila en ese punto. Con imagen, filtro o adorno encima no se adivina: `duda`. */
  function fondos(e, x, y) {
    let pila = [], duda = '', parada = null;
    if (x !== undefined) { pila = e.getRootNode().elementsFromPoint(x, y); const i = pila.indexOf(e); pila = i < 0 ? [] : pila.slice(i); }
    if (!pila.length) for (let a = e; a; a = padre(a)) pila.push(a);
    const grupos = []; for (let a = e; a; a = padre(a)) { if (+cs(a).opacity < 1) grupos.unshift(a); if (cs(a).filter !== 'none' || cs(a).mixBlendMode !== 'normal') duda = 'filtro o mezcla'; }
    const capas = [];
    for (const c of pila) {
      const s = cs(c), propia = dentro(c, e); let op = 1;
      if (!propia) for (let a = c; a && !dentro(a, e); a = padre(a)) op *= +cs(a).opacity;
      const g = s.backgroundImage;
      if (g !== 'none' && !/text/.test(s.backgroundClip)) {
        if (!/url\(|image/.test(g) && !parada) capas.unshift({ c, op, paradas: parada = colores(g) });
        else if (!(/^url/.test(g) && s.backgroundRepeat === 'no-repeat' && !/cover|contain|%/.test(s.backgroundSize) && c.matches(CONTROL))) duda = 'imagen de fondo';
      }
      if (!propia && /^(img|video|canvas|svg|iframe|object|embed)$/i.test(c.localName)) duda = 'imagen detrás';
      for (const p of ['::before', '::after']) {
        const q = getComputedStyle(c, p); if (q.content === 'none' || !/absolute|fixed/.test(q.position) || !(q.backgroundImage !== 'none' || rgba(q.backgroundColor)[3])) continue;
        const k = caja(c); if (px(q.width) > k.w * .5 && px(q.height) > Math.min(24, k.h * .5)) duda = 'adorno detrás';
      }
      const b = rgba(s.backgroundColor); if (b[3]) capas.unshift({ c, op, b });
      if (b[3] === 1 && op === 1 && !grupos.some(k => dentro(k, c))) break;
    }
    const junta = (paso, texto) => {
      const pinta = (cs_, base) => cs_.reduce((f, k) => sobre(k.b || paso, f, k.op), base);
      const nivel = (cs_, gs, base) => {
        if (!gs.length) { const f = pinta(cs_, base); return [f, sobre(texto, f)]; }
        const fuera = pinta(cs_.filter(k => !dentro(gs[0], k.c)), base), d = nivel(cs_.filter(k => dentro(gs[0], k.c)), gs.slice(1), fuera), o = +cs(gs[0]).opacity;
        return d.map(v => sobre([...v.slice(0, 3), o], fuera));
      };
      return nivel(capas, grupos, memo.papel);
    };
    return { duda, pares: t => (parada ? parada : [null]).map(p => junta(p, t)), degradado: !!parada };
  }
  /** El tono más cercano al original que ya pasa: ahorra un viaje de prueba y error. */
  function arregla(t, f, pide) {
    for (const meta of luz(f) > .18 ? [[0, 0, 0, 1], [255, 255, 255, 1]] : [[255, 255, 255, 1], [0, 0, 0, 1]])
      for (let k = .02; k <= 1; k += .02) { const c = sobre([...meta.slice(0, 3), k], t).map(Math.round); if (wcag(c, f) >= pide + .03) return hex(c); }
    return '';
  }

  // ── textos que se ven ──
  function propio(e) {
    const s = cs(e), k = caja(e), raiz = e === document.body || e === document.documentElement;
    if (/rect\((0|1)px/.test(s.clip) && s.position !== 'static' || /inset\((50|100)%/.test(s.clipPath) || (k.w <= 1.5 || k.h <= 1.5) && s.overflowX !== 'visible') return { l: 0, t: 0, r: 0, b: 0 };
    const x = /hidden|clip/.test(s.overflowX) && !raiz, y = /hidden|clip/.test(s.overflowY) && !raiz;
    return { l: x ? k.l : -1e9, r: x ? k.r : 1e9, t: y ? k.t : -1e9, b: y ? k.b : 1e9 };
  }
  /** Hasta dónde se ve `e` según los ancestros que cortan. Los que se desplazan no cuentan: ahí el texto se alcanza. */
  function recorte(e) {
    let r = memo.corte.get(e); if (r) return r;
    const pos = cs(e).position, p = pos === 'fixed' ? null : pos === 'absolute' && e.offsetParent ? e.offsetParent : padre(e);
    let h = p ? recorte(p) : INF; if (p && area(h)) { const s = cs(p), x = /auto|scroll/.test(s.overflowX), y = /auto|scroll/.test(s.overflowY); if (x || y) h = { ...h, ...(x && { l: -1e9, r: 1e9 }), ...(y && { t: -1e9, b: 1e9 }) }; }
    memo.corte.set(e, r = cruza(propio(e), h)); return r;
  }
  function leeTextos() {
    const r = [], rango = document.createRange();
    for (const e of memo.todos) {
      if (/^(script|style|noscript|template|title|option|textarea|iframe)$/.test(e.localName)) continue;
      const campo = e.matches('input:not([type=hidden],[type=checkbox],[type=radio],[type=range],[type=color],[type=file],[type=image]),textarea,select');
      if (campo) {
        const v = e.localName === 'select' ? e.selectedOptions[0]?.text : e.value; if (!limpio(v || e.placeholder || '') || !seVe(e)) continue;
        const k = caja(e), f = cs(e); r.push({ e, t: v || e.placeholder, campo, hueco: !v, rects: [{ l: k.l + px(f.paddingLeft), r: k.r - px(f.paddingRight), t: k.t + 2, b: k.b - 2 }] }); continue;
      }
      let visto;
      for (const n of e.childNodes) {
        if (n.nodeType !== 3 || !limpio(n.data)) continue;
        if (visto ??= seVe(e) ? 1 : 0, !visto) break;
        rango.selectNodeContents(n);
        const rects = [...rango.getClientRects()].filter(k => k.width > 1 && k.height > 1).map(k => ({ l: k.left + scrollX, t: k.top + scrollY, r: k.right + scrollX, b: k.bottom + scrollY }));
        if (rects.length) r.push({ e, n, t: n.data, rects });
      }
    }
    for (const t of r) t.ve = t.rects.every(k => k.r <= 0 || k.b <= 0) ? 0 : t.rects.reduce((s, k) => s + area(cruza(k, recorte(t.e))), 0) / t.rects.reduce((s, k) => s + area(k), 0);
    return r;
  }
  const apagado = e => { for (let a = e; a; a = padre(a)) if (a.matches(':disabled,[aria-disabled=true],[inert]') || a.localName === 'label' && a.control?.disabled) return true; return false; };
  const bloque = e => { while (e && /^(inline|contents)/.test(cs(e).display) && padre(e)) e = padre(e); return e; };
  const renglon = ts => ts.map(t => t.t).join('').replace(/[^\S\u00a0\u202f]+/g, ' ').trim();          // el espacio duro se conserva: es lo que se revisa
  function porBloque() {
    const m = new Map(); for (const t of textos) if (!t.campo && t.ve > .5) { const b = bloque(t.e); m.has(b) ? m.get(b).push(t) : m.set(b, [t]); }
    return [...m].map(([e, ts]) => {
      const filas = []; for (const k of ts.flatMap(t => t.rects)) { const f = filas.find(f => Math.min(f.b, k.b) - Math.max(f.t, k.t) > .5 * Math.min(f.b - f.t, k.b - k.t)); f ? Object.assign(f, { l: Math.min(f.l, k.l), r: Math.max(f.r, k.r), t: Math.min(f.t, k.t), b: Math.max(f.b, k.b) }) : filas.push({ ...k }); }
      return { e, ts, t: renglon(ts), filas, tam: px(cs(ts[0].e).fontSize), codigo: !!e.closest(CODIGO) || ts.every(t => t.e.closest(CODIGO)) };
    });
  }

  // ── contraste y textos encimados: hay que ir bajando por la página, porque el navegador solo dice qué hay en un punto que está a la vista ──
  function contraste(t, x, y) {
    const { e } = t, s = cs(e), letras = /[\p{L}\p{N}]/u.test(t.t) && !/^[\ue000-\uf8ff\s]+$/.test(t.t);
    if (apagado(e) || !letras && !e.closest(CONTROL)) return;
    const f = fondos(e, x, y), color = rgba(t.hueco ? getComputedStyle(e, '::placeholder').color : e.closest('svg') ? s.fill === 'none' ? s.stroke : s.fill : s.webkitTextFillColor || s.color);
    if (/text/.test(s.backgroundClip)) f.duda = 'texto con degradado';
    const tam = px(s.fontSize), peso = +s.fontWeight || 400, pide = !letras || tam >= 24 || tam >= 18.5 && peso >= 700 ? 3 : 4.5;
    const pares = f.pares(color).map(([b, c]) => ({ b, c, r: wcag(c, b) })).sort((a, b) => a.r - b.r), peor = pares[0], n = Math.floor(peor.r * 100) / 100;
    const muestra = { color: hex(peor.c), fondo: hex(peor.b), tema: 1 }, que = t.hueco ? 'el texto de ejemplo del campo casi no se lee' : 'el texto se confunde con su fondo';
    if (f.duda) { if (letras) anota(MIRAR, 'V-24', `texto sobre ${f.duda}: revisa que se lea`, e, '', `${pide}:1`, { ...muestra, foto: 1 }); return; }
    if (peor.r < pide) {
      if (f.degradado) return anota(MIRAR, 'V-24', 'texto sobre degradado: en alguna parte no alcanza', e, `${n}:1 en lo peor`, `${pide}:1`, { ...muestra, foto: 1 });
      if (e.closest('[aria-hidden=true]') || !letras) return anota(AVISO, letras ? 'V-24' : 'V-25', letras ? 'texto pálido oculto a lectores de pantalla' : 'el símbolo de un control se confunde con su fondo', e, `${n}:1 (${hex(peor.c)} sobre ${hex(peor.b)})`, `${pide}:1`, muestra);
      return anota(FALLA, 'V-24', que, e, `${n}:1 (${hex(peor.c)} sobre ${hex(peor.b)})`, `${pide}:1, con ${arregla(peor.c, peor.b, pide)} pasa`, muestra);
    }
    if (!letras || t.hueco || f.degradado) return;
    const lc = apca(peor.c, peor.b), min = Math.min(pideApca(tam, peso), t.t.length > 80 ? 75 : 60);
    if (lc < min - .5) anota(AVISO, 'V-27', 'pasa la norma pero cuesta leerlo (APCA)', e, `Lc ${Math.round(lc)} a ${red(tam)} px/${peso} (${hex(peor.c)} sobre ${hex(peor.b)})`, `Lc ${min}`, { tema: 1 });
  }
  function porPantallas(soloColor) {
    const vistos = textos.filter(t => t.ve > .3).map(t => ({ ...t, k: t.rects.find(k => area(cruza(k, recorte(t.e)))) || t.rects[0] })).sort((a, b) => a.k.t - b.k.t);
    const pares = soloColor ? [] : cruces(vistos), alto = innerHeight, modal = document.querySelector('dialog:modal,[aria-modal=true]');
    const quita = pone('*{pointer-events:auto!important}');
    const ir = y => { if (Math.abs(scrollY - y) > 1) scrollTo({ top: y, behavior: 'instant' }); };
    let saltos = 0, tope = -1;
    for (const t of vistos) {
      if (t.k.b > tope && saltos < 60) { ir(Math.max(0, t.k.t - 90)); tope = scrollY + alto - 10; saltos++; }
      const x = Math.min(t.k.l + 6, (t.k.l + t.k.r) / 2) - scrollX, y = (t.k.t + t.k.b) / 2 - scrollY;
      if (modal && !dentro(modal, t.e)) continue;                                                       // detrás de un diálogo no se lee ni se debe
      x >= 0 && x < innerWidth && y >= 0 && y < alto ? contraste(t, x, y) : contraste(t);
    }
    for (const [a, b, z] of pares.slice(0, 80)) {
      ir(Math.max(0, z.t - alto / 2)); const pila = document.elementsFromPoint((z.l + z.r) / 2 - scrollX, (z.t + z.b) / 2 - scrollY), [i, j] = [pila.indexOf(a.e), pila.indexOf(b.e)].sort((p, q) => p - q);
      if (i < 0 || pila.slice(0, j).some(c => !dentro(c, pila[j]) && (rgba(cs(c).backgroundColor)[3] > .6 || cs(c).backgroundImage !== 'none'))) continue;          // uno tapa al otro a propósito
      anota(a.e.closest('svg,canvas') || b.e.closest('svg') ? MIRAR : FALLA, 'T-03', 'dos textos encimados', a.e, `${Math.round(z.r - z.l)}×${Math.round(z.b - z.t)} px con «${corto(b.t, 24)}» (${sel(b.e)})`, 'sin cruzarse', { foto: 1, otro: 1 });
    }
    ir(0); quita();
  }
  /** Parejas cuyas letras se cruzan. Se compara la franja de las minúsculas, no la caja, que siempre se traslapa un poco con el renglón de al lado. */
  function cruces(ts) {
    const celdas = new Map(), pares = new Map();
    ts.forEach((t, i) => t.campo || t.e.closest('.katex,math,sub,sup,rt') || !/[\p{L}\p{N}]/u.test(t.t) || t.rects.forEach(k0 => {
      const h = k0.b - k0.t, k = cruza({ l: k0.l + 1.5, r: k0.r - 1.5, t: k0.t + h * .32, b: k0.b - h * .28 }, recorte(t.e)); if (!area(k)) return;
      for (let y = k.t >> 6; y <= k.b >> 6; y++) for (let x = k.l >> 7; x <= k.r >> 7; x++) {
        const c = `${x},${y}`, l = celdas.get(c) || celdas.set(c, []).get(c);
        for (const [j, q] of l) { const z = cruza(k, q); if (j !== i && z.r - z.l > 3 && z.b - z.t > 2 && !dentro(ts[j].e, t.e) && !dentro(t.e, ts[j].e) && limpio(ts[j].t) !== limpio(t.t) && desplaza(ts[j].e) === desplaza(t.e)) pares.set(`${j},${i}`, [ts[j], t, z]); }
        l.push([i, k]);
      }
    }));
    return [...pares.values()];
  }

  // ── caja y lugar ──
  function desborde() {
    const d = document.scrollingElement, sobra = d.scrollWidth - d.clientWidth; if (sobra <= 1) return;
    const fuera = memo.todos.filter(e => { const k = caja(e); return k.w && k.r > innerWidth + 1 && seVe(e) && recorte(e).r > innerWidth + 1 && !enDesplazable(e); });
    const culpa = fuera.filter(e => !fuera.some(x => x !== e && dentro(e, x) && caja(x).r >= caja(e).r - 1)).sort((a, b) => caja(b).r - caja(a).r)[0] || fuera[0];
    const dos = culpa?.closest('table,pre,svg,canvas,math');           // WCAG 1.4.10 perdona lo que necesita dos dimensiones
    anota(dos ? AVISO : FALLA, 'W-1.4.10', dos ? 'una tabla o bloque de código ensancha la página: dale su propio desplazamiento' : 'la página se desborda a lo ancho', dos || culpa, `sobran ${sobra} px a ${innerWidth}`, '0 px', { foto: 1, ancho: 1 });
  }
  const desplaza = e => { for (e = padre(e); e; e = padre(e)) if (/auto|scroll/.test(cs(e).overflowY + cs(e).overflowX)) return e; return null; };
  const enDesplazable = e => { for (let a = padre(e); a && a !== document.body && a !== document.documentElement; a = padre(a)) if (/auto|scroll/.test(cs(a).overflowX)) return true; return false; };
  /** WCAG pide 24 px (FALLA); en pantalla chica el dedo pide 44, y eso sale en un solo aviso. La separación compensa igual en los dos. */
  function blancos() {
    const cs_ = memo.todos.filter(e => e.matches(CONTROL) && seVe(e) && !apagado(e) && area(recorte(e)) && cs(e).pointerEvents !== 'none').map(e => {
      const ks = [e, ...e.querySelectorAll('*')].filter(x => x === e || cs(e).display === 'inline').map(caja).filter(k => k.w && k.h);
      return { e, ks: /^inline$/.test(cs(e).display) && !e.children.length ? [...e.getClientRects()].map(k => ({ l: k.left + scrollX, t: k.top + scrollY, r: k.right + scrollX, b: k.bottom + scrollY })) : null, k: ks.length ? { l: Math.min(...ks.map(k => k.l)), t: Math.min(...ks.map(k => k.t)), r: Math.max(...ks.map(k => k.r)), b: Math.max(...ks.map(k => k.b)) } : null };
    }).filter(c => c.k && area(cruza(c.k, recorte(c.e))) > 1).map(c => ({ ...c, w: c.k.r - c.k.l, h: c.k.b - c.k.t, x: (c.k.l + c.k.r) / 2, y: (c.k.t + c.k.b) / 2 }));
    const lejos = (c, o) => Math.min(...(o.ks || [o.k]).map(k => Math.hypot(Math.max(k.l - c.x, 0, c.x - k.r), Math.max(k.t - c.y, 0, c.y - k.b))));          // un enlace en dos renglones no ocupa toda su caja
    const conEtiqueta = c => {                                          // en una casilla el blanco es también su etiqueta
      const l = c.e.matches('[type=checkbox],[type=radio]') && c.e.labels?.[0]; if (!l || !seVe(l)) return c;
      const q = caja(l), k = { l: Math.min(c.k.l, q.l), t: Math.min(c.k.t, q.t), r: Math.max(c.k.r, q.r), b: Math.max(c.k.b, q.b) }; return { ...c, ks: null, k, l, w: k.r - k.l, h: k.b - k.t, x: (k.l + k.r) / 2, y: (k.t + k.b) / 2 };
    };
    const malos = [], ya = new Set();
    for (const lado of innerWidth > 480 ? [24] : [24, 44]) for (const c of lado > 24 ? cs_.map(conEtiqueta) : cs_) {
      const { e } = c, radio = lado / 2 - .5, chico = c => c.w < lado - .5 || c.h < lado - .5; if (!chico(c) || ya.has(e)) continue;
      if (lado === 24 && e.matches('input[type=checkbox],input[type=radio]') && cs(e).appearance !== 'none' || e.closest('svg')) continue;         // sin tocar por el autor: exento
      const b = bloque(padre(e)) || e, resto = limpio([...b.childNodes].map(n => n.nodeType === 3 ? n.data : n.nodeType === 1 && !n.matches(CONTROL) && !n.querySelector(CONTROL) && /^inline/.test(cs(n).display) ? n.textContent : '').join(' '));
      if (/^inline/.test(cs(e).display) && (/[\p{L}\p{N}]{2}/u.test(resto) || b.localName === 'p')) continue;          // va dentro de un renglón o de un párrafo
      const otros = cs_.filter(o => o !== c && !dentro(o.e, e) && !dentro(e, o.e) && !(o.e.href && o.e.href === e.href) && o.e.control !== e && !(c.l && dentro(c.l, o.e)));
      if (e.href && cs_.some(o => o.e.href === e.href && !chico(o))) continue;                            // hay otro igual que sí alcanza
      const v = otros.find(o => lejos(c, o) < radio || chico(o) && Math.hypot(o.x - c.x, o.y - c.y) < lado - .5); if (!v) continue;
      scrollTo({ top: c.y - innerHeight / 2, behavior: 'instant' });
      const pega = (dx, dy) => { const p = document.elementFromPoint(c.x + dx - scrollX, c.y + dy - scrollY); return p && (dentro(e, p) || p.closest('label')?.control === e); };
      if (!pega(0, 0) || [[0, radio], [0, -radio], [radio, 0], [-radio, 0]].every(p => pega(...p))) continue;  // tapado, o con el área agrandada por fuera de su caja
      ya.add(e); if (lado > 24) malos.push(c); else anota(FALLA, 'V-46', 'blanco de clic chico y pegado a otro', e, `${red(c.w)}×${red(c.h)} px, junto a «${nombre(v.e)}»`, '24×24 px, o 24 px entre centros');
    }
    malos.sort((a, b) => Math.min(a.w, a.h) - Math.min(b.w, b.h) || a.w * a.h - b.w * b.h);
    if (malos.length) anota(AVISO, 'V-46', 'blanco chico para el dedo y pegado a otro', malos[0].e, `${malos.length} de ${cs_.length} controles; los peores: ${malos.slice(0, 3).map(c => `«${corto(nombre(c.e) || sel(c.e), 20)}» ${red(c.w)}×${red(c.h)}`).join(', ')}`, '44×44 px, o 44 px entre centros');
    scrollTo({ top: 0, behavior: 'instant' }); return cs_;
  }
  /** Textos a los que un contenedor con `overflow: hidden` les quita una parte. */
  function cortados() {
    const m = new Map();
    for (const t of textos) {
      if (t.campo || t.ve <= 0 || t.ve > .985) continue;
      const r = recorte(t.e), tam = px(cs(t.e).fontSize); let c = padre(t.e); for (let a = t.e; a; a = padre(a)) if (/hidden|clip/.test(cs(a).overflowX + cs(a).overflowY)) { c = a; break; }
      const lado = Math.max(...t.rects.map(k => Math.max(k.r - r.r, r.l - k.l))), alto = t.rects.some(k => k.b - r.b > tam * .45 || r.t - k.t > tam * .45);
      if (lado > 3 || alto) m.set(t.n, { t, c, mide: lado > 3 ? `faltan ${Math.round(lado)} px a lo ancho` : 'se pierden renglones', puntos: cs(c).textOverflow === 'ellipsis' || cs(c).webkitLineClamp !== 'none' });
    }
    return m;
  }
  function radios() {
    for (const e of memo.vistos) {
      const p = padre(e); if (!p || !px(cs(e).borderTopLeftRadius) || !px(cs(p).borderTopLeftRadius)) continue;
      const a = caja(e), b = caja(p), re = px(cs(e).borderTopLeftRadius), rp = px(cs(p).borderTopLeftRadius), dx = a.l - b.l, dy = a.t - b.t;
      if (/%/.test(cs(e).borderTopLeftRadius + cs(p).borderTopLeftRadius) || re >= a.h / 2 - 1 || rp >= b.h / 2 - 1 || dx < 0 || Math.abs(dx - dy) > 1 || dx >= rp || !(pintado(e) && pintado(p))) continue;
      if (Math.abs(re - (rp - dx)) > 2) anota(AVISO, 'V-66', 'radio de adentro que no sigue al de afuera', e, `${red(re)} px dentro de ${red(rp)} px con ${red(dx)} px de separación`, `${red(rp - dx)} px`);
    }
  }
  const pintado = e => { const s = cs(e); return rgba(s.backgroundColor)[3] > 0 || s.backgroundImage !== 'none' || px(s.borderTopWidth) && rgba(s.borderTopColor)[3] > 0 || s.boxShadow !== 'none'; };
  const primero = e => { const t = textos.find(t => t.ve > .5 && dentro(e, t.e)); return t && t.rects[0]; };
  function alineacion(controles) {
    for (const p of unicos(memo.vistos.map(padre).filter(Boolean))) {
      const hs = [...p.children].filter(e => memo.sVistos.has(e) && !/absolute|fixed/.test(cs(e).position) && !/^inline/.test(cs(e).display)); if (hs.length < 3 || hs.length > 60 || p.closest('svg,table')) continue;
      const izq = hs.map(e => red(caja(e).l)), base = izq.find(l => izq.filter(x => Math.abs(x - l) < .3).length > hs.length / 2); if (base === undefined) continue;
      hs.forEach((e, i) => { const d = Math.abs(izq[i] - base); if (d >= .9 && d <= 3.1 && primero(e)) anota(AVISO, 'V-78', 'borde casi alineado con sus vecinos', e, `${red(izq[i] - base)} px de diferencia`, '0 px, o una sangría que se note'); });
    }
    const boton = controles.filter(c => !c.e.matches('textarea,[type=checkbox],[type=radio],[type=range],[type=color]') && pintado(c.e) && !/^inline$/.test(cs(c.e).display));
    for (const a of boton) for (const b of boton) {
      const d = Math.abs(a.h - b.h); if (b.k.l < a.k.r || b.k.l - a.k.r > 20 || d <= 1 || d > 12 || Math.min(a.k.b, b.k.b) - Math.max(a.k.t, b.k.t) < Math.min(a.h, b.h) * .7 || dentro(a.e, b.e) || bloque(padre(a.e)) !== bloque(padre(b.e)) && padre(padre(a.e)) !== padre(padre(b.e))) continue;
      anota(AVISO, 'V-77', 'controles contiguos con distinto alto', b.e, `${red(b.h)} px junto a «${nombre(a.e)}» de ${red(a.h)} px`, 'el mismo alto');
    }
  }
  function grupos() {
    const hueco = (a, b) => { const [x, y] = [a, b].map(e => textos.filter(t => t.ve > .5 && dentro(e, t.e)).flatMap(t => t.rects)); return x.length && y.length ? Math.min(...y.map(k => k.t)) - Math.max(...x.map(k => k.b)) : null; };
    for (const h of memo.vistos.filter(e => /^h[2-4]$/.test(e.localName) && !e.closest('nav,header,aside,footer') && !pintado(e)).slice(0, 60)) {
      const a = h.previousElementSibling, d = h.nextElementSibling; if (!a || !d || ![a, d].every(e => memo.sVistos.has(e) && !pintado(e)) || !d.matches('p,ul,ol,dl')) continue;
      const arriba = hueco(a, h), abajo = hueco(h, d); if (arriba === null || abajo === null || abajo < 4 || arriba < 0 || caja(a).r <= caja(h).l) continue;
      if (arriba < abajo * 1.3) anota(AVISO, 'V-41', 'título tan cerca del bloque de arriba como del suyo', h, `${Math.round(arriba)} px arriba, ${Math.round(abajo)} abajo`, `${Math.round(abajo * 1.5)} px arriba o más`);
    }
    for (const p of unicos(memo.vistos.filter(e => e.children.length > 1).map(padre).filter(Boolean))) {
      const igual = (a, b) => a.className === b.className && a.localName === b.localName, base = [...p.children].find(e => igual(e, e.nextElementSibling || p) && e.children.length > 1); if (!base) continue;
      const hs = [...p.children].filter(e => memo.sVistos.has(e) && igual(e, base)); if (hs.length < 3 || hs.length > 40 || p.closest('table,svg,pre,nav') || hs.some(e => pintado(e) || e.children.length < 2 || e.children.length > 6 || limpio(e.textContent).length > 200 || [...e.children].some(c => /^inline/.test(cs(c).display)))) continue;
      if (hs.some((e, i) => i && caja(e).t < caja(hs[i - 1]).b - 1)) continue;                           // solo pilas: en rejilla manda otra cosa
      const den = hs.flatMap(e => [...e.children].slice(1).map((c, i) => hueco(e.children[i], c))).filter(x => x !== null && x >= 0), fue = hs.slice(1).map((e, i) => hueco(hs[i], e)).filter(x => x !== null && x >= 0);
      if (!den.length || !fue.length) continue; const a = mediana(den), b = mediana(fue);
      if (a > 2 && b < a * 1.5) anota(AVISO, 'V-40', 'los grupos no se distinguen: casi el mismo espacio dentro que entre ellos', hs[0], `${Math.round(a)} px dentro, ${Math.round(b)} entre grupos`, `${Math.round(a * 1.5)} px entre grupos o más`);
    }
  }

  // ── letra ──
  const NO_CORRIDO = CODIGO + ',sub,sup,table,button,label,legend,summary,nav,footer,svg,h1,h2,h3,h4,h5,h6,[role=heading],[role=button],[role=tab],[role=menuitem],[role=option]';
  function letra(bloques) {
    const tams = new Map(), pesos = new Map(), fams = new Map(), suma = (m, k, n, e) => { const v = m.get(k) || m.set(k, { n: 0, e }).get(k); v.n += n; };
    const muchos = (m, tope, regla, que, u = '') => { if (m.size > tope) { const o = [...m].sort((a, b) => a[1].n - b[1].n); anota(AVISO, regla, que, o[0][1].e, [...m.keys()].sort((a, b) => a - b || 0).join(', ') + u, `hasta ${tope}; el menos usado es ${o[0][0]}`); } };
    const chicos = [];
    for (const t of textos) {
      if (t.ve < .5 || t.e.closest('svg') || !/[\p{L}\p{N}]/u.test(t.t)) continue;
      const s = cs(t.e), tam = red(px(s.fontSize)), peso = +s.fontWeight, n = t.t.length;
      if (!t.e.closest(CODIGO + ',sub,sup')) { suma(tams, Math.round(tam), n, t.e); suma(pesos, peso, n, t.e); suma(fams, s.fontFamily.split(',')[0].replace(/["']/g, '').trim(), n, t.e); }
      if (tam < 12.95 && !t.e.closest('sub,sup,rt')) chicos.push({ e: t.e, tam });
      if (peso < 400 && tam < 24) anota(AVISO, 'V-10', 'letra delgada en tamaño chico', t.e, `peso ${peso} a ${tam} px`, 'peso 400 o más');
      if (t.campo && innerWidth <= 480 && tam < 15.95) anota(AVISO, 'V-98', 'el iPhone hará zoom al tocar este campo', t.e, `${tam} px`, '16 px');
    }
    chicos.sort((a, b) => a.tam - b.tam); const otros = unicos(chicos.slice(0, 80).map(c => `${c.tam} px en ${sel(c.e)}`)).slice(1, 4);
    if (chicos.length) anota(AVISO, 'V-02', 'letra de menos de 13 px', chicos[0].e, `${chicos.length} texto${chicos.length > 1 ? 's' : ''}; el menor, ${chicos[0].tam} px${otros.length ? ` (también ${otros.join(', ')})` : ''}`, '14 px para el apoyo; nada por debajo de 13');
    muchos(tams, 7, 'V-09', 'demasiados tamaños de letra', ' px'); muchos(pesos, 3, 'V-10', 'demasiados pesos de letra');
    muchos(new Map([...fams].filter(([f]) => !/mono|code|consol|courier|icon|symbol|awesome/i.test(f))), 2, 'V-15', 'demasiadas familias de letra');
    const tope = modo === 'operar' ? 100 : 85, parrafos = bloques.filter(b => !b.codigo && b.t.length > 100 && b.filas.length > 1 && !b.e.closest('td,th,svg'));
    const corrido = bloques.filter(b => !b.codigo && b.tam < 24 && (b.e.matches('p,li,dd,blockquote') || b.t.length > 40)).map(b => ({ ...b, ts: b.ts.filter(t => { const a = t.e.closest('a'); return !t.e.closest(NO_CORRIDO) && (!a || a !== b.e && dentro(a, b.e)); }) })).filter(b => b.ts.length);
    for (const b of [...corrido.filter(b => b.filas.length > 1), ...parrafos.filter(p => p.tam < 24 && !corrido.some(b => b.e === p.e))]) {
      const paso = mediana(b.filas.slice(1).map((f, i) => (f.t + f.b - b.filas[i].t - b.filas[i].b) / 2)) / b.tam;
      if (paso > .5 && paso < 1.395 || paso > 1.95 && b.t.length > 100) anota(AVISO, 'V-04', 'interlineado de párrafo fuera de lo cómodo', b.e, `${red(paso, 2)}`, '1.4 a 1.6');
    }
    for (const b of parrafos) {
      const s = cs(b.e);
      const anchos = b.filas.map(f => f.r - f.l), porRenglon = Math.round(b.t.length * Math.max(...anchos) / anchos.reduce((x, y) => x + y));
      if (porRenglon > tope) anota(AVISO, 'V-07', 'renglón muy largo', b.e, `${porRenglon} caracteres`, `45 a ${tope === 100 ? 100 : 80}`);
      if (s.textAlign === 'justify') anota(AVISO, 'V-17', 'párrafo justificado', b.e, '', 'a la izquierda');
      if (s.textAlign === 'center' && b.filas.length > 3) anota(AVISO, 'V-17', 'párrafo largo centrado', b.e, `${b.filas.length} renglones`, 'a la izquierda; centrado solo hasta 3');
    }
    // Uno o dos textos de menos de cuatro palabras («3 documentos») son etiquetas; si no hay más que de esos, deciden cuando son varios.
    const cuerpo = new Map(), frases = corrido.filter(b => b.t.split(' ').length > 3); let letras = 0;
    for (const b of frases.length ? frases : corrido) for (const t of b.ts) {
      const tam = red(px(cs(t.e).fontSize)), n = (t.t.match(/[\p{L}\p{N}]/gu) || []).length; if (tam > 14.9 && tam < 15.95 && b.t.length < 80 && b.e.closest('li')) continue;          // en una lista densa se admiten 15
      suma(cuerpo, tam, n, t.e); letras += n;
    }
    const [tam, v] = [...cuerpo].sort((a, b) => b[1].n - a[1].n)[0] || [];
    if (tam < 15.95 && (frases.length || letras > 39)) anota(AVISO, 'V-01', 'cuerpo de texto chico', v.e, `${tam} px en ${v.n} de las ${letras} letras de texto corrido`, '16 px; 14 solo para el apoyo');
  }
  function consistencia() {
    const cuenta = (lista, valor) => { const m = new Map(); for (const e of lista) for (const v of [valor(e)].flat()) if (v !== null) { const x = m.get(v) || m.set(v, { n: 0, e }).get(v); x.n++; } return m; };
    const raro = m => [...m].sort((a, b) => a[1].n - b[1].n)[0], el = memo.vistos.filter(e => !e.closest('svg,pre'));
    const r = cuenta(el, e => { const v = cs(e).borderTopLeftRadius, k = caja(e); return !px(v) || /%/.test(v) || px(v) >= Math.min(k.w, k.h) / 2 - 1 || !pintado(e) ? null : Math.round(px(v)); });
    if (r.size > 4) anota(AVISO, 'V-50', 'demasiados radios distintos', raro(r)[1].e, [...r.keys()].sort((a, b) => a - b).join(', ') + ' px', `hasta 4; el menos usado es ${raro(r)[0]}`);
    const b = cuenta(el.filter(e => !e.matches('hr')), e => ['Top', 'Right', 'Bottom', 'Left'].filter(l => px(cs(e)[`border${l}Width`]) && !/none|hidden/.test(cs(e)[`border${l}Style`])).map(l => rgba(cs(e)[`border${l}Color`])).filter(c => c[3] > .02 && oklch(c)[1] < .05).slice(0, 1).map(c => hex(c) + (c[3] < 1 ? ` al ${Math.round(c[3] * 100)}%` : '')));
    if (b.size > 3) anota(AVISO, 'V-79', 'demasiados grises de borde', raro(b)[1].e, [...b.keys()].slice(0, 7).join(', '), `hasta 3; el menos usado es ${raro(b)[0]}`, { tema: 1 });
    const t = cuenta(el.filter(e => !e.closest(CODIGO + ',img')), e => { const s = cs(e), c = [rgba(s.backgroundColor), ...(textos.some(t => t.e === e) ? [rgba(s.color)] : [])].filter(c => c[3] > .3).map(oklch).filter(c => c[1] > .08); return c.map(c => Math.round(c[2] / 30) % 12 * 30); });
    if (t.size > 5) anota(AVISO, 'V-31', 'demasiados tonos de color', raro(t)[1].e, `${t.size} tonos`, '1 de marca y 4 de estado', { tema: 1 });
    const e = cuenta(el.filter(e => !e.matches('body,html,li,ul,ol,dd,dl,input,button,select,hr') && !e.closest(CODIGO)), e => { const s = cs(e); return unicos(['paddingTop', 'paddingLeft', 'paddingBottom', 'marginTop', 'marginBottom', 'rowGap', 'columnGap'].map(k => Math.abs(red(px(s[k])))).filter(v => v > 1 && v < 97)); });
    const n = [...e.values()].reduce((s, v) => s + v.n, 0), fuera = [...e].filter(([v]) => v % 4 && ![2, 6, 10].includes(v)), m = fuera.reduce((s, [, v]) => s + v.n, 0);
    if (fuera.length >= 5 && m > n * .15) { fuera.sort((a, b) => b[1].n - a[1].n); anota(AVISO, 'V-39', 'espacios fuera de una escala', fuera[0][1].e, `${Math.round(100 * m / n)}% suelto: ${fuera.slice(0, 7).map(x => x[0]).join(', ')} px`, 'casi todo en 2, 4, 6, 8, 12, 16, 24, 32, 48…'); }
  }
  function tablas() {
    const regla = document.createElement('span'); regla.style.cssText = 'position:absolute;visibility:hidden;white-space:pre'; const ancho = (e, t) => { const s = cs(e); Object.assign(regla.style, { font: s.font, fontVariantNumeric: s.fontVariantNumeric, fontFeatureSettings: s.fontFeatureSettings }); regla.textContent = t; return regla.getBoundingClientRect().width; };
    document.body.append(regla);
    for (const t of memo.vistos.filter(e => e.localName === 'table' && !e.querySelector('table'))) {
      const filas = [...t.rows].filter(f => f.querySelector('td') && seVe(f)); if (filas.length < 3) continue;
      const cab = [...t.rows].find(f => f.querySelector('th') && !f.querySelector('td'));
      if (cab && filas.length > 12 && caja(t).h > innerHeight * 1.5 && ![cab, padre(cab), ...cab.cells].some(e => cs(e).position === 'sticky')) anota(AVISO, 'V-64', 'tabla larga cuyo encabezado se va al bajar', t, `${filas.length} filas, ${red(caja(t).h / innerHeight)} pantallas`, 'encabezado fijo (position: sticky)');
      for (let i = 0; i < Math.min(20, filas[0].cells.length); i++) {
        const cel = filas.map(f => f.cells[i]).filter(c => c && c.colSpan === 1 && limpio(c.innerText)), num = cel.filter(c => /^[-−–+]?[$€£]?\s?\d[\d,.\s]*\s?(%|[A-Za-z]{1,3})?$/.test(limpio(c.innerText)));
        const largos = unicos(num.map(c => limpio(c.innerText).replace(/\D/g, '').length)); if (num.length < 3 || num.length < cel.length * .8 || largos.length < 2 || /^(id|folio|a[ñn]o|year|fecha|date|tel|c[oó]digo|code|cp|zip|#|n[º°o.]*)\b/i.test(limpio(cab?.cells[i]?.innerText || ''))) continue;
        const c = num[0], que = `columna «${corto(cab?.cells[i]?.innerText || String(i + 1), 20)}»`, hoja = [...c.querySelectorAll('*')].find(x => limpio(x.innerText || '') === limpio(c.innerText)) || c;
        if (Math.abs(ancho(hoja, '1111') - ancho(hoja, '8888')) > .2) anota(AVISO, 'V-67', 'cifras de distinto ancho en una columna', c, que, 'font-variant-numeric: tabular-nums');
        if (!/right|end/.test(cs(c).textAlign) && Math.abs(primero(c)?.r - caja(c).r) > 24) anota(AVISO, 'V-63', 'columna de cifras sin alinear a la derecha', c, que, 'text-align: right, también en su encabezado');
        const g = num.find(c => /^-\d/.test(limpio(c.innerText))); if (g && es) anota(AVISO, 'V-88', 'negativo con guion en vez de signo menos', g, limpio(g.innerText), limpio(g.innerText).replace('-', '−'));
      }
    }
    regla.remove();
  }

  // ── contenido ──
  function idioma() {
    const v = ` ${limpio(textos.filter(t => !t.e.closest(CODIGO)).map(t => t.t).join(' ')).toLowerCase()} `, n = r => (v.match(r) || []).length, e = n(/ (?:el|la|los|las|de|que|en|y|una?|con|para|por|se|del|su)(?= )/g), i = n(/ (?:the|of|and|to|in|is|for|with|that|this|are|or|your)(?= )/g);
    const l = document.documentElement.lang.trim(); es = e > i * 2 && e > 4 || /^es/i.test(l) && e >= i;
    if (!l) anota(FALLA, 'V-89', 'la página no dice en qué idioma está', document.documentElement, 'sin lang', es ? '<html lang="es-MX">' : '<html lang="…">');
    else if (/^en/i.test(l) && e > 20 && e > i * 5 || /^es/i.test(l) && i > 20 && i > e * 5) anota(FALLA, 'V-89', 'el idioma declarado no es el del texto', document.documentElement, `lang="${l}"`, es ? 'es-MX' : 'en');
  }
  function contenido(bloques) {
    idioma();
    for (const e of memo.todos.filter(e => e.localName === 'img' && !e.hasAttribute('alt') && !e.closest('[aria-hidden=true],[role=presentation],[role=none]') && !e.hasAttribute('aria-label') && !e.hasAttribute('aria-labelledby') && !e.title && seVe(e) && caja(e).w > 2 && caja(e).h > 2)) anota(FALLA, 'W-1.1.1', 'imagen sin texto alternativo', e, corto((e.currentSrc || e.src).replace(/^data:.*/, 'data:').split('/').pop(), 30), 'alt="lo que muestra", o alt="" si es adorno');
    for (const e of memo.vistos) if (e.localName === 'img' && e.complete && !e.naturalWidth && /^http/.test(e.src) && new URL(e.src).host !== location.host) anota(FALLA, 'T-02', 'imagen rota', e, corto(e.src, 60), '');
    const h = memo.todos.filter(e => (/^h[1-6]$/.test(e.localName) && !e.hasAttribute('role') || e.getAttribute('role') === 'heading') && e.checkVisibility({ visibilityProperty: true }) && limpio(e.textContent)), nivel = e => +(e.getAttribute('aria-level') || e.localName[1]) || 2;
    if (h.length && !h.some(e => nivel(e) === 1)) anota(FALLA, 'W-1.3.1', 'hay encabezados pero ningún h1', h[0], `empieza en h${nivel(h[0])}`, 'un h1 que diga de qué es la página');
    else if (!h.length && textos.length > 15) anota(MIRAR, 'W-1.3.1', 'la página no tiene encabezados', null, '', 'al menos un h1');
    h.forEach((e, i) => { if (i && nivel(e) > nivel(h[i - 1]) + 1 && !e.closest('nav,aside,footer')) anota(AVISO, 'W-1.3.1', 'encabezado que se salta un nivel', e, `de h${nivel(h[i - 1])} a h${nivel(e)}`, `h${nivel(h[i - 1]) + 1}`); });
    if (!document.querySelector('meta[name=viewport]')) anota(AVISO, 'T-04', 'sin meta viewport: el teléfono la enseña encogida', null, '', '<meta name="viewport" content="width=device-width">');
    if (es) for (const b of bloques.filter(b => !b.codigo)) {
      const t = renglon(b.ts.filter(t => !t.e.closest(CODIGO))), raya = (r, regla, que, debe) => { const m = r.exec(t); if (m) anota(AVISO, regla, que, b.e, `«${corto(t.slice(Math.max(0, m.index - 12), m.index + m[0].length + 8), 34)}»`, debe); };
      raya(/\w\.\.\.(?!\.)/, 'V-86', 'tres puntos en vez de puntos suspensivos', '…'); raya(/(^|\s)--(\s|\w)|\w--\w/, 'V-22', 'guiones dobles en vez de raya', '—'); raya(/"[^"]{2,}"/, 'V-87', 'comillas rectas', '«…» o “…”');
      raya(/(^|[\s(])-\d/, 'V-88', 'negativo con guion en vez de signo menos', '−'); if (b.filas.length > 1) raya(/\d (MB|GB|KB|TB|km|kg|cm|mm|ms|h|min|%|°C)(?=[\s.,;)]|$)/, 'V-85', 'la unidad se puede separar de su cifra', 'espacio duro (&nbsp;)');
      for (const f of t.match(/[^.?!¿¡…:;»”"()]+[?!]+/g) || []) { const m = f.at(-1) === '?' ? '¿' : '¡', i = t.indexOf(f); if (/[a-záéíóúñ]{2}\s?[?!]+$/i.test(f) && !t.slice(0, i + 1).split(/[?!]/).at(-1).includes(m)) { anota(AVISO, 'V-21', `falta abrir con ${m}`, b.e, `«${corto(f)}»`, `${m}${corto(f, 20)}`); break; } }
    }
    for (const { t, c, mide, puntos } of cortados().values()) {
      const salida_ = [t.e, c, padre(c)].some(e => e && (e.title || e.getAttribute('aria-label') || e.matches('a[href],[aria-describedby],summary') || e.closest('a[href]'))) || [...(padre(c) || c).querySelectorAll('button,a,summary')].some(b => /m[aá]s|complet|expand|todo|more|full|show/i.test(b.innerText));
      if (!salida_) anota(AVISO, 'V-90', 'texto cortado sin forma de verlo completo', t.e, mide + (puntos ? ' (…)' : ''), 'que quepa, que baje de renglón o que se pueda abrir');
    }
    for (const e of memo.vistos.filter(e => e.localName === 'iframe' && caja(e).w > 60)) anota(MIRAR, 'T-05', 'un marco (iframe) que no se midió por dentro', e, '', 'mide su dirección aparte');
  }
  function movimiento() {
    const seg = s => s.split(',').map(x => parseFloat(x) * (/ms/.test(x) ? 1 : 1000));
    for (const e of memo.vistos) {
      const s = cs(e), d = seg(s.transitionDuration), ps = s.transitionProperty.split(', '), max = Math.max(...d); if (!max) continue;
      if (ps.some((p, i) => p === 'all' && d[i % d.length])) anota(AVISO, 'V-71', 'transition: all', e, `${max} ms`, 'solo lo que cambia: opacity, transform, color');
      const mueve = ps.filter((p, i) => /^(width|height|top|left|right|bottom|margin|padding|font-size|(min|max)-(width|height))/.test(p) && d[i % d.length]);
      if (mueve.length) anota(AVISO, 'I-41', 'anima algo que recoloca la página', e, unicos(mueve).join(', '), 'transform y opacity');
      if (max > 500 && e.matches(CONTROL)) anota(AVISO, 'I-38', 'respuesta lenta en un control', e, `${max} ms`, '70 a 240 ms');
    }
  }
  function principales(controles) {
    const zonas = new Map();
    for (const c of controles) {
      const s = cs(c.e), b = rgba(s.backgroundColor); if (!c.e.matches('button,a,[role=button],[type=submit]') || c.e.closest('table,pre,[role=tablist],[role=toolbar],[role=group]') || c.e.matches('[aria-pressed],[aria-selected],[role=tab]') || b[3] < .9 || oklch(b)[1] < .06 || c.h < 24 || !nombre(c.e) || oklch(b)[0] > .85) continue;
      const z = c.e.closest('form,dialog,[role=dialog],article,li,header,nav,footer,section,aside,main,body'), k = hex(b); if (/cookie/i.test(z.textContent.slice(0, 400))) continue;          // ahí aceptar y rechazar deben pesar lo mismo
      (zonas.get(z) || zonas.set(z, new Map()).get(z)).set(nombre(c.e), { e: c.e, k });
    }
    for (const m of zonas.values()) { const xs = [...m.values()], x = xs.find(a => xs.filter(b => b.k === a.k).length > 1); if (x) { const i = xs.filter(b => b.k === x.k); anota(AVISO, 'V-47', 'más de una acción principal en la misma zona', x.e, i.slice(0, 4).map(a => `«${nombre(a.e)}»`).join(', '), 'una llena; las demás, de contorno o texto'); } }
  }
  function plantilla(bloques) {
    const r = [], v = memo.vistos, hay = (n, que) => n && r.push(que), morado = c => { const [, C, H] = oklch(c); return C > .08 && H > 270 && H < 325; }, azul = c => { const [, C, H] = oklch(c); return C > .08 && H > 225 && H < 325; };
    const tarj = v.filter(e => { const s = cs(e), k = caja(e); return pintado(e) && px(s.borderTopLeftRadius) >= 6 && k.w > 140 && k.h > 70 && !e.matches(CONTROL + ',img,pre,table') && textos.some(t => dentro(e, t.e)); });
    hay(v.some(e => { const g = cs(e).backgroundImage; if (!/gradient/.test(g)) return false; const c = colores(g); return c.some(morado) && c.filter(azul).length > 1; }), 'degradado morado-azul');
    hay(v.some(e => /text/.test(cs(e).backgroundClip) && /gradient/.test(cs(e).backgroundImage)), 'texto con degradado');
    hay(tarj.filter(e => { const s = cs(e); return px(s.borderLeftWidth) >= 3 && px(s.borderRightWidth) < 3 && oklch(rgba(s.borderLeftColor))[1] > .06; }).length > 1, 'tarjetas con franja de color');
    const tit = v.filter(e => /^h[1-3]$/.test(e.localName)), alzado = tit.filter(e => { const a = e.previousElementSibling; return a && memo.sVistos.has(a) && limpio(a.textContent).length < 40 && (cs(a).textTransform === 'uppercase' || /^[^a-z]{4,}$/.test(limpio(a.textContent))) && px(cs(a).letterSpacing) > .4; });
    hay(alzado.length > 1 && alzado.length >= tit.length * .4, 'etiqueta en mayúsculas sobre cada título');
    const emo = v.filter(e => !e.children.length && /^\p{Extended_Pictographic}\ufe0f?$/u.test(limpio(e.textContent)) || /^(h[1-4]|button)$/.test(e.localName) && /^\p{Extended_Pictographic}/u.test(limpio(e.textContent))); hay(emo.length > 2, `emojis como íconos (${emo.length})`);
    const lar = bloques.filter(b => !b.codigo && b.t.length > 25 && !b.e.closest('td,th,button')); hay(lar.length > 5 && lar.filter(b => cs(b.e).textAlign === 'center').length > lar.length * .7, 'todo centrado');
    const firma = e => { const s = cs(e); return [s.borderTopLeftRadius, s.backgroundColor, s.boxShadow, s.paddingTop].join(); }, enT = lar.filter(b => tarj.some(t => dentro(t, b.e))).length;
    hay(tarj.length > 5 && unicos(tarj.map(firma)).length < 3 && enT > lar.length * .7, 'todo en tarjetas iguales');
    const rad = v.filter(e => pintado(e) && px(cs(e).borderTopLeftRadius) && caja(e).h > 20).map(e => cs(e).borderTopLeftRadius); hay(rad.length > 11 && unicos(rad).length === 1 && px(rad[0]) >= 8, `un solo radio para todo (${rad[0]})`);
    hay(v.filter(e => /blur/.test(cs(e).backdropFilter) && !/fixed|sticky/.test(cs(e).position)).length > 1, 'vidrio esmerilado');
    hay(v.filter(e => (cs(e).boxShadow.match(/(-?[\d.]+)px (-?[\d.]+)px ([\d.]+)px/g) || []).some(s => px(s.split(' ')[2]) >= 40) && !e.matches('dialog,[role=dialog],[popover]')).length > 1, 'sombras difusas enormes');
    hay(unicos(v.map(padre).filter(Boolean)).some(p => { const h = [...p.children].filter(e => memo.sVistos.has(e)); return [3, 6].includes(h.length) && Math.abs(caja(h[0]).t - caja(h[2]).t) < 2 && h.every(e => { const t = e.querySelector('h2,h3,h4'), i = t && [...e.querySelectorAll('svg,img,i,span,div')].find(x => caja(x).w < 80 && caja(x).w > 10 && caja(x).b <= caja(t).t + 2); return i && e.querySelector('p') && !e.querySelector('img[width="400"]'); }); }), 'tres columnas de ícono, título y párrafo');
    const cif = bloques.filter(b => b.tam >= 28 && /^[+~<>]?[$€]?\d[\d.,]*\s?(\+|%|x|[KMB]\+?|ms|h|min)?$/i.test(b.t) && b.e.nextElementSibling && px(cs(b.e.nextElementSibling).fontSize) < b.tam * .6); hay(cif.length > 2, `cifra gigante con etiqueta chica (${cif.length})`);
    return r;
  }

  // ── lo que llama ojo.py ──
  function prepara(m) {
    modo = m; salida = []; dueños = []; memo = { cs: new Map(), corte: new Map() }; scrollTo({ top: 0, left: 0, behavior: 'instant' });
    const p = document.createElement('div'); p.style.cssText = 'all:initial;background:Canvas;color-scheme:' + getComputedStyle(document.documentElement).colorScheme; document.documentElement.append(p); memo.papel = [...rgba(getComputedStyle(p).backgroundColor)]; p.remove();
    memo.todos = todos(document.body); memo.vistos = memo.todos.filter(e => { const k = e.getBoundingClientRect(); return k.width > 1 && k.height > 1 && seVe(e) && area(cruza(caja(e), recorte(e))) > 1; }); memo.sVistos = new Set(memo.vistos); textos = leeTextos();
  }
  function mide(m, soloColor) {
    prepara(m); let r = [], hay = true;
    if (!soloColor) { const b = porBloque(), c = blancos(); hay = textos.some(t => t.ve > 0) || c.some(({ k }) => k.r > 0 && k.b > 0); contenido(b); desborde(); letra(b); radios(); alineacion(c); grupos(); tablas(); movimiento(); principales(c); r = plantilla(b); }
    consistencia(); if (soloColor) salida = salida.filter(h => h.tema);
    porPantallas(soloColor); return { hallazgos: salida, plantilla: r, hay };
  }
  const soloDesborde = () => { prepara('operar'); desborde(); return salida; };
  const cuadro = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  /** WCAG 1.4.12: se fuerza el espaciado y se reporta solo lo que se corta por eso. */
  async function espacia() {
    prepara('operar'); const antes = cortados(), dos = new Set(cruces(textos).map(p => p[0].n)),
      quita = pone('*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}'); await cuadro(); prepara('operar');
    for (const [n, { t, c, mide: m, puntos }] of cortados()) if (!antes.has(n)) anota(puntos ? AVISO : FALLA, 'V-06', 'se corta si la persona agranda el espaciado', t.e, `${m} en ${sel(c)}`, /ancho/.test(m) ? 'que baje de renglón: overflow-wrap, sin nowrap' : 'que la caja crezca: min-height, no height', { foto: 0 });
    for (const [a, b] of cruces(textos)) if (!dos.has(a.n) && !a.e.closest('svg') && ![a.e, ...cadena(a.e), b.e, ...cadena(b.e)].some(x => /absolute|fixed|sticky/.test(cs(x).position))) anota(MIRAR, 'V-06', 'se encima si la persona agranda el espaciado', a.e, `con «${corto(b.t, 24)}»`, 'que la caja crezca');
    quita(); return salida;
  }
  /** Lo que tiene clic y no llega con teclado. `oyentes` es getEventListeners, que solo existe para el que depura. */
  function soloClic(oyentes) {
    prepara('operar');
    for (const e of memo.vistos) {
      if (e.matches(CONTROL + ',label,option,html,body,video,audio,canvas,iframe,details') || e.closest('a[href],button,label,summary,select,svg svg') || e.tabIndex >= 0 || e.isContentEditable) continue;
      const o = oyentes(e), k = ['click', 'mousedown', 'pointerdown', 'mouseup'].filter(x => o[x]?.length), mano = cs(e).cursor === 'pointer' && cs(padre(e) || e).cursor !== 'pointer'; if (!k.length && !mano || !nombre(e)) continue;
      if (e.querySelector(CONTROL + ',[tabindex]') || e.closest('[tabindex="0"],[role=listbox],[role=menu],[role=tree],[role=grid]') || document.querySelector(`[aria-controls="${CSS.escape(e.id || '¬')}"]`)) continue;
      if (k.length && cs(e).cursor === 'pointer') anota(FALLA, 'I-14', 'solo responde al clic: con teclado no se llega', e, `<${e.localName}> con ${k[0]}`, 'un <button>, o un <a> si lleva a otro lado');
      else if (mano) anota(MIRAR, 'I-14', 'parece que se puede picar y no se llega con teclado', e, `<${e.localName}> con cursor de mano`, 'un <button>, o quitar la mano');
    }
    return salida;
  }
  function sinNombre(rol) {
    memo ??= { cs: new Map(), corte: new Map() }; salida = []; const e = this; if (!seVe(e) && !e.matches('input') || !caja(e).w || e.closest('[aria-hidden=true]')) return salida;
    const campo = /textbox|combobox|searchbox|spinbutton|listbox|slider|checkbox|radio|switch/i.test(rol), icono = pieza(e.querySelector('svg,img,i') || e);
    anota(FALLA, campo ? 'W-3.3.2' : 'W-4.1.2', campo ? 'campo sin etiqueta' : 'control sin nombre: un lector de pantalla solo dice «botón» o «enlace»', e, campo ? `<${e.localName}>` : `solo trae ${icono}`, campo ? '<label for="…">' : 'texto visible o aria-label', { foto: 1 }); return salida;
  }
  function soloEjemplo() {
    prepara('operar');
    for (const e of memo.vistos) if (e.matches('input,textarea') && e.placeholder && !e.labels?.length && !['aria-label', 'aria-labelledby', 'title'].some(a => e.getAttribute(a))) anota(AVISO, 'I-21', 'campo cuya única etiqueta es el texto de ejemplo', e, `placeholder="${corto(e.placeholder, 24)}"`, 'una <label> que no se borre al escribir');
    return salida;
  }

  /** Lleva a la vista el hallazgo `i` y dice qué recorte fotografiar. */
  function acerca(i, aire = 0) {
    const e = dueños[i]; if (!e?.isConnected) return null; e.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
    const k = !aire && e.getClientRects()[0] || e.getBoundingClientRect(), x = Math.max(0, k.left - aire), y = Math.max(0, k.top - aire), width = Math.min(innerWidth, k.right + aire, x + 640) - x, height = Math.min(innerHeight, k.bottom + aire, y + 320) - y;
    return width > 2 && height > 2 ? { x, y, width, height } : null;
  }

  // ── foco y cursor ──
  let quietud, vistas, foco;
  const quieto = () => { quietud = pone('*,*::before,*::after{transition:none!important;caret-color:transparent!important;scroll-behavior:auto!important}'); vistas = []; foco = null; memo = { cs: new Map(), corte: new Map() }; scrollTo(0, 0); };
  const tabulables = () => todos(document.body).filter(e => e.tabIndex >= 0 && !e.disabled && e.matches(CONTROL + ',[tabindex]') && seVe(e) && caja(e).w > 1 && !(e.type === 'radio')).length;
  function enfocado() {
    let e = document.activeElement; while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement; if (!e || e === document.body || e === document.documentElement) return null;
    memo = { cs: new Map(), corte: new Map() }; foco = e; let n = vistas.indexOf(e); const repetido = n >= 0; if (!repetido) n = vistas.push(e) - 1;
    let c = e; const oculto = x => !seVe(x) || caja(x).w <= 2 || caja(x).h <= 2 || !area(cruza(caja(x), recorte(x))) || caja(x).r <= 0 || caja(x).b <= 0; const solo = oculto(e); if (solo) c = e.labels?.[0] || padre(e) || e;
    const k = c.getBoundingClientRect(), z = { x: Math.max(0, k.left - 7), y: Math.max(0, k.top - 7) }; z.width = Math.min(innerWidth, k.right + 7, z.x + 700) - z.x; z.height = Math.min(innerHeight, k.bottom + 7, z.y + 260) - z.y;
    const pts = [[.5, .5], [.1, .2], [.9, .2], [.1, .8], [.9, .8]].map(([a, b]) => document.elementFromPoint(k.left + k.width * a, k.top + k.height * b)), tapa = !solo && k.top >= 0 && k.bottom <= innerHeight && pts.every(p => p && !dentro(c, p) && !dentro(p, c) && [p, ...cadena(p)].some(q => /fixed|sticky/.test(cs(q).position))) && pts[0];
    const f = fondosDe(padre(e) || e); return { n, repetido, firma: [e.localName, e.type, e.className?.baseVal ?? e.className, f, solo].join('|'), zona: z.width > 4 && z.height > 4 ? z : null, solo, campo: e.matches('textarea,input:not([type=checkbox],[type=radio],[type=button],[type=submit],[type=range],[type=color],[type=file])'), marco: /^(iframe|video|audio)$/.test(e.localName), modal: !!e.closest('dialog,[role=dialog],[aria-modal=true],[role=menu]'), tapa: tapa ? sel(tapa) : '' };
  }
  const cadena = e => { const r = []; while ((e = padre(e))) r.push(e); return r; }, fondosDe = e => { for (; e; e = padre(e)) { const b = cs(e).backgroundColor; if (rgba(b)[3] > .5) return b; } return ''; };
  const suelta = () => { foco?.blur(); return cuadro(); }, retoma = () => foco?.isConnected && foco.focus({ preventScroll: true });
  function delFoco(clase, regla, que, mide_, debe) { salida = []; memo = { cs: new Map(), corte: new Map() }; anota(clase, regla, que, foco, mide_, debe, { foto: 1 }); return salida; }
  const imagen = async b64 => { const m = await createImageBitmap(new Blob([Uint8Array.from(atob(b64), c => c.charCodeAt(0))])), x = new OffscreenCanvas(m.width, m.height).getContext('2d'); x.drawImage(m, 0, 0); return x.getImageData(0, 0, m.width, m.height).data; };
  /** Cuántos puntos cambian entre dos fotos y cuánto contraste gana el cambio (casi el más alto, para que no decida un solo punto). */
  async function difiere(a, b) {
    const [p, q] = [await imagen(a), await imagen(b)], r = []; for (let i = 0; i < p.length; i += 4) if (Math.abs(p[i] - q[i]) + Math.abs(p[i + 1] - q[i + 1]) + Math.abs(p[i + 2] - q[i + 2]) > 12) r.push(wcag([p[i], p[i + 1], p[i + 2]], [q[i], q[i + 1], q[i + 2]]));
    r.sort((x, y) => x - y); return [r.length, r.length ? red(r[Math.floor(r.length * .97)], 2) : 1];
  }
  /** El color que más se repite en una foto: el fondo de verdad, pintado por el navegador. */
  async function dominante(a) { const p = await imagen(a), m = new Map(); for (let i = 0; i < p.length; i += 4) { const k = p[i] << 16 | p[i + 1] << 8 | p[i + 2]; m.set(k, (m.get(k) || 0) + 1); } return '#' + [...m].sort((x, y) => y[1] - x[1])[0][0].toString(16).padStart(6, '0'); }
  let encima;
  function paraHover() {
    prepara('operar'); const f = new Map(); for (const e of memo.vistos) if (e.matches(CONTROL + ',tr,li') && !apagado(e)) { const k = [e.localName, e.className?.baseVal ?? e.className, padre(e)?.className].join(); if (!f.has(k)) f.set(k, e); }
    encima = [...f.values()].slice(0, 30); return encima.length;
  }
  const vecinos = e => { const r = []; for (let a = e, i = 0; a && i < 3; a = padre(a), i++) for (const x of [a.previousElementSibling, a.nextElementSibling]) if (x && caja(x).w && caja(x).h) r.push(x); return r; };
  function antes(i) { const e = encima[i]; if (!e.isConnected) return null; e.scrollIntoView({ block: 'center', behavior: 'instant' }); const k = e.getBoundingClientRect(); encima.v = vecinos(e).map(x => [x, x.getBoundingClientRect()]); encima.p = getComputedStyle(e).fontWeight; const p = [k.left + Math.min(k.width / 2, 40), k.top + k.height / 2]; return dentro(e, document.elementFromPoint(...p)) ? p : null; }
  function despues(i) {
    const e = encima[i]; salida = []; memo = { cs: new Map(), corte: new Map() };
    const m = encima.v.find(([x, k]) => { const q = x.getBoundingClientRect(); return x.isConnected && q.width && (Math.abs(q.left - k.left) > .6 || Math.abs(q.top - k.top) > .6); }), w = getComputedStyle(e).fontWeight;
    if (w !== encima.p) anota(AVISO, 'V-69', 'cambia de grosor al pasar el cursor', e, `${encima.p} → ${w}`, 'el mismo peso; cambia color o fondo'); else if (m) anota(AVISO, 'V-70', 'mueve a sus vecinos al pasar el cursor', e, `se corre «${nombre(m[0])}»`, '0 px');
    return salida;
  }

  // ── carga y animación ──
  const cls = () => cuadro().then(() => new Promise(r => { let s = 0, peor = null, max = 0; try { new PerformanceObserver(l => { for (const x of l.getEntries()) if (!x.hadRecentInput) { s += x.value; if (x.value > max) { max = x.value; peor = x.sources?.find(f => f.node?.nodeType === 1)?.node || peor; } } }).observe({ type: 'layout-shift', buffered: true }); } catch { } setTimeout(() => { memo = { cs: new Map(), corte: new Map() }; salida = []; if (s > .1) anota(AVISO, 'V-96', 'la página brinca al cargar', peor?.isConnected ? peor : null, `CLS ${red(s, 2)}`, '0.1 o menos: reserva el espacio'); r(salida); }, 60); }));
  async function asienta() {
    for (let y = 0, i = 0; y < document.documentElement.scrollHeight && i < 40; y += innerHeight * .8, i++) { scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 12)); }
    scrollTo({ top: 0, behavior: 'instant' }); await Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 1500))]); acaba(); await cuadro();
  }
  function acaba() { for (const a of document.getAnimations()) try { a.effect.getComputedTiming().endTime === Infinity || a.timeline !== document.timeline ? 0 : a.finish(); } catch { } }
  function sigueMoviendo() {
    prepara('operar');
    for (const a of document.getAnimations()) { const e = a.effect?.target, t = a.effect?.getComputedTiming(); if (a.playState !== 'running' || !e || !seVe(e) || a.timeline !== document.timeline || a instanceof CSSTransition || t.endTime < 5000) continue; if (a.effect.getKeyframes().some(k => k.transform || k.translate || k.scale || k.rotate || k.left || k.top || k.backgroundPosition)) anota(AVISO, 'I-42', 'se sigue moviendo aunque la persona pidió menos movimiento', e, a.animationName || 'animación', '@media (prefers-reduced-motion: reduce)'); }
    return salida;
  }
  /** Una firma de los colores: si en oscuro sale igual, la página no tiene oscuro y no se mide dos veces. */
  const firmaColor = () => { const r = []; for (const e of todos(document.documentElement).slice(0, 1500)) { const s = getComputedStyle(e); r.push(s.color, s.backgroundColor); } return r.concat(getComputedStyle(document.documentElement).backgroundColor, getComputedStyle(document.documentElement).colorScheme).join(); };
  /** Una página de un solo archivo que nunca menciona el tema no puede tener oscuro: se ahorra cargarla otra vez. */
  const sinOscuro = () => !document.querySelector('script[src],link[rel~=stylesheet]') && !/color-scheme|light-dark\(/.test(document.documentElement.outerHTML);
  return { mide, acerca, cuantas: () => vistas.length, soloDesborde, espacia, soloClic, sinNombre, soloEjemplo, quieto, sueltaTodo: () => quietud?.(), tabulables, enfocado, suelta, retoma, sinOscuro, delFoco, difiere, dominante, paraHover, antes, despues, cls, asienta, acaba, sigueMoviendo, firmaColor };
})();
