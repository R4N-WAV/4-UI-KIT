// Preset menu study (round 1). Injected into reference/top_bar/index.html after the bar is built.
// window.drawMenu(kind, opts): kind = 'M1' | 'M2' | 'M3'; opts = { search: '', hoverCat, hoverRow, winH }
// Uses only window.TOPBAR tokens (ink, type, cut, states). Study code, not the final reference.
(function () {
  const T = window.TOPBAR, G = T.geometry, Y = T.type;
  const C = Object.assign({}, T.colour, T.inkModes.light);   // menus are always on their own dark glass in this study
  const DATA = {
    current: 'Lead Vocal - Smooth', edited: true,
    factory: {
      'Vocals': ['Lead Vocal - Gentle', 'Lead Vocal - Silk', 'Lead Vocal - Smooth', 'Lead Vocal - Upfront', 'Vocal Parallel - Thick'],
      'Drums': ['Drum Bus - Glue', 'Drums - Smash Parallel'],
      'Bass': ['Bass - Growl', 'Bass - Round'],
      'Mix & Master': ['Mix Bus - Gentle Glue', 'Mix Bus - Warm', 'Master - Light Touch'],
    },
    user: ['My Vox Chain', 'Kick Squash 2'],
    fav: ['Lead Vocal - Silk', 'Drum Bus - Glue'],
  };
  const cut = (w, h, s = 0.5) => { const c = G.cutOffset * h / G.controlHeight; return `${s},${s} ${w - c - s},${s} ${w - s},${h - s} ${c + s},${h - s}`; };
  const css = (el, s) => (el.style.cssText += s, el);
  const div = (parent, s = '', text) => { const d = document.createElement('div'); css(d, s); if (text != null) d.textContent = text; parent && parent.appendChild(d); return d; };
  const uiFont = `font:${Y.ui.weight} ${Y.ui.size}px/1 "${Y.ui.family}";letter-spacing:${Y.ui.trackingEm}em;text-transform:uppercase`;
  const monoFont = `font:${Y.preset.weight} ${Y.preset.size}px/1 "${Y.preset.family}";letter-spacing:0`;
  const STAR = '<svg width="9" height="9" viewBox="0 0 9 9"><polygon points="2.4,0 9,0 6.6,9 0,9" fill="currentColor"/></svg>';

  // a row/key with the bar's 75-degree frame; state: 'on' | 'hover' | null
  function frame(el, state, outline) {
    const r = el.getBoundingClientRect(), w = r.width, h = r.height;
    let fill = 'none', fo = 1;
    if (state === 'hover') { fill = C.ink; fo = C.hoverFillOpacity; }
    if (state === 'on') { fill = C.ink; fo = 1; el.style.color = '#141416'; el.style.textShadow = 'none'; }
    if (!outline && !state) return;
    el.insertAdjacentHTML('afterbegin', `<svg style="position:absolute;inset:0;overflow:visible" width="${w}" height="${h}"><polygon points="${cut(w, h)}" fill="${fill}" fill-opacity="${fo}" ${outline ? `stroke="${C.ink}" stroke-width="1"` : ''}/></svg>`);
  }
  function glass(el) {   // the menu surface: smoked glass with a 1 px ink edge, lit from the upper left
    css(el, `position:absolute;z-index:10;color:${C.ink};background:linear-gradient(160deg,rgba(255,255,255,.06),rgba(255,255,255,0) 40%),rgba(16,16,18,.94);
      backdrop-filter:blur(6px);box-shadow:inset 0 0 0 1px rgba(255,255,255,.45),2px 3px 10px rgba(0,0,0,.55)`);
  }
  const rows = [];
  function row(parent, label, opts = {}) {
    const r = div(parent, `position:relative;height:24px;display:flex;align-items:center;gap:8px;padding:0 14px 0 ${opts.indent || 14}px;${opts.mono === false ? uiFont : monoFont};white-space:nowrap;${opts.dim ? `opacity:${C.disabledOpacity}` : ''}`);
    const lab = div(r, 'position:relative;flex:1;display:flex;align-items:center;gap:8px');
    lab.innerHTML = (opts.star ? `<span style="color:${C.led}">${STAR}</span>` : '<span style="width:9px"></span>') + `<span>${label}</span>`;
    if (opts.arrow) div(r, 'position:relative;opacity:.7;font:9px/1 sans-serif', '▶');
    if (opts.note) div(r, `position:relative;opacity:.55;${uiFont};font-size:10px`, opts.note);
    rows.push([r, opts.state, false]); return r;
  }
  function head(parent, label) { return div(parent, `height:22px;display:flex;align-items:flex-end;padding:0 14px 3px;${uiFont};font-size:10px;opacity:.55`, label); }
  function rule(parent) { div(parent, `height:1px;margin:5px 10px;background:${C.ink};opacity:.25`); }
  function search(parent, text, w) {
    const s = div(parent, `position:relative;height:${G.controlHeight}px;margin:8px 10px 4px;display:flex;align-items:center;padding:0 14px;${monoFont};${w ? `width:${w}px` : ''}`);
    div(s, `position:relative;opacity:${text ? 1 : .5}`, text || 'Type to search');
    if (text) div(s, `position:relative;width:1px;height:14px;background:${C.ink};margin-left:1px`);
    rows.push([s, null, true]); s.dataset.fill = '1'; return s;
  }
  function action(parent, label, dim) { const k = div(parent, `position:relative;height:22px;display:flex;align-items:center;padding:0 12px;${uiFont};${dim ? `opacity:${C.disabledOpacity}` : ''}`); div(k, 'position:relative', label); rows.push([k, null, true]); return k; }

  const matchAll = q => { const out = []; for (const [c, l] of Object.entries(DATA.factory)) for (const p of l) if (p.toLowerCase().includes(q)) out.push([p, c]); for (const p of DATA.user) if (p.toLowerCase().includes(q)) out.push([p, 'User']); return out; };

  // ---------------------------------------------------------------- M1 drop list + side flyout
  function M1(o, host) {
    const pr = document.querySelector('[data-id=preset]').getBoundingClientRect();
    const m = div(host); glass(m); css(m, `left:${pr.left}px;top:${G.barHeight}px;width:${Math.max(250, pr.width)}px;padding:2px 0 8px`);
    search(m, o.search);
    if (o.search) {
      head(m, `${matchAll(o.search.toLowerCase()).length} matches`);
      for (const [p, c] of matchAll(o.search.toLowerCase())) row(m, p, { note: c, state: p === DATA.current ? 'on' : null, star: DATA.fav.includes(p) });
    } else {
      head(m, 'Favourites'); for (const p of DATA.fav) row(m, p, { star: true });
      head(m, 'Factory');
      for (const c of Object.keys(DATA.factory)) row(m, c, { mono: false, arrow: true, state: c === o.hoverCat ? 'hover' : null, note: c === 'Vocals' ? '●' : null });
      head(m, 'User'); for (const p of DATA.user) row(m, p);
      rule(m);
      const a = div(m, 'display:flex;gap:4px;padding:4px 10px;flex-wrap:wrap');
      for (const [l, d] of [['Save as…', 0], ['Rename', 1], ['Delete', 1], ['Folder', 0]]) action(a, l, d);
    }
    if (o.hoverCat && !o.search) {   // flyout
      const catRow = rows.find(([r]) => r.textContent.includes(o.hoverCat))[0].getBoundingClientRect();
      const f = div(host); glass(f); css(f, `left:${m.getBoundingClientRect().right - 2}px;top:${catRow.top - 6}px;width:230px;padding:6px 0`);
      for (const p of DATA.factory[o.hoverCat]) row(f, p + (p === DATA.current && DATA.edited ? ' *' : ''), { state: p === DATA.current ? 'on' : (p === o.hoverRow ? 'hover' : null), star: DATA.fav.includes(p) });
    }
  }

  // ---------------------------------------------------------------- M2 browser sheet (full width, over the face)
  function M2(o, host, W) {
    // detached: the sheet is its own pop-up window of fixed size, anchored under the bar (may pass the plugin edge)
    const sw = o.detached ? 680 : W - 2 * G.padX, compact = sw < 600;
    const h = o.detached ? 340 : Math.min(o.winH - G.barHeight - 8, compact ? 300 : 340);
    const m = div(host); glass(m); css(m, `left:${G.padX}px;top:${G.barHeight + 4}px;width:${sw}px;height:${h}px;display:flex;flex-direction:column`);
    const top = div(m, 'display:flex;align-items:center;gap:6px;padding:0 4px');
    search(top, o.search, compact ? 150 : 260);
    const tabs = div(top, 'display:flex;gap:3px;margin-top:4px');
    for (const [t, on] of [['All', 1], ['Factory', 0], ['User', 0], ['★', 0]]) { const k = div(tabs, `position:relative;height:22px;display:flex;align-items:center;padding:0 12px;${uiFont}`); div(k, 'position:relative', t); rows.push([k, on ? 'on' : null, true]); }
    const close = div(top, `margin-left:auto;margin-right:8px;margin-top:4px;position:relative;height:22px;width:30px;display:flex;align-items:center;justify-content:center;${uiFont}`); div(close, 'position:relative', '✕'); rows.push([close, null, true]);
    const body = div(m, 'flex:1;display:flex;min-height:0;margin-top:4px');
    const cats = div(body, `width:${compact ? 120 : 170}px;padding:4px 0;border-right:1px solid rgba(255,255,255,.18);overflow:hidden`);
    head(cats, 'Category');
    for (const c of ['All', ...Object.keys(DATA.factory), 'User']) row(cats, c, { mono: false, state: c === (o.hoverCat || 'Vocals') ? 'on' : null });
    const list = div(body, `flex:1;padding:4px 0;overflow:hidden;display:grid;grid-template-columns:${compact ? '1fr' : '1fr 1fr'};align-content:start`);
    const items = o.search ? matchAll(o.search.toLowerCase()).map(x => x[0]) : DATA.factory[o.hoverCat || 'Vocals'];
    css(head(list, o.search ? `${items.length} matches` : (o.hoverCat || 'Vocals')), 'grid-column:1/-1');
    for (const p of items) row(list, p + (p === DATA.current && DATA.edited ? ' *' : ''), { state: p === DATA.current ? 'on' : (p === o.hoverRow ? 'hover' : null), star: DATA.fav.includes(p) });
    const foot = div(m, 'display:flex;gap:4px;padding:6px 10px 8px;border-top:1px solid rgba(255,255,255,.18);justify-content:flex-end');
    for (const [l, d] of [['Save as…', 0], ['Rename', 1], ['Delete', 1], ['Show folder', 0]]) action(foot, l, d);
  }

  // ---------------------------------------------------------------- M3 display browser (a lit display under glass)
  function M3(o, host, W) {
    const pr = document.querySelector('[data-id=preset]').getBoundingClientRect();
    const w = Math.min(W - 2 * G.padX, 380), left = Math.max(G.padX, Math.min(pr.left, W - G.padX - w));
    const m = div(host); css(m, `position:absolute;z-index:10;left:${left}px;top:${G.barHeight + 4}px;width:${w}px;padding:8px;
      background:linear-gradient(160deg,rgba(255,255,255,.08),rgba(255,255,255,0) 35%),#121214;box-shadow:inset 0 0 0 1px rgba(255,255,255,.35),2px 3px 10px rgba(0,0,0,.6)`);
    const lcd = div(m, `position:relative;color:${C.led};padding:6px 0 4px;text-shadow:0 0 4px rgba(255,170,60,.55);
      background:repeating-linear-gradient(0deg,rgba(0,0,0,.25) 0 1px,transparent 1px 3px),repeating-linear-gradient(90deg,rgba(0,0,0,.25) 0 1px,transparent 1px 3px),#1a1208;
      box-shadow:inset 1.5px 1.5px 4px #000`);
    const tabs = div(lcd, `display:flex;justify-content:space-between;padding:0 10px 6px;${monoFont};font-size:12px`);
    const cats = ['VOCALS', 'DRUMS', 'BASS', 'MIX', 'USER', '★'];
    for (const t of cats) { const s = div(tabs, `padding:2px 4px;${t === 'VOCALS' ? `background:${C.led};color:#1a1208;text-shadow:none` : ''}`, t); }
    const list = o.search ? matchAll(o.search.toLowerCase()).map(x => x[0]) : DATA.factory.Vocals;
    if (o.search) div(lcd, `padding:0 12px 4px;${monoFont};font-size:12px`, `SEARCH: ${o.search.toUpperCase()}_`);
    list.forEach((p, i) => div(lcd, `padding:3px 12px;${monoFont};${p === DATA.current ? `background:${C.led};color:#1a1208;text-shadow:none` : ''}`,
      `${String(i + 1).padStart(2, '0')} ${p}${p === DATA.current && DATA.edited ? ' *' : ''}${DATA.fav.includes(p) ? '  ★' : ''}`));
    div(lcd, `padding:6px 12px 0;${monoFont};font-size:11px;opacity:.7`, `${list.length} PRESETS · ▲▼ SELECT · ENTER LOAD`);
    const keys = div(m, 'display:flex;gap:4px;margin-top:8px');
    for (const [l, d] of [['◀ Page', 0], ['Page ▶', 0], ['Save as', 0], ['Rename', 1], ['Folder', 0]]) { const k = action(keys, l, d); css(k, 'flex:1;justify-content:center'); }
  }

  window.drawMenu = function (kind, o) {
    const host = document.getElementById('wrap'); const W = host.getBoundingClientRect().width;
    o = Object.assign({ search: '', winH: host.getBoundingClientRect().height }, o);
    ({ M1, M2, M3 })[kind](o, host, W);
    rows.forEach(([el, st, outline]) => frame(el, st, outline));
    document.querySelectorAll('[data-fill="1"]').forEach(e => e.querySelector('polygon') && e.querySelector('polygon').setAttribute('fill', 'rgba(0,0,0,.45)'));
  };
})();
