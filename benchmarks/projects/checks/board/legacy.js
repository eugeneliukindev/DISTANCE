const test = require('node:test');
const a = require('node:assert/strict');
const {Board} = require('./index');
test('v1 output', () => {
  const b = new Board();
  b.edit({kind:'add',id:'k',title:'T'});
  a.deepEqual(JSON.parse(b.save()),{version:1,cards:[{id:'k',title:'T',labels:[]}]});
});
