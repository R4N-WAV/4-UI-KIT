// Behaviour test: operates the reference controls like a person and checks every rule against the tokens.
// usage: node reference/controls/behaviour_test.js   -> prints each check and PASS/FAIL (exit 1 on failure)
const { chromium } = require('playwright'); const path = require('path');
const K = (() => { const s = require('fs').readFileSync(path.join(__dirname, '..', '..', 'generated', 'controls_tokens.js'), 'utf8'); return JSON.parse(s.slice(s.indexOf('=') + 1).trim().replace(/;$/, '')); })();
const C = K.continuous;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 400 } });
  await p.goto('file://' + path.join(__dirname, 'index.html')); await p.waitForSelector('body[data-ready="1"]');
  let fails = 0; const near = (a, x, tol = 0.004) => Math.abs(a - x) <= tol;
  const check = (name, ok, got) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${got !== undefined ? '  (got ' + got + ')' : ''}`); if (!ok) fails++; };
  const norm = async id => parseFloat(await p.$eval('#k_' + id, e => e.dataset.norm));
  const text = async id => (await p.$eval('#v_' + id, e => e.textContent)).trim();
  const centre = async id => { const r = await (await p.$('#k_' + id)).boundingBox(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; };
  const drag = async (id, dy, dx = 0, shift = false) => {
    const c = await centre(id); if (shift) await p.keyboard.down('Shift');
    await p.mouse.move(c.x, c.y); await p.mouse.down(); const steps = 25;
    for (let i = 1; i <= steps; i++) await p.mouse.move(c.x + dx * i / steps, c.y - dy * i / steps);
    await p.mouse.up(); if (shift) await p.keyboard.up('Shift');
  };
  const gestures = () => p.evaluate(() => window.gestures.length);

  // set MIX to 0 with the keyboard (PageDown x10), then drag
  await p.click('#k_mix'); for (let i = 0; i < 10; i++) await p.keyboard.press('PageDown');
  check('PageDown steps by keyPageStep down to the minimum', near(await norm('mix'), 0), await norm('mix'));
  await drag('mix', C.dragFullTravelPx / 2);
  check(`dragging up ${C.dragFullTravelPx / 2} px = half the range`, near(await norm('mix'), 0.5), await norm('mix'));
  await drag('mix', 0, C.dragFullTravelPx / 4);
  check('dragging right also increases (both axes)', near(await norm('mix'), 0.75), await norm('mix'));
  await drag('mix', C.dragFullTravelPx / 2, 0, true);
  check(`Shift = ${C.fineFactor}x fine`, near(await norm('mix'), 0.75 + 0.5 * C.fineFactor), await norm('mix'));
  // wheel: one notch, a fine notch, and one gesture per burst
  let g0 = await gestures(); const m = await centre('mix'); await p.mouse.move(m.x, m.y);
  const before = await norm('mix'); await p.mouse.wheel(0, -100); await p.mouse.wheel(0, -100);
  await p.waitForTimeout(C.wheelGestureIdleMs + 150);
  check('wheel: one notch = wheelPerNotch', near(await norm('mix'), before + 2 * C.wheelPerNotch), await norm('mix'));
  check('wheel burst = one automation gesture', (await gestures()) - g0 === 1, (await gestures()) - g0);
  const b2 = await norm('mix'); await p.keyboard.down('Shift'); await p.mouse.wheel(0, -100); await p.keyboard.up('Shift'); await p.waitForTimeout(C.wheelGestureIdleMs + 150);
  check('Shift+wheel = wheelFinePerNotch', near(await norm('mix'), b2 + C.wheelFinePerNotch, 0.0005), await norm('mix'));
  // resets
  await p.dblclick('#k_mix'); check('double-click resets to default (100 %)', (await text('mix')) === '100 %', await text('mix'));
  await p.click('#k_mix'); for (let i = 0; i < 3; i++) await p.keyboard.press('PageDown');
  await p.click('#k_mix', { modifiers: ['Control'] }); check('Ctrl+click resets to default', (await text('mix')) === '100 %', await text('mix'));
  await p.keyboard.press('PageDown'); await p.keyboard.press('Home'); check('Home = default', (await text('mix')) === '100 %', await text('mix'));
  // right-click does nothing to the value (the host owns it)
  const r0 = await norm('mix'); await p.click('#k_mix', { button: 'right' }); check('right-click leaves the value alone', (await norm('mix')) === r0);
  // keyboard steps
  await p.click('#k_freq'); await p.keyboard.press('Home'); const f0 = await norm('freq'); await p.keyboard.press('ArrowUp');
  check('ArrowUp = keyStep', near(await norm('freq'), f0 + C.keyStep, 0.0005), await norm('freq'));
  await p.keyboard.press('Shift+ArrowDown'); check('Shift+ArrowDown = keyFineStep', near(await norm('freq'), f0 + C.keyStep - C.keyFineStep, 0.0005), await norm('freq'));
  // typed entry with units and k
  await p.dblclick('#v_freq'); await p.keyboard.press('Control+a'); await p.keyboard.type('2k'); await p.keyboard.press('Enter');
  check('typed "2k" = 2.00 kHz', (await text('freq')) === '2.00 kHz', await text('freq'));
  await p.dblclick('#v_gain'); await p.keyboard.press('Control+a'); await p.keyboard.type('-3 dB'); await p.keyboard.press('Enter');
  check('typed "-3 dB" = −3.0 dB (true minus sign shown)', (await text('gain')) === '−3.0 dB', await text('gain'));
  await p.dblclick('#v_gain'); await p.keyboard.press('Control+a'); await p.keyboard.type('99'); await p.keyboard.press('Enter');
  check('out-of-range entry clamps', (await text('gain')) === '+18.0 dB', await text('gain'));
  await p.dblclick('#v_gain'); await p.keyboard.press('Control+a'); await p.keyboard.type('5'); await p.keyboard.press('Escape');
  check('Esc cancels entry', (await text('gain')) === '+18.0 dB', await text('gain'));
  // bipolar detent at the default (0 dB)
  await p.dblclick('#k_gain'); await drag('gain', C.detent.widthPx - 2);
  check(`detent: a ${C.detent.widthPx - 2} px nudge from 0 dB stays at 0 dB`, (await text('gain')) === '0.0 dB', await text('gain'));
  await p.dblclick('#k_gain'); await drag('gain', C.detent.widthPx + 25);
  check('detent: past its width the knob moves on smoothly', near(await norm('gain'), 0.5 + 25 / C.dragFullTravelPx, 0.006), await norm('gain'));
  await p.dblclick('#k_gain'); await drag('gain', C.detent.widthPx - 2, 0, true);
  check('detent ignored with Shift (fine)', !near(await norm('gain'), 0.5, 0.0001), await norm('gain'));
  // one gesture per drag
  g0 = await gestures(); await drag('freq', 40); check('one drag = one automation gesture', (await gestures()) - g0 === 1, (await gestures()) - g0);
  // stepped selector
  await p.click('#sel'); await p.click('#sel'); check('stepped: click = next step', (await p.$eval('#sel', e => e.dataset.index)) === '2');
  await p.click('#sel', { modifiers: ['Shift'] }); check('stepped: Shift+click = previous step', (await p.$eval('#sel', e => e.dataset.index)) === '1');
  console.log(fails ? `FAIL (${fails})` : 'PASS'); await b.close(); process.exit(fails ? 1 : 0);
})();
