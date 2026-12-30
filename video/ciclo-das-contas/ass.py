import json,numpy as np
MP=json.load(open('el/mapa.json'));MT=lambda t:float(np.interp(t,MP['velho'],MP['novo']));inv=lambda t:float(np.interp(t,MP['novo'],MP['velho']))  # tempo original -> tempo da narração em uso
FIM=MP['fim']
from PIL import ImageFont,Image,ImageDraw
TL=json.load(open('tts/timeline.json'));FD='fonts/'
def ts(t):t=max(0,t);c=round(t*100);return f'{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}'
W=lambda s,z,f='Poppins-Black':ImageFont.truetype(FD+f+'.ttf',1000).getlength(s)*z/1000
TEAL='&HBFD42D&';NAVY='&H140D08&';ev=[]
def E(l,a,b,st,tx):ev.append(f'Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}')
# libass usa altura ascent+descent como tamanho; Poppins: (1050+350)/1000... fator lido da fonte
ft=ImageFont.truetype(FD+'Poppins-Black.ttf',1000);asc,desc=ft.getmetrics();FK=1.2;K=(asc+desc)/1000*FK
def rr(w,h,r):
    k=r*.45;return f'm {r} 0 l {w-r} 0 b {w-k:.0f} 0 {w} {k:.0f} {w} {r} l {w} {h-r} b {w} {h-k:.0f} {w-k:.0f} {h} {w-r} {h} l {r} {h} b {k:.0f} {h} 0 {h-k:.0f} 0 {h-r} l 0 {r} b 0 {k:.0f} {k:.0f} 0 {r} 0'
