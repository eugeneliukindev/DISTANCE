function paste(board, rows) {
  for (const row of rows) {
    board.edit({kind: 'add', id: row.id, title: row.title});
    for (const label of row.labels) {
      board.edit({kind: 'label', id: row.id, label});
    }
  }
}

function duplicate(board, sourceId, newId) {
  const source = board.snapshot().find(c => c.id === sourceId);
  paste(board, [{ ...source, id: newId }]);
}
module.exports = { paste, duplicate };
