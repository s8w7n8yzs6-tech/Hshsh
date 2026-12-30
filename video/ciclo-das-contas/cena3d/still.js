// node still.js mod out.jpg w n t1 t2 ...   -> folha de contato
const {start,page}=require('./srv.js'),{spawnSync}=require('child_process'),fs=require('fs');
(async()=>{const[,,mod,out,w,n,...ts]=process.argv;let k=0;const H=Math.round(w*16/9/2)*2,tmp=fs.mkdtempSync(require('os').tmpdir()+'/st-');
const port=await start(async(u,b)=>{spawnSync('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${H}`,'-i','-','-vf','vflip',`${tmp}/${String(k++).padStart(3,'0')}.png`],{input:b})});
const[b,p]=await page(port,`mod=${mod}&w=${w}&n=${n}`);const t0=Date.now();for(const t of ts){try{await p.evaluate(([t,u])=>send(t,u),[+t,`http://localhost:${port}/f`])}catch(e){console.log('T',t,String(e).slice(0,500))}}
console.log('ms/frame',(Date.now()-t0)/ts.length);await b.close();const c=Math.min(ts.length,+process.env.COLS||6);spawnSync('ffmpeg',['-v','error','-y','-i',`${tmp}/%03d.png`,'-vf',`tile=${c}x${Math.ceil(ts.length/c)}:padding=6`,'-frames:v','1','-q:v','3',out],{stdio:'inherit'});fs.rmSync(tmp,{recursive:true});process.exit()})();
