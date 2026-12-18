const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const vm = require('node:vm');

function fixture() {
  const source = readFileSync(require.resolve('../assets/signature.js'),'utf8');
  const code = source.slice(source.indexOf('  const pendingCartLines ='),source.indexOf("  document.addEventListener('submit'"));
  const row = key => ({dataset:{cartLine:key,updatingLabel:'Updating…',removingLabel:'Removing…'},attrs:{},status:{textContent:''},pending:{hidden:true},setAttribute(k,v){this.attrs[k]=v;},removeAttribute(k){delete this.attrs[k];}});
  const rows = [row('first'),row('second')];
  const input = {dataset:{cartQuantity:'first'},disabled:false,value:'2',defaultValue:'1'};
  const checkout = {disabled:false};
  const previouslyDisabled = {disabled:true};
  const remove = {attrs:{},setAttribute(k,v){this.attrs[k]=v;},removeAttribute(k){delete this.attrs[k];}};
  let complete, fail;
  let calls = [], errors = [];
  const context = {
    Set, Promise, JSON, root:'/', location:{pathname:'/cart'},
    $:(selector,node)=>selector==='[data-cart-line-status]'?node.status:node.pending,
    $$:selector=>selector==='[data-cart-line]'?rows:selector==='[data-cart-remove]'?[remove]:selector==='[data-cart-quantity]'?[input]:[input,checkout,previouslyDisabled],
    cartSectionIds:()=>['ts-cart-drawer','cart-main'],
    requestJSON:(url,options)=>{calls.push({url,body:JSON.parse(options.body)});return new Promise((resolve,reject)=>{complete=resolve;fail=reject;});},
    renderCart:()=>true, refreshCart:async()=>{}, toast:message=>errors.push(message)
  };
  vm.createContext(context);
  vm.runInContext('let cartQueue = Promise.resolve();\n'+code,context);
  return {context,rows,input,checkout,previouslyDisabled,remove,calls,errors,change:(key,q)=>context.changeCart(key,q),complete:()=>complete({item_count:2,sections:{}}),fail:()=>fail(new Error('Connection interrupted'))};
}

test('quantity changes identify only the affected row and prevent duplicate requests',async()=>{
  const f=fixture();
  const pending=f.change('first',2);
  assert.equal(f.rows[0].attrs['aria-busy'],'true');
  assert.equal(f.rows[0].status.textContent,'Updating…');
  assert.equal(f.rows[0].pending.hidden,false);
  assert.equal(f.rows[1].attrs['aria-busy'],undefined);
  assert.equal(f.change('first',2),pending);
  await Promise.resolve();await Promise.resolve();
  assert.equal(f.calls.length,1);
  assert.equal(f.calls[0].body.quantity,2);
  assert.equal(f.checkout.disabled,true);
  assert.equal(f.remove.attrs['aria-disabled'],'true');
  f.complete();await pending;
  assert.equal(f.rows[0].attrs['aria-busy'],undefined);
  assert.equal(f.rows[0].pending.hidden,true);
  assert.equal(f.checkout.disabled,false);
  assert.equal(f.previouslyDisabled.disabled,true);
  assert.equal(f.remove.attrs['aria-disabled'],undefined);
});

test('removing an item uses distinct feedback and sends quantity zero',async()=>{
  const f=fixture();const pending=f.change('first',0);
  assert.equal(f.rows[0].status.textContent,'Removing…');
  await Promise.resolve();await Promise.resolve();
  assert.equal(f.calls[0].body.quantity,0);
  f.complete();await pending;
  assert.equal(f.rows[0].pending.hidden,true);
});

test('failed requests clear feedback and restore the original quantity when refresh also fails',async()=>{
  const f=fixture();f.context.refreshCart=async()=>{throw new Error('Offline');};
  const pending=f.change('first',2);
  await Promise.resolve();await Promise.resolve();
  f.fail();await pending;
  assert.deepEqual(f.errors,['Connection interrupted']);
  assert.equal(f.input.value,'1');
  assert.equal(f.checkout.disabled,false);
  assert.equal(f.rows[0].pending.hidden,true);
  const retry=f.change('first',2);
  await Promise.resolve();await Promise.resolve();
  assert.equal(f.calls.length,2);
  f.complete();await retry;
});
