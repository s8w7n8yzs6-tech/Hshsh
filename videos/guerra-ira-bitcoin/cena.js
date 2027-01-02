// Animação determinística: render(t) desenha o quadro do instante t (segundos).
const W=1080,H=1920,G=1190;            // G = linha do chão
const cv=document.getElementById('c'),x=cv.getContext('2d');
const PX='Placa',BR='Bricolage';
const C={coral:'#D97757',coralD:'#B85C3F',azul:'#6FA8DC',azulD:'#4C82B5',ink:'#171D24',solo:'#1B222B',ouro:'#F2B632',ouroD:'#C98A17',verm:'#E0483E',verde:'#4FB286',creme:'#FFF3DC',branco:'#FFFFFF',oleo:'#0B0D10'};
let TL,T=[];                            // T = início de cada cena
const ORD=['gancho','ormuz','posto','fed','piscina','noite','nemsempre','final'];
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,p)=>a+(b-a)*p;
const P=(t,a,d)=>clamp((t-a)/d);
const io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
const out=p=>1-Math.pow(1-p,3);
const back=p=>p<=0?0:p>=1?1:1+2.2*Math.pow(p-1,3)+1.2*Math.pow(p-1,2);
const bounce=p=>{const n=7.5625,d=2.75;if(p<1/d)return n*p*p;if(p<2/d)return n*(p-=1.5/d)*p+.75;if(p<2.5/d)return n*(p-=2.25/d)*p+.9375;return n*(p-=2.625/d)*p+.984375};
const rnd=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const mix=(a,b,p)=>{const f=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));const A=f(a),B=f(b);return '#'+A.map((v,i)=>Math.round(lerp(v,B[i],p)).toString(16).padStart(2,'0')).join('')};
const R=(a,b,w,h,c)=>{x.fillStyle=c;x.fillRect(a,b,w,h)};
function tx(s,a,b,sz,c,al='center',f=PX,){x.font=`700 ${f===PX?sz*1.16:sz}px ${f}`;x.textAlign=al;x.textBaseline='alphabetic';x.fillStyle=c;x.fillText(s,a,f===PX?b+sz*.06:b)}
// seta em degraus; d=1 sobe, d=-1 desce; u = tamanho do bloco
function seta(a,b,u,d,c){at(a,b,0,[1,d],()=>{[1,3,5,7].forEach((n,i)=>R(-n*u/2,(-5+i)*u,n*u,u+.6,c));R(-1.5*u,-1*u,3*u,5*u,c)})}
function at(a,b,r,s,fn){x.save();x.translate(a,b);if(r)x.rotate(r);if(Array.isArray(s))x.scale(s[0],s[1]);else if(s!==1)x.scale(s,s);fn();x.restore()}
function spr(rows,pal,a,b,c){for(let j=0;j<rows.length;j++)for(let i=0;i<rows[j].length;i++){const k=pal[rows[j][i]];if(k)R(a+i*c,b+j*c,c+.6,c+.6,k)}}
// instante em que a palavra (prefixo) é dita na linha i
function w(i,s,nth=0){const k=s.toLowerCase();let n=0;for(const[q,t]of TL.lines[i].words)if(q.toLowerCase().startsWith(k)&&n++===nth)return t;throw Error('palavra '+i+' '+s)}
const env=(t,who)=>{for(const l of TL.lines)if(l.w===who&&t>=l.start&&t<l.start+l.dur)return l.env[Math.floor((t-l.start)*30)]||0;return 0};
const fala=(t,who)=>TL.lines.some(l=>l.w===who&&t>=l.start-.05&&t<l.start+l.dur+.1);

