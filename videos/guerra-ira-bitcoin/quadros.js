// node quadros.js saida.jpg t1 t2 ...   -> folha de contato para conferência
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{const[o,...ts]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage();p.on('pageerror',e=>console.log('ERRO',e.message));
await p.goto('file://'+path.resolve(__dirname,'cena.html'));await p.evaluate(tl=>init(tl),JSON.parse(fs.readFileSync(path.join(__dirname,'timeline.json'))));
if(process.env.L)console.log(await p.evaluate(()=>BL.map(b=>b.w+' '+b.a.toFixed(1)+' '+b.ws.map(q=>q[0]).join(' ')).join('\n')));const d=await p.evaluate(ts=>{const s=.37,n=Math.min(5,ts.length),r=Math.ceil(ts.length/n),o=document.createElement('canvas');o.width=n*400;o.height=r*711;const g=o.getContext('2d');ts.forEach((t,i)=>{render(+t);g.drawImage(cv,(i%n)*400,Math.floor(i/n)*711,396,704)});return o.toDataURL('image/jpeg',.9)},ts);
fs.writeFileSync(o,Buffer.from(d.split(',')[1],'base64'));await b.close()})()
