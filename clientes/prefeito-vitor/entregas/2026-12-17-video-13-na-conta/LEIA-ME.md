# Vídeo "13º na conta" — 17/12/2026

- `video.mp4`: final 9:16, 81 s, com letterings 3D e emojis animados, mais a legenda pequena com contorno verde (#015927).
- `letterings/`: 6 artes nas cores do Vitor (face verde #0AA514, volume em degradê do verde-claro ao #015927, como na referência `referencia-new.jpg`). As originais do Magnific (amarelo/rosa) estão em `letterings/originais-magnific/`; a troca de cores é feita por `recolor.py`.
- Emojis (2–3 por momento) posicionados fora do rosto, que é detectado quadro a quadro (`rostos.json`).
- `legenda.srt`/`legenda.ass`: legenda, transcrita da fala com Whisper e revisada à mão.
- `anima.py`: gera a camada animada (`python3 anima.py 81 letterings rostos.json | ffmpeg ...`); `legenda.py` gera o .ass.
- Trecho de 2,5 a 3,3 s ficou sem legenda porque a fala está inaudível.
- O bruto (118 MB) não foi versionado: está no Google Drive do dono.
