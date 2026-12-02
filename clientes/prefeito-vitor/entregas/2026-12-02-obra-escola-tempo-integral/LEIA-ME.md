# Obra da Escola de Tempo Integral — Reels 9:16 (v2)

- Brutos: pasta do Drive "ANDAMENTO DA OBRA ESCOLA MUNICIPAL" (12 clipes IMG_6657–6672, 4K vertical). Não commitados (440 MB).
- Fala transcrita com Whisper (local): `fonte/transcricao.json`.
- Trilha v2: Magnific · Google Lyria 3 Pro (160 créditos), pop animado 117 BPM, a partir de 0:06,62; cortes na batida.
- Abertura: letreiro de nuvem "Escola de Tempo Integral" gerado no Magnific (Nano Banana Pro, 150 créditos),
  recortado do céu (`recorta_nuvem.py`), céu do clipe recortado com SAM 3.1 no Magnific (200 créditos),
  câmera rastreada pelas nuvens com OpenCV (`rastreia.py`) e composição com limpeza das nuvens reais (`compoe_ceu.py`).
  O iPhone troca para a lente 0,5x aos 1,6 s; o rastreio é parcial de propósito para o letreiro continuar enquadrado.
- Lettering: Baloo 2 800 + Montserrat; verdes do brief `#015927`/`#0AA514`; branco sobre `#015927` = 8,5:1.
  Etapas da obra (estrutura, cobertura, revestimento, acabamento, pintura) rotuladas só pelo que aparece nas imagens.
- Ordem para refazer: `compoe_ceu.py` → `seg.py` → `monta.py` → `grafismo.js grafismo.html ov 39.5` → `audio.sh` → overlay final.
- v1 (trilha calma, título simples) está no histórico do git.
