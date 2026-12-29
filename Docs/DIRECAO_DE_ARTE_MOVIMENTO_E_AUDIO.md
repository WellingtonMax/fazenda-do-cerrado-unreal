# Direção de arte — estudo de movimento e áudio
Data: 29/12/2026. Estudo técnico inicial; não é aprovação de novos sprites.
Projeto idealizado por Daniel. As decisões de regras e mitologia permanecem autorais.

## Identidade e restrições
- Fazenda brasileira: culinária, vegetação, paisagens, relações, mitologia e práticas de cultivo com identidade regional. Cerrado é referência inicial, não definição de toda a geografia.
- Não derrubar árvores. Madeira obtida por troca com comunidades de povos originários, segundo a premissa comunicada por Wellington. Evitar transformar esses povos em meros vendedores ou misturar tradições reais como se fossem homogêneas. Definir com Daniel a ficção, a consulta cultural e as economias.
- Pixel art top-down ortográfico, sem perspectiva isométrica; preservar o personagem aprovado V03 e os tiles V06. Personagem 64×96 px, tile 64×64 px, pivô original (32,90). A área de um quadro de ação pode aumentar para não cortar ferramentas, mas a escala e a posição de referência do corpo não mudam.
- Distinção visual: textura irregular e contraste controlado; priorizar a leitura de mãos, pés e ferramenta à escala nativa, luz e perspectiva coerentes com o cenário.

## O problema da animação
Não deslocar um corpo rígido nem interpolar/pintar por cima de quadros. Uma pose precisa existir em três dimensões conceituais antes de ser projetada em pixels. A perna que sustenta o peso não desliza no chão. Ombros e quadril se articulam; cabeça, mãos, botas e roupa conservam proporções. Cotovelos e joelhos flexionam de modo plausível, ombros e quadril permitem rotação. A mão toca o cabo, não flutua ao seu lado. Braço atravessando o torso, inversão de pegada, encurtamento súbito de cabo ou pé sem apoio são reprovação.

### Método de produção
1. Escolher um gesto e a intenção da ação. Registrar referência humana ou vídeo autorizado, lateral/frontal/traseiro e diagonal. Não reproduzir sprites de outros jogos.
2. Bloquear a silhueta com esqueleto simplificado: cabeça, cintura escapular, tronco, quadril, cotovelo, punho, joelho, tornozelo e pontos de pegada.
3. Marcar apoio de cada pé e linha de ação; manter comprimentos anatômicos no modelo, aceitando encurtamento na projeção. Ferramenta tem comprimento constante.
4. Desenhar poses-chave distintas, em ordem de ação; só preencher intermediários quando as poses forem convincentes. A roupa e o rosto acompanham o corpo sem trocar identidade.
5. Redesenhar as oito direções a partir da mesma pose e câmera. Espelhar apenas quando anatomia, assimetria da roupa, lateralidade e ação permitirem.
6. Entregar .aseprite com camadas corpo, roupa, ferramenta, guias (ocultas no export); frames individuais transparentes, PNGs, sprite sheet, pivôs e manifesto. Wellington mantém controle da animação final. Prévia é somente para conferir.
7. Revisar em escala nativa, zoom inteiro, montagens sobrepostas e repetição em câmera do jogo. Remover guias no export, não aplicar filtros de suavização. Rejeitar frames inconsistentes antes de integrar em Paper2D.

### Caminhada: ciclo inicial de oito poses
As oito poses abaixo são uma proposta artística, não uma cópia literal das oito fases clínicas da marcha. Validar com vídeo de referência:
1. contato inicial pé D, braço E à frente;
2. aceitação de peso com flexão discreta;
3. passagem do pé E, D sustenta o corpo;
4. impulsão D, E avança;
5. contato inicial E, braço D à frente;
6. aceitação de peso;
7. passagem do pé D;
8. impulsão E, D avança.
A duração do ciclo é ajustada à velocidade real no mundo (distância por ciclo / velocidade), e não o contrário. Partir de 0,85–1,05 s para a caminhada, medir no mapa e ajustar. O pé em apoio deve ficar quase imóvel no mundo durante a passada. Marcha normal tem aproximadamente 60% de apoio e 40% de balanço em cada perna; sacar proveito dessa assimetria, em vez de manter todos os quadros rigidamente iguais. O tronco não deve saltar como se estivesse correndo.
Produção: primeiro uma direção lateral e uma diagonal de frente. Aprovar, depois expandir para 8 direções × 8 poses = 64 frames de caminhada.

### Ações agrícolas: não reutilizar o mesmo gesto para tudo
| Ação | Poses-chave candidatas | Total inicial, a validar | Contato/evento |
|---|---|---:|---|
| Enxada | base, preparar, levantar, antecipar, descida, contato, puxar terra, retorno | 12–16 | lâmina no solo, terra muda 1 vez |
| Picareta | preparação, arco, descida pesada, contato, recuperação | 12–16 | pedra, som mineral, não árvore |
| Foice | base, rotação de tronco, varredura lateral, desaceleração | 8–12 | vegetação autorizada |
| Regador | levantar, inclinar, fluxo contínuo, desinclinar, retorno | 8–12 | fluxo durante a fase de rega |
| Plantar | agachar, alcançar solo, depositar, erguer | 8–12 | semente ao contato |
| Colher | inclinar, alcançar, pegar, erguer | 8–12 | transferência para inventário |
| Machado | sem corte de árvores; eventual trabalho em madeira já obtida, se Daniel aprovar | indefinido | não habilitar derrubada |
Ferramentas de cabo curto e longo mudam a postura e o arco. O ritmo deve transmitir resistência e peso, não acelerar tudo. Cada ação tem preparação, esforço, contato e recuperação; a passagem por um evento não pode duplicar a alteração do mundo. Planejar pegar/guardar e transições para idle separadamente.

