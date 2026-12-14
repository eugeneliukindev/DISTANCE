const assert = require('node:assert/strict');
const { Signal } = require('./candidate.js');

function trace(setup) {
  const s = new Signal(), seen = [];
  setup(s, value => seen.push(value));
  return seen.join('');
}
const tests = {
  duplicates(s, log) {
    const off = s.on(log);
    s.on(log); s.emit(1); off(); off(); s.emit(2);
    return '112';
  },
  remove(s, log) {
    s.on(() => off());
    const off = s.on(log);
    s.emit(1);
    return '';
  },
  nested(s, log) {
    s.once(x => { log(x); if (x === 1) s.emit(2); });
    s.on(log); s.emit(1); s.emit(3);
    return '1213';
  },
  pending(s, log) {
    s.on(x => { if (x === 1) s.emit(2); });
    s.once(log); s.emit(1); s.emit(3);
    return '2';
  },
  add(s, log) {
    s.on(x => { if (x === 1) { s.on(log); s.emit(2); } });
    s.emit(1); s.emit(3);
    return '23';
  },
  failure(s, log) {
    const e = new Error();
    s.once(() => { throw e; });
    s.once(log);
    assert.throws(() => s.emit(1), err => err === e);
    s.emit(2); s.emit(3);
    return '2';
  },
  replace(s, log) {
    s.once(() => { off(); s.on(log); });
    const off = s.on(log);
    s.emit(1); s.emit(2);
    return '2';
  },
  isolate(s, log) {
    s.once(log);
    new Signal().emit(1); s.emit(2); s.emit(3);
    return '2';
  },
};
for (const [name, run] of Object.entries(tests)) {
  try {
    let expected;
    const actual = trace((s, log) => { expected = run(s, log); });
    assert.equal(actual, expected);
    console.log('PASS', name);
  } catch (error) {
    console.error('FAIL', name, error);
    process.exitCode = 1;
  }
}
