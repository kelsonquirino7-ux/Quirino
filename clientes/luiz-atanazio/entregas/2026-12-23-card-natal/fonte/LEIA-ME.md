# Como refazer
1. `pip install bpy==4.5.18 pillow` (Python 3.11)
2. `python terreno3d.py ter.png 1500 56` → terreno 3D (divisão real, de `lotes-geometria.json`)
3. `python cena-natal.py ter.png cena.png 1620 48` → feltro + foto + laço; salvar como `cena-natal.jpg`
4. Textos: editar `../card-natal.html` e rodar `node ferramentas/render.js`.
Final (`card-natal.png`): cena 3D própria com terreno ampliado, sem Magnific.
Versões anteriores: Magnific (Nano Banana Pro, 2K), 2 imagens, 150 créditos aprovados pelo dono, a partir de `cena-natal.jpg`.
`magnific-opcao1.jpg` segue os lotes reais (terreno menor). A opção 2 mostra um terreno ilustrativo, com divisão que NÃO é a real.
Versão com foto real (`card-natal-foto-real.png`): `python foto-real.py real.jpg ../../../fotos/terreno-aereo-limpo.jpg` (precisa de opencv) limpa a foto do drone; depois `python cena-natal.py real.jpg ...`. Retoques: galhos, monte de terra, arbusto seco, carro e lixo removidos; cor corrigida; lotes redesenhados na mesma posição.
Versão verde (`card-natal-foto-verde.png`): mesmo processo, com o chão tingido de grama. `foto-real.py ... --natural` gera sem o tingimento.
