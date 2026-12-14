const test = require('node:test');
const a = require('node:assert/strict');
const {Board} = require('./index');
const add = id => ({kind:'add',id,title:id});
const entry = {key:'a',text:'A',tags:['x']};
const doc = {version:2,entries:[entry]};
test('migration', () => {
  const b = new Board();
  b.load(JSON.stringify({version:1,cards:[{id:'a',title:'A',labels:['x']}]}));
  a.deepEqual(JSON.parse(b.save()),doc);
  b.load(JSON.stringify({...doc,entries:[{...entry,secret:true}]}));
  a.deepEqual(JSON.parse(b.save()),doc);
  a.deepEqual(b.snapshot(),[{id:'a',title:'A',labels:['x']}]);
});
test('invalid v2', () => {
  const b = new Board();
  b.edit(add('a'));
  const before=b.save();
  for (const entries of [[entry,entry],[{...entry,tags:['x','x']}],[{...entry,text:1}],
    [{...entry,key:''}],[{...entry,tags:[false]}],null]) {
    a.throws(() => b.load(JSON.stringify({version:2,entries})),TypeError);
    a.equal(b.save(),before);
  }
});
test('rename', () => {
  const b = new Board(), seen=[];
  b.editMany([add('a'),add('b')]);
  b.subscribe(cs => seen.push(cs.map(c => c.title)));
  const rename = {kind:'rename',id:'a',title:'A'};
  a.throws(() => b.editMany([rename,{...rename,title:''}]),TypeError);
  a.equal(b.snapshot()[0].title,'a');
  a.throws(() => b.edit({...rename,id:'c'}),TypeError);
  b.edit(rename);
  b.edit(rename);
  a.deepEqual(seen,[['A','b']]);
});
test('FIFO and event snapshots', () => {
  const b = new Board(), log=[];
  b.subscribe(cs => {
    log.push('A'+cs.length);
    if (cs.length===1) {
      b.edit(add('b'));
      log.push('now'+b.snapshot().length);
      b.edit(add('c'));
    }
  });
  b.subscribe(cs => log.push('B'+cs.length));
  b.edit(add('a'));
  a.deepEqual(log,['A1','now2','B1','A2','B2','A3','B3']);
});
test('subscriptions', () => {
  const b = new Board(), log=[];
  const fn=cs => log.push(cs.length);
  const off=b.subscribe(fn);
  b.subscribe(fn);
  b.edit(add('a'));
  off(); off();
  b.edit(add('b'));
  a.deepEqual(log,[1,1,2]);
});
test('changes during dispatch', () => {
  const b = new Board(), log=[];
  b.subscribe(cs => {
    if (cs.length===1) {
      b.edit(add('b'));
      b.subscribe(s => log.push('new'+s.length));
      off();
    }
  });
  const off=b.subscribe(() => log.push('removed'));
  b.edit(add('a'));
  a.deepEqual(log,['new2']);
});
test('failure recovery', () => {
  const b = new Board(), log=[], x=Error('x'), y=Error('y'), z=Error('z');
  b.subscribe(cs => {
    if (cs.length===1) { b.edit(add('b')); throw x; }
    if (cs.length===2) throw z;
  });
  b.subscribe(cs => { log.push(cs.length); if (cs.length===1) throw y; });
  a.throws(() => b.edit(add('a')), e => e===x);
  a.deepEqual(x.secondary,[y,z]);
  b.edit(add('c'));
  a.deepEqual(log,[1,2,3]);
});
