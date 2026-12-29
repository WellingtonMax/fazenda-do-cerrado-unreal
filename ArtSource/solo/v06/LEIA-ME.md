# Fazenda do Cerrado — Tiles Solo V06
Revisão por solicitação de solo cavado e molhado com contorno orgânico, sem quadrado marcado.
## Oito estados (6 variantes por estado)
1. chão comum; 2. grama; 3. terra cultivável seca; 4. terra cavada seca; 5. terra cavada com semente seca; 6. terra cultivável molhada; 7. terra cavada molhada; 8. terra cavada com semente molhada.
- Mantidos os 96 tiles de transições de V05. Total: 144 PNGs e 144 documentos Aseprite RGBA individuais, três atlas e JSON RLE. Atlas principal 8 colunas × 6 linhas, células 64×64, largura 512×384; mapas de transição 256×768 cada.
- Chão comum, grama, terra cultivável seca e transições permanecem pixel por pixel iguais à V05.
- Cavado dissolve seu perímetro irregularmente no mesmo solo cultivável. Molhado é uma mancha irregular de umidade mais escura, sem bloco retangular, sem poça artificial. As sementes são preservadas nos mesmos pixels após regar.
- A versão propõe estado visual de umidade, não implementa lógica da simulação. A alteração por ação não muda tamanho do tile.
- Matriz e hash de cada tile verificáveis via Python/Pillow, execute python reproduzir.py. Os atlas e cels Aseprite foram decodificados/comparados. Interface Aseprite e integração Godot ainda não testadas.