## Áudio: estratégia híbrida, sem gastar com bancos pagos por ora
- Para texturas reconhecíveis (terra seca/molhada, madeira, folhas, água, ferragens): gravação própria ou bancos com licença explícita. Freesound permite pesquisar CC0 ou CC-BY; salvar autoria, endereço original, licença, data e alterações. Só CC0 por padrão para fontes redistribuídas no repo; CC-BY mediante atribuição completa e conferência; evitar NC e licenças ambíguas. Nenhum download feito neste estudo.
- Para interface, elementos mágicos e sons autorais: síntese/geração original; não depender de efeitos placeholder. Trilha original, sem reproduzir músicas de jogos existentes. Sons culturais/rituais exigem contexto e cuidado, não usar amostra aleatória de tradição indígena.
- Para biomas: ambiências gravadas com localização e época corretas; aves, insetos, vento e chuva por hora e estação. Não tentar recriar fauna genérica tropical com espécies aleatórias.
- Padrão proposto: WAV PCM 16-bit/48 kHz; mono para fontes posicionais, estéreo para ambientes, sem clipping, início limpo, caudas preservadas, loops sem emenda; manter masters e metadata. Sem música no mesmo arquivo de SFX.
- MVP: 4–6 variações por terreno (grama, terra seca, terra molhada, madeira, pedra), 3–4 variações por ferramenta (preparação, contato etc.), porta dobradiça e trinco separados, água contínua e final, ambiência em camadas. Disparo por evento de pé no solo e contato da ferramenta, não por tecla ou temporizador arbitrário. Variações leves e aleatórias de intensidade/pitch, evitando repetição imediata. Volume separado para ambiente, interface, efeitos e música.
- Unreal C++: metadados data-driven (direção, duração por frame, pé/contato, ponto de emissão, superfície), Paper2D Flipbook e eventos de contato tratados pelo código; escolher sons por superfície e ação, Sound Cue ou MetaSound, sem amarrar regras agrícolas aos assets. Documentação Epic consultada é a mais recente; API exata precisa ser conferida/compilada em UE 5.5.

## Critérios de aprovação
- A silhueta explica a ação mesmo sem ferramenta colorida? Reconhece-se o mesmo personagem em todos os ângulos?
- Pés não patinam, proporções não variam, mão não solta cabo na fase de contato; sombra aderente ao chão e sem trocar eixo.
- A ação funciona parada ou em movimento permitido, o evento ocorre exatamente uma vez, e o som coincide com o impacto.
- Avaliar tempo real: resposta ao comando, antecipação, peso, recuperação, não só quantidade de quadros. Um teste humano visual é obrigatório; testes de código não certificam qualidade de arte.
- Próxima entrega recomendada: estudo de caminhada e enxada em duas direções, com referências anatômicas e quadros organizados em .aseprite, antes da multiplicação em massa.

## Referências consultadas
- OpenStax, Anatomia e Fisiologia — movimentos articulares: https://openstax.org/books/anatomy-and-physiology/pages/9-5-types-of-body-movements
- Pirker & Katzenschlager, Gait disorders in adults and the elderly: https://pmc.ncbi.nlm.nih.gov/articles/PMC5318488/
- Tao e colaboradores, Gait Analysis Using Wearable Sensors: https://pmc.ncbi.nlm.nih.gov/articles/PMC3304165/
- NIOSH/University of Wisconsin, estudo de postura e enxada de cabo longo: https://stacks.cdc.gov/view/cdc/224812
- Epic Games, Paper2D Flipbooks: https://dev.epicgames.com/documentation/unreal-engine/paper-2d-flipbooks-in-unreal-engine
- Epic Games, passos por superfície e contato de pé: https://dev.epicgames.com/documentation/en-us/unreal-engine/artist-11-add-footstep-sounds-to-a-character
- Epic Games, importação de áudio: https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-audio-files
- Freesound, licenças e atribuições: https://freesound.org/help/faq/

## Complemento do estudo artístico (29/12, 09h46)
- Pedro Medeiros (Saint11), co-criador de arte de Celeste e TowerFall, ensina começar pelas poses-chave antes dos intermediários; aconselha resolver pernas primeiro, braços depois. Usa seis poses quando simplifica, oito a dez ou doze conforme a necessidade: https://www.patreon.com/saint11/posts/simple-walk-14234033 e https://www.patreon.com/saint11/posts/animation-7585006
- Sandy Gordon decompõe a passada em contato, baixar, passagem, elevar; pequenas mudanças alteram a personalidade: https://www.patreon.com/bandygrass/posts/walk-cycle-7500022
- Em Aseprite, onion skin e comparação em escala nativa ajudam a corrigir saltos. Não há quantidade universal de pixels: depende da escala, velocidade e projeção. Para nosso sprite de 64×96, testar 1–2 px de oscilação vertical da cabeça/tronco por pose, deslocamento relativo dos pés legível (~3–8 px entre extremos em vista frontal) e swing proporcional dos braços. Esses intervalos são heurísticas candidatas, não regras dos artistas citados. Guardar idle fora do loop de caminhada; 8 poses principais para duas passadas e refinamento para 10–12 se a prévia exigir. Testar a velocidade do jogo versus deslocamento do pé plantado.