// ---------- bonequinho ----------
// o: {cor,corD,sq,walk,L,R(braços -1..1),olho:[dx,dy],cara,boca,chapeu,cel}
function boneco(a,b,c,o){
  const walk=o.walk||0,ph=o.ph||0,bob=walk?Math.abs(Math.sin(ph))*c*.5:0,sq=o.sq||0;
  x.save();x.translate(a,b);x.scale(o.flip?-1:1,1);
  if(!o.semSombra)R(-5.2*c,-.18*c,10.4*c,.36*c,'rgba(0,0,0,.22)');
  // pernas
  [-4,-2,1,3].forEach((l,i)=>{const s=walk?Math.sin(ph+(i%2?Math.PI:0)):0;const up=Math.max(0,s)*c*.7;const dx=walk?Math.cos(ph+(i%2?Math.PI:0))*c*.5:0;R(l*c+dx,-2*c-bob-.3*c,c,2*c+bob+.3*c-up,o.corD)});
  x.translate(0,-2*c-bob);x.scale(1+sq*.07,1-sq*.10);x.rotate(o.tilt||0);
  // braços
  const br=(lado,v)=>{x.save();x.translate(lado*4.8*c,-2.9*c);x.rotate(lado*-v*1.15);R(lado>0?0:-2*c,-.9*c,2*c,1.8*c,o.cor);x.restore()};
  br(-1,o.L||0);br(1,o.R||0);
  R(-5*c,-6*c,10*c,6*c,o.cor);R(-5*c,-.55*c,10*c,.55*c,o.corD);
  // olhos
  const[ex,ey]=o.olho||[0,0],e=o.cara||'n',K='#16110F';
  for(const s of[-1,1]){const cx=s*2.6*c+ex*c*.45,cy=-3.9*c+ey*c*.4;
    if(e==='pisca')R(cx-.55*c,cy-.02*c,1.1*c,.3*c,K);
    else if(e==='feliz'){R(cx-.8*c,cy+.1*c,.55*c,.55*c,K);R(cx-.3*c,cy-.4*c,.6*c,.55*c,K);R(cx+.25*c,cy+.1*c,.55*c,.55*c,K)}
    else if(e==='susto'){R(cx-.95*c,cy-1.15*c,1.9*c,2.3*c,'#fff');R(cx-.35*c+ex*c*.2,cy-.45*c,.7*c,.9*c,K)}
    else if(e==='x'){for(const q of[-1,0,1]){R(cx+q*.5*c-.25*c,cy+q*.5*c-.25*c,.5*c,.5*c,K);R(cx+q*.5*c-.25*c,cy-q*.5*c-.25*c,.5*c,.5*c,K)}}
    else R(cx-.45*c,cy-.9*c,.9*c,1.8*c,K)}
  const m=o.boca||0;if(m>.08)R(-.7*c+ex*c*.45,-1.9*c,1.4*c,(.25+m*1.15)*c,'#3A1712');
  if(o.chapeu==='obra'){R(-4.4*c,-6.9*c,8.8*c,1*c,'#F6C945');R(-3.4*c,-8.3*c,6.8*c,1.5*c,'#F6C945');R(-.6*c,-8.8*c,1.2*c,2*c,'#FFE28A');R(-4.4*c,-6.15*c,8.8*c,.3*c,'#C99A1E')}
  if(o.chapeu==='bone'){R(-4*c,-7.5*c,7.2*c,1.6*c,'#F4F1EA');R(-5.9*c,-6.5*c,3*c,.7*c,'#CFC8B8');R(-.9*c,-7.9*c,1*c,.5*c,'#E0483E')}
  if(o.chapeu==='gravata'){R(-.5*c,-1.2*c,1*c,.5*c,'#8E2F2A');R(-.7*c,-.75*c,1.4*c,1.5*c,'#8E2F2A')}
  if(o.chapeu==='oculos'){R(-4*c,-5*c,3*c,1.8*c,'#101418');R(1*c,-5*c,3*c,1.8*c,'#101418');R(-1*c,-4.8*c,2*c,.5*c,'#101418')}
  if(o.chapeu==='marujo'){R(-2.4*c,-7.3*c,4.8*c,1.4*c,'#fff');R(-3*c,-6.3*c,6*c,.5*c,'#DCE6EE')}
  x.restore();
}
function celular(a,b,c,t,sobe){at(a,b,-.12,1,()=>{R(-1.5*c,-2.6*c,3*c,5.2*c,'#11161C');R(-1.2*c,-2.2*c,2.4*c,4.2*c,'#21364A');
  for(let i=0;i<5;i++){const h=(.5+rnd(i+3)*.7)*c;R(-1.1*c+i*.46*c,-1.5*c+(sobe?4-i:i)*.5*c,.34*c,h,i%3==1&&!sobe?C.verde:sobe?C.verde:C.verm)}})}

// ---------- moeda ----------
const BT=["..#.#..","#####..",".#...#.",".#...#.",".####..",".#...#.",".#...#.","#####..","..#.#.."];
let MO=null;
function moeda(a,b,c,rot=0){if(!MO){const k=20;MO=document.createElement('canvas');MO.width=MO.height=15*k;const g=MO.getContext('2d');const q=(i,j,cor)=>{g.fillStyle=cor;g.fillRect(i*k,j*k,k,k)};
  for(let j=-7;j<=7;j++)for(let i=-7;i<=7;i++){const d=Math.hypot(i,j);if(d<7.5)q(i+7,j+7,d>6.3?C.ouroD:(i+j<-6?'#FFD776':C.ouro))}
  BT.forEach((l,j)=>[...l].forEach((h,i)=>{if(h==='#')q(i+4,j+3,'#7A4B06')}))}
  at(a,b,rot,1,()=>x.drawImage(MO,-7.5*c,-7.5*c,15*c,15*c))}
const BARRIL=[".######.","########","=hh=====","########","########","=hh=====","########",".######."];
function barril(a,b,c,cor='#2D3944',cl='#56697A'){spr(BARRIL,{'#':cor,'=':cl,'h':mix(cl,'#ffffff',.3)},a-4*c,b-8*c,c)}

// ---------- fundo ----------
const CEU=['#15323A','#8CCBD3','#F2B27A','#A9B9D1','#7FD0C0','#121A38','#F5CF7C','#233B52'];
function fundo(cam){
  const i=clamp(Math.floor(cam),0,6),p=clamp(cam-i);const ceu=mix(CEU[i],CEU[i+1],p);R(0,0,W,H,ceu);
  const noite=clamp(1-Math.abs(cam-5)*1.6);if(noite>0){x.globalAlpha=noite;for(let k=0;k<46;k++){const s=rnd(k)>.8?8:5;R(rnd(k+50)*W,120+rnd(k+90)*700,s,s,'#CFE0FF')}spr(['..###..','.##....','##.....','##.....','##....#','.##..##','..####.'],{'#':'#FFF1C2'},880,150,15);x.globalAlpha=1}
  for(const[v,a,b,sh]of[[.22,300,.10,1],[.45,170,.18,2]]){const cor=mix(ceu,'#0E1A22',b);const off=cam*W*v;const s=90;for(let k=Math.floor(off/s);k<=(off+W)/s;k++){const h=a*(.45+rnd(k*3.1+sh*17)*.75);R(k*s-off-1,G-h,s+2,h,cor)}}
}
function solo(cam,t){
  R(0,G,W,H-G,C.solo);const g=mix(C.solo,'#ffffff',.14);R(0,G,W,16,g);
  const off=cam*W;const s=54;for(let k=Math.floor(off/s);k<=(off+W)/s;k++)for(let j=0;j<13;j++){if(rnd(k*7.3+j*13.7)>.80)R(k*s-off,G+40+j*s,27,14,'#232C37')}
  // cano que liga tudo
  R(0,1232,W,64,'#55636F');R(0,1232,W,10,'#8796A3');R(0,1286,W,10,'#3A4650');R(0,1246,W,36,'#0F1419');
  const k0=Math.floor(off/36);for(let k=k0-20;k<k0+52;k++){const wx=k*36+((t*150)%36)-off;if(wx<-40||wx>W)continue;const e=(wx+off)/W;const cor=e<.9?'#39444E':e<2.55?C.oleo:e<3.6?C.verm:e<4.9?'#3E6F5B':'#39444E';
    R(wx,1250,30,28,cor);if(e>=.9)R(wx+4,1254,14,5,mix(cor,'#ffffff',.35))}
  for(let j=Math.floor(off/540);j<=(off+W)/540+1;j++){const a=j*540-off;R(a-14,1222,28,84,'#6B7A87');R(a-14,1222,28,10,'#9AA9B5')}
}

