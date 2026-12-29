/* Kit: drawing, routing and flashcard helpers for revision decks. It has NO look of its own.

Set the look through Kit.style and the deck's CSS:
  Kit.style({ink, paper, sw, r, node, tip, size})   colours may be CSS vars: 'var(--ink)'
  CSS the deck must supply:  .ma (maths italic face)   svg text{white-space:pre}   section{display:none} section.on{…}

DRAWING: every function returns an SVG string; join them and set svg.innerHTML.
  text(x,y,str,{size,w,a,c,cls})   *x* = maths italic, _{0} = subscript, e.g. '*q*_{0} is marked'. a: start|middle|end
  rect(x,y,w,h,{f,s,sw,r,d})  circle(x,y,r,{…})  line(x0,y0,x1,y1,{…})  path(d,{…})   f fill, s stroke, d dashes
  arrow(x0,y0,x1,y1,{via:[cx,cy],s,sw,d})          straight, or curved through a control point
  node([x,y],label,{on,acc})  edge(a,b,label,{bend,s,dx,dy})  loop(a,label,{down,s})     graphs and automata
  plot(fn,x0,x1,X,Y,n)                             path data for y=fn(x), X and Y map values to pixels
  hit(id,inner,name)                               makes a drawing clickable; pad it with a transparent shape
  onHit(svg,fn)                                    fn(id) on click, Enter or Space
  onDrag(svg,fn)                                   fn(id,x,y) while dragging a hit, in viewBox units
  link(el,fn)                                      linked views. Anything inside el with data-link="id [more ids]" gets class .lit
                                                   when one of its ids is active. Pointing at it, or tapping to keep it, activates its FIRST id.
                                                   fn(id|null) updates a caption; it must not redraw. Returns {mark,clear}: call mark() after a redraw.

DECK
  slides({onChange(i,section,sections)})           routing, arrow keys, #hash, Ctrl K search. Draw your own navigation in onChange.
  go(i | 'id')                                     [data-go="next|prev|<id>"] buttons are wired automatically
  cards(el,[[question,answer],…],{show,hide})      el holds .q .a [data-show] [data-next] and optionally .n
  Search is a <dialog class="jump">: style .jump, .jump input, .jump button in the deck. */
