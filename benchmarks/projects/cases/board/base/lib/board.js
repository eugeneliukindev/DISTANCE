const { apply } = require('./model');
const { decode, encode } = require('./file');

class Board {
  constructor() {
    this.cards = [];
    this.listeners = new Set();
  }
  snapshot() { return this.cards.slice(); }
  edit(op) {
    apply(this.cards, op);
    for (const fn of this.listeners) fn(this.snapshot());
  }
  subscribe(fn) {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }
  save() { return encode(this.cards); }
  load(text) { this.cards = decode(text); }
}
module.exports = { Board };
