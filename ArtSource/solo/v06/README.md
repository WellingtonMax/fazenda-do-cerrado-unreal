## Tiles de solo V06 · base experimental aprovada por Wellington para o M1

Wellington pediu que a terra cavada se misture ao entorno. A V06 suaviza os limites dos sulcos com uma máscara irregular. Em `Terreno_rega_V06.png`, verificar se a umidade parece uma mancha de terra escurecida, sem poças ou contornos quadrados.

**Três propostas visuais de umidade** · Em `Estados_secos_e_molhados_V06.png`, comparar a terra molhada antes de cavar, depois de cavar e depois de semear. Os grãos conservam a posição e a cor nas seis variantes. O M1 implementa essas três combinações.

Na Library, procure `Fazenda_Tiles_Solo_v06.zip` ou `tiles_solo_v06.aseprite`. Dentro do pacote, `tiles_solo.aseprite` reúne oito estados com seis variantes cada em 512 × 384 px. Com as 96 transições, são 144 tiles RGBA de 64 × 64 px, três atlas e 243 cores.

Os 114 tiles de chão, grama, terra cultivável seca e transições permanecem idênticos à V05. As matrizes reconstruídas conferem com os PNGs e os cels Aseprite dos tiles e atlas. Os hashes e as bordas das variantes conferem. A V06 é uma base inicial. O teste no motor foi feito sem janela. A interface do Aseprite segue sem verificação.
