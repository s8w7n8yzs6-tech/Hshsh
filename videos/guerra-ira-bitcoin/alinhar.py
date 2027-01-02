"""Dá a cada palavra da legenda o instante em que ela é dita."""
import re, unicodedata, difflib
def n(w): return re.sub(r"[^a-z0-9$%]","",unicodedata.normalize("NFD",w.lower()).encode("ascii","ignore").decode())
def match(src,tim,dst):
    out=[None]*len(dst)
    for op,a,b,c,d in difflib.SequenceMatcher(None,[n(x) for x in src],[n(x) for x in dst],autojunk=False).get_opcodes():
        if op=="equal":
            for i in range(b-a): out[c+i]=tim[a+i]
        elif op=="replace": out[c]=tim[a]
    return out
def fill(ws,t,dur):
    """completa as palavras não reconhecidas, proporcional ao tamanho delas"""
    wt=[len(w)+1+(6 if w[-1] in ".?!:" else 3 if w[-1]=="," else 0) for w in ws]
    if t[0] is None: t[0]=0.0
    g=[0]
    for i in range(1,len(t)):
        if t[i] is not None and t[i]>t[g[-1]]: g.append(i)
    g.append(len(ws))
    for a,b in zip(g,g[1:]):
        end=dur if b==len(ws) else t[b]; s=sum(wt[a:b]); base=t[a]; acc=0
        for i in range(a,b): t[i]=base+(end-base)*acc/s; acc+=wt[i]
    return t
def words(l,heard):
    ts=l["t"].split(); cs=l.get("c",l["t"]).split()
    tt=match([x[0] for x in heard],[x[1] for x in heard],ts)
    for i,v in l.get("m",{}).items(): tt[int(i)]=v      # marcas manuais (segundos dentro da fala)
    if "m" in l:
        k=min(map(int,l["m"])); tt=[v if i<k or str(i) in l["m"] else None for i,v in enumerate(tt)]
    tt=fill(ts,tt,l["dur"])
    ct=fill(cs,match(ts,tt,cs),l["dur"])
    return [[w,round(l["start"]+x,3)] for w,x in zip(cs,ct)]