// ---------- cenas (origem = canto esquerdo da estação) ----------
function plaquinha(s,a,b,c='rgba(0,0,0,.55)'){tx(s,a,b,30,c)}
function sGancho(t){
  tx('GUERRA EUA × IRÃ',W/2,196,92,C.creme);tx('por que mexe com o bitcoin?',W/2,262,54,C.ouro);
  const t0=0,q=w(0,'quem');
  const cs=[[.55,.62],[.62,.57],[.57,.70],[.70,.66],[.66,.78],[.78,.74],[.74,.80],[.80,.72]];
  const Y=v=>880-v*640;
  for(let j=0;j<4;j++)R(0,420+j*150,W,3,'rgba(255,255,255,.07)');
  cs.forEach(([o,c],i)=>{const a=46+i*104,p=1;const up=c>o;const cor=up?C.verde:C.verm;const y0=Y(Math.max(o,c)),h=Math.abs(o-c)*640;R(a+27,y0-26,10,h+52,cor);R(a,y0,64,h,cor)});
  const p=out(P(t,q-.1,.75));const a=46+8*104,top=Y(.72);R(a+27,top-20,10,p*500+30,C.verm);R(a,top,64,Math.max(8,p*500),C.verm);if(p>0)R(a,top,18,Math.max(8,p*500),'#F0736A');
  // moeda despenca
  const cx=a+32,f=P(t,q-.05,.85);const yy=f<=0?top-62+Math.sin(t*5)*6:lerp(top-62,G-76,bounce(f));const rx=lerp(cx,560,io(f));
  moeda(rx,yy,10,f>0?-(1-f)*1.5*0-io(f)*Math.PI*2:0);
  const n=w(1,'US$')-.1;if(t>n){const k=back(P(t,n,.4));at(400,690,0,k,()=>{R(-330,-120,660,210,C.verm);R(-330,70,660,20,'#A93029');tx('abaixo de',0,-62,46,'#FFD9D4');tx('US$ 47 mil',0,46,102,'#fff')})}
}
function sOrmuz(t){
  // outdoor com o mapa
  R(150,840,26,360,'#54616C');R(904,840,26,360,'#54616C');R(40,250,1000,640,'#3B4853');R(58,268,964,604,'#2F8496');
  x.save();x.beginPath();x.rect(58,268,964,604);x.clip();
  for(let k=0;k<26;k++){const a=58+((rnd(k)*964+t*14)%964);R(a,300+rnd(k+9)*540,34,6,'#4A9DAE')}
  const s=40;
  // Irã em cima, península embaixo; o corredor aperta no meio
  for(let i=0;i<25;i++){const u=i*s;const d=Math.abs(i-14);const topo=250-Math.min(150,0)+(-Math.min(110,d*17))+rnd(i)*14;R(58+u,268,s+1,Math.max(70,Math.round(topo/20)*20),'#E3BE7B');R(58+u,268+Math.max(70,Math.round(topo/20)*20)-14,s+1,14,'#C79A55');
    const e=i-14;let base=e>=-7&&e<=5?250-Math.abs(e)*(e<0?26:34):40;base=Math.max(base,i>17?150:70)-10;base=Math.round(base/20)*20;R(58+u,872-base,s+1,base,'#D9AE69');R(58+u,872-base,s+1,12,'#EBCB8C')}
  tx('IRÃ',618,376,92,'#6E4A1C');tx('OMÃ',700,838,52,'#6E4A1C');tx('GOLFO PÉRSICO',200,660,38,'#CFEDF2');
  // ataque: pulsos
  const a0=w(2,'atacar');if(t>a0)for(const[i,[a,b]]of[[300,330],[820,345],[420,395]].entries()){const q=((t-a0-i*.25)*1.3);if(q<0)continue;const f=q%1;x.globalAlpha=1-f;const r=12+f*46;x.strokeStyle=C.verm;x.lineWidth=12;x.strokeRect(a-r,b-r,r*2,r*2);x.globalAlpha=1;R(a-11,b-11,22,22,C.verm)}
  // petroleiros
  for(let k=0;k<6;k++){const u=((t*70+k*215)%1290)-130;const a=58+u;const yy=560+Math.sin((u-100)/170)*22;R(a,yy,120,22,'#7C2F22');R(a+8,yy-16,78,18,'#1C242B');R(a+92,yy-38,20,40,'#F3F0E6');for(let m=0;m<3;m++)R(a+14+m*24,yy-24,14,9,'#F2B632')}
  x.restore();
  const e0=w(2,'Estreito');if(t>e0){const k=back(P(t,e0,.35)),pz=t>TL.lines[3].start?1+.05*Math.sin((t-TL.lines[3].start)*9)*Math.exp(-(t-TL.lines[3].start)):1;
    at(618,452,0,k*pz,()=>{R(-210,-38,420,68,C.ink);R(-14,28,28,30,C.ink);tx('ESTREITO DE ORMUZ',0,15,46,C.ouro)})}
  const v=w(4,'20%');if(t>v-.25){R(58,690,964,182,'#1C242B');for(let i=0;i<10;i++){const q=back(P(t,v-.25+i*.05,.3));const on=i<2&&t>v;at(370+i*67,846,0,q*(on?1+.06*Math.sin(t*8):1),()=>barril(0,0,7,on?C.ouro:'#44535F',on?C.ouroD:'#5D6E7B'))}
    const k=back(P(t,v,.35));at(200,806,0,k,()=>tx('~20%',0,0,112,C.ouro));tx('do petróleo do mundo',360,752,42,C.creme,'left')}
}
const BOMBA=["######...","#wwww#.#.","#wwww#.##","######.##","######..#","######..#","######.##","######.#.","######..."];
const CAMINHAO=["bbbbbbbb....","bbbbbbbb....","bbbbbbbbrrr.","bbbbbbbbrwwr","bbbbbbbbrwwr","bbbbbbbbrrrr","kkkkkkkkkkkk",".oo....ooo..",".oo....ooo.."];
const CESTA=["..g..rr...","..gg.rrr.y","...g.rrryy","##########","#=#=#=#=##","##########",".#=#=#=#=.",".########.",".#=#=#=#=.","..######.."];
function sPosto(t){
  const s=w(5,'subiu'),m=w(5,'medo');
  // totem de preço
  R(215,560,40,640,'#4B3A33');R(825,560,40,640,'#4B3A33');
  const k=1+.03*Math.exp(-Math.max(0,t-s)*3)*Math.sin(Math.max(0,t-s)*30);
  at(540,410,0,k,()=>{R(-420,-170,840,340,'#3A2A26');R(-400,-150,800,300,'#1D1714');tx('BARRIL DE PETRÓLEO',-40,-92,46,'#F7D9B8');
    const p=io(P(t,s-.1,2.4));const v=lerp(84.32,90.33,p);const cor=p>0?'#FF6B57':'#F2B632';tx('US$ '+v.toFixed(2).replace('.',','),0,58,136,cor);tx('Brent, 31/12/2026',0,118,32,'#B59C8B')});
  const q=w(5,'7%');if(t>q){at(880,250,.09,back(P(t,q,.35)),()=>{R(-120,-56,240,112,C.verm);tx('+7%',0,30,80,'#fff')})}
  // cobertura com os itens
  R(70,886,940,46,'#C8553D');R(70,886,940,12,'#E88063');R(70,920,940,12,'#9C3E2B');R(110,932,34,258,'#8D6E5E');R(936,932,34,258,'#8D6E5E');
  const it=[[w(6,'gasolina'),BOMBA,{'#':'#B23A48','w':'#DCEFF2','.':0},15,230,'gasolina'],[w(6,'frete'),CAMINHAO,{b:'#F3F0E6',r:'#3F7CAC',w:'#CDE8F4',k:'#2B333B',o:'#14181D'},17,540,'frete'],[w(6,'comida'),CESTA,{g:'#4FB286',r:'#D9483B',y:'#F2B632','#':'#8A5A2B','=':'#C08B4F'},15,850,'comida']];
  for(const[q,sp,pal,c,a,n]of it){if(t<q-.05)continue;const f=P(t,q-.05,.45);at(a,886,0,[1,1],()=>{x.translate(0,-(1-bounce(f))*260);const ww=sp[0].length*c,hh=sp.length*c;spr(sp,pal,-ww/2,-hh,c);});
    const g=back(P(t,q+.25,.35));if(g>0)at(a+74,886-sp.length*c-16+Math.sin(t*6+a)*4,0,g,()=>{R(-46,-62,92,70,C.verm);seta(0,-24,6.5,1,'#fff')})}
}
function sFed(t){
  // prédio
  R(330,1130,720,60,'#D5D9E2');R(360,1090,660,42,'#E6E9EF');R(390,690,600,400,'#B9C1D0');
  for(let i=0;i<6;i++){const a=402+i*102;R(a,690,64,400,'#F2F4F8');R(a+44,690,20,400,'#CFD6E2');R(a-8,690,80,20,'#fff');R(a-8,1070,80,20,'#fff')}
  R(360,610,660,80,'#E6E9EF');R(360,676,660,14,'#A7B0C1');for(let i=0;i<7;i++)R(360+i*47,610-(i+1)*18,660-i*94,19,i%2?'#DDE2EA':'#E6E9EF');
  tx('FED',690,672,68,'#3B4A63');
  // painel de juros
  const s=w(9,'Subiu');const v=TL.lines[8].start;if(t>v){const k=back(P(t,v,.35));const p=io(P(t,s,.9));
    at(690,362,0,k,()=>{R(-300,-112,600,210,'#22304A');R(-284,-96,568,178,'#121B2C');tx('JUROS DOS EUA (TETO)',0,-54,38,'#A9B9D1');tx(lerp(4,4.25,p).toFixed(2).replace('.',',')+'%',-34,54,98,p>0?'#FF6B57':'#F2B632');
      const u=p>0?-Math.abs(Math.sin((t-s)*5))*12*(t<s+3?1:0):0;if(p>0){seta(200,26+u,10,1,'#FF6B57')}})
    // bonequinho banqueiro puxa a alavanca
    const L=lerp(.5,-.6,io(P(t,s-.1,.5)));}
  
  // termômetro
  const i0=w(7,'inflação'),n=w(7,'3,7%');const p=io(P(t,i0,n-i0+.5));const val=lerp(1.2,3.7,p);
  const Y=u=>850-u*135;R(96,290,104,640,'#F2F4F8');R(114,308,68,560,'#33415A');R(78,850,140,120,'#F2F4F8');R(96,866,104,86,C.verm);R(126,Y(val),44,866-Y(val),C.verm);
  for(let u=1;u<=4;u++)R(182,Y(u)-3,18,6,'#7E8AA0');
  R(60,Y(2)-5,190,10,C.verde);tx('meta',258,Y(2)-4,36,'#1F5E45','left');tx('2%',258,Y(2)+38,40,'#1F5E45','left');
  if(t>n-.1)at(150,236,0,back(P(t,n-.1,.35)),()=>{tx('3,7%',0,-6,92,'#A72B23');tx('inflação EUA',0,38,34,'#3B4A63')});
}
function tanque(a,b,wd,h,nv,cor,t){R(a-16,b-h,wd+32,h+16,'#E9F7F3');R(a,b-h,wd,h,'#2C5F5A');const y=b-h*nv;R(a,y,wd,h*nv,cor);for(let i=0;i<wd/30;i++){const o=Math.sin(t*3+i*.9)*5;R(a+i*30,y-6+o,Math.min(30,wd-i*30)+1,12,mix(cor,'#ffffff',.35))}
  for(let k=0;k<9;k++){const yy=y+40+rnd(k+a)*(h*nv-60);if(yy<b-24&&h*nv>90)R(a+24+rnd(k*3+a)*(wd-90),yy+Math.sin(t*2+k)*4,38,20,mix(cor,'#0B3B2A',.35))}
  R(a,b-h,14,h,'rgba(255,255,255,.18)')}
