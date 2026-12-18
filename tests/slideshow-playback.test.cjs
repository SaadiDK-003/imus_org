const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const vm = require('node:vm');

function fixture({mouse = false, reduced = false, autoplay = true} = {}) {
  const source = readFileSync(require.resolve('../assets/signature.js'),'utf8');
  const code = source.slice(source.indexOf('  function initSlides('),source.indexOf('  let searchController,'));
  const slides = Array.from({length:3},(_,i)=>({active:i===0,inert:i!==0,classList:{toggle(name,active){slides[i].active=active;}}}));
  const listeners = {};
  const hero = {dataset:{autoplay:String(autoplay),slideInterval:'5'},isConnected:true,hover:false,keyboardFocus:false,
    addEventListener(name,fn){listeners[name]=fn;},matches(selector){assert.equal(selector,':hover');return this.hover;}};
  let tick, interval, cleared = false;
  const document = {hidden:false};
  const context = {document,reducedMotion:{matches:reduced},matchMedia:()=>({matches:mouse}),
    $:(selector)=>selector===':focus-visible' && hero.keyboardFocus ? {} : null,
    $$:selector=>selector==='[data-slideshow]'?[hero]:selector==='[data-slide]'?slides:[],
    setInterval(fn,ms){tick=fn;interval=ms;return 1;},clearInterval(){cleared=true;}};
  vm.createContext(context);vm.runInContext(code,context);context.initSlides(document);
  return {hero,document,slides,interval,tick:()=>tick(),cleared:()=>cleared,
    active:()=>slides.findIndex(slide=>slide.active),
    select:index=>listeners.click({target:{closest:selector=>selector==='[data-slide-to]'?{dataset:{slideTo:String(index)}}:null}})};
}

test('touch hover and a tapped navigation dot do not leave autoplay stuck',()=>{
  const f=fixture();assert.equal(f.interval,5000);
  f.hero.hover=true;
  f.tick();assert.equal(f.active(),1);
  f.select(2);assert.equal(f.active(),2);
  f.tick();assert.equal(f.active(),0);
  f.tick();assert.equal(f.active(),1);
  assert.equal(f.slides[1].inert,false);
  assert.equal(f.slides[0].inert,true);
});

test('mouse hover and keyboard focus pause temporarily and resume when released',()=>{
  const f=fixture({mouse:true});
  f.hero.hover=true;f.tick();assert.equal(f.active(),0);
  f.hero.hover=false;f.tick();assert.equal(f.active(),1);
  f.hero.keyboardFocus=true;f.tick();assert.equal(f.active(),1);
  f.hero.keyboardFocus=false;f.tick();assert.equal(f.active(),2);
});

test('reduced motion, disabled autoplay, and a hidden document prevent rotation',()=>{
  for(const options of [{reduced:true},{autoplay:false}]) {
    const f=fixture(options);f.tick();assert.equal(f.active(),0);
    f.select(2);assert.equal(f.active(),2);
  }
  const f=fixture();f.document.hidden=true;f.tick();assert.equal(f.active(),0);
  f.document.hidden=false;f.tick();assert.equal(f.active(),1);
  f.hero.isConnected=false;f.tick();assert.equal(f.cleared(),true);
});
