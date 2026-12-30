import {Engine} from './engine.js';
const q=new URLSearchParams(location.search);const w=+q.get('w')||540,n=+q.get('n')||6;
const E=window.E=new Engine(w,Math.round(w*16/9/2)*2,n);
const {SHOTS,at}=await import('./'+(q.get('mod')||'shots.js'));
const built={};
window.meta=()=>SHOTS.map(s=>[s.id,s.t0,s.d]);
window.draw=(t)=>{const i=at(t),s=SHOTS[i];const b=built[i]??=s.build(E.env);for(const k in built)if(k<i-1)delete built[k];E.render(b,t-s.t0);return s.id};
window.send=async(t,url)=>{const id=draw(t);const p=E.pixels();await fetch(url,{method:'POST',body:p});return id};
window.ready=1;
