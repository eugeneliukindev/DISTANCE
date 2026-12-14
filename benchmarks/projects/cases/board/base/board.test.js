const test = require('node:test');
const assert = require('node:assert/strict');
const { Board, duplicate, paste } = require('./index');

test('duplicate copies labels', () => {
  const board = new Board();
  paste(board, [{ id: 'a', title: 'alpha', labels: ['one'] }]);
  duplicate(board, 'a', 'b');
  assert.deepEqual(board.snapshot().map(c => c.labels), [['one'], ['one']]);
});

test('round trip', () => {
  const board = new Board();
  board.edit({ kind: 'add', id: 'a', title: 'alpha' });
  const other = new Board();
  other.load(board.save());
  assert.deepEqual(other.snapshot(), board.snapshot());
});
