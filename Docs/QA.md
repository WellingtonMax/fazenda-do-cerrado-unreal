# Verificação · 29/12/2026

## Executada
- C++17 (GCC, warnings como erros): mapa com 1.224 células/529 cultiváveis (23 × 23) e seis variantes; velocidade diagonal normalizada; colisão da casa; ferramentas e sementes, incluindo recusa de machado em árvore viva sem mudança no estado persistente; efeito uma única vez por golpe e enxada repetida no solo cavado/molhado; proteção das plantas; cultivo em dias regados, colheita e economia; porta abre, transfere e fecha, bloqueio durante transição; colisão com mobília; tempo e save V2, migração de saves V1 preservando culturas, inventário e recursos removidos, round trip e rejeição de arquivo inválido.
- Verificação asset a asset: 85 sprites, 4 tilesets, 10 WAV; hashes e dimensões, alfa, equivalência de pixels dos originais reaproveitados; 28 editáveis de integração.
- Prévia estática: exterior/interior/HUD compostos com os arquivos reais e posições do modelo.

## Pendente no Unreal (não executado neste ambiente)
1. Compilar FazendaCerradoEditor e executar commandlet. Confirmar importação de 99 entradas, mapa e ausência de erros.
2. Play: câmera ortográfica, pixel art sem blur, tiles sem costuras, personagem com sombra e ordem de camadas junto a árvore/casa.
3. Caminhar nos oito sentidos. Testar alvos das ferramentas e sementes, sem atravessar rochas, árvores ou paredes. Repetir o machado em árvores vivas: feedback, sem golpe, som de sucesso, alteração de colisão ou madeira.
4. Plantar, regar, avançar dois dias, colher, vender e comprar sementes; conferir inventário e terreno seco/molhado.
5. Entrar e sair pela porta nos dois sentidos; verificar quatro quadros, som, bloqueio e colisão da mobília.
6. Salvar durante e depois de golpe, carregar e usar novamente; sem duplicar recurso ou consumo. Testar F9 dentro da casa.
7. Revisar visual e ergonomia com o autor. Validar exportação de build e logs no Windows antes de chamar versão de jogável.

## Prévia HTML
Modelo JavaScript testado em Node: terreno, ferramentas de cultivo, inventário, porta e persistência; recusa repetida do machado em árvores, sem evento sonoro, sem perda de colisão ou obtenção de madeira. Scripts integrados executados com canvas/DOM simulado. Chromium desktop/mobile foi incluído na verificação do GitHub antes da publicação da prévia. O teste local não pôde ser executado por falta do binário do navegador; resultado aguardado no CI.
