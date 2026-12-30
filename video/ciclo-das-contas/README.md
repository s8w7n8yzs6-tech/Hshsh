# O ciclo das contas

Vídeo vertical (1080x1920, 30 fps, 113 s) em animação 3D para Reels e anúncio.

- `cena3d/`: personagens (`char.js`), adereços (`props.js`), as 14 cenas (`shots.js`) e o render (`farm.js`), em three.js.
- `audio/script.py`: texto da narração. `audio.py`: trilha e efeitos, sintetizados no próprio script.
- `ass.py`: etiquetas, legenda palavra por palavra e aviso de risco.
- `montar.sh`: refaz tudo do zero em `build/`. `finalizar.sh`: só a montagem final.

Para refazer uma cena: `cd build/v && node farm.js 864 6 ../final 7` (id da tomada) e depois `finalizar.sh`.

Licenças: voz Kokoro (Apache 2.0), fonte Poppins (OFL), three.js (MIT). Trilha e efeitos são originais.
