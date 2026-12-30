"""Gera a narração (Kokoro, voz pm_alex, tom rebaixado) frase a frase.
uso: python narracao.py <pasta_modelos> <pasta_saida> [cena]"""
import sys, json, os
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

SR = 48000
# (cena, [(texto falado, pausa depois)])
FALAS = {
 1: [("Dois trêiders começaram no mercado com o mesmo objetivo: crescer financeiramente.", 0)],
 2: [("Um decidiu começar exclusivamente com seu próprio capital.", .25),
     ("Com pouco dinheiro, cada pequeno resultado representava um avanço.", .25),
     ("O crescimento era possível, mas exigia tempo e muita paciência.", 0)],
 3: [("Eu escolhi outro caminho.", .35),
     ("Comecei através de mesas proprietárias.", .45),
     ("Depois do meu primeiro saque, comecei a reinvestir parte dos resultados em novos testes e novas oportunidades.", 0)],
 4: [("Assim, fui construindo minha estrutura, aumentando minhas oportunidades e escalando gradualmente.", .4),
     ("Não foi mágica.", .3),
     ("Foi planejamento, disciplina e reinvestimento.", 0)],
 5: [("Hoje, utilizo essa estrutura para buscar novas oportunidades no mercado.", .25),
     ("Porque não basta saber operar.", .2),
     ("Também é importante saber construir seu caminho.", 0)],
 6: [("Quer acompanhar minhas operações e aprender comigo?", .2),
     ("Na Sala Veltro temos operações ao vivo às dez da manhã e às vinte e uma horas.", .2),
     ("Clique no botão seguir e acompanhe meus conteúdos para aprender mais sobre Fórex!", 0)],
}
TOM = 0.90          # <1 = voz mais grave (reamostragem; a velocidade é compensada no TTS)
VEL = 1.0

def apara(a, sr, lim=.012):
    i = np.where(np.abs(a) > lim)[0]
    return a[max(0, i[0]-int(.06*sr)): i[-1]+int(.06*sr)]

def main():
    mod, out = sys.argv[1:3]
    cenas = [int(sys.argv[3])] if len(sys.argv) > 3 else list(FALAS)
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{mod}/kokoro-v1.0.onnx", f"{mod}/voices-v1.0.bin")
    os.makedirs(out, exist_ok=True)
    for c in cenas:
        partes, marcas, t = [], [], 0
        for txt, pausa in FALAS[c]:
            a, sr = k.create(txt, voice="pm_alex", speed=VEL/TOM, lang="pt-br")
            a = apara(np.asarray(a, dtype=np.float64), sr)
            a = resample_poly(a, 200, int(200*TOM))       # alonga e baixa o tom
            a = resample_poly(a, SR//1000, sr//1000)
            marcas.append([round(t, 3), round(t+len(a)/SR, 3), txt])
            partes += [a, np.zeros(int(pausa*SR))]
            t += len(a)/SR + pausa
        a = np.concatenate(partes)
        sf.write(f"{out}/n{c}.wav", a/np.abs(a).max()*.9, SR)
        json.dump(marcas, open(f"{out}/n{c}.json", "w"), ensure_ascii=False, indent=1)
        print(c, round(len(a)/SR, 2), marcas, flush=True)
if __name__ == "__main__": main()
