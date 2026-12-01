import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const Engine = require('../public/cyber-turtle-engine.js');

test('encode/decode round-trips every mode with clamping intact', () => {
  const cases = [
    { mode: 'lsystem', p: { axiom: 'F--F--F', rules: 'F=F+F--F+F', angle: 60, iter: 4, step: 10, heading: 0 } },
    { mode: 'logo', p: { script: 'repeat 36 [ fd 100 rt 170 ]', sample: 'flower' } },
    { mode: 'truchet', p: { rows: 8, cols: 8, style: 'arcs', seed: 42 } },
    { mode: 'maze', p: { rows: 12, cols: 12, algo: 'braided', seed: 7, solve: true } },
    { mode: 'spirograph', p: { outer: 120, inner: 45, pen: 65, steps: 1200 } },
  ];
  for (const c of cases) {
    const enc = Engine.encodeDesign(c);
    assert.equal(enc.isValid, true, c.mode);
    assert.ok(typeof enc.hash === 'string' && enc.hash.length > 10);
    assert.ok(!enc.hash.includes('#'), 'hash must be fragment-safe');
    const dec = Engine.decodeDesign(enc.hash);
    assert.equal(dec.isValid, true, c.mode);
    assert.deepEqual(dec.design, { v: 1, mode: c.mode, p: c.p });
  }
});

test('decode sanitizes hostile input: clamps, drops unknowns, rejects garbage', () => {
  const enc = Engine.encodeDesign({ mode: 'maze', p: { rows: 9999, cols: -3, algo: 'nope', seed: 'x', solve: 'true', evil: 'drop me' } });
  assert.equal(enc.isValid, true);
  const dec = Engine.decodeDesign(enc.hash);
  assert.equal(dec.isValid, true);
  assert.deepEqual(dec.design.p, { rows: 50, cols: 2, seed: 0, solve: true });
  for (const bad of [null, '', '%%%', 'not-json', '%7B%22v%22%3A2%7D', encodeURIComponent(JSON.stringify({ v: 1, mode: 'nope', p: {} })), encodeURIComponent(JSON.stringify({ v: 9, mode: 'maze', p: {} }))]) {
    const out = Engine.decodeDesign(bad);
    assert.equal(out.isValid, false, String(bad).slice(0, 30));
  }
  const fit = Engine.encodeDesign({ mode: 'logo', p: { script: 'x'.repeat(7900) } });
  assert.equal(fit.isValid, true, 'near-cap scripts stay valid');
  const big = Engine.encodeDesign({ mode: 'logo', p: { script: 'x'.repeat(9000) } });
  assert.equal(big.isValid, false, 'over-cap designs are refused, not truncated silently');
});

test('encodeDesign rejects invalid shapes without throwing', () => {
  for (const bad of [null, {}, { mode: 'nope', p: {} }, { mode: 'maze' }, 'x']) {
    const out = Engine.encodeDesign(bad);
    assert.equal(out.isValid, false);
    assert.ok(out.error);
  }
});
