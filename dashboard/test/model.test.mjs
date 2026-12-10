import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as m from '../src/model.js';

const golden = JSON.parse(fs.readFileSync(new URL('../src/golden.json', import.meta.url)));
const rateAt = (s) => 0.001 + 0.0005 * Math.sin(s / 1000) ** 2;

for (const c of golden) {
  test(`${c.fn}(${c.args.join(', ')}) matches Python`, () => {
    const got = c.fn === 'pFoundVarying' ? m.pFoundVarying(rateAt, ...c.args) : m[c.fn](...c.args);
    const tol = 1e-9 * Math.max(1, Math.abs(c.expected));
    assert.ok(Math.abs(got - c.expected) <= tol, `JS ${got} vs Python ${c.expected}`);
  });
}