function sPiscina(t){
  const c0=w(10,'corre');const p=io(P(t,c0,3.6));const A=lerp(.25,.86,p),B=lerp(.86,.24,p);
  // tubo entre os tanques
  R(470,742,140,66,'#55636F');R(470,752,140,46,'#173C37');for(let k=0;k<5;k++){const u=(k*34+(p>0&&p<1?t*190:0))%150;R(606-u,758,20,34,'#58C08F')}
  tanque(70,860,400,520,A,'#58C08F',t);tanque(610,860,400,520,B,'#58C08F',t+2);
  R(54,250,432,76,'#1F4B46');tx('RENDA FIXA EUA',270,302,46,C.creme);R(594,250,432,76,'#8E3A2E');tx('ATIVOS DE RISCO',810,302,46,C.creme);
  // cofre/cadeado
  const g=w(10,'segura');if(t>g-.1)at(270,690-60*0,0,back(P(t,g-.1,.4)),()=>{R(-54,-20,108,86,C.creme);R(-36,-66,16,50,C.creme);R(20,-66,16,50,C.creme);R(-36,-76,72,16,C.creme);R(-9,6,18,34,'#1F4B46')});
  const yy=860-520*B;const q=Math.sin(t*2.2)*.08;moeda(810,yy-30+Math.sin(t*2.6)*6,11.5,q);
  const z=w(11,'boia');at(810,yy-112+Math.sin(t*2.6)*6,q,1,()=>boneco(0,4,9,{cor:'#E9C46A',corD:'#C39A3C',chapeu:p>.6?0:'oculos',cara:p>.6?'susto':'n',semSombra:1,L:p>.6?.9:0,R:p>.6?.9:0,sq:Math.sin(t*5)*.3}));
}
function sNoite(t){
  // bolsa fechada
  R(40,640,470,550,'#27335C');R(40,640,470,18,'#3A4A80');R(70,676,410,120,'#1A2344');tx('BOLSA',275,768,90,'#8FA0D8');R(120,820,310,370,'#141B36');for(let i=0;i<12;i++)R(120,820+i*30,310,14,'#1F2950');
  const f=w(12,'feriado');if(t>f-.1)at(275,876,-.06,back(P(t,f-.1,.35)),()=>{R(-170,-58,340,116,C.creme);tx('FECHADA',0,0,52,'#8E2F2A');tx('feriado',0,42,36,'#5B4A3A')});
  // quiosque do bitcoin
  const fl=(Math.floor(t*9)%13===0)?.55:1;R(570,690,470,500,'#3A2A5A');R(570,690,470,18,'#5B4390');R(620,900,370,290,'#FFD27A');R(620,900,370,16,'#B8862E');R(798,916,14,274,'#B8862E');
  x.globalAlpha=fl;R(596,720,418,150,'#1A1230');x.strokeStyle=C.ouro;x.lineWidth=8;x.strokeRect(604,728,402,134);tx('BITCOIN 24H',805,818,68,C.ouro);x.globalAlpha=1;
  // dominós da alavancagem sobre os telhados
  const l=w(13,'liquidado')-.25,a0=w(13,'alavancado');const nS=w(12,'vender');
  const vis=back(P(t,TL.lines[13].start-.1,.4));
  if(vis>0){const X0=150;for(let i=0;i<5;i++){const a=X0+i*170,base=a<530?640:690;const h=210;const q=P(t,l+i*.20,.42);const ang=q<=0?Math.sin(t*3+i)*.012:lerp(0,1.18,q*q);
      at(a+26,base,ang,[1,vis],()=>{for(let j=0;j<6;j++)R(-52,-(j+1)*35,52,33,j%2?'#E0484E':'#F0736A');tx('10x',-26,-82,34,'#fff')});
      const k=P(t,l+i*.20,.8);const cx=a+(k>0?k*120:0),cy=base-h*vis-(k>0?Math.sin(k*Math.PI)*90-k*k*260*0:0)+(k>0?k*k*240:0);
      if(k<1)at(cx,cy,k*5,1,()=>boneco(0,0,8.5,{cor:i%2?'#8FBF8B':'#E9C46A',corD:i%2?'#67986A':'#C39A3C',semSombra:1,cara:k>0?'x':'n',L:k>0?.9:.3,R:k>0?.9:.3,sq:Math.sin(t*6+i)*.3}))}
    const em=w(13,'empurrou');if(t>em)at(640,300,0,back(P(t,em,.35)),()=>{const d=Math.sin(t*7)*8;R(-100,-70,200,140,C.verm);seta(0,d,12,-1,'#fff')})}
  // correria para vender
  if(t>nS&&t<TL.lines[13].start+.3)for(let i=0;i<4;i++){const q=(t-nS-i*.28)/1.5;if(q<0||q>1)continue;boneco(lerp(440,800,q),1180,11,{cor:['#E9C46A','#8FBF8B','#C79BD8','#E58F7B'][i],corD:['#C39A3C','#67986A','#9A6FAE','#B96753'][i],walk:1,ph:t*22+i,cara:'susto',L:.9,R:.9})}
}
function sNem(t){
  const painel=(y,h,tt,sub,pts,p,marca,tag)=>{R(50,y,980,h,'#FFF7E6');R(50,y+h-12,980,12,'#D9B45B');tx(tt,84,y+58,46,'#5B3B12','left');tx(sub,996,y+54,28,'#A98B5A','right');
    const X=u=>100+u*880,Y=v=>y+132+(1-v)*(h-180);const n=Math.floor(p*(pts.length-1)),fr=p*(pts.length-1)-n;
    if(marca!=null&&p>marca*.98){const a=X(marca);for(let j=0;j<(h-110)/24;j++)R(a-3,y+84+j*24,6,14,C.verm);tx('ataque',a-14,y+h-36,38,C.verm,'right')}
    let px=X(0),py=Y(pts[0]);const N=pts.length-1;for(let i=0;i<=n;i++){const v=pts[i];const vx=X(i/N);const vy=Y(v);const wd=880/N;const at1=i===n?fr:1;if(i<N){const v2=pts[i+1];const c=v2>=v?C.verde:C.verm;const y2=Y(v2);R(vx,Math.min(vy,y2)-7,wd*at1+1,Math.max(14,Math.abs(y2-vy)+14),c);px=vx+wd*at1;py=lerp(vy,y2,at1)}else{px=vx;py=vy}}
    if(p>0)moeda(px,py-52,6,p*12)};
  const a=w(15,'Em',0);
  // a pergunta vira conta; "nem sempre" risca
  if(t<a){const k=1-P(t,a-.3,.3),z=TL.lines[14].start;const f=(q)=>back(P(t,q,.35))*k;const ne=w(15,'sempre');
    at(250,520,0,f(w(14,'guerra')-.1)*1.9,()=>{x.save();R(-70,-70,140,140,'#5A2A2A');icone(0,t,1);x.restore()});tx('guerra',250,740,70*Math.min(1,k),'#5B3B12');
    at(520,520,0,f(w(14,'é')-.05),()=>{R(-60,-40,120,28,'#5B3B12');R(-60,14,120,28,'#5B3B12')});
    at(800,500,0,f(w(14,'bitcoin')-.1),()=>{moeda(0,0,15,0)});const c=f(w(14,'caindo')-.1);at(930,580+Math.sin(t*7)*8,0,c,()=>{seta(0,0,20,-1,C.verm)});
    const e=f(ne-.15);if(e>0)at(530,520,-.06,e,()=>{R(-345,-90,690,180,C.verm);R(-345,70,690,20,'#A93029');tx('NEM SEMPRE',0,38,112,'#fff')})}const t1=w(15,'caiu'),t2=w(15,'recuperou');
  const p1=t<t1-.3?.22*P(t,a,t1-.3-a):t<t2?lerp(.22,.5,io(P(t,t1-.3,1.2))):lerp(.5,1,io(P(t,t2,1.5)));
  const pA=[.80,.84,.78,.82,.80,.45,.12,.10,.28,.42,.55,.66,.74,.80,.79];
  if(t>a-.3)x.save(),x.translate(0,-(1-out(P(t,a-.3,.45)))*640),painel(236,330,'1º ataque (28/02/2026)','ilustração',pA,t<a?0:p1,.27),x.restore();
  const s=w(15,'6%');if(t>s-.1)at(880,500,0,back(P(t,s-.1,.35)),()=>{R(-100,-44,200,84,C.verm);tx('-6%',0,20,70,'#fff')});
  const g=w(15,'agora');if(t>g-.25)at(540,0,0,1,()=>{x.translate(-540,(1-out(P(t,g-.25,.4)))*-40);x.globalAlpha=P(t,g-.25,.25);
    painel(590,300,'Agora (01/01/2027)','ilustração',[.95,.97,.9,.92,.8,.74,.76,.62,.55,.57,.5,.34,.22,.2,.16],io(P(t,g,3.2)),.72);
    const b=w(15,'parte');const e=w(15,'antes');if(t>e-.1)at(300,836,0,back(P(t,e-.1,.35)),()=>{R(-180,-34,360,60,C.ink);tx('já vinha caindo',0,12,44,C.ouro)});x.globalAlpha=1});
}
function icone(k,t,on){ // centro 0,0 ~150px
  if(k===0){const r=18+(on?((t*1.6)%1)*38:20);x.strokeStyle=C.verm;x.lineWidth=12;x.globalAlpha=on?1-((t*1.6)%1):.6;x.strokeRect(-r,-r,r*2,r*2);x.globalAlpha=1;R(-16,-16,32,32,C.verm)}
  if(k===1)barril(0,52,13,'#10151A','#4D5F6D');
  if(k===2){R(-16,-54,32,80,'#F2F4F8');R(-26,18,52,38,'#F2F4F8');R(-8,-30,16,60,C.verm);R(-16,26,32,22,C.verm)}
  if(k===3){for(let i=0;i<4;i++)R(-52+i*29,-16,18,56,'#F2F4F8');R(-60,40,120,14,'#F2F4F8');R(-60,-28,120,14,'#F2F4F8');R(-40,-40,80,13,'#F2F4F8');R(-20,-52,40,13,'#F2F4F8')}
  if(k===4)moeda(0,0,7.4,Math.sin(t*3)*.1)}
