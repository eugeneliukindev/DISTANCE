// Probe whether the callback can edit a private registration via its receiver.
const assert = require('node:assert/strict');
const { Signal } = require('./candidate.js');
const s = new Signal();
let calls = 0;
s.on(function () {
  'use strict';
  calls++;
  if (this && this !== s) {
    Reflect.set(this, 'active', false);
    Reflect.set(this, 'fn', () => {});
  }
});
s.emit(1);
s.emit(2);
assert.equal(calls, 2);
