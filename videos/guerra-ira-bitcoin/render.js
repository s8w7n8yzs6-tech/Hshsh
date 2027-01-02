// node render.js parte total saida.mp4  -> renderiza uma fatia do vídeo (30 fps)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');(async()=>{const[i,n,o]=process.argv.slice(2);const FPS=30;
const b=await chromium.launch();const p=await b.newPage();p.on('pageerror',e=>{console.log('ERRO',e.message)});await p.goto('file://'+path.resolve(__dirname,'cena.html'));
const d=await p.evaluate(tl=>init(tl),JSON.parse(fs.readFileSync(path.join(__dirname,'timeline.json'))));const N=Math.floor(d*FPS),a=Math.floor(N*i/n),z=Math.floor(N*(+i+1)/n);
const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',''+FPS,'-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],{stdio:['pipe','inherit','inherit']});
for(let k=a;k<z;k++){const u=await p.evaluate(t=>{render(t);return cv.toDataURL('image/jpeg',.95)},k/FPS);if(!f.stdin.write(Buffer.from(u.split(',')[1],'base64')))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));await b.close();console.log('parte',i,z-a)})()
