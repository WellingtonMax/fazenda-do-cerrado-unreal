# Caminhada frontal V3 — candidata, não integrada ao runtime

- A arte original V03 continua intacta. A V2 continua preservada.
- Canvas nativo 64 × 96, origem do jogo (32,90). Oito frames de 100 ms.
- Começa por quadril, joelho e tornozelo em coordenadas 3D, com projeção top-down; coxa e canela medem 15,3 unidades cada em todos os quadros. A perna apoiada recua 4,25 unidades por quadro, compensando o deslocamento do corpo; a outra passa por apoio de ponta, balanço e contato. Pequena rotação do joelho para fora e oscilação vertical controlada.
- Não são poses geradas independentemente. Braços em contrafase, corpo e cabeça preservados da referência, pernas e botas desenhadas em pixels nativos. A paleta da fonte é preservada sem cores novas.
- `01_Modelo_Estrutural.aseprite`: estudo de movimento em blocos de cor.
- `Caminhada_Frente_V3.aseprite`: documento RGBA com 8 frames e 6 camadas individuais (pernas, quadril, braços, cabeça/tronco).
- `Frente_01.png` a `Frente_08.png`: frames individuais transparentes com matrizes RGBA e SHA-256.
- `02_Caminhada_V3.gif`: prévia ampliada por vizinho mais próximo; não é a fonte.
- `geometria.json`: coordenadas de todas as articulações.
- Reprodução: `python Tools/estudo_caminhada_v3.py` na raiz do repositório. O script verifica comprimentos, trajetória de apoio, cores e decodifica cada cel Aseprite para conferir a composição exata.
- O desenho está em revisão estética. Não foi promovido ao runtime, não substitui os sprites originais nem foi validado visualmente no Unreal.

Referências metodológicas: SLYNYRD, Pixelblog 22 e 55 (top-down); Roman Gurbanov, Pixel Art School (walk cycle); Manning Krull (walking tutorial).
