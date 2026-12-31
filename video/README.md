# Reel FIMATHE — 32 s, 1080x1920, 30 fps

Vídeo gerado por código (sem IA de vídeo): geometria exata, texto sem erro e áudio original.

```bash
sudo apt-get install -y ffmpeg libegl1 libgl1 libgles2
pip install -r requirements.txt
./build.sh fimathe.mp4                 # vídeo completo (~3 min em 4 núcleos)
python render.py still 23.9 quadro.png # um quadro só
python render.py check                 # confere que nenhum texto encosta em outro ou em vela
```

- `timeline.py` — velas, níveis (CA 0→1, C1 1→2, entrada 2, stop −0,12, alvo 4), textos e tempos. **Mude aqui**: imagem e áudio acompanham.
- `render.py` — câmera, desenho e efeitos. `audio.py` — batida (150 BPM) e efeitos sonoros.
- Fonte: Anton (licença OFL em `fonts/OFL.txt`).
