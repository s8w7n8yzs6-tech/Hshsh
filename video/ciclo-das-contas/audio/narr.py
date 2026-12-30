import sys,json,numpy as np
from scipy.io import wavfile
from t2 import mk
# (texto falado, texto da legenda, velocidade, pausa depois)
V=json.load(open('script.json'))
i=int(sys.argv[1]);n=int(sys.argv[2])
t=mk('kokoro')
for k,sc in enumerate(V):
    if k%n!=i: continue
    for j,s in enumerate(sc):
        a=t.generate(s['say'],sid=43,speed=s.get('sp',1.15));y=np.array(a.samples,dtype=np.float32)
        e=np.convolve(np.abs(y),np.ones(240)/240,'same');ix=np.where(e>.008)[0];y=y[max(0,ix[0]-300):ix[-1]+900]
        f=np.ones(len(y));f[:120]=np.linspace(0,1,120);f[-500:]=np.linspace(1,0,500);y=y*f
        np.save(f'n_{k}_{j}.npy',y)
