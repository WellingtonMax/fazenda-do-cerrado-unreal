# Personagem 03 — oito direções
Sprite sheet PNG transparente, 256 × 192 pixels, 4 colunas e 2 linhas. Cada célula tem 64 × 96 px; o pivô dos pés é (32,90), com origem (0,0) no canto superior esquerdo de cada quadro.

Ordem:
- Linha 1: sul (frente), sudeste (diagonal frontal direita), leste (perfil direito), nordeste (diagonal traseira direita).
- Linha 2: norte (costas), noroeste (diagonal traseira esquerda), oeste (perfil esquerdo), sudoeste (diagonal frontal esquerda).

O desenho original é uma arte de conceito gerada; as versões de produção são recortadas, alinhadas e quantizadas com paleta fixa de 58 cores opacas, mais transparência. As matrizes em `sprites.json` são a fonte canônica de reprodução, não um novo prompt para IA. Cada caractere corresponde a um pixel e à cor RGBA de `palette`. Cada quadro contém contagens por cor e SHA-256 do conteúdo RGBA bruto. Os 8 quadros são poses paradas, não ciclos de caminhada.

`python reproduzir.py` (com Pillow instalado) regenera os PNGs e o atlas a partir dessas matrizes. O arquivo de visualização 5× utiliza nearest-neighbor, sem interpolação. Para uso no jogo, usar preferencialmente os PNGs nativos e aplicar nearest-neighbor.