# etiquetas: lista de linhas; cada linha = [(trecho, t_entrada)]
def label(a,b,lines,y=375,maxw=900,mz=104,pulses=()):
    a,b=MT(a),MT(b);lines=[[(s,MT(t) if t else 0) for s,t in L] for L in lines];pulses=[MT(p) for p in pulses]
    full=[''.join(s for s,_ in L) for L in lines];z=min([mz]+[maxw/W(f,1) for f in full]);lh=z*1.16;h=int(lh*len(lines)+z*.42);w=int(max(W(f,z) for f in full)+z*.8)
    an=r'\fscx0\fscy60\t(0,130,\fscx112\fscy112)\t(130,220,\fscx97\fscy97)\t(220,290,\fscx100\fscy100)'
    for p in pulses:
        m=int((p-a)*1000)
        if m>300:an+=rf'\t({m},{m+70},\fscx107\fscy107)\t({m+70},{m+190},\fscx100\fscy100)'
    out=r'\t(%d,%d,\fscx0\fscy40)'%(int((b-a)*1000)-120,int((b-a)*1000))
    E(5,a,b,'Box',r'{\an5\pos(546,%d)%s%s\1c%s\1a&H50&\p1}'%(y+10,an,out,NAVY)+rr(w,h,min(30,h//3)))
    E(6,a,b,'Box',r'{\an5\pos(540,%d)%s%s\1c%s\p1}'%(y,an,out,TEAL)+rr(w,h,min(30,h//3)))
    for i,L in enumerate(lines):
        yy=y+(i-(len(lines)-1)/2)*lh;tx=''
        for s,t in L:
            m=int((t-a)*1000);tx+=(r'{\alpha&H00&}' if m<=60 else r'{\alpha&HFF&\t(%d,%d,\alpha&H00&)}'%(m,m+60))+s
        E(7,a,b,'Label',r'{\an5\pos(540,%d)\fs%.1f%s%s}'%(yy+z*.03,z*K,an,out)+tx)
label(4.31,6.98,[[('JÁ DEU',4.3)],[('DINHEIRO?',4.3)]],y=360)
label(12.62,16.95,[[('+5%',0),(' = R$ 50',14.14)]])
label(22.46,26.95,[[('1 ANO',0),(' = R$ 796',25.4)]])
label(27.4,31.05,[[('SAQUE Nº 1',0)]])
label(37.24,40.95,[[('SAQUE APROVADO',0)]],pulses=[36.66+.62*k for k in range(2,7)])
label(45.35,47.05,[[('MESMA ENTRADA.',0)],[('MESMO STOP.',46.1)]],y=300,mz=92)
label(52.3,59.95,[[('TAXA',0),(' > PROVA',53.7)],[('> CONTA',56.15),(' > DIVISÃO',57.75)]],y=300,mz=84)
label(61.96,64.9,[[('1 CONTA',0)]])
label(67.45,76.95,[[('SAQUE',0),(' > MAIS CONTAS',70.0),(' > SAQUE',74.1)]],y=430)
label(77.12,83.9,[[('1',0),(' > 3',77.62),(' > 8',78.68),(' > 20',79.85)]],y=430,pulses=[77.62,78.68,79.85,81.95])
label(95.28,97.96,[[('ONDE FAZ',0)],[('ESSA PROVA?',0)]],y=360)
label(101.95,105.05,[[('ME CHAMA NO WHATSAPP',0)]],y=425,pulses=[102.9,103.6,104.1,104.6])
label(105.35,107.55,[[('AO VIVO TODO DIA',0)]],y=425)
label(107.7,110.2,[[('LINK NA BIO',0)]],y=425,mz=92,pulses=[108.5,109.2,109.8])
label(110.42,113,[[('ME SEGUE',0)]],y=425,mz=92,pulses=[111.05,111.8])
# aviso
AV=['Conteúdo educativo. História ilustrativa. Trade envolve risco,','nem todos passam na avaliação e ganhos passados','não garantem ganhos futuros.'];z=29
f2=ImageFont.truetype(FD+'Poppins-SemiBold.ttf',1000);K2=sum(f2.getmetrics())/1000*FK
for a,b in((67,84),(98,113)):
    a,b=MT(a),MT(b)
    w=int(max(W(x,z,'Poppins-SemiBold') for x in AV)+44);h=int(z*1.36*3+22)
    E(3,a,b,'Box',r'{\an5\pos(540,268)\1c%s\1a&H55&\p1}'%NAVY+rr(w,h,18))
    for i,x in enumerate(AV):E(4,a,b,'Aviso',r'{\an5\pos(540,%d)\fs%.1f}'%(268+(i-1)*z*1.36+1,z*K2)+x)
# legenda palavra por palavra
Z=76;Y=1372
INI=sorted(w[1] for q in TL for s in q['s'] for w in s['words'])
for sc in TL:
    for s in sc['s']:
        ch=[[]]
        for w in s['words']:
            cur=ch[-1];txt=' '.join(x[0] for x in cur+[w])
            if cur and (W(txt,Z,'Poppins-ExtraBold')>800 or len(cur)>=4 or cur[-1][0][-1] in ',.:!?'):ch.append([]);cur=ch[-1]
            cur.append(w)
        for k in range(1,len(ch)):
            if len(ch[k])==1 and len(ch[k-1])>=3 and ch[k-1][-1][0][-1] not in ',.:!?':ch[k].insert(0,ch[k-1].pop())
        for ci,c in enumerate(ch):
            end=ch[ci+1][0][1] if ci+1<len(ch) else min([s['t']+s['d']+.16]+[v for v in INI if v>c[-1][1]+.02])  # não invade a frase seguinte
            for i,w in enumerate(c):
                a=w[1];b=c[i+1][1] if i+1<len(c) else end
                if b-a<.02:continue
                tx=''
                for j,x in enumerate(c):
                    if j<i:tx+=r'{\alpha&H00&\1c&HFFFFFF&\fscx100\fscy100}'
                    elif j==i:tx+=r'{\alpha&H00&\1c%s\fscx88\fscy88\t(0,70,\fscx106\fscy106)\t(70,130,\fscx100\fscy100)}'%'&HD8F05A&'
                    else:tx+=r'{\alpha&HFF&\fscx100\fscy100}'
                    tx+=x[0]+(r'{\fscx135} ' if j<len(c)-1 else '')
                E(8,a,b,'Leg',r'{\an5\pos(540,%d)}'%Y+tx)
f3=ImageFont.truetype(FD+'Poppins-ExtraBold.ttf',1000);K3=sum(f3.getmetrics())/1000*FK
open('ov.ass','w').write(f'''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Box,Poppins Black,20,&H00BFD42D,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Label,Poppins Black,100,&H00FFFFFF,&H00FFFFFF,&H00140D08,&H00140D08,0,0,0,0,100,100,0,0,1,5,0,5,0,0,0,1
Style: Aviso,Poppins SemiBold,40,&H00FFFFFF,&H00FFFFFF,&H00140D08,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Leg,Poppins ExtraBold,{Z*K3:.1f},&H00FFFFFF,&H00FFFFFF,&H00140D08,&H78140D08,0,0,0,0,100,100,0,0,1,7,3,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''+'\n'.join(ev)+'\n')
g=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(g)
for y in range(1180,1920):k=min(1,(y-1180)/330);k=k*k*(3-2*k);d.line([(0,y),(1080,y)],fill=(8,13,20,int(255*k)))
g.save('fade.png')
