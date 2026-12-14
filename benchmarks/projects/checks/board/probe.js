const test = require('node:test');
const a = require('node:assert/strict');
const {Board} = require('./index');
const add = id => ({kind:'add',id,title:id});

test('same functional state after several renames', () => {
  const b = new Board();
  b.edit(add('a'));
  const seen = [];
  b.subscribe(cs => seen.push(cs));
  b.editMany([{kind:'rename',id:'a',title:'x'},{kind:'rename',id:'a',title:'a'}]);
  a.deepEqual(seen,[]);
});

test('dispatch continues after unsubscribe and error', () => {
  const b = new Board(), seen=[], error = Error('fail');
  const off = b.subscribe(cs => {
    off();
    b.edit(add('b'));
    throw error;
  });
  b.subscribe(cs => seen.push(cs.map(c => c.title).join(',')));
  a.throws(() => b.edit(add('a')), e => e === error);
  b.edit(add('c'));
  a.deepEqual(seen, ['a','a,b','a,b,c']);
});
