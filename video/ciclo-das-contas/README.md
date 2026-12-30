# O ciclo das contas

Vídeo vertical (1080x1920, 30 fps, 120 s) em animação 3D para Reels e anúncio.

- `cena3d/`: personagens (`char.js`), adereços (`props.js`), as 14 cenas (`shots.js`) e o render (`farm.js`), em three.js.
- `audio/script.py`: texto da narração. `audio.py`: trilha e efeitos, sintetizados no próprio script.
- `audio/transcrever.py` e `audio/mapa.py`: acham o tempo de cada palavra da narração e ajustam cenas, etiquetas e sons a ela.
- `ass.py`: etiquetas, legenda palavra por palavra e aviso de risco.
- `montar.sh narracao.mp3`: refaz tudo em `build/` com uma narração do mesmo texto. `finalizar.sh`: só a montagem final.

O arquivo da narração (ElevenLabs) não está no repositório.

Para refazer uma cena: `cd build/v && node farm.js 864 6 ../final 7` (id da tomada) e depois `finalizar.sh`.

Licenças: fonte Poppins (OFL), three.js (MIT). Trilha e efeitos são originais.
