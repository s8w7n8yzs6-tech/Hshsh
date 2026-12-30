import sherpa_onnx,sys,glob,numpy as np,time
from scipy.io import wavfile
T=["Você começou com mil reais do seu bolso. Estudou, respeitou o stop e fez cinco por cento no mês. Cinco por cento! Dá cinquenta reais. Mal paga a pizza.",
"O Thiago opera em mesa proprietária. Ele paga uma taxa, faz uma prova e, se passar respeitando as regras, opera o capital da mesa e fica com uma parte do lucro."]
which=sys.argv[1]
def mk(which,ls=None,ns=.667,nw=.8):
    if which=='kokoro':
        d=glob.glob('dl_kokoro*/*')[0]
        m=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=d+'/model.onnx',voices=d+'/voices.bin',tokens=d+'/tokens.txt',data_dir=d+'/espeak-ng-data',lang='pt-br'),num_threads=1)
    else:
        d=glob.glob(f'dl_vits-piper-pt_BR-{which}*/*')[0]
        m=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=glob.glob(d+'/*.onnx')[0],tokens=d+'/tokens.txt',data_dir=d+'/espeak-ng-data',noise_scale=ns,noise_scale_w=nw),num_threads=1)
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=m))
if __name__=='__main__':
    t=mk(which)
    for s in ([43,44] if which=='kokoro' else [0]):
        for k,x in enumerate(T):
            t0=time.time();a=t.generate(x,sid=s,speed=1.0);y=np.array(a.samples,dtype=np.float32)
            wavfile.write(f'v_{which}{s}_{k}.wav',a.sample_rate,(np.clip(y,-1,1)*32767).astype(np.int16));print(which,s,k,len(y)/a.sample_rate,'gen',round(time.time()-t0,1))
