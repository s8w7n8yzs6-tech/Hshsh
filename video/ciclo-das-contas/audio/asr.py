import sherpa_onnx,sys,glob,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
d=glob.glob('asr/*/')[0]
def rec():
    return sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',num_threads=3,model_type='nemo_transducer')
def run(r,sr,y):
    s=r.create_stream();s.accept_waveform(sr,y.astype(np.float32));r.decode_stream(s);return s.result
if __name__=='__main__':
    r=rec()
    for f in sys.argv[1:]:
        sr,y=wavfile.read(f);x=run(r,sr,y/32768.);print(f,round(len(y)/sr,1),x.text)
    print(x.tokens[:12],x.timestamps[:12])
