// node farm.js w n dir [ids...]  : renderiza em blocos com 4 workers, retomável
const {start,page}=require('./srv.js'),{spawn}=require('child_process'),fs=require('fs');
(async()=>{const[,,w,n,dir,...ids]=process.argv;const H=Math.round(w*16/9/2)*2;fs.mkdirSync(dir,{recursive:true});const sinks={};
const port=await start((u,b)=>new Promise(r=>sinks[+u.slice(2)].stdin.write(b,()=>r())));
let[b0,p0]=await page(port,'w=32&n=1');const meta=await p0.evaluate('meta()');await b0.close();
let q=[];for(const[id,t0,d]of meta){if(ids.length&&!ids.includes(id))continue;let a=Math.round(t0*30),e=Math.round((t0+d)*30);const k=Math.ceil((e-a)/75);for(let i=0;i<k;i++){const x=Math.round(a+(e-a)*i/k),y=Math.round(a+(e-a)*(i+1)/k),f=`${dir}/c_${String(x).padStart(5,'0')}.mkv`;if(ids.length||!fs.existsSync(f))q.push([id,x,y,f])}}
const tot=q.reduce((s,c)=>s+c[2]-c[1],0);let done=0;const T=Date.now();
await Promise.all([0,1,2,3].map(async k=>{while(q.length){const c=q.shift();const[b,p]=await page(port,`w=${w}&n=${n}`);const tmp=c[3]+'.tmp.mkv';
 const ff=sinks[k]=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${H}`,'-r','30','-i','-','-vf','vflip','-c:v','libx264','-preset','ultrafast','-qp','6','-pix_fmt','yuv444p','-threads','1',tmp],{stdio:['pipe','inherit','inherit']});const end=new Promise(r=>ff.on('close',r));
 for(let f=c[1];f<c[2];f++){await p.evaluate(([t,u])=>send(t,u),[f/30+1e-5,`http://localhost:${port}/f${k}`]);done++}
 ff.stdin.end();const code=await end;await b.close();if(code!==0){console.log('ERRO',c);continue}fs.renameSync(tmp,c[3]);const s=(Date.now()-T)/1000;console.log(`${c[0]} ${c[1]}-${c[2]} ok | ${done}/${tot} | ${(s/60).toFixed(1)}min | resta ${((tot-done)*s/done/60).toFixed(1)}min`)}}));
console.log('RENDER COMPLETO');process.exit()})();
