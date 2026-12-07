# Faixa 5,09 m x 0,92 m · 3X sem juros

Mesma arte da `2026-12-02-faixa-3x-4x1`, adaptada para 5,09 x 0,92 m sem esticar nada.
- Palco 5090x920 px (1 px = 1 mm). Os 3 blocos (círculo do texto, selo, mascote) ficam na escala 0,92 e
  foram redistribuídos, com bordas laterais iguais.
- `faixa-509x092.png`: 15270x2760 px (escala 3, cerca de 76 dpi no tamanho real, o triplo do mínimo para faixa vista de longe).
- `faixa-509x092.pdf`: 5,09:0,92, feito a partir do PNG (fica igual em qualquer leitor).
- Exportar de novo: `node exportar.js faixa-509x092 3`

## Versão final
- Da esquerda para a direita: sacola, círculo do 3X, círculo do selo, mascote, sacola.
- Espaços iguais medidos no contorno visível: 155,6 mm entre todos esses elementos e nas duas bordas laterais.
- Mais 2 sacolas encostadas nos círculos: na borda de cima do 3X e embaixo, entre os dois círculos. São 4 sacolas no total.
- Círculos e mascote na mesma escala (1,05), sem distorcer.
- Carrinho e cartões retirados a pedido do dono. O cartão 3D (Magnific, 135 créditos) ficou salvo em `identidade/campanhas/cartao-moedas-3d.png`.

## Arquivos para a gráfica (`impressao/`)
- TIFF (gerado de novo a partir do PNG, fora do git por ser grande) e JPG em tamanho real 509 x 92 cm, 76 dpi, sRGB.
- PDF em escala 1:10, porque o PDF não aceita página maior que 5,08 m. Ver `impressao/LEIA-ME-GRAFICA.txt`.
