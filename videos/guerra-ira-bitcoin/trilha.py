"""Trilha + efeitos sintetizados, mixados com a voz. uso: python trilha.py voz.wav saida.wav"""
import json,sys,numpy as np,soundfile as sf
SR=48000; D=json.load(open("timeline.json")); L=D["lines"]; N=int(D["dur"]*SR); rg=np.random.default_rng(7)
v,_=sf.read(sys.argv[1]); v=np.pad(v,(0,max(0,N-len(v))))[:N]
mus=np.zeros(N); fx=np.zeros(N)
def w(i,p,n=0):
    k=[t for q,t in L[i]["words"] if q.lower().startswith(p.lower())]; return k[n]
def put(b,t,s,g=1):
    a=int(t*SR)
    if a<0 or a>=N: return
    s=s[:N-a]; b[a:a+len(s)]+=s*g
def tt(d): return np.arange(int(d*SR))/SR
def nota(m): return 440*2**((m-69)/12)
def pluck(m,d=.5,br=3.):
    t=tt(d); f=nota(m); s=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+k*br))/k for k in(1,2,3,4)); return s*np.minimum(1,t/.004)
def baixo(m,d=.45):
    t=tt(d); f=nota(m); return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t))*np.exp(-t*4)*np.minimum(1,t/.006)
def noise(d): return rg.standard_normal(int(d*SR))
def lp(s,k):  # passa-baixa simples por média móvel
    return np.convolve(s,np.ones(k)/k,"same")
# --- música: 104 bpm, lá menor, arpejo leve
B=60/104; AC=[(45,[57,60,64,67]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])]
n=0
while n*B/2<D["dur"]-2:
    t=n*B/2; bar=(n//8)%4; root,ch=AC[bar]; st=n%8
    if st in(0,3,6): put(mus,t,baixo(root),.5)
    pat=[0,2,1,3,2,1,3,2]; put(mus,t,pluck(ch[pat[st]]+12,.4),.11 if st%2 else .17)
    if st in(2,6): put(mus,t,lp(noise(.07),3)*np.exp(-tt(.07)*60),.10)
    if st in(0,4): k=tt(.16); put(mus,t,np.sin(2*np.pi*(50*k+60*(1-np.exp(-k*30))/30))*np.exp(-k*18),.55)
    n+=1
put(mus,D["dur"]-1.9,sum(pluck(m,1.8,1.) for m in(57,60,64,69)),.16)
# --- efeitos
def queda(d=.7): t=tt(d); f=900*np.exp(-t*2.6)+90; return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*1.5)*.35
def baque(): t=tt(.3); return np.sin(2*np.pi*(55*t+40*(1-np.exp(-t*25))/25))*np.exp(-t*14)+lp(noise(.3),12)*np.exp(-t*40)*.8
def pop(f=520): t=tt(.12); return np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*32)
def ding(m=84): t=tt(.7); return (np.sin(2*np.pi*nota(m)*t)+.4*np.sin(2*np.pi*nota(m)*2.76*t))*np.exp(-t*7)
def vento(): t=tt(.75); return lp(noise(.75),18)*np.sin(np.pi*t/.75)**2
def tique(): t=tt(.03); return np.sign(np.sin(2*np.pi*1500*t))*np.exp(-t*160)
def carimbo(): return np.concatenate([baque()])
def bip(): t=tt(.09); return np.sign(np.sin(2*np.pi*330*t))*np.hanning(len(t))
q=w(0,"quem"); put(fx,q-.05,queda(),.5); put(fx,q+.28,baque(),.9); put(fx,q+.58,baque(),.35)
put(fx,L[1]["start"]-.35,pop(260),.6); put(fx,w(1,"US$")-.1,carimbo(),.6)
S={}
for l in L: S.setdefault(l["s"],l["start"])
for i,(k,t) in enumerate(S.items()):
    if i: put(fx,t-.62,vento(),1.1)
for i in range(3): put(fx,w(2,"atacar")+i*.25,lp(noise(.35),30)*np.exp(-tt(.35)*11),1.1)
put(fx,w(2,"Estreito"),pop(),.5)
for i in range(10): put(fx,w(4,"20%")-.25+i*.05,tique(),.16)
put(fx,w(4,"20%"),ding(81),.28)
s=w(5,"subiu")-.1
for i in range(26): put(fx,s+2.4*(.5+np.sign(i/26-.5)*.5*(1-(1-abs(2*i/26-1))**.5)),tique(),.2)
put(fx,w(5,"7%"),carimbo(),.55)
for i,p in enumerate(("gasolina","frete","comida")): put(fx,w(6,p)+.12,baque(),.5); put(fx,w(6,p)+.25,pop(600+i*90),.45)
a=w(7,"inflação"); b=w(7,"3,7%"); d=b-a+.5; t=tt(d); put(fx,a,np.sin(2*np.pi*np.cumsum(260+420*(t/d)**2)/SR)*np.sin(np.pi*t/d)*.5,.16); put(fx,b-.1,ding(76),.25)
put(fx,L[8]["start"],pop(),.45)
for i in range(6): put(fx,w(9,"Subiu")+i*.12,tique(),.22)
put(fx,w(9,"Subiu")+.8,ding(74),.28)
c=w(10,"corre"); d=3.6; t=tt(d); put(fx,c,lp(noise(d),8)*np.sin(np.pi*t/d)*(.6+.4*np.sin(2*np.pi*7*t)),.22)
put(fx,w(10,"segura")-.1,tique(),.5); put(fx,w(10,"segura"),pop(300),.5)
put(fx,w(12,"feriado")-.1,carimbo(),.5)
for i in range(8): put(fx,w(12,"vender")+i*.14,pop(700+(i%3)*80),.16)
e=w(13,"liquidado")-.25
for i in range(5): put(fx,e+i*.2+.35,baque(),.55); put(fx,e+i*.2+.1,queda(.35),.14)
put(fx,w(13,"empurrou"),queda(.6),.28)
put(fx,w(14,"caindo")-.1,queda(.5),.22); put(fx,w(15,"sempre")-.15,carimbo(),.7)
put(fx,w(15,"Em")-.3,vento(),.6); put(fx,w(15,"6%")-.1,carimbo(),.45)
for i,m in enumerate((69,72,76,81)): put(fx,w(15,"recuperou")+i*.16,ding(m),.16)
put(fx,w(15,"agora")-.25,vento(),.6); put(fx,w(15,"antes")-.1,pop(),.45)
for i,p in enumerate(("guerra","petróleo","inflação","juros","bitcoin")): put(fx,w(16,p),ding(69+[0,3,5,7,12][i]),.24)
put(fx,w(16,"petróleo",1)-.1,carimbo(),.6)
put(fx,L[17]["start"]-.1,pop(480),.5)
# --- mixagem: música baixa sob a voz
e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same")); duck=1-.55*np.clip(lp(np.clip(e/.05,0,1),9600),0,1)
f=np.ones(N); k=int(1.2*SR); f[-k:]=np.linspace(1,0,k)
mus/=np.abs(mus).max(); fx=np.tanh(fx*.8)
y=v+(mus*.17*duck)*f+fx*.20*(0.55+.45*duck)
y=y/np.abs(y).max()*.9; sf.write(sys.argv[2],y.astype(np.float32),SR); print("ok",len(y)/SR)
