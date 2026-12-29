# Enxada sudeste V03

Piloto para a avaliação visual de Wellington. Abra **Enxada_sudeste_V03.aseprite** e percorra as poses manualmente. O mestre reúne os desenhos em ordem de consulta. Wellington escolhe quais usar e define o ritmo. Uma duração uniforme preenche o campo obrigatório do formato Aseprite.

## Para editar

- A pasta `aseprite/` tem um documento RGBA de um quadro por pose. Cada arquivo em `png/` reproduz o documento de mesmo nome sobre transparência.
- A folha `Enxada_sudeste_V03_comparacao.png` põe o personagem original ao lado das seis poses-chave. A folha `Enxada_sudeste_V03_poses.png` identifica os 22 desenhos e traz uma amostra em tamanho nativo.
- Cada pose tem **11 camadas independentes**, sem cels vinculados. Botas, calça, camisa, lenço, cabeça, dois braços, duas mãos, cabo e lâmina podem ser editados separadamente. O mestre e os arquivos avulsos são independentes entre si. Uma edição em um deles não se propaga aos demais.
- A fatia **Apoio dos pés** marca o pivô em **(64, 132)**. Conserve a tela de **176 × 184 px**, o fundo transparente e a grade de 64 px. Na exportação, preserve as margens transparentes para manter o encaixe.

| Poses | Gesto | O que conferir |
| --- | --- | --- |
| 01–03 | Equipar | A esquerda sustenta a guia. A direita alcança a base e fecha a pega em 03. |
| 04–05 | Preparar | Os joelhos flexionam e a lâmina ganha altura. |
| 06–09 | Subir | Os ombros giram e as mãos sobem junto ao rosto. |
| 10–15 | Descer | O tronco avança e a lâmina se aproxima do solo. |
| 16–17 | Impacto | O fio encosta em 16. O corpo absorve o peso em 17. |
| 18–20 | Puxar | A lâmina retorna em direção às botas e se solta em 20. |
| 21–22 | Retornar | O tronco se ergue e as mãos retomam a guarda. |

A pose 01 mostra a enxada em repouso no solo. O contato do golpe é a pose 16. Uma futura integração deve aplicar o efeito uma única vez nesse contato e nunca no apoio inicial. O estudo permanece fora do M1.

## Referência e medidas

O personagem sudeste V03 de 64 × 96 px mantém a escala de desenho. A ampliação da tela dá espaço à ferramenta. A origem do personagem em repouso fica em (32, 42), de modo que seu pivô original (32, 90) coincide com o novo. As coordenadas começam em zero no canto superior esquerdo. A câmera é ortográfica de três quartos, vista de cima. O sudeste indica a orientação no mapa.

A cabeça preserva os 543 pixels selecionados do original, com translação inteira. A camada das botas mantém os 268 pixels de referência em posição fixa. A paleta conserva as 59 entradas originais e adiciona dez para a enxada. A transparência usa alfa RGBA explícito.

Os comprimentos espaciais em `anatomia.json` são estimativas de desenho, em unidades relativas. A projeção encurta a haste conforme ela aponta para a câmera. O cabo mede 66 unidades da base ao encaixe e a distância das duas pegas é 16. Na pose 16, o centro do fio está em (105, 168). Com o ator centrado na célula, a aresta de (98, 171) a (112, 165) está dentro da célula sudeste.

## Conferir e reconstruir

Para editar, basta o Aseprite. Os comandos abaixo são opcionais e devem ser executados na pasta extraída.

- `python3 verificar.py` lê os Aseprites, as matrizes e os PNGs com a biblioteca padrão do Python 3.9 ou superior. Use o pacote intacto para comparar com a entrega.
- `node reproduzir.cjs` usa o Node.js 22.2 ou superior e cria uma pasta nova chamada `reproduzido`. Reconstrói o mestre, os 22 Aseprites e os 22 PNGs a partir das matrizes. Aceita outro nome de pasta como argumento e recusa uma pasta já existente.
- `matrizes.json` traz as linhas RLE de cada imagem e de cada cel, a paleta, os pivôs e os hashes dos pixels RGBA em ordem de linha. `SHA256SUMS.txt` verifica os arquivos completos da entrega.

O leitor binário independente e o ase-parser 0.0.19 conferiram os 484 cels e as 22 composições com zero divergências. A interface do Aseprite não foi testada neste ambiente.
