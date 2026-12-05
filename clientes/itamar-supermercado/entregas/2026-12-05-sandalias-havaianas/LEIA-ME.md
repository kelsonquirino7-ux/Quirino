# Sandálias Havaianas — Reels 9:16 (33 s)
- `video.mp4` — final. `legenda.srt` (fala transcrita pelo Magnific, revisada), `vinheta-sem-arroba.html/.png`.
- Trilha BG: `trilha-bg-magnific.mp3` (Magnific, Lyria 3 Pro, 160 créditos), com ducking sob a fala.
- Letterings vazados: `lettering/folha-magnific.png` (Magnific GPT 2.6, uma folha com os 9, 135 créditos),
  recortados em `lettering/1.png` … `9.png`; tempos em `lettering/tempos.txt`, aplicados por `lettering/aplicar.py`.
- Transições: xfade no ffmpeg (sem custo). Áudio de bastidor dos clipes 2–5 e 7 removido.
- Brutos: pasta do Drive (IMG_2156–2164, IMG_6813; IMG_2162 vinha duplicado).
- Refazer: `bash ferramentas/video.sh -c itamar-supermercado -i cortado.mp4 -o base.mp4 -l legenda.srt -k FF291E -z 6.8,18.4,24.9 -V vinheta-sem-arroba.png`,
  depois `python3 lettering/aplicar.py <esta pasta> <pasta com base.mp4 e trilha.mp3>`.
