// Reference implementation of rules/PRESET_MENU_SPEC.md ("Browser sheet" v1.0.0).
// Injected into reference/top_bar/index.html after the bar is ready (it uses the bar's ?w=, ?ink=, ?plateBase=).
// Every number comes from window.PRESETMENU (generated/preset_menu_tokens.js) and window.TOPBAR.
// window.drawPresetMenu(opts): opts = { search, category, source, selection, unsaved, presetCount }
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
  const frames = [];
  function framed(node, state, outline, fill) { frames.push([node, state, outline, fill]); return node; }
  function paint() {
    for (const [n, st, outline, fillOverride] of frames) {
      const r = n.getBoundingClientRect(); if (!r.width) continue;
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
    return framed(r, o.state || null, false);
  }
  const head = (parent, label) => el(parent, `height:${L.sectionHeadHeight}px;flex:none;display:flex;align-items:flex-end;padding:0 14px 3px;${uiFont};font-size:${L.sectionHeadSize}px;opacity:${L.sectionHeadOpacity}`, label);
  function key(parent, label, o = {}) {
    const k = el(parent, `position:relative;height:${o.h || L.actionHeight}px;flex:none;display:flex;align-items:center;justify-content:center;padding:0 12px;${uiFont};${o.dim ? `opacity:${C.disabledOpacity}` : ''}`);
    el(k, 'position:relative', label); return framed(k, o.on ? 'on' : null, true);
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
    const wrap = document.getElementById('wrap'), W = wrap.getBoundingClientRect().width, H = wrap.getBoundingClientRect().height;
    const sw = Math.min(W - 2 * S.insetX, S.maxWidth), sh = Math.min(H - G.barHeight - S.gapBelowBar - S.insetBottom, S.maxHeight);
    const sheet = el(wrap, `position:absolute;z-index:10;left:${S.insetX}px;top:${G.barHeight + S.gapBelowBar}px;width:${sw}px;height:${sh}px;
      display:flex;flex-direction:column;color:${C.ink};text-shadow:${C.textShadow};
      background:linear-gradient(160deg,${SF.sheen},rgba(0,0,0,0) 40%),${SF.fill};backdrop-filter:blur(${PM.surfaces.backdropBlur}px);
      box-shadow:inset 0 0 0 1px ${MODE === 'dark' ? `rgba(0,0,0,${SF.edgeOpacity})` : `rgba(255,255,255,${SF.edgeOpacity})`},${SF.shadow}`);
    sheet.id = 'presetSheet';

    // header: search, source tabs, close
    const hdr = el(sheet, `height:${L.headerHeight}px;flex:none;display:flex;align-items:center;gap:6px;padding:0 ${L.padX}px`);
    const sw2 = Math.max(L.searchMinWidth, Math.min(L.searchMaxWidth, sw * L.searchWidthFraction));
    const search = el(hdr, `position:relative;height:${G.controlHeight}px;width:${sw2}px;flex:none;display:flex;align-items:center;padding:0 14px;${monoFont}`);
    el(search, `position:relative;opacity:${o.search ? 1 : .5};overflow:hidden;white-space:nowrap`, o.search || 'Type to search');
    framed(search, null, true, SF.searchFill);
    const source = o.source || 'All';
    for (const t of L.tabs) key(hdr, t, { on: t === source });
    el(hdr, 'flex:1');
    key(hdr, '✕', { h: L.tabHeight }).id = 'closeKey';

    // body: categories + presets
    const body = el(sheet, 'flex:1;min-height:0;display:flex');
    const cw = Math.max(L.categoryMinWidth, Math.min(L.categoryMaxWidth, sw * L.categoryWidthFraction));
    const cats = scrollCol(body, `width:${cw}px;flex:none;border-right:1px solid rgba(${MODE === 'dark' ? '0,0,0' : '255,255,255'},${L.dividerOpacity})`);
    head(cats.inner, 'Category');
    const cat = o.category || 'Vocals';
    for (const c of ['All', ...Object.keys(FACTORY), 'User']) row(cats.inner, c, { ui: true, state: !o.search && c === cat ? 'on' : null });

    const two = sw >= L.twoColumnListFromWidth;
    const list = scrollCol(body, 'flex:1;min-width:0');
    let items;
    if (o.search) {
      const s = o.search.toLowerCase(); items = [];
      for (const [c, l] of Object.entries(FACTORY)) for (const p of l) if (p.toLowerCase().includes(s)) items.push([p, c]);
      for (const p of USER) if (p.toLowerCase().includes(s)) items.push([p, 'User']);
    } else items = (cat === 'User' ? USER : FACTORY[cat] || []).map(p => [p, null]);
    head(list.inner, o.search ? `${items.length} matches` : cat);
    if (o.unsaved && !o.search) row(list.inner, `↩ Unsaved: ${CURRENT} *`, { state: o.selection === '__unsaved' ? 'sel' : null });
    // two columns read down the first column, then the second
    const perCol = two ? Math.ceil(items.length / 2) : items.length;
    const grid = el(list.inner, `display:grid;grid-auto-flow:column;grid-template-columns:${two ? '1fr 1fr' : '1fr'};grid-template-rows:repeat(${Math.max(1, perCol)},${L.rowHeight}px)`);
    for (const [p, c] of items) row(grid, p + (p === CURRENT && o.edited ? ' *' : ''),
      { star: FAV.includes(p), note: c, state: p === (o.loaded || CURRENT) ? 'on' : (p === o.selection ? 'sel' : null) });

    // footer actions
    const foot = el(sheet, `height:${L.footerHeight}px;flex:none;display:flex;align-items:center;justify-content:${L.footerAlign === 'right' ? 'flex-end' : 'flex-start'};gap:4px;padding:0 ${L.padX}px;
      border-top:1px solid rgba(${MODE === 'dark' ? '0,0,0' : '255,255,255'},${L.dividerOpacity})`);
    const factoryCurrent = Object.values(FACTORY).some(l => l.includes(o.loaded || CURRENT));
    L.footerActions.forEach(a => key(foot, a, { dim: factoryCurrent && (a === 'Rename' || a === 'Delete') }));

    paint(); indicator(cats); indicator(list);
    // report for fitcheck
    const sr = sheet.getBoundingClientRect(), wr = wrap.getBoundingClientRect();
    const lastHdr = document.getElementById('closeKey').getBoundingClientRect();
    const tabsEnd = [...hdr.children].filter(c => c.style.flex !== '1' && c.id !== 'closeKey').pop().getBoundingClientRect();
    const firstAct = foot.firstElementChild.getBoundingClientRect();
    const visRows = Math.floor((list.box.clientHeight - L.sectionHeadHeight) / L.rowHeight) * (two ? 2 : 1);
    return {
      inside: sr.left >= wr.left - 0.5 && sr.right <= wr.right + 0.5 && sr.bottom <= wr.bottom + 0.5,
      header: tabsEnd.right <= lastHdr.left - 4 && lastHdr.right <= sr.right - L.padX + 0.5,
      footer: firstAct.left >= sr.left + L.padX - 0.5,
      rows: visRows >= S.minVisibleRows, visRows, sheet: [Math.round(sr.width), Math.round(sr.height)],
    };
  };
})();
