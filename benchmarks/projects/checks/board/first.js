const test = require('node:test');
const a = require('node:assert/strict');
const {Board, paste, duplicate} = require('./index');
const row = {id:'a',title:'A',labels:['x']};
const add = (id='a') => ({kind:'add',id,title:id.toUpperCase()});
const label = {kind:'label',id:'a',label:'x'};
const v1 = cards => JSON.stringify({version:1,cards});

test('one shot and order', () => {
  const b = new Board(), seen = [];
  b.subscribe(cs => seen.push(cs));
  b.editMany([add(),label,label,add('b')].values());
  a.deepEqual(seen,[[row,{id:'b',title:'B',labels:[]}]]);
});
test('atomic insert', () => {
  const b = new Board(), seen = [];
  b.edit(add());
  b.subscribe(cs => seen.push(cs));
  a.throws(() => b.editMany([label,add()]),TypeError);
  a.deepEqual(b.snapshot(),[{...row,labels:[]}]);
  a.deepEqual(seen,[]);
});
test('iterator error', () => {
  const b = new Board(), failure = Error('bad');
  function* ops() { yield add(); throw failure; }
  a.throws(() => b.editMany(ops()), e => e === failure);
  a.deepEqual(b.snapshot(),[]);
});
test('no change', () => {
  const b = new Board(), seen = [];
  paste(b,[row]);
  b.subscribe(cs => seen.push(cs));
  b.editMany([]);
  b.edit(label);
  b.editMany([{kind:'remove',id:'a'},add(),label]);
  a.deepEqual(seen,[]);
});
test('invalid commands', () => {
  const b = new Board();
  for (const op of [null,{}, {kind:'other'}, {kind:'remove',id:'x'},label,
    {...add(),id:1},{...add(),title:''},{...add(),title:false}]) {
    a.throws(() => b.edit(op),TypeError);
    a.deepEqual(b.snapshot(),[]);
  }
});
test('paste and duplicate notify once', () => {
  const b = new Board(), seen = [];
  b.subscribe(cs => seen.push(cs.length));
  paste(b,[row,{...row,id:'z'}]);
  duplicate(b,'a','b');
  a.deepEqual(seen,[2,3]);
  a.deepEqual(b.snapshot()[2],{...row,id:'b'});
});
test('paste rollback', () => {
  const b = new Board();
  for (const bad of [{...row,id:'b',labels:'bad'},{...row,id:'b',labels:[1]},row]) {
    a.throws(() => paste(b,[row,bad]),TypeError);
    a.deepEqual(b.snapshot(),[]);
  }
  a.throws(() => duplicate(b,'unknown','a'),TypeError);
  a.deepEqual(b.snapshot(),[]);
});
test('isolation', () => {
  const b = new Board(), original = {...row,labels:['x']};
  let copy;
  b.subscribe(cs => { cs[0].labels.push('listener'); cs[0].title='bad'; });
  b.subscribe(cs => { copy=cs; });
  paste(b,[original]);
  original.labels.push('late');
  b.snapshot()[0].labels.push('external');
  a.deepEqual(copy,[row]);
  a.deepEqual(b.snapshot(),[row]);
});
test('bad files', () => {
  const b = new Board();
  b.edit(add());
  const before = b.snapshot();
  for (const text of ['x','null','{}','{"version":3,"cards":[]}',v1([row,row]),
    v1([{...row,labels:['x','x']}]), v1([{...row,id:null}]),v1([{...row,title:''}]),
    v1([{...row,labels:[1]}]),v1([{...row,labels:'x'}])]) {
    a.throws(() => b.load(text),TypeError);
    a.deepEqual(b.snapshot(),before);
  }
});
test('v1 round trip', () => {
  const b = new Board(), seen = [];
  b.subscribe(cs => seen.push(cs));
  b.load(v1([{...row,internal:1}]));
  a.deepEqual(b.snapshot(),[row]);
  a.deepEqual(seen,[]);
  a.ok(!b.save().includes('internal'));
  const other = new Board();
  other.load(b.save());
  a.deepEqual(other.snapshot(),[row]);
});
