# Dois traders, dois caminhos para crescer

Vídeo vertical 2160×3840 (4K nativo), 24 fps, 75 s. Animação 3D low-poly feita por código no Blender (Cycles, via `bpy`), com trilha e efeitos sintetizados.

| Arquivo | Função |
|---|---|
| `personagens.py` | Thiago, trader de azul e equipe (modelos, mochilas, poses, caminhada) |
| `cenarios.py` | montanha, trilhas, acampamentos, parede de escalada, cume, sala ao vivo |
| `cenas.py` | os 23 planos: tempos, câmera e atuação |
| `narracao.py` | texto da narração e voz provisória (Kokoro `pm_alex`); a versão final usa uma gravação do ElevenLabs |
| `linha_tempo.py` | início da narração de cada cena (ajustado à voz gravada no ElevenLabs) |
| `audio.py` | trilha, efeitos e mixagem |
| `pos.py` | luz volumétrica, neve, cor, cartão "Sala Veltro" e botão "Seguir" |
| `legendas.py` | gera o `.srt` |

## Refazer

```bash
pip install bpy kokoro-onnx soundfile scipy numpy pillow opencv-python-headless
# modelos: kokoro-v1.0.onnx e voices-v1.0.bin (releases de thewh1teagle/kokoro-onnx, tag model-files-v1.0)
python narracao.py modelos nar && python labial.py nar env.json && python audio.py nar mix.wav
python render.py p1a,p1b,p1c quadros --env env.json   # repetir para todos os planos; retoma de onde parou
./montar.sh quadros mix.wav dois-traders.mp4 && python legendas.py nar dois-traders.srt
```

Para trocar a voz por uma gravação real, substitua `nar/n1.wav` … `n6.wav` (um por cena) e rode de novo `labial.py`, os planos `p5c` e `p6*`, `audio.py` e `montar.sh`.

A fonte Poppins usa a licença OFL (`fontes/OFL.txt`).
