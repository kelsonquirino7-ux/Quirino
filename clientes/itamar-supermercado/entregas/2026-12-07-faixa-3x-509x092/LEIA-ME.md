# Faixa 5,09 m x 0,92 m · 3X sem juros

Mesma arte da `2026-12-02-faixa-3x-4x1`, adaptada para 5,09 x 0,92 m sem esticar nada.
- Palco 5090x920 px (1 px = 1 mm). Os 3 blocos (círculo do texto, selo, mascote) ficam na escala 0,92 e
  foram redistribuídos, com bordas laterais iguais.
- `faixa-509x092.png`: 15270x2760 px (escala 3, cerca de 76 dpi no tamanho real, o triplo do mínimo para faixa vista de longe).
- `faixa-509x092.pdf`: 5,09:0,92, feito a partir do PNG (fica igual em qualquer leitor).
- Exportar de novo: `node exportar.js faixa-509x092 3`

## Versão final
- Nenhum elemento encosta no outro. Da esquerda para a direita: sacola, círculo do 3X, círculo do selo,
  coluna com 2 sacolas, mascote, sacola.
- Espaços iguais medidos no contorno visível de cada elemento: 97,4 mm entre todos e nas duas bordas laterais.
  Na coluna de sacolas, 95,3 mm acima, entre e abaixo delas.
- Círculos e mascote na mesma escala (1,05), sem distorcer. Posições calculadas em script (ver histórico do commit).
- Carrinho e cartões retirados a pedido do dono. O cartão 3D (Magnific, 135 créditos) ficou salvo em `identidade/campanhas/cartao-moedas-3d.png`.
