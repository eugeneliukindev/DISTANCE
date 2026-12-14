const test = require('node:test');
const a = require('node:assert/strict');
const {Board, paste, duplicate} = require('./index');
const add = id => ({kind:'add',id,title:id});
const label = {kind:'label',id:'a',label:'L'};
const ids = b => b.snapshot().map(c => c.id).join('');
const init = () => {
  const b = new Board();
  b.edit(add('a'));
  b.edit(add('b'));
  b.undo();
  return b;
};

test('limits', () => {
  for (const historyLimit of [null, '1', false, -1, 0.1, NaN, 2**53]) {
    a.throws(() => new Board({historyLimit}), TypeError);
  }
  const b = new Board({historyLimit:0});
  b.edit(add('a'));
  a.equal(b.undo(),false);
  a.equal(ids(b),'a');
});
test('default capacity', () => {
  const b = new Board();
  for(let i=0;i<21;i++) b.edit(add(String(i)));
  for(let i=0;i<20;i++) a.equal(b.undo(),true);
  a.equal(b.undo(),false);
  a.equal(ids(b),'0');
});
test('bound across redo', () => {
  const b = new Board({historyLimit:2});
  for (const id of 'abc') b.edit(add(id));
  a.ok(b.undo() && b.undo());
  a.equal(ids(b),'a');
  a.equal(b.undo(),false);
  a.ok(b.redo() && b.redo());
  a.equal(b.redo(),false);
  a.equal(ids(b),'abc');
});
test('composite actions', () => {
  const b = new Board();
  paste(b,[{id:'a',title:'A',labels:['X']},{id:'b',title:'B',labels:[]}]);
  duplicate(b,'a','c');
  b.snapshot()[0].labels.pop();
  a.equal(b.undo(),true);
  a.equal(ids(b),'ab');
  a.equal(b.undo(),true);
  a.equal(ids(b),'');
  b.redo(); b.redo();
  a.deepEqual(b.snapshot()[2].labels,['X']);
});
test('no-op preserves branch', () => {
  const b = init();
  b.editMany([{kind:'remove',id:'a'}, add('a')]);
  a.equal(b.redo(),true);
  a.equal(ids(b),'ab');
});
test('real edit forks history', () => {
  const b = init();
  b.edit(label);
  a.equal(b.redo(),false);
  b.undo();
  a.deepEqual(b.snapshot()[0].labels,[]);
});
test('failed edits', () => {
  const b = init(), e = new Error();
  a.throws(()=>b.editMany([label,add('a')]),TypeError);
  function* ops(){ yield add('c'); throw e; }
  a.throws(()=>b.editMany(ops()),err=>err===e);
  a.equal(ids(b),'a');
  a.equal(b.redo(),true);
  a.equal(ids(b),'ab');
  a.equal(b.undo(),true);
});
test('load resets even when equal', () => {
  const b = init();
  const events=[];
  b.subscribe(x=>events.push(x));
  const saved=b.save();
  a.deepEqual(JSON.parse(saved),{version:2,entries:[{key:'a',text:'a',tags:[]}]});
  b.load(saved);
  a.equal(b.undo(),false);
  a.equal(b.redo(),false);
  a.deepEqual(events,[]);
});
test('invalid load keeps history', () => {
  const b=init();
  a.throws(()=>b.load('bad'),TypeError);
  a.ok(b.redo() && b.undo() && b.undo());
  a.equal(ids(b),'');
});
test('nested edits during iteration', () => {
  const b = new Board();
  const saved=b.save();
  function* ops() {
    yield add('a');
    a.equal(b.save(),saved);
    a.equal(ids(b),'');
    for (const fn of [()=>b.undo(),()=>b.redo(),()=>b.load(saved),()=>b.edit(add('c')),()=>b.editMany([])]) {
      a.throws(fn,Error);
    }
    yield label;
  }
  b.editMany(ops());
  a.deepEqual(b.snapshot()[0].labels,['L']);
  a.equal(b.undo(),true);
});
test('iterator creation guarded', () => {
  const b = init();
  const ops = { [Symbol.iterator]() {
    a.throws(()=>b.redo(), Error);
    return [label].values();
  }};
  b.editMany(ops);
  a.equal(ids(b),'a');
  a.ok(b.undo());
});
test('history visible to listeners', () => {
  const b = new Board(), log=[];
  let first = true;
  b.subscribe(cs=>{
    log.push('A'+cs.length);
    if(first){first=false; a.equal(b.undo(),true); log.push(ids(b)); a.equal(b.redo(),true);}
  });
  b.subscribe(cs=>log.push('B'+cs.length));
  b.edit(add('a'));
  a.deepEqual(log,['A1','','B1','A0','B0','A1','B1']);
});
test('errors preserve commit', () => {
  const b = new Board(), first=Error(), second=Error();
  const off=b.subscribe(()=>{throw first;});
  const stop=b.subscribe(()=>{throw second;});
  a.throws(()=>b.edit(add('a')),e=>e===first);
  a.deepEqual(first.secondary,[second]);
  off(); stop();
  a.equal(b.undo(),true);
  a.equal(ids(b),'');
});
test('undo failure after commit', () => {
  const b = init(), failure=Error();
  const off=b.subscribe(()=>{throw failure;});
  a.throws(()=>b.undo(),e=>e===failure);
  off();
  a.equal(ids(b),'');
  a.equal(b.redo(),true);
  a.equal(ids(b),'a');
});
test('queued snapshots isolated', () => {
  const b=new Board();
  b.editMany([add('a'),label]);
  b.edit(add('b'));
  b.subscribe(cs=>cs[0].labels.push('external'));
  b.undo(); b.redo();
  a.deepEqual(b.snapshot()[0].labels,['L']);
});
test('empty operations silent', () => {
  const b=new Board(), events=[];
  b.subscribe(cs=>events.push(cs));
  a.equal(b.undo(),false);
  a.equal(b.redo(),false);
  a.deepEqual(events,[]);
});
