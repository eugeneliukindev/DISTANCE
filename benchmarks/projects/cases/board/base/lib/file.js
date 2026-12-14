function encode(cards) {
  return JSON.stringify({ version: 1, cards });
}
function decode(text) {
  return JSON.parse(text).cards;
}
module.exports = { encode, decode };