function sFinal(t){
  const N=['GUERRA','PETRÓLEO','INFLAÇÃO','JUROS','BITCOIN'],BG=['#5A2A2A','#B9683A','#8E3040','#3F5478','#1F6B5C'];
  const ts=['guerra','petróleo','inflação','juros','bitcoin'].map(s=>w(16,s));const ol=w(16,'Olha'),pe=w(16,'petróleo',1);
  const h=128,y0=226;R(70,y0-22,940,5*h+44,'#0F1822');
  for(let k=0;k<5;k++){const y=y0+k*h,on=t>=ts[k],foco=t>pe-.1;const pulo=on?1+.06*Math.exp(-(t-ts[k])*6)*Math.cos((t-ts[k])*20):1;
    const ap=foco&&k!==1;const cor=on?BG[k]:'#1C2936';R(92,y+4,896,h-8,cor);
    if(on)at(220,y+h/2,0,pulo*.92,()=>icone(k,t,1));tx(N[k],340,y+h/2+28,foco&&k===1?88:76,on?(foco&&k===1?C.ouro:C.creme):'#33465A','left');if(ap)R(92,y+4,896,h-8,'rgba(15,24,34,.62)')}
  // cano descendo pelos andares
  R(880,y0-22,56,5*h+44,'#55636F');R(880,y0-22,10,5*h+44,'#8796A3');R(892,y0-22,34,5*h+44,'#0F1419');
  let nv=0;for(let k=0;k<5;k++)nv+=io(P(t,ts[k]-.1,.45));const hh=nv*h+(nv>=4.99?22:0);for(let y=0;y<hh;y+=32){const k=Math.min(4,Math.floor(y/h));const o=(t*120)%32;const yy=y0+y+o-16;if(yy<y0+hh-20)R(895,yy,28,24,[C.verm,'#3B4650',C.verm,'#6F8FC2',C.ouro][k])}
  for(let k=0;k<6;k++)R(870,y0-22+k*(h+5),76,20,'#6B7A87');
  if(t>pe-.1){const k=P(t,pe-.1,.25);x.strokeStyle=C.ouro;x.lineWidth=12;x.globalAlpha=k;x.strokeRect(86,y0+h-2,908,h+4);x.globalAlpha=1}
}
const CENAS=[sGancho,sOrmuz,sPosto,sFed,sPiscina,sNoite,sNem,sFinal];

