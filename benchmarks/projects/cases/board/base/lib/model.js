function card(id, title) {
  return { id, title, labels: [] };
}

function apply(cards, op) {
  if (op.kind === 'add') cards.push(card(op.id, op.title));
  if (op.kind === 'remove') cards.splice(cards.findIndex(c => c.id === op.id), 1);
  if (op.kind === 'label') cards.find(c => c.id === op.id).labels.push(op.label);
}

module.exports = { apply };