window.Kit = (() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const S = {ink: '#111', paper: '#fff', sw: 3, r: 12, node: 38, tip: 16, size: 26};
  const style = o => Object.assign(S, o);
  const esc = t => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const un = (x, y) => { const l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
  const at = (o, f) => `fill="${o.f ?? f}" stroke="${o.s ?? S.ink}" stroke-width="${o.sw ?? S.sw}"${o.d ? ` stroke-dasharray="${o.d}"` : ''}${o.o != null ? ` opacity="${o.o}"` : ''}`;

  const text = (x, y, str, o = {}) => {
    const z = o.size || S.size; let sub = false;
    const t = String(str).split(/(\*[^*]+\*|_\{[^}]+\})/).filter(Boolean).map(p => {
      if (p.startsWith('_{')) { sub = true; return `<tspan dy="${z * .24}" font-size="${z * .68}">${esc(p.slice(2, -1))}</tspan>`; }
      const dy = sub ? ` dy="${-z * .24}"` : ''; sub = false;
      return p[0] == '*' && p.length > 2 ? `<tspan${dy} class="ma" font-style="italic">${esc(p.slice(1, -1))}</tspan>` : `<tspan${dy}>${esc(p)}</tspan>`;
    }).join('');
    return `<text x="${x}" y="${y}" font-size="${z}" font-weight="${o.w || 500}" text-anchor="${o.a || 'middle'}" fill="${o.c || S.ink}"${o.cls ? ` class="${o.cls}"` : ''}>${t}</text>`;
  };
  const rect = (x, y, w, h, o = {}) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${o.r ?? S.r}" ${at(o, S.paper)}/>`;
  const circle = (x, y, r, o = {}) => `<circle cx="${x}" cy="${y}" r="${r}" ${at(o, S.paper)}/>`;
  const line = (x0, y0, x1, y1, o = {}) => `<line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}" ${at(o, 'none')}/>`;
  const path = (d, o = {}) => `<path d="${d}" stroke-linejoin="round" ${at(o, 'none')}/>`;
  const tip = (x, y, ux, uy, c) => { const t = S.tip, h = t * .55; return `<path d="M${x} ${y}L${x - ux * t - uy * h} ${y - uy * t + ux * h}L${x - ux * t + uy * h} ${y - uy * t - ux * h}Z" fill="${c}"/>`; };
  const arrow = (x0, y0, x1, y1, o = {}) => {
    const [cx, cy] = o.via || [(x0 + x1) / 2, (y0 + y1) / 2], [ux, uy] = un(x1 - cx, y1 - cy), b = S.tip * .75;
    return path(`M${x0} ${y0}Q${cx} ${cy} ${x1 - ux * b} ${y1 - uy * b}`, o) + tip(x1, y1, ux, uy, o.s || S.ink);
  };
  const node = ([x, y], label, o = {}) => circle(x, y, S.node, {f: o.on ? S.ink : S.paper}) + (o.acc ? circle(x, y, S.node - 7, {f: 'none', s: o.on ? S.paper : S.ink, sw: S.sw * .8}) : '') + text(x, y + 9, label, {c: o.on ? S.paper : S.ink});
  // bend > 0 curves the edge to one side, so a→b and b→a with the same bend don't overlap
  const edge = (a, b, label = '', o = {}) => {
    const n = o.bend || 0, [ux, uy] = un(b[0] - a[0], b[1] - a[1]), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, cx = mx + uy * n, cy = my - ux * n;
    const [sx, sy] = un(cx - a[0], cy - a[1]), [ex, ey] = un(b[0] - cx, b[1] - cy), r = S.node + 3, s = n < 0 ? -1 : 1;
    return arrow(a[0] + sx * r, a[1] + sy * r, b[0] - ex * r, b[1] - ey * r, {...o, via: [cx, cy]})
      + (label && text(mx + uy * (n / 2 + 20 * s) + (o.dx || 0), my - ux * (n / 2 + 20 * s) + 9 + (o.dy || 0), label, {c: o.s}));
  };
  const loop = ([x, y], label = '', o = {}) => {
    const s = o.down ? 1 : -1, r = S.node + 3, c = o.s || S.ink, dx = Math.sin(.42) * r, y0 = y + s * Math.cos(.42) * r, k = y + s * (r + 66), [ux, uy] = un(dx - 44, y0 - k), b = S.tip * .75;
    return path(`M${x - dx} ${y0}C${x - 44} ${k} ${x + 44} ${k} ${x + dx - ux * b} ${y0 - uy * b}`, o) + tip(x + dx, y0, ux, uy, c) + (label && text(x, k + (o.down ? 18 : 2), label, {c: o.s}));
  };
  const plot = (fn, x0, x1, X, Y, n = 200) => Array.from({length: n + 1}, (_, i) => { const x = x0 + (x1 - x0) * i / n; return (i ? 'L' : 'M') + X(x).toFixed(1) + ' ' + Y(fn(x)).toFixed(1); }).join('');

  const hit = (id, inner, name) => `<g data-hit="${id}" tabindex="0" role="button" aria-label="${esc(name || id).replace(/"/g, '&quot;')}" style="cursor:pointer">${inner}</g>`;
  const onHit = (svg, fn) => {
    svg.addEventListener('click', e => { const g = e.target.closest('[data-hit]'); if (g) fn(g.dataset.hit); });
    svg.addEventListener('keydown', e => {
      const g = e.target.closest('[data-hit]'); if (!g || (e.key != 'Enter' && e.key != ' ')) return;
      e.preventDefault(); e.stopPropagation(); const id = g.dataset.hit; fn(id); $(`[data-hit="${id}"]`, svg)?.focus();
    });
  };
  const onDrag = (svg, fn) => {
    let id = null; svg.style.touchAction = 'none';
    const at = e => new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.getScreenCTM().inverse());
    svg.addEventListener('pointerdown', e => { const g = e.target.closest('[data-hit]'); if (g) { id = g.dataset.hit; svg.setPointerCapture(e.pointerId); } });
    svg.addEventListener('pointermove', e => { if (id != null) { const p = at(e); fn(id, p.x, p.y); } });
    for (const t of ['pointerup', 'pointercancel']) svg.addEventListener(t, () => id = null);
  };

  const link = (el, fn = () => {}) => {
    let hov = null, pin = null;
    const ids = e => e.dataset.link.split(' '), of = e => { const n = e.target.closest('[data-link]'); return n && el.contains(n) ? ids(n)[0] : null; };
    const mark = () => {
      const on = hov ?? pin, seen = new Set();
      $$('[data-link]', el).forEach(e => {
        const l = ids(e); e.classList.toggle('lit', on != null && l.includes(on));
        if (!seen.has(l[0])) { seen.add(l[0]); if (!e.hasAttribute('tabindex')) e.setAttribute('tabindex', '0'); }
      });
      fn(on);
    };
    const over = id => { if (id !== hov) { hov = id; mark(); } }, keep = id => { if (id != null) { pin = pin == id ? null : id; mark(); } };
    el.addEventListener('pointerover', e => { if (e.pointerType != 'touch') over(of(e)); });
    el.addEventListener('pointerleave', () => over(null));
    el.addEventListener('focusin', e => { if (e.target.matches(':focus-visible')) over(of(e)); });
    el.addEventListener('focusout', () => over(null));
    el.addEventListener('click', e => keep(of(e)));
    el.addEventListener('keydown', e => { if ((e.key == 'Enter' || e.key == ' ') && e.target.matches('[data-link]')) { e.preventDefault(); keep(of(e)); } });
    mark(); return {mark, clear() { hov = pin = null; mark(); }};
  };

  let sec = [], cur = 0, cb = () => {};
  const go = t => {
    const i = typeof t == 'string' ? sec.findIndex(s => s.id == t) : t; if (i < 0) return;
    cur = Math.max(0, Math.min(sec.length - 1, i));
    sec.forEach((s, j) => s.classList.toggle('on', j == cur)); sec[cur].scrollTop = 0;
    try { history.replaceState(null, '', '#' + sec[cur].id); } catch {}
    $$('[data-go=prev]').forEach(b => b.disabled = !cur); $$('[data-go=next]').forEach(b => b.disabled = cur == sec.length - 1);
    cb(cur, sec[cur], sec);
  };
  const slides = ({onChange} = {}) => {
    sec = $$('section[data-t]'); cb = onChange || cb;
    const d = document.createElement('dialog'); d.className = 'jump'; d.innerHTML = '<input type="search" aria-label="Find a slide" placeholder="Find a slide"><div></div>'; document.body.append(d);
    const q = $('input', d), out = $('div', d), words = sec.map(s => (s.dataset.t + ' ' + s.textContent).toLowerCase());
    const find = () => { const v = q.value.trim().toLowerCase(); out.replaceChildren(...sec.flatMap((s, i) => { if (v && !words[i].includes(v)) return []; const b = document.createElement('button'); b.textContent = $('h1,h2', s)?.textContent || s.dataset.t; b.onclick = () => { d.close(); go(i); }; return [b]; })); };
    q.oninput = find; q.onkeydown = e => { if (e.key == 'Enter') { e.preventDefault(); $('button', out)?.click(); } };
    const jump = () => { q.value = ''; find(); d.showModal(); q.focus(); };
    document.addEventListener('click', e => { const g = e.target.closest('[data-go]')?.dataset.go; if (g) g == 'next' ? go(cur + 1) : g == 'prev' ? go(cur - 1) : g == 'find' ? jump() : go(g); });
    addEventListener('keydown', e => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() == 'k') { e.preventDefault(); if (!d.open) jump(); return; }
      if (d.open || e.ctrlKey || e.altKey || e.metaKey || e.target.matches('input,select,textarea')) return;
      const to = {ArrowRight: cur + 1, PageDown: cur + 1, ArrowLeft: cur - 1, PageUp: cur - 1, Home: 0, End: sec.length - 1}[e.key];
      if (to != null) { e.preventDefault(); go(to); }
    });
    const start = () => go(Math.max(0, sec.findIndex(s => '#' + s.id == location.hash)));
    addEventListener('hashchange', start); start();
  };
  const cards = (el, list, {show = 'Show answer', hide = 'Hide answer'} = {}) => {
    const q = $('.q', el), a = $('.a', el), b = $('[data-show]', el), n = $('.n', el); let i = 0;
    const draw = () => { q.innerHTML = list[i][0]; a.innerHTML = list[i][1]; a.hidden = true; b.textContent = show; if (n) n.textContent = `${i + 1} of ${list.length}`; };
    b.onclick = () => { a.hidden = !a.hidden; b.textContent = a.hidden ? show : hide; };
    $('[data-next]', el).onclick = () => { i = (i + 1) % list.length; draw(); }; draw();
  };
  return {$, $$, style, text, rect, circle, line, path, arrow, node, edge, loop, plot, hit, onHit, onDrag, link, slides, go, cards};
})();