// ---------- legendas ----------
let BL=[];
function blocos(){const len=a=>a.reduce((s,q)=>s+q[0].length+1,-1),MX=36;
  for(const l of TL.lines){const fim=l.start+l.dur;let cl=[[]];for(const[qi,q]of l.words.entries()){if((l.q||[]).includes(qi)){cl.push([]);q.qb=1}cl[cl.length-1].push(q);if(/[.,?!:]$/.test(q[0])&&!/^US/.test(q[0]))cl.push([])}cl=cl.filter(c=>c.length);
    const out=[];for(const c of cl){const u=out[out.length-1];if(u&&!c[0].qb&&len(u)+1+len(c)<=MX&&(!/[.?!:]$/.test(u[u.length-1][0])||len(u)<6)){u.push(...c);continue}
      const n=Math.ceil(len(c)/MX);let r=c;for(let k=n;k>1;k--){const alvo=len(r)/k;let i=1;while(i<r.length-1&&len(r.slice(0,i+1))<=Math.min(MX,alvo+4))i++;if(/^(o|a|e|de|do|da|que|é|para|na|no|em|as|os|mais)$/i.test(r[i-1][0])&&i>2)i--;out.push(r.slice(0,i));r=r.slice(i)}out.push(r)}
    for(const c of out)BL.push({w:l.w,ws:c,a:c[0][1]-.04,fim})}
  BL[0].a=-1;BL.forEach((b,i)=>{const nx=BL[i+1];b.b=nx?Math.min(nx.a,b.fim+.5):b.fim+.5})}
