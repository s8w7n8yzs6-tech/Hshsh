import json,numpy as np
MP=json.load(open('../el/mapa.json'));MT=lambda t:float(np.interp(t,MP['velho'],MP['novo']));inv=lambda t:float(np.interp(t,MP['novo'],MP['velho']))  # tempo original -> tempo da narração em uso
FIM=MP['fim']
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=48000;N=int(SR*FIM);R=np.random.default_rng(7)
mus=np.zeros((N+SR*4,2));sfx=np.zeros((N+SR*4,2))
def add(b,x,t,g=1,pan=0):
    i=int((MT(t) if b is sfx else t)*SR)
    if i<0 or i>=len(b):return
    x=x[:len(b)-i];l=np.cos((pan+1)*np.pi/4)*1.414;r=np.sin((pan+1)*np.pi/4)*1.414
    b[i:i+len(x),0]+=x*g*l;b[i:i+len(x),1]+=x*g*r
def T(d):return np.arange(int(d*SR))/SR
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
F=lambda m:440*2**((m-69)/12)
_c={}
def pizz(m,d=.5,br=.5):
    k=('p',m,d,br)
    if k not in _c:
        f=F(m);n=int(SR/f);b=R.uniform(-1,1,n);b=lp(np.tile(b,3),2500+4000*br)[n:2*n];out=np.zeros(int(d*SR));from_=b.copy()
        L=len(out);dec=.994-.004*(m>70)
        for i in range(0,L,n):
            e=min(n,L-i);out[i:i+e]=from_[:e];from_=dec*(.5*from_+.5*np.roll(from_,1))
        out*=np.exp(-T(d)*5)[:L];out[-400:]*=np.linspace(1,0,400);_c[k]=out/np.abs(out).max()
    return _c[k]
def mar(m,d=.45):
    f=F(m);t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*9)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*26)+.1*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*60))*np.minimum(1,t*800)
def bell(m,d=1.1,g=1):
    f=F(m);t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*4.5)+.45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*16))*np.minimum(1,t*1200)*g
def bass(m,d=.35):
    f=F(m);t=T(d);return np.tanh(1.6*(np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t)))*np.minimum(1,t*300)*np.exp(-t*4.5)*np.minimum(1,(d-t)*60)
def kick(g=1):t=T(.28);return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*32))))*np.exp(-t*13)*g
def snap():t=T(.12);return bp(R.normal(size=len(t)),1200,5200)*np.exp(-t*42)*1.3
def shk(d=.06):t=T(d);return hp(R.normal(size=len(t)),6500)*np.exp(-t*60)*.6
def pad(ms,d,cut=1200):
    t=T(d);x=np.zeros(len(t))
    for m in ms:
        for dt in(-.06,.05):f=F(m+dt);x+=sum(np.sin(2*np.pi*f*k*t+m*k)/k**1.4 for k in range(1,7))
    e=np.minimum(1,t/.35)*np.minimum(1,(d-t)/.4);return lp(x,cut)*e/len(ms)/2.4
def sweep(f0,f1,d,curve=1):
    t=T(d);k=(t/d)**curve;f=f0*(f1/f0)**k;return np.sin(2*np.pi*np.cumsum(f)/SR)
