// The top bar's layout rule (TOP_BAR_SPEC section 3, v1.2.0), as one pure function. The reference page uses it and the
// JUCE module implements the same steps (juce/four_ui/source/FourTopBar.cpp, layoutItems).
// layoutBar(T, W, widths): T = window.TOPBAR, W = window width, widths = { id: measured width } for every item but the
// preset window. Returns { scale, rows, height, items: [{ id, x, y, w, h, row }] } in layout px (multiply by scale).
(function () {
  function layoutBar(T, W, widths) {
    const G = T.geometry;
    const scale = W < G.scaleBelowWidth ? W / G.scaleBelowWidth : 1, LW = W / scale, avail = LW - 2 * G.padX;
    const margin = id => id === 'name' ? [G.nameGapX, G.nameGapX] : id === 'mark' ? [0, G.markGapRight] : [0, 0];
    const height = id => id === 'mark' ? G.markHeight : id === 'name' ? T.type.name.size : G.controlHeight;
    const pairSecond = (id, prev) => T.pairs.some(p => p[0] === prev && p[1] === id);
    // groups and what stands before each in the bar order: 'separator', 'spacer' or nothing
    const groups = T.groups.map(items => ({ items: [...items], before: null }));
    for (let g = 1; g < groups.length; g++) {
      const a = T.order.indexOf(groups[g - 1].items.at(-1)), b = T.order.indexOf(groups[g].items[0]);
      const between = T.order.slice(a + 1, b);
      groups[g].before = between.includes('spacer') ? 'spacer' : between.includes('separator') ? 'separator' : null;
    }
    const spacerAt = groups.findIndex(g => g.before === 'spacer');
    const itemW = (id, presetW) => id === 'preset' ? presetW : widths[id];
    const groupW = (g, presetW) => g.items.reduce((s, id, i) => s + itemW(id, presetW) + margin(id)[0] + margin(id)[1]
      + (i ? (pairSecond(id, g.items[i - 1]) ? G.pairGap : G.itemGap) : 0), 0);
    const joinW = g => g.before === 'separator' ? 2 * G.itemGap + G.separatorBox : g.before === 'spacer' ? 2 * G.itemGap : G.itemGap;
    const rowW = (row, presetW) => row.reduce((s, g, i) => s + (i ? joinW(g) : 0) + groupW(g, presetW), 0);

    // one row while everything fits with the preset window at presetMinWidth
    let rows = [groups];
    if (rowW(groups, G.presetMinWidth) > avail + 0.01) {
      rows = []; let cur = [];
      const units = [];
      for (const g of groups) {
        if (g.items.includes('preset') && groupW(g, G.presetMinWidth) > avail + 0.01) {   // only this group may split
          const k = g.items.indexOf('preset');
          if (k > 0) units.push({ items: g.items.slice(0, k), before: g.before });
          units.push({ items: ['preset'], before: k > 0 ? null : g.before });
          if (k < g.items.length - 1) units.push({ items: g.items.slice(k + 1), before: null });
        } else units.push(g);
      }
      for (const u of units) {                       // greedy fill gives the fewest rows...
        if (cur.length && rowW([...cur, u], G.presetMinWidth) > avail + 0.01) { rows.push(cur); cur = []; }
        cur.push(u);
      }
      rows.push(cur);
      // ...then, with that many rows, the most even split: the narrowest widest row, a break that isn't at a
      // separator or the spacer costing breakPenalty px. Ties keep the earliest breaks.
      const n = units.length, R = rows.length; let best = null;
      const tryBreaks = (start, left, cuts) => {
        if (left === 1) {
          const bounds = [0, ...cuts, n], rs = [];
          for (let k = 0; k < R; k++) rs.push(units.slice(bounds[k], bounds[k + 1]));
          const widest = Math.max(...rs.map(r => rowW(r, G.presetMinWidth)));
          if (widest > avail + 0.01) return;
          const cost = widest + cuts.filter(c => !units[c].before).length * G.breakPenalty;
          if (!best || cost < best.cost - 0.001) best = { cost, rs };
          return;
        }
        for (let c = start + 1; c <= n - left + 1; c++) tryBreaks(c, left - 1, [...cuts, c]);
      };
      tryBreaks(0, R, []);
      if (best) rows = best.rs;
    }

    const out = [];
    rows.forEach((row, r) => {
      const hasPreset = row.some(g => g.items.includes('preset'));
      let presetW = G.presetMinWidth, free = avail - rowW(row, G.presetMinWidth), spacerW = 0, lead = 0;
      const firstPost = row.findIndex(g => (g.before === 'spacer') || (spacerAt >= 0 && groups.indexOf(g) > spacerAt));
      if (rows.length === 1) {                       // the single row: preset at its preferred width, the spacer takes the rest
        const pref = Math.min(G.presetMaxWidth, LW * G.presetWidthFraction);
        presetW = Math.min(pref, G.presetMinWidth + free); spacerW = Math.max(0, free - (presetW - G.presetMinWidth));
      } else if (hasPreset) presetW += free;         // a wrapped row with the preset window: it fills the row
      else if (firstPost === 0) lead = free;         // a row of groups from after the spacer: right-aligned
      else if (firstPost > 0) spacerW = free;        // the spacer falls inside this row
      let x = G.padX + lead; const cy = r * G.rowHeight + G.barHeight / 2;
      row.forEach((g, gi) => {
        if (gi) {
          if (g.before === 'separator') { x += G.itemGap; out.push({ id: 'separator', x, y: cy - G.controlHeight / 2, w: G.separatorBox, h: G.controlHeight, row: r }); x += G.separatorBox; }
          if (g.before === 'spacer' || (gi === firstPost && spacerW > 0)) { x += G.itemGap; out.push({ id: 'spacer', x, y: cy, w: spacerW, h: 0, row: r }); x += spacerW; }
          x += G.itemGap;
        }
        g.items.forEach((id, i) => {
          if (i) x += pairSecond(id, g.items[i - 1]) ? G.pairGap : G.itemGap;
          const [ml, mr] = margin(id), w = itemW(id, presetW), h = height(id);
          x += ml; out.push({ id, x, y: cy - h / 2, w, h, row: r }); x += w + mr;
        });
      });
    });
    return { scale, rows: rows.length, height: rows.length * G.rowHeight, items: out };
  }
  if (typeof window !== 'undefined') window.layoutBar = layoutBar;
  if (typeof module !== 'undefined') module.exports = layoutBar;
})();
