import json,numpy as np,difflib,unicodedata,re
from asr import rec,run
from scipy.io import wavfile
V=json.load(open('script.json'));D=[7,10,10,7,7,9,10,7,10,7,6,8,7,8];LEAD=[.35,.2,.15,.25,.3,.35,.3,.35,.35,.1,.45,.3,.3,.3]
r=rec();N=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.lower()) if c.isalnum())
T0=0;mix=np.zeros(int(24000*113.0),dtype=np.float32);out=[]
for k,sc in enumerate(V):
    t=T0+LEAD[k];sents=[]
    for j,s in enumerate(sc):
        y=np.load(f'n_{k}_{j}.npy');x=run(r,24000,np.concatenate([np.zeros(4800,np.float32),y,np.zeros(7200,np.float32)]))
        dur=len(y)/24000;at=[];ac=''
        for tok,ts in zip(x.tokens,x.timestamps):
            for c in N(tok): ac+=c;at.append(max(0,ts-.2))
        words=s['cap'].split();cc='';own=[]
        for wi,w in enumerate(words):
            for c in N(w): cc+=c;own.append(wi)
        xs=[0];ys=[0.0]
        for m in difflib.SequenceMatcher(None,cc,ac,False).get_matching_blocks():
            if m.size>=2:
                for q in range(m.size):
                    if at[m.b+q]>=ys[-1] and m.a+q>xs[-1]: xs.append(m.a+q);ys.append(at[m.b+q])
        xs.append(len(cc));ys.append(dur)
        st=[float(np.interp(own.index(wi),xs,ys)) for wi in range(len(words))]
        W=[[w,round(t+st[i],3),round(t+(st[i+1] if i+1<len(st) else dur),3)] for i,w in enumerate(words)]
        sents.append(dict(t=round(t,3),d=round(dur,3),words=W))
        a=int(t*24000);mix[a:a+len(y)]+=y[:len(mix)-a]
        print(k+1,j,round(t,2),round(dur,2),'|',x.text)
        t+=dur+(s['p'] if j<len(sc)-1 else 0)
    print('   cena',k+1,'fala termina',round(t-T0,2),'de',D[k])
    out.append(dict(t0=T0,d=D[k],s=sents));T0+=D[k]
json.dump(out,open('timeline.json','w'),ensure_ascii=False);wavfile.write('narr.wav',24000,mix)
