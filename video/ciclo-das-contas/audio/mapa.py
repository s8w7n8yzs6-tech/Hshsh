import json,re,numpy as np,difflib,unicodedata
from scipy.interpolate import PchipInterpolator
OFF=.30;TAIL=.95
A=json.load(open('el/asr.json'));TL=json.load(open('el/tl_velho.json'));DUR=A['dur']-.04
N=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.lower()) if c.isalnum())
# tokens -> palavras
W=[]
for t,ts in A['tok']:
    if t[0] in ' ▁' or not W:W.append([t.strip(' ▁'),ts])
    else:W[-1][0]+=t
num={'5':'cinco','50':'cinquenta','800':'oitocentos','5%':'cincoporcento'}
sil=A['sil'];ac='';at=[]
for i,(w,ts) in enumerate(W):
    nx=W[i+1][1] if i+1<len(W) else DUR
    for a,b in sil:
        if ts<a<nx:nx=a;break
    c=N(num.get(w.strip('.,!?:'),w))
    for k,ch in enumerate(c):ac+=ch;at.append(ts+(nx-ts)*k/len(c))
words=[(si,qi,wi,w) for si,s in enumerate(TL) for qi,q in enumerate(s['s']) for wi,w in enumerate(q['words'])]
cc='';own=[]
for n,(_,_,_,w) in enumerate(words):
    for ch in N(w[0]):cc+=ch;own.append(n)
xs=[0];ys=[at[0]];M=0
for m in difflib.SequenceMatcher(None,cc,ac,False).get_matching_blocks():
    M+=m.size
    if m.size>=2:
        for q in range(m.size):
            if m.a+q>xs[-1] and at[m.b+q]>=ys[-1]:xs.append(m.a+q);ys.append(at[m.b+q])
print('casamento',round(M/len(cc),3));xs.append(len(cc));ys.append(DUR)
st=[float(np.interp(own.index(n),xs,ys)) for n in range(len(words))]
ends=[b for a,b in sil]
st[0]=.0
# início de frase = fim da pausa mais próxima
for n,(s,q,wi,w) in enumerate(words):
    if wi==0 and n:
        b=min(ends,key=lambda e:abs(e-st[n]));
        if abs(b-st[n])<.35:st[n]=b-.02
        else:print('sem pausa',w[0],st[n],b)
for n in range(1,len(st)):st[n]=max(st[n],st[n-1]+.05)
new=[];n=0;idx={}
for si,s in enumerate(TL):
    S=[]
    for qi,q in enumerate(s['s']):
        k=len(q['words']);a=st[n];nx=st[n+k] if n+k<len(st) else DUR
        e=nx
        for x,b in sil:
            if abs(b-.02-nx)<.03 and x>a:e=x
        w=[[q['words'][i][0],round(OFF+st[n+i],3),round(OFF+(st[n+i+1] if i+1<k else e),3)] for i in range(k)]
        S.append(dict(t=round(OFF+a,3),d=round(e-a,3),words=w));n+=k
    new.append(dict(s=S))
END=round((OFF+DUR+TAIL)*30)/30
prev=0
for i,s in enumerate(new):
    if i==0:s['t0']=0
    else:
        p=new[i-1]['s'][-1];gap=s['s'][0]['t']-p['t']-p['d'];lead=TL[i]['s'][0]['t']-TL[i]['t0'];s['t0']=round((s['s'][0]['t']-min(lead,gap*.62))*30)/30
for i,s in enumerate(new):s['d']=round((new[i+1]['t0'] if i+1<len(new) else END)-s['t0'],4)
# âncoras velho->novo
P={0.:0.,113.:END}
for o,s in zip(TL,new):
    P[float(o['t0'])]=s['t0']
    for a,b in zip(o['s'],s['s']):P[a['t']]=b['t']
def fit():
    k=sorted(P);v=[P[x] for x in k];return np.array(k),np.array(v)
def clean(m=.4):
    k=sorted(P);sc={float(o['t0']) for o in TL}|{113.}
    out=[k[0]]
    for x in k[1:]:
        if x-out[-1]<m:
            if x in sc:
                if out[-1] not in sc:out.pop()
            else:continue
        out.append(x)
    for x in list(P):
        if x not in out:del P[x]
clean()
wo=[(a[1],b[1],a[0]) for o,s in zip(TL,new) for x,y in zip(o['s'],s['s']) for a,b in zip(x['words'],y['words'])]
for _ in range(60):
    k,v=fit();f=PchipInterpolator(k,v);best=None
    for a,b,w in wo:
        e=abs(float(f(a))-b)
        if e<.13:continue
        i=np.searchsorted(k,a)
        if min(a-k[i-1],k[min(i,len(k)-1)]-a)<.35:continue
        s1=(b-v[i-1])/(a-k[i-1]);s2=(v[i]-b)/(k[i]-a)
        if min(s1,s2)<.6 or max(s1,s2)>1.8:continue
        if best is None or e>best[0]:best=(e,a,b,w)
    if not best:break
    P[best[1]]=best[2]
k,v=fit();f=PchipInterpolator(k,v);g=np.linspace(0,113,11301);d=np.gradient(f(g),g)
sl=np.diff(v)/np.diff(k);print('ancoras',len(k),'inclinacao',sl.min().round(2),np.median(sl).round(2),sl.max().round(2),'fim',END,round(END*30))
for a,b,s in zip(k,k[1:],sl):
    if s<.6 or s>1.7:print('  extremo',round(a,2),round(b,2),round(s,2))
er=[(abs(float(f(a))-b),round(b,2),w) for a,b,w in wo];er.sort(reverse=True);print('desvio max',[(round(e,2),t,w) for e,t,w in er[:6]],'medio',round(np.mean([e for e,_,_ in er]),3))
json.dump(new,open('tts/timeline.json','w'),ensure_ascii=False)
tab=f(g);json.dump(dict(velho=[round(float(x),4) for x in g[::5]],novo=[round(float(x),5) for x in tab[::5]],cenas=[[o['t0'],s['t0']] for o,s in zip(TL,new)],fim=END),open('el/mapa.json','w'))
for i,s in enumerate(new):print(i+1,round(s['t0'],2),round(s['d'],2),'(antes',TL[i]['d'],')',[q['t'] for q in s['s']])