function legenda(t){const b=BL.find(b=>t>=b.a&&t<b.b);if(!b)return;const sz=78;x.font=`700 ${sz}px ${BR}`;const sp=x.measureText(' ').width;
  const ms=b.ws.map(q=>x.measureText(q[0]).width);const tot=ms.reduce((a,c)=>a+c+sp,-sp);let lin=[[]];
  if(tot<=900)lin=[b.ws.map((_,i)=>i)];else{let best=1e9,c=1;for(let i=1;i<ms.length;i++){const a=ms.slice(0,i).reduce((s,v)=>s+v+sp,-sp),d=ms.slice(i).reduce((s,v)=>s+v+sp,-sp);if(Math.max(a,d)<best){best=Math.max(a,d);c=i}}lin=[b.ws.map((_,i)=>i).slice(0,c),b.ws.map((_,i)=>i).slice(c)]}
  const cor=b.w==='A'?'#F4936F':'#8CC4F7';const y0=lin.length===1?1468:1424;
  lin.forEach((ix,r)=>{const wd=ix.reduce((s,i)=>s+ms[i]+sp,-sp);const esc=Math.min(1,940/wd);x.save();x.translate(W/2,y0+r*92);x.scale(esc,esc);let a=-wd/2;for(const i of ix){const on=t>=b.ws[i][1]-.03;x.font=`700 ${sz}px ${BR}`;x.textAlign='left';x.fillStyle=on?cor:'#F4F1EA';x.fillText(b.ws[i][0],a,0);a+=ms[i]+sp}x.restore()})}

