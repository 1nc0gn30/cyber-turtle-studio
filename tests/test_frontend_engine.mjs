import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const engine = require('../public/cyber-turtle-engine.js');

test('28 presets catalog complete and Pythagoras Tree draws > 0 segments', () => {
  assert.equal(engine.PRESETS.length, 28);
  const pyth = engine.PRESETS.find((p) => p.id === 'pythagoras_tree');
  assert.ok(pyth, 'Pythagoras Tree preset must exist');
  const expanded = engine.expandLSystem(pyth.axiom, pyth.rules, pyth.iterations);
  const res = engine.interpretLSystem(expanded, { angle: pyth.angle, step: pyth.step, heading: pyth.heading });
  assert.ok(res.stats.drawSegments > 100, `Expected >100 draw segments for Pythagoras Tree, got ${res.stats.drawSegments}`);
});

test('Logo DSL supports circle, make/:var, to..end, and recursive if/stop Koch', () => {
  const flower = engine.executeLogo(engine.LOGO_SAMPLES.flower.code);
  assert.ok(flower.stats.drawSegments >= 144, `Flower of Life must draw circle segments, got ${flower.stats.drawSegments}`);

  const spiral = engine.executeLogo(engine.LOGO_SAMPLES.spiral.code);
  assert.ok(spiral.stats.drawSegments === 72 && spiral.stats.drawDistance > 1000);

  const koch = engine.executeLogo(engine.LOGO_SAMPLES.koch.code);
  assert.equal(koch.stats.drawSegments, 3 * 4 ** 3);
});

test('Deterministic DoS bounds reject runaway repeat, recursion, L-System, and grid dims', () => {
  assert.throws(() => engine.executeLogo('repeat 999999 [ fd 1 ]'), /out of bounds/i);
  assert.throws(() => engine.executeLogo('to f f end f'), /recursion depth/i);
  assert.throws(() => engine.expandLSystem('F', { F: 'FF' }, 25), /out of bounds/i);
  assert.throws(() => engine.generateTruchet({ rows: 500, cols: 5 }), /out of bounds/i);
  assert.throws(() => engine.generateMaze({ rows: 5, cols: 500 }), /out of bounds/i);
});

test('Pen-Up G-Code gating emits G0 rapid (never G1) during pen-up travel', () => {
  const res = engine.executeLogo('fd 40 pu fd 50 pd fd 40');
  const gcode = engine.exportGCode(res.segments, { bedWidth: 200, bedHeight: 200 });
  assert.ok(gcode.includes('G21'), 'metric G21 required');
  assert.ok(gcode.includes('G0 Z5.000'), 'pen up Z lift required');
  assert.ok(gcode.includes('; Rapid travel'), 'pen-up travel must emit G0 rapid');
  const g1Moves = gcode.split('\n').filter((l) => l.startsWith('G1 X'));
  assert.equal(g1Moves.length, 2, `Expected exactly 2 G1 cutting moves, got ${g1Moves.length}`);
});

test('2-Opt TSP reduces air travel on disconnected geometry', () => {
  const segs = [
    { x1: 0, y1: 0, x2: 10, y2: 0, is_draw: true },
    { x1: 100, y1: 100, x2: 110, y2: 100, is_draw: true },
    { x1: 12, y1: 0, x2: 22, y2: 0, is_draw: true },
    { x1: 90, y1: 100, x2: 100, y2: 100, is_draw: true },
    { x1: 24, y1: 0, x2: 34, y2: 0, is_draw: true },
  ];
  const opt = engine.optimizeToolpath2Opt(segs);
  assert.ok(opt.report.optimizedAirTravel < opt.report.initialAirTravel, '2-Opt TSP must reduce air travel');
  assert.ok(opt.report.savedMm > 50, `Expected >50mm savings, got ${opt.report.savedMm}`);
});

test('2x4 Unicode Braille rasterizer produces genuine U+2800..U+28FF glyphs and sanitized SVG blocks XSS', () => {
  const res = engine.executeLogo('repeat 4 [ fd 80 rt 90 ]');
  const braille = engine.rasterizeBraille(res.segments, 32, 12);
  assert.ok(/[\u2801-\u28ff]/.test(braille), 'Braille output must contain active U+2800..U+28FF cells');
  assert.ok(!braille.includes('Cyber Turtle Studio ASCII Viewport'), 'Must not be static box stub');

  const svg = engine.exportSvgString(res, {
    title: 'Test"><script>alert(1)</script>',
    overrideColor: 'red"/><script>alert(1)</script>',
    lightMode: true,
  });
  assert.ok(!svg.toLowerCase().includes('<script>'), 'SVG output must never contain <script>');
  assert.ok(svg.includes('#FAF8F3'), 'Light mode SVG must use Editorial Ivory background');
});