def boom(d=1.1,f=42):t=T(d);return np.tanh(2.2*np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*16)))))*np.exp(-t*3.6)+.4*lp(R.normal(size=len(t)),900)*np.exp(-t*18)
def whoosh(d=.35,lo=400,hi=3500):t=T(d);x=bp(R.normal(size=len(t)),lo,hi);return x*np.sin(np.pi*t/d)**2
# ===== música =====
# cômica (dó maior, 118 bpm), pizzicato + clarinete/marimba
def comic(t0,t1,g=1,bpm=118,sad=False,tr=0):
    t0,t1=MT(t0),MT(t1)
    b=60/bpm;ch=[(48,[60,64,67]),(45,[57,60,64]),(50,[57,62,65]),(43,[59,62,67])] if not sad else [(45,[57,60,64]),(41,[57,60,65]),(38,[57,62,65]),(40,[56,59,64])]
    mel=[[72,None,76,79,None,76,72,None],[69,None,72,76,None,72,69,71],[74,None,77,81,None,77,74,None],[79,77,74,None,71,None,67,None]]
    i=0;t=t0
    while t<t1-.02:
        bar=(i//8)%4;st=i%8;r,c=ch[bar]
        if st in(0,4):add(mus,bass((r if st==0 else r-5)-0+tr,.3),t,.34*g)
        if st in(2,6):
            for q,m in enumerate(c):add(mus,pizz(m+tr,.35),t+.004*q,.13*g,-.3)
            add(mus,snap(),t,.05*g,.2)
        m=mel[bar][st]
        if m and (i//32)%2==0 or (m and st in(0,3,4)):add(mus,pizz(m+tr,.4,.9),t,.15*g,.3);add(mus,mar(m+tr),t,.10*g,.3)
        add(mus,shk(),t,.035*g*(1.4 if st%2 else .8),.4)
        i+=1;t=t0+i*b/2+(b*.08 if i%2 else 0)
comic(0,3.95);                      # para de repente quando VOCÊ trava
comic(7.0,12.4,.9);comic(12.62,13.9,1.05)
comic(17.0,24.4,.85,bpm=126);comic(24.45,26.95,.7,bpm=100,sad=True)
comic(27.0,28.9,1);comic(31.1,33.95,.65,bpm=92,sad=True)
# cena 5: groove que cresce com os plins
def groove(t0,t1,g=1,bpm=112,lvl=lambda t:1,root=(45,41,48,43)):
    t0,t1=MT(t0),MT(t1);lv=lvl;lvl=lambda t:lv(inv(t))
    b=60/bpm;i=0;t=t0
    while t<t1-.02:
        L=lvl(t);r=root[(i//16)%4];st=i%16
        if st%4==0:add(mus,kick(),t,.42*g*min(1,L+.2))
        if st in(4,12) and L>.45:add(mus,snap(),t,.20*g,.1)
        if st in(0,3,6,10,14):add(mus,bass(r+(12 if st==14 else 0)-0,.26),t,.30*g)
        if L>.3:add(mus,shk(.05),t,.045*g*(1.5 if st%4==2 else .8),.35)
        ar=[12,19,24,27 if r in(45,) else 28,24,19,24,31][st%8]
        if L>.55:add(mus,mar(r+ar+12,.3),t,.075*g*L,-.35 if st%2 else .35)
        i+=1;t=t0+i*b/4
    n=int(np.ceil((t1-t0)/(b*4)))
    for k in range(n):
        d=min(b*4+.3,t1-(t0+k*b*4)+.15);r=root[k%4]
        if d>.8:add(mus,pad([r+12,r+19,r+24+(3 if r==45 else 4)],d),t0+k*b*4,.13*g*(.5+.5*lvl(t0+k*b*4)))
groove(34.0,40.95,.85,lvl=lambda t:.35+.5*(t-34)/7)
# espião
def spy(t0,t1,g=1):
    t0,t1=MT(t0),MT(t1)
    b=60/132;i=0;t=t0;ln=[40,40,43,40,45,40,44,43]
    while t<t1-.02:
        add(mus,bass(ln[i%8],.22),t,.36*g)
        if i%4==2:
            for m in(64,67,71 if (i//8)%2==0 else 70):add(mus,pizz(m,.3,.8),t,.10*g,-.3)
        if i%2:add(mus,shk(),t,.06*g,.4)
        if i%8==0:add(mus,mar([76,75,79,78][(i//8)%4],.5),t,.13*g,.35);add(mus,mar([79,78,82,81][(i//8)%4],.5),t+b*.75,.10*g,.35)
        if i%4==0:add(mus,kick(),t,.22*g)
        i+=1;t=t0+i*b/2
spy(41.0,47.08)
groove(50.0,59.95,.8,bpm=104,lvl=lambda t:.6)
# 8: tensão baixa + coração
add(mus,pad([33,40,45],MT(67.1)-MT(60),420),MT(60),.32);add(mus,pad([57,58],MT(66.9)-MT(60.4),900),MT(60.4),.035)
def heart(t):
    for o,g in((0,1),(.19,.7)):x=T(.2);add(sfx,np.sin(2*np.pi*(46*x+3*(1-np.exp(-x*30))))*np.exp(-x*17),t+o,.75*g)
t=60.2
while t<66.8:heart(t);t+=.86-.34*(t-60)/7
groove(67.1,76.95,1,bpm=116,lvl=lambda t:.3+.6*(t-67)/10)
groove(77.0,84.0,1.1,bpm=120,lvl=lambda t:.8+.3*(t-77)/7,root=(45,48,41,43))
# 11: silêncio e depois um piano-marimba só
add(mus,pad([45,52,57,60],MT(90)-MT(84.95)+.2,700),MT(84.95),.13)
for k,(tt,n_) in enumerate([(85.2,69),(85.9,72),(86.6,76),(88.1,74),(88.8,72),(89.4,69)]):add(mus,mar(n_,1.0),MT(tt),.10)
comic(90.0,96.9);
groove(98.0,111.9,.9,bpm=112,lvl=lambda t:.7+.3*(t-98)/14)
for q in(45,57,64,69,73,76):add(mus,mar(q,1.8)*1,MT(112.05),.14);add(mus,bell(q+12,1.4),MT(112.05)+.02*(q%5),.05)
add(mus,pad([45,57,61,64],1.2,1600),MT(112.05),.2);add(mus,boom(1.0,55),MT(112.05),.22)
# ===== efeitos =====
def cutl(t,g=1):
    for k,(o,s) in enumerate([(0,1),(.09,.6),(.16,.45),(.21,.3),(.25,.2)]):
        x=T(.5);y=sum(a*np.sin(2*np.pi*f*(1+.03*k)*x)*np.exp(-x*d) for f,a,d in[(2310,1,14),(3870,.8,18),(5940,.6,24),(8120,.4,30)]);add(sfx,y*np.minimum(1,x*3000),t+o,.10*g*s,.2)
def scratch(t,g=1):
    x=T(.42);f=sweep(300,2600,.42,.6);y=bp(R.normal(size=len(x)),500,4500)*(.5+.5*np.sin(2*np.pi*(9*x)+1))+.35*f*np.sin(2*np.pi*11*x);add(sfx,np.tanh(2*y)*np.exp(-x*3.5),t,.28*g)
def stamp(t,g=1):x=T(.3);add(sfx,np.tanh(3*np.sin(2*np.pi*(70*x+5*(1-np.exp(-x*45)))))*np.exp(-x*16)+.6*bp(R.normal(size=len(x)),300,2800)*np.exp(-x*45),t,.42*g)
def ding(t,g=1,m=88):add(sfx,bell(m,.8),t,.13*g,.25);add(sfx,bell(m+5,.9),t+.08,.13*g,.25)
def buzz(t,d=.34):x=T(d);add(sfx,lp(np.sign(np.sin(2*np.pi*152*x))*(.7+.3*np.sin(2*np.pi*31*x)),900)*np.minimum(1,np.minimum(x,d-x)*80),t,.10,.15)
def click(t,g=1):x=T(.03);add(sfx,hp(R.normal(size=len(x)),1800)*np.exp(-x*220),t,.35*g);add(sfx,hp(R.normal(size=len(x)),1500)*np.exp(-x*260),t+.055,.22*g)
def powr(t,g=1,d=.5):x=T(d);add(sfx,(sweep(110,660,d,.5)+.4*sweep(220,1320,d,.5))*np.minimum(1,x*30)*np.exp(-x*5),t,.13*g);add(sfx,bell(81,.5),t+.12,.06*g)
wh=lambda t,g=.2,d=.35:add(sfx,whoosh(d),t-d/2,g)
# 1
wh(1.9,.22);add(sfx,mar(48,.5),1.98,.3);scratch(3.9,.6);wh(4.1,.3,.3);
x=T(.9);add(sfx,sweep(700,180,.9)*np.exp(-x*1.5)*(1+.0*x)*.6,4.15,.10);cutl(6.35,1.5)
# 2
stamp(8.02,.5);
for i in range(9):add(sfx,mar(64+[0,2,4,5,7,9,11,12,14][i],.3),9.2+i*.36,.06)
ding(12.55,1.6,84);
for k,m in enumerate([72,76,79,84]):add(sfx,bell(m,.7),12.55+k*.07,.11)
# desafina no final
x=T(.95);f=F(84)*2**(-(x*4.2)/12*(1+.25*np.sin(2*np.pi*6*x)));add(sfx,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*2),13.05,.12)
ding(14.0,.9,76);wh(15.35,.3,.5)
for k,(m,d) in enumerate([(60,.28),(59,.28),(58,.28),(57,.8)]):
    x=T(d);f=F(m-0)*(1+.012*np.sin(2*np.pi*5.5*x));y=lp(sum(np.sin(2*np.pi*np.cumsum(f)/SR*h)/h for h in range(1,9)),1300);add(sfx,y*np.minimum(1,x*40)*np.minimum(1,(d-x)*30),15.75+k*.27,.085)
# 3 tique-taque acelerando + folhas
t=17.1;i=0
while t<24.3:
    x=T(.05);add(sfx,np.sin(2*np.pi*(2100 if i%2 else 1650)*x)*np.exp(-x*110)+.5*hp(R.normal(size=len(x)),3000)*np.exp(-x*200),t,.17,-.3 if i%2 else .3);t+=max(.09,.46-.4*(t-17.1)/6.8);i+=1
def leaf(t,g=1):x=T(.16);add(sfx,bp(R.normal(size=len(x)),1500,8000)*np.sin(np.pi*x/.16)**.6*(.6+.4*np.sin(2*np.pi*40*x)),t,.13*g,R.uniform(-.4,.4))
for q in(19.45,20.6,21.75):
    for k in range(5):leaf(q-.2+k*.07)
for k in range(12):leaf(22.4+k*.13,.7)
x=T(.5);add(sfx,sweep(500,900,.5)*np.minimum(1,x*20)*np.exp(-x*4)*.8,19.45,.10);add(sfx,sweep(900,1500,.3)*np.exp(-T(.3)*6),19.5,.08)
for k in range(8):add(sfx,bell([88,91,93,88,91,93,88,96][k],.4),21.78+k*.09,.035,.4)
x=T(.9);add(sfx,lp(np.sign(np.sin(2*np.pi*np.cumsum(70+25*np.sin(2*np.pi*1.2*x))/SR)),500)*np.sin(np.pi*x/.9)*bp(np.ones(len(x))+R.normal(size=len(x)),40,900),24.6,.05)
# 4 balão esvaziando
ding(27.15,1,79);d=MT(28.9+1.65)-MT(28.9);x=T(d);f=np.interp(x,[0,.3,1.1,d],[520,760,430,150])*(1+.10*np.sin(2*np.pi*23*x)+.05*np.sin(2*np.pi*7*x));y=lp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),1900)*.5+bp(R.normal(size=len(x)),900,5000)*.35;add(sfx,y*np.minimum(1,x*30)*np.minimum(1,(d-x)*6),28.9,.17,.3)
add(sfx,mar(45,.6),30.55,.25);x=T(.12);add(sfx,lp(R.normal(size=len(x)),700)*np.exp(-x*40),33.3,.5)
# 5 plins no ritmo (112 bpm) e vibração
wh(35.2,.25,1.2);k=0;t=36.62
while t<40.9:
    buzz(t);ding(t+.04,1.05,[84,88,86,91][k%4]);k+=1;t+=.62
add(sfx,mar(84,.4),39.78,.2);wh(39.78,.25)
# 6
wh(41.2,.2);x=T(.2);add(sfx,sweep(300,900,.2)*np.exp(-x*9),41.2,.12);wh(42.8,.15);wh(43.35,.15);wh(44.45,.28)
for k in range(10):add(sfx,mar(69+k,.12),44.5+k*.1,.045)
click(45.4,.8);click(46.15,.8);ding(46.5,.9,81);scratch(47.08,1.3)
x=T(.5);add(sfx,sweep(900,250,.5)*np.exp(-x*3),48.35,.09);x=T(.1);add(sfx,lp(R.normal(size=len(x)),1500)*np.exp(-x*50),48.9,.3)
# 7 engrenagens + carimbo
def gear(t0,t1,g=1):
    t=t0
    while t<t1:x=T(.05);add(sfx,bp(R.normal(size=len(x)),700,2600)*np.exp(-x*90)+.4*np.sin(2*np.pi*310*x)*np.exp(-x*70),t,.11*g,.2*np.sin(t*9));t+=.115
gear(50.1,52.1);gear(56.1,57.0,1.3);wh(51.3,.2,1.2)
x=T(.3);add(sfx,sweep(400,800,.3)*np.exp(-x*6),52.72,.08)
for s in(53.11,55.78,57.21,59.21):stamp(s)
for s in(53.6,56.05,57.55):x=T(.3);add(sfx,sweep(900,260,.3)*np.exp(-x*3),s-.1,.10)
for k in range(10):x=T(.12);add(sfx,sweep(500+40*(k%2),560,.12)*np.exp(-x*22),54.0+k*.16,.045)
x=T(.8);add(sfx,lp(R.normal(size=len(x)),400)*np.sin(np.pi*x/.8),56.4,.5);add(sfx,boom(.8,50),56.95,.16)
def coin(t,g=1):add(sfx,bell(95+R.integers(0,6),.35),t,.05*g,R.uniform(-.5,.5));add(sfx,bell(101,.3),t+.05,.04*g)
for k in range(9):coin(57.98+k*.045);
for k in range(10):coin(58.5+k*.05)
# 8
click(64.95,1.4);x=T(1.4);add(sfx,lp(np.sin(2*np.pi*92*x)+.6*np.sin(2*np.pi*97*x),400)*np.sin(np.pi*x/1.4),65.3,.12)
# 9
ding(67.3,1.1,83);coin(67.45);wh(68.1,.12);wh(69.3,.12);wh(70.4,.2,.4);powr(70.75,1.3)
x=T(.5);add(sfx,(R.normal(size=len(x))*(np.sin(2*np.pi*27*x)>0))*np.exp(-x*6),71.8,.12,.5);x=T(.7);add(sfx,sweep(700,60,.7)*np.exp(-x*3),72.0,.12,.4);x=T(.9);add(sfx,hp(R.normal(size=len(x)),3000)*np.sin(np.pi*x/.9)*.5,72.1,.07,.4)
x=T(.6);add(sfx,bp(R.normal(size=len(x)),300,1600)*np.sin(np.pi*x/.6)**2,72.3,.12);wh(73.05,.2);stamp(73.5,.5);powr(73.5,1)
gear(74.1,76.9,.7)
for k in range(24):coin(74.15+k*.115,.8)
# 10 impactos
for s,g in((77.15,.5),(77.62,.75),(78.68,.85),(79.85,1)):add(sfx,boom(1.0),s,.42*g);powr(s+.05,.8)
for k in range(12):add(sfx,mar(72+k,.15),79.8+k*.05,.05)
x=T(.9);add(sfx,whoosh(.9,300,6000)*np.linspace(0,1,len(x)),81.05,.35);click(81.93,1.6);add(sfx,boom(1.8,38),81.97,.6)
for m in(57,64,69,76,81):add(sfx,bell(m,1.8),81.98,.06)
powr(81.98,1.6,.9)
# 12, 13
for k in range(8):x=T(.07);add(sfx,lp(R.normal(size=len(x)),900)*np.exp(-x*60),90.2+k*.26,.22,-.6+k*.12)
x=T(.12);add(sfx,lp(R.normal(size=len(x)),700)*np.exp(-x*40),92.95,.4);click(93.6,.5);leaf(93.95,1.3);click(94.12,1.5)
for k in range(14):x=T(.07);add(sfx,bp(R.normal(size=len(x)),2500,7000)*np.sin(np.pi*x/.07),95.3+k*.11,.045,.1)
scratch(96.93,.5);cutl(97.68,1.3)
wh(98.35,.25,.5);ding(98.75,1.1,86);add(sfx,mar(76,.4),101.95,.12);add(sfx,mar(81,.4),102.08,.12);ding(104.1,1.2,88)
wh(105.0,.28,.4);powr(105.05,1);wh(106.4,.15);add(sfx,mar(76,.4),107.58,.16);add(sfx,mar(83,.4),107.68,.16);coin(107.7,1.5);wh(109.95,.14);add(sfx,mar(79,.4),110.05,.16);click(111.0,.6);ding(111.62,1.1,84)
# ===== mixagem =====
def rev(b,g=.12):
    n=int(.9*SR);ir=R.normal(size=(n,2))*np.exp(-np.arange(n)/SR*6.5)[:,None];ir=np.stack([bp(ir[:,0],250,6000),bp(ir[:,1],250,6000)],1);ir/=np.sqrt((ir**2).sum(0));return b+g*np.stack([fftconvolve(b[:,c],ir[:,c])[:len(b)] for c in(0,1)],1)
# paradas secas da trilha
for a,z in((3.95,7.0),(13.93,17.0),(47.08,50.0),(84.0,84.9),(96.93,98.0)):
    i,j=int(MT(a)*SR),int(MT(z)*SR);f=int(.025*SR);mus[i:i+f]*=np.linspace(1,0,f)[:,None];mus[i+f:j]=0
mus=rev(mus,.10)[:N];sfx=rev(sfx,.10)[:N]
for a,z in((84.02,84.5),):mus[int(MT(a)*SR):int(MT(z)*SR)]*=.0
sr,v=wavfile.read('../el/v48.wav');v=np.concatenate([np.zeros(int(.30*SR)),v/32768.])[:N];v=np.pad(v,(0,N-len(v)))
v=hp(v,75);v=v+.12*bp(v,2500,6000,1)
e=np.sqrt(np.maximum(1e-9,lp(v**2,18,1)));e=np.maximum(e,1e-4);th=.09;v=v*np.where(e>th,(e/th)**(-.45),1);v/=np.sqrt((v[np.abs(v)>.01]**2).mean());v*=.155
act=lp((np.abs(v)>.02).astype(float),6,1);act=np.clip(lp(act,3,1)*2.2,0,1)
mus*=(1-.58*act)[:,None]*.86;sfx*=(1-.30*act)[:,None]*.95
vs=v[:,None]*np.ones(2);m=vs*1.0+mus+sfx
fo=int(.12*SR);m[-fo:]*=np.linspace(1,0,fo)[:,None]
m=np.tanh(m*1.15)/1.15
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('voz',db(v[act>.5]),'musica sob voz',db(mus[act>.5]),'sfx',db(sfx[act>.5]),'musica livre',db(mus[act<.1]),'pico',np.abs(m).max())
wavfile.write('../mix.wav',SR,(np.clip(m,-1,1)*32767).astype(np.int16))
wavfile.write('../bed.wav',SR,(np.clip(mus+sfx,-1,1)*32767).astype(np.int16))
