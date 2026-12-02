# Faixa 4x1 m · 3X sem juros (modelo círculos + mascote)

- `faixa-4x1-3x.html`: fonte editável (palco 4000x1000 px = 1 px por mm).
- `faixa-4x1-3x.png`: 8000x2000 px, para impressão. `faixa-4x1-3x.pdf`: 4:1. `faixa-4x1-3x-preview.jpg`: prévia para o celular.
- Exportar de novo: `node exportar.js faixa-4x1-3x`
- Layout inspirado na arte de referência enviada pelo dono, nas cores do Itamar (amarelo #FFD302, vermelho #FF291E).
- Sacolas 3D: Magnific, 1 geração (135 créditos), aprovada pelo dono. Original em `sacolas-magnific.png`; recortes em `identidade/campanhas/sacola-*-3d.png`.
- Sem logo grande: a marca aparece só na camisa do mascote (pedido do dono).
- Mascote: imagem enviada pelo dono (480x720), recorte próprio sem custo (borda limpa, sem halo), ampliada 4x por `identidade/recortar-mascote.py` → `identidade/mascote-itamar-recorte.png`.
  Para a impressão ficar mais nítida, o ideal é o arquivo original do mascote em alta resolução.
- Marca d'água: logo do Itamar em branco (`identidade/logo-itamar-marca-dagua-branca.png`, tile `marca-dagua-itamar-tile.png`), repetido no fundo com 14% de opacidade.
- Bordas laterais iguais: círculo à esquerda e mão do mascote à direita a 274 mm da borda; sacolas das pontas a 114 mm de cada lado.
- PDF gerado a partir do PNG 8000x2000 (imagem única), para não escurecer sombras/degradês em leitores de PDF.
