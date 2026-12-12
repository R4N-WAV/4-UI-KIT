// Reference implementation of rules/PRESET_MENU_SPEC.md ("Browser sheet" v1.0.0).
// Injected into reference/top_bar/index.html after the bar is ready (it uses the bar's ?w=, ?ink=, ?plateBase=).
// Every number comes from window.PRESETMENU (generated/preset_menu_tokens.js) and window.TOPBAR.
// window.drawPresetMenu(opts): opts = { search, category, source, selection, unsaved, loaded, edited, level }
// v1.1.0: narrow layout below sheet.narrowBelowWindowWidth (one column, categories open in place, source tabs and footer
// actions wrap onto more rows: nothing hidden), and below the bar's scaleBelowWidth everything is laid out at that width and
// scaled. The sheet starts under the bar, however many rows the bar has. Every part carries data-kind / data-label.
(function () {
  const PM = window.PRESETMENU, T = window.TOPBAR, G = T.geometry, Y = T.type;
  const q = new URLSearchParams(location.search);
  const MODE = q.get('ink') === 'dark' ? 'dark' : 'light';
  const C = Object.assign({}, T.colour, T.inkModes[MODE]);
  const SF = PM.surfaces[MODE], S = PM.sheet, L = PM.layout;

  const FACTORY = {
    'Vocals': ['Lead Vocal - Gentle', 'Lead Vocal - Silk', 'Lead Vocal - Smooth', 'Lead Vocal - Upfront', 'Vocal Parallel - Thick',
               'Backing Vox - Wide', 'Rap Vocal - Tight', 'Vocal Bus - Glue'],
    'Drums': ['Drum Bus - Glue', 'Drums - Smash Parallel', 'Kick - Punch', 'Snare - Crack', 'Room - Squash'],
    'Bass': ['Bass - Growl', 'Bass - Round', '808 - Hold'],
    'Mix & Master': ['Mix Bus - Gentle Glue', 'Mix Bus - Warm', 'Master - Light Touch'],
  };
  const USER = ['My Vox Chain', 'Kick Squash 2'], FAV = ['Lead Vocal - Silk', 'Drum Bus - Glue'];
  const CURRENT = 'Lead Vocal - Smooth';

  const el = (parent, css = '', text) => { const d = document.createElement('div'); d.style.cssText = css; if (text != null) d.textContent = text; parent && parent.appendChild(d); return d; };
  const uiFont = `font:${Y.ui.weight} ${Y.ui.size}px/1 "${Y.ui.family}";letter-spacing:${Y.ui.trackingEm}em;text-transform:uppercase`;
  const monoFont = `font:${Y.preset.weight} ${Y.preset.size}px/1 "${Y.preset.family}";letter-spacing:0`;
  const cut = (w, h, s = 0.5) => { const c = G.cutOffset * h / G.controlHeight; return `${s},${s} ${w - c - s},${s} ${w - s},${h - s} ${c + s},${h - s}`; };
  const frames = []; let SCALE = 1;
  const DOTS = `<svg width="14" height="14" viewBox="0 0 14 14" style="display:block"><circle cx="3" cy="7" r="1.3" fill="currentColor"/><circle cx="7" cy="7" r="1.3" fill="currentColor"/><circle cx="11" cy="7" r="1.3" fill="currentColor"/></svg>`;
  const CHEV = (d, sz) => `<svg width="${sz}" height="${sz}" viewBox="0 0 14 14" style="flex:none;display:block"><path d="${d === 'r' ? 'm5 2 5 5-5 5' : 'M9 2 4 7l5 5'}" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>`;
  const tag = (n, kind, label = '') => { n.dataset.kind = kind; n.dataset.label = label; return n; };
  function framed(node, state, outline, fill) { frames.push([node, state, outline, fill]); return node; }
  function paint() {
    for (const [n, st, outline, fillOverride] of frames) {
      const r0 = n.getBoundingClientRect(); if (!r0.width) continue;
      const r = { width: r0.width / SCALE, height: r0.height / SCALE };   // local px (the sheet may be scaled)
      let fill = fillOverride || 'none', fo = 1;
      if (st === 'sel') { fill = C.ink; fo = C.hoverFillOpacity; }
      if (st === 'on') { fill = C.ink; fo = 1; n.style.color = SF.stampText; n.style.textShadow = 'none'; }
      if (!outline && !st && !fillOverride) continue;
      n.insertAdjacentHTML('afterbegin', `<svg style="position:absolute;left:0;top:0;overflow:visible;pointer-events:none" width="${r.width}" height="${r.height}"><polygon points="${cut(r.width, r.height)}" fill="${fill}" fill-opacity="${fo}" ${outline ? `stroke="${C.ink}" stroke-width="${G.stroke}"` : ''}/></svg>`);
    }
  }
  const STAR = `<svg width="9" height="9" viewBox="0 0 9 9" style="flex:none"><polygon points="2.4,0 9,0 6.6,9 0,9" fill="${C.led}"/></svg>`;
  function row(parent, label, o = {}) {
    const r = el(parent, `position:relative;height:${L.rowHeight}px;flex:none;display:flex;align-items:center;gap:8px;padding:0 14px;${o.ui ? uiFont : monoFont};white-space:nowrap;min-width:0`);
    const inner = el(r, 'position:relative;display:flex;align-items:center;gap:8px;min-width:0;flex:1');
    inner.innerHTML = (o.star ? STAR : '<span style="width:9px;flex:none"></span>') + `<span style="overflow:hidden;text-overflow:ellipsis">${label}</span>`;
    if (o.note) el(r, `position:relative;flex:none;opacity:.55;${uiFont};font-size:10px`, o.note);
    if (o.chevron) { const c = el(r, 'position:relative;flex:none;opacity:.55'); c.innerHTML = CHEV('r', PM.narrow.chevronSize); }
    tag(r, o.kind || 'preset', o.labelKey || label);
    return framed(r, o.state || null, false);
  }
  const head = (parent, label, back) => { const h = el(parent, `height:${L.sectionHeadHeight}px;flex:none;display:flex;align-items:flex-end;padding:0 14px 3px;${uiFont};font-size:${L.sectionHeadSize}px;opacity:${L.sectionHeadOpacity};gap:4px`, back ? null : label);
    if (back) h.innerHTML = CHEV('l', PM.narrow.chevronSize) + `<span>${label}</span>`;
    return tag(h, 'head', label); };
  function key(parent, label, o = {}) {
    const k = el(parent, `position:relative;height:${o.h || L.actionHeight}px;flex:none;${o.wrap ? `margin:${(PM.narrow.extraRowHeight - L.actionHeight) / 2}px 0;` : ''}display:flex;align-items:center;justify-content:center;padding:0 12px;${uiFont};${o.dim ? `opacity:${C.disabledOpacity}` : ''}`);
    const lab = el(k, 'position:relative', label === '⋯' ? null : label); if (label === '⋯') lab.innerHTML = DOTS;
    tag(k, o.kind || 'key', label); return framed(k, o.on ? 'on' : null, true);
  }
  function scrollCol(parent, css) {   // a clipped list with a thin scroll indicator when it overflows
    const box = el(parent, `position:relative;overflow:hidden;${css}`);
    const inner = el(box, 'display:flex;flex-direction:column');
    return { box, inner };
  }
  function indicator(col) {
    const hb = col.box.clientHeight, hi = col.inner.scrollHeight;
    if (hi <= hb + 1) return;
    el(col.box, `position:absolute;right:2px;top:2px;width:${L.scrollBarWidth}px;height:${Math.max(16, (hb - 4) * hb / hi)}px;background:${C.ink};opacity:${L.scrollBarOpacity}`);
  }

  window.drawPresetMenu = function (o = {}) {
    frames.length = 0;
    const wrap = document.getElementById('wrap'), W0 = wrap.getBoundingClientRect().width, H0 = wrap.getBoundingClientRect().height;
    SCALE = W0 < G.scaleBelowWidth ? W0 / G.scaleBelowWidth : 1;          // laid out at scaleBelowWidth, drawn scaled
    const W = W0 / SCALE, H = H0 / SCALE, narrow = W < S.narrowBelowWindowWidth;
    const sw = Math.min(W - 2 * S.insetX, S.maxWidth);
    const barH = document.getElementById('bar').getBoundingClientRect().height / SCALE;   // the bar may have wrapped
    const sh = Math.min(H - barH - S.gapBelowBar - S.insetBottom, S.maxHeight), top = barH + S.gapBelowBar;
    const sheet = el(wrap, `position:absolute;z-index:10;left:${S.insetX}px;top:${top}px;width:${sw}px;height:${sh}px;
      transform:scale(${SCALE});transform-origin:${-S.insetX}px ${-top}px;
      display:flex;flex-direction:column;color:${C.ink};text-shadow:${C.textShadow};
      background:linear-gradient(160deg,${SF.sheen},rgba(0,0,0,0) 40%),${SF.fill};backdrop-filter:blur(${PM.surfaces.backdropBlur}px);
      box-shadow:inset 0 0 0 1px ${MODE === 'dark' ? `rgba(0,0,0,${SF.edgeOpacity})` : `rgba(255,255,255,${SF.edgeOpacity})`},${SF.shadow}`);
    sheet.id = 'presetSheet'; tag(sheet, 'sheet');
    const divider = `1px solid rgba(${MODE === 'dark' ? '0,0,0' : '255,255,255'},${L.dividerOpacity})`;

    // header: search, source tabs, close. Narrow: search + close, the tabs wrap onto rows below
    const hdr = el(sheet, `flex:none;display:flex;flex-direction:column`);
    const hrow = el(hdr, `height:${L.headerHeight}px;flex:none;display:flex;align-items:center;gap:6px;padding:0 ${L.padX}px`);
    const sw2 = Math.max(L.searchMinWidth, Math.min(L.searchMaxWidth, sw * L.searchWidthFraction));
    const search = el(hrow, `position:relative;height:${G.controlHeight}px;${narrow ? `flex:1 1 0;min-width:${PM.narrow.searchMinWidth}px` : `width:${sw2}px;flex:none`};display:flex;align-items:center;padding:0 14px;${monoFont}`);
    el(search, `position:relative;opacity:${o.search ? 1 : .5};overflow:hidden;white-space:nowrap;text-overflow:ellipsis`, o.search || 'Type to search');
    framed(tag(search, 'search'), null, true, SF.searchFill);
    const source = o.source || 'All';
    const tabsBox = narrow ? el(hdr, `flex:none;display:flex;flex-wrap:wrap;column-gap:6px;padding:0 ${L.padX}px`) : hrow;
    for (const t of L.tabs) key(tabsBox, t, { on: t === source, kind: 'tab', wrap: narrow });
    if (!narrow) el(hrow, 'flex:1');
    key(hrow, '✕', { h: L.tabHeight, kind: 'close' }).id = 'closeKey';

    // body
    const body = el(sheet, 'flex:1;min-height:0;display:flex');
    const cat = o.category || 'Vocals';
    const cats = ['All', ...Object.keys(FACTORY), 'User'];
    const itemsOf = c => c === 'User' ? USER : c === 'All' ? [...Object.values(FACTORY).flat(), ...USER] : (FACTORY[c] || []);
    let colCats = null;
    if (!narrow) {
      const cw = Math.max(L.categoryMinWidth, Math.min(L.categoryMaxWidth, sw * L.categoryWidthFraction));
      colCats = scrollCol(body, `width:${cw}px;flex:none;border-right:${divider}`);
      head(colCats.inner, 'Category');
      for (const c of cats) row(colCats.inner, c, { ui: true, kind: 'category', state: !o.search && c === cat ? 'on' : null });
    }
    const two = !narrow && sw >= L.twoColumnListFromWidth;
    const list = scrollCol(body, 'flex:1;min-width:0');
    if (narrow && o.level === 'categories' && !o.search) {
      // categories as rows; one opens in place
      head(list.inner, 'Category');
      for (const c of cats)
        row(list.inner, c, { ui: true, kind: 'category', chevron: true, state: c === (o.selection || cat) ? 'sel' : null });
    } else {
      let items;
      if (o.search) {
        const q = o.search.toLowerCase(); items = [];
        for (const [c, l] of Object.entries(FACTORY)) for (const p of l) if (p.toLowerCase().includes(q)) items.push([p, c]);
        for (const p of USER) if (p.toLowerCase().includes(q)) items.push([p, 'User']);
      } else items = itemsOf(cat).map(p => [p, null]);
      head(list.inner, o.search ? `${items.length} matches` : cat, narrow && !o.search);
      if (o.unsaved && !o.search) row(list.inner, `↩ Unsaved: ${CURRENT} *`, { kind: 'unsaved', state: o.selection === '__unsaved' ? 'sel' : null });
      // two columns read down the first column, then the second
      const perCol = two ? Math.ceil(items.length / 2) : items.length;
      const grid = el(list.inner, `display:grid;grid-auto-flow:column;grid-template-columns:${two ? '1fr 1fr' : '1fr'};grid-template-rows:repeat(${Math.max(1, perCol)},${L.rowHeight}px)`);
      for (const [p, c] of items) row(grid, p + (p === (o.loaded || CURRENT) && o.edited ? ' *' : ''),
        { star: FAV.includes(p), note: c, labelKey: p, state: p === (o.loaded || CURRENT) ? 'on' : (p === o.selection ? 'sel' : null) });
    }

    // footer actions, right-aligned; narrow: they wrap onto more rows (nothing hidden)
    const foot = el(sheet, `height:${L.footerHeight}px;flex:none;display:flex;flex-wrap:wrap;align-content:center;align-items:center;justify-content:${L.footerAlign === 'right' ? 'flex-end' : 'flex-start'};column-gap:4px;padding:0 ${L.padX}px;border-top:${divider}`);
    const factoryCurrent = Object.values(FACTORY).some(l => l.includes(o.loaded || CURRENT));
    L.footerActions.forEach(a => key(foot, a, { kind: 'action', wrap: true, dim: factoryCurrent && (a === 'Rename' || a === 'Delete') }));
    const footRows = new Set([...foot.children].map(c => Math.round(c.getBoundingClientRect().top))).size;
    foot.style.height = (L.footerHeight + (footRows - 1) * PM.narrow.extraRowHeight) + 'px';

    paint(); if (colCats) indicator(colCats); indicator(list);
    // report for fitcheck
    const sr = sheet.getBoundingClientRect(), wr = wrap.getBoundingClientRect();
    const lastHdr = document.getElementById('closeKey').getBoundingClientRect();
    const hk = [...hrow.children].filter(c => c.style.flexGrow !== '1' || c.dataset.kind === 'search');
    const beforeClose = hk[hk.length - 2].getBoundingClientRect();
    const sr0 = () => sheet.getBoundingClientRect();
    const tabsOk = [...tabsBox.children].every(c => c.dataset.kind !== 'tab' || c.getBoundingClientRect().right <= sr0().right - (L.padX - 0.5) * SCALE);
    const firstAct = { left: Math.min(...[...foot.children].map(c => c.getBoundingClientRect().left)) };
    const visRows = Math.floor((list.box.getBoundingClientRect().height / SCALE - L.sectionHeadHeight) / L.rowHeight + 1e-6) * (two ? 2 : 1);   // exact, not the rounded clientHeight
    return {
      inside: sr.left >= wr.left - 0.5 && sr.right <= wr.right + 0.5 && sr.bottom <= wr.bottom + 0.5,
      header: beforeClose.right <= lastHdr.left - 4 * SCALE + 0.5 && lastHdr.right <= sr.right - (L.padX - 0.5) * SCALE
        && (!narrow || search.getBoundingClientRect().width >= (PM.narrow.searchMinWidth - 0.5) * SCALE) && tabsOk,
      footer: firstAct.left >= sr.left + (L.padX - 0.5) * SCALE,
      rows: visRows >= S.minVisibleRows, visRows, sheet: [Math.round(sr.width), Math.round(sr.height)], narrow, scale: SCALE,
      footRows, tabRows: narrow ? new Set([...tabsBox.children].map(c => Math.round(c.getBoundingClientRect().top))).size : 0,
    };
  };
})();
