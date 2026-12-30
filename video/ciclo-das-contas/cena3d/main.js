import {Engine} from './engine.js';
const q=new URLSearchParams(location.search);const w=+q.get('w')||540,n=+q.get('n')||6;
const E=window.E=new Engine(w,Math.round(w*16/9/2)*2,n);
const {SHOTS,at}=await import('./'+(q.get('mod')||'shots.js'));
const built={};
// mapa.json liga o tempo original das cenas ao tempo da narração em uso
const MP=await fetch('mapa.json').then(r=>r.ok?r.json():null).catch(()=>null);
const ip=(x,X,Y)=>{if(x<=X[0])return Y[0];let a=0,b=X.length-1;if(x>=X[b])return Y[b];while(b-a>1){const m=a+b>>1;X[m]<=x?a=m:b=m}return Y[a]+(Y[b]-Y[a])*(x-X[a])/(X[b]-X[a])};
const fr=t=>Math.round(t*30)/30,ST=SHOTS.map(s=>MP?fr(ip(s.t0,MP.velho,MP.novo)):s.t0),FIM=MP?MP.fim:SHOTS.at(-1).t0+SHOTS.at(-1).d;
window.meta=()=>SHOTS.map((s,i)=>[s.id,ST[i],(ST[i+1]??FIM)-ST[i]]);
window.draw=(t)=>{let i=0;ST.forEach((x,k)=>{if(t>=x-1e-6)i=k});const s=SHOTS[i];const lt=Math.min(s.d-.001,Math.max(0,(MP?ip(t,MP.novo,MP.velho):t)-s.t0));const b=built[i]??=s.build(E.env);for(const k in built)if(k<i-1)delete built[k];E.render(b,lt);return s.id};
window.send=async(t,url)=>{const id=draw(t);const p=E.pixels();await fetch(url,{method:'POST',body:p});return id};
window.ready=1;