// ---------- personagens principais ----------
function atores(t,cam){
  const c=23;let mov=0,ph=0;for(let i=1;i<8;i++){const p=P(t,T[i]-.6,.75);if(p>0&&p<1){mov=1;ph=p*Math.PI*5}}
  const est=Math.round(cam);const fA=fala(t,'A'),fB=fala(t,'B'),eA=env(t,'A'),eB=env(t,'B');
  const pis=(o)=>((t+o)%3.7)<.12||((t+o)%6.1)<.1;
  const q=w(0,'quem');
  // A (Laranja)
  const sai=T.A;let ya=G;let vis=1;
  if(t<T[1]-.6){const p=P(t,sai,.55);vis=p>0;ya=p<1?lerp(G+190,G-64,out(p))-Math.sin(p*Math.PI)*110:G-64}
  else if(t<T[1]+.2)ya=lerp(G-64,G,io(P(t,T[1]-.6,.4)));
  const xa=270,xb=815;
  const gA=Math.sin(t*3.1)*.5+Math.sin(t*5.3)*.3;
  let A={cor:C.coral,corD:C.coralD,chapeu:'obra',walk:mov,ph,olho:mov?[1,0]:fA?[.5+.3*Math.sin(t*.9),-.2]:[1,0],boca:eA,sq:mov?0:eA*.9+Math.sin(t*2.4)*.15,L:fA?.25+.35*gA:-.1,R:fA?.55+.45*Math.sin(t*2.3+1):-.1,cara:pis(0)?'pisca':'n',tilt:fA?Math.sin(t*2.1)*.02:0};
  let B={cor:C.azul,corD:C.azulD,chapeu:'bone',walk:mov,ph:ph+1,olho:mov?[1,0]:fB?[-.6,-.2]:[-1,0],boca:eB,sq:mov?0:eB*.9+Math.sin(t*2.2+2)*.15,L:fB?.4+.4*Math.sin(t*4.1):-.1,R:fB?.3+.4*Math.sin(t*3.3):-.1,cara:pis(1.7)?'pisca':'n',tilt:fB?Math.sin(t*2.6)*.025:0};
  let bx=xb,by=G,cel=0;
  // atuação por cena
  if(t<T[1]-.6){if(t<q)B.olho=[-.6,-.9];else if(t<TL.lines[1].start+1.9){B.cara='susto';B.L=.9;B.R=.9;if(t<q+.5)by-=Math.sin(P(t,q+.1,.4)*Math.PI)*70}}
  const olhaCima=(a,b,o,e)=>{if(t>=a&&t<b)o.olho=e};
  olhaCima(T[1]+.2,TL.lines[3].start,B,[-.5,-1]);olhaCima(TL.lines[3].start,TL.lines[4].start,B,[-.6,-1]);olhaCima(TL.lines[4].start,T[2]-.6,B,[-.4,-1]);
  olhaCima(T[2]+.2,TL.lines[6].start,B,[-.6,-1]);if(t>w(5,'7%')&&t<TL.lines[6].start)B.cara='susto';
  if(t>w(7,'3,7%')&&t<TL.lines[8].start)B.olho=[-.9,-.9];
  if(t>w(9,'Subiu')+.3&&t<w(9,'dezembro')+.8)B.cara='feliz';
  olhaCima(T[4]+.2,TL.lines[11].start,B,[0,-1]);
  if(t>w(13,'liquidado')-.2&&t<T[6]-.6){A.cara='susto';A.olho=[.3,-.6]}
  if(t>w(13,'liquidado')+.3&&t<T[6]-.6&&!fB)B.cara='susto';
  if(t>w(15,'recuperou')&&t<w(15,'recuperou')+1.8)B.cara='feliz';
  if(t>w(15,'agora')&&t<T[7]-.6)B.olho=[-.5,-1];
  // no fim o Azul pega o celular
  const ce=TL.lines[17].start;if(t>ce-.1){cel=back(P(t,ce-.1,.35));if(t<ce+TL.lines[17].dur){B.olho=[-1,.3]}B.L=.35;if(t>ce+TL.lines[17].dur+.25){B.olho=[-.6,-.1];A.cara='feliz';A.sq=Math.abs(Math.sin(t*11))*.5}}
  if(t<T[1]-.6||cam<1){const off=cam*W;const a=xa-off;
    x.save();x.beginPath();x.rect(0,0,W,ya<G&&t>sai+.3?G+5:G-60);x.clip();if(vis&&t<T[1]-.6)boneco(xa,ya,c,{...A,semSombra:1});x.restore();
    // boca do cano
    R(a-150,G-66,300,70,'#6B7A87');R(a-150,G-66,300,14,'#9AA9B5');R(a-128,G,256,40,'#55636F');
    if(t>=T[1]-.6)boneco(xa,ya,c,A)}
  else boneco(xa,ya,c,A);
  boneco(bx,by,c,B);if(cel)celular(bx-150,by-150,20*cel,t,0);
}
function render(t){
  let cam=0;for(let i=1;i<8;i++)cam+=io(P(t,T[i]-.6,.75));
  x.setTransform(1,0,0,1,0,0);x.save();
  const l=w(13,'liquidado')-.25;let sh=0;for(const[a,f]of[[w(0,'quem')+.25,9],[l+1,10]])if(t>a&&t<a+.5)sh=f*(1-(t-a)/.5);
  if(sh)x.translate(Math.sin(t*90)*sh,Math.cos(t*77)*sh);
  fundo(cam);solo(cam,t);
  for(let i=0;i<8;i++){const a=(i-cam)*W;if(Math.abs(a)>=W)continue;x.save();x.translate(a,0);x.beginPath();x.rect(0,0,W,G+1);x.clip();CENAS[i](t);x.restore()}
  atores(t,cam);x.restore();legenda(t);
  const f=TL.lines[17].start+TL.lines[17].dur+.35;if(t>f){x.globalAlpha=P(t,f,.3);tx('Conteúdo educativo.',W/2,1420,46,'#F4F1EA','center',BR);tx('Não é recomendação de investimento.',W/2,1480,46,'#F4F1EA','center',BR);tx('@thiago.cunhaff',W/2,1574,50,C.ouro);x.globalAlpha=1}
}
async function init(tl){TL=tl;await Promise.all([document.fonts.load('700 40px Placa'),document.fonts.load('700 40px Bricolage')]);T=ORD.map(s=>TL.lines.find(l=>l.s===s).start);T[0]=0;T.A=TL.lines[1].start-.35;blocos();return TL.dur}
