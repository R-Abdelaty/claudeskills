/* Added to preview.html only. In the browser: await deckCheck()
   Reports, slide by slide, what is measurably wrong at the current window size. It can't see labels sitting on
   arrows, ugly layouts or wrong answers, so still look at every slide. */
window.deckCheck = async () => {
  const out = [], vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const start = location.hash.slice(1), name = e => `"${(e.textContent || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 32)}"`;
  const sections = [...document.querySelectorAll('section[data-t]')];
  for (const s of sections) {
    Kit.go(s.id); void s.offsetHeight; await new Promise(r => setTimeout(r, 60));
    const say = m => out.push(`${s.id}: ${m}`);
    if (document.documentElement.scrollWidth > innerWidth + 1) say('page scrolls sideways');
    const els = [s, ...s.querySelectorAll('*')].filter(vis);
    for (const e of els) if (!e.closest('svg') && e.scrollWidth > e.clientWidth + 2 && e.clientWidth && getComputedStyle(e).overflowX != 'visible') say(`${e.tagName.toLowerCase()}.${e.className} is ${e.scrollWidth - e.clientWidth}px too wide`);
    if (innerWidth > 900) for (const e of els) if (!e.closest('svg') && /auto|scroll/.test(getComputedStyle(e).overflowY) && e.scrollHeight > e.clientHeight + 2) say(`needs ${e.scrollHeight - e.clientHeight}px of scrolling on a laptop`);
    // anything cut off by a clipping ancestor
    for (const e of s.querySelectorAll('svg,canvas,img,button,svg text')) {
      if (!vis(e)) continue;
      const r = e.getBoundingClientRect();
      for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
        if (p.namespaceURI.endsWith('svg') && p.tagName != 'svg') continue;
        const o = getComputedStyle(p); if (!/hidden|clip/.test(o.overflowX + o.overflowY)) { if (/auto|scroll/.test(o.overflowY)) break; continue; }
        const b = p.getBoundingClientRect();
        if (r.bottom > b.bottom + 2 || r.right > b.right + 2 || r.left < b.left - 2 || r.top < b.top - 2) say(`${name(e)} is cut off`);
        break;
      }
    }
    for (const svg of s.querySelectorAll('svg')) {
      if (!vis(svg)) continue;
      const k = svg.getScreenCTM()?.a || 1, T = [...svg.querySelectorAll('text')].filter(vis), B = T.map(t => t.getBoundingClientRect());
      const small = T.filter(t => parseFloat(getComputedStyle(t).fontSize) * k < 11); if (small.length) say(`${small.length} diagram labels under 11px, e.g. ${name(small[0])}`);
      B.forEach((a, i) => B.slice(i + 1).forEach((b, j) => { const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (w > 3 && h > Math.min(a.height, b.height) * .35) say(`labels overlap: ${name(T[i])} and ${name(T[i + 1 + j])}`); }));
    }
    // short names drawn in a diagram that the slide's own words never mention: "who is w?"
    if (!s.dataset.role) {
      const c = s.cloneNode(true); c.querySelectorAll('svg,script').forEach(x => x.remove());
      const names = t => t.match(/\b(?:[A-Za-z]\d{0,2}|[A-Z]{2,5}\d?)\b/g) || [], known = new Set(names(c.textContent)), skip = /^(?:[aAI]|AND|OR|NOT|XOR|OK)$/;
      const lost = [...new Set([...s.querySelectorAll('svg text')].flatMap(t => names(t.textContent)))].filter(n => !known.has(n) && !skip.test(n));
      // t0, t1, t2, t3 is one question, not four
      const stem = n => n.replace(/\d+$/, ''), row = n => /\d$/.test(n) ? lost.filter(m => /\d$/.test(m) && stem(m) == stem(n)) : [];
      const ask = [...new Set(lost.map(n => row(n).length > 2 ? `${row(n)[0]}…${row(n).at(-1)}` : n))];
      if (ask.length) say(`who is ${ask.slice(0, 8).join(' / ')}? In the diagram, not in the text`);
    }
    for (const i of s.querySelectorAll('img')) if (!i.naturalWidth) say('an image did not load');
    if (!s.dataset.role) { const c = s.cloneNode(true); c.querySelectorAll('svg,button,script').forEach(x => x.remove()); const n = c.textContent.trim().split(/\s+/).length; if (n > 130) say(`${n} words; aim for about 80`); }
  }
  if (start) Kit.go(start);
  return out.length ? [...new Set(out)].join('\n') : `OK: ${sections.length} slides at ${innerWidth}x${innerHeight}`;
};
