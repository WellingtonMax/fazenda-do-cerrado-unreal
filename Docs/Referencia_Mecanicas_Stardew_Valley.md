# Fazenda do Cerrado — referência de mecânicas de Stardew Valley

**Documento técnico de game design e implementação original | 29/12/2026**

**Objetivo:** compreender a sequência funcional dos sistemas de Stardew Valley e construir equivalentes próprios, no contexto brasileiro, em Unreal Engine 5 / C++. Não são utilizados código-fonte descompilado, assets, interface, textos, personagens, mapas, fórmulas internas ou arquivos de dados do jogo de referência. A documentação oficial de ConcernedApe confirma os sistemas principais; a wiki comunitária serve apenas para descrever comportamentos observáveis. Os detalhes assinalados como **proposta Cerrado** são decisões de projeto, não alegações sobre o jogo original nem cânone definitivo do projeto.

## 1. A lógica estrutural do jogo

A referência combina um ciclo curto (uma ação), um ciclo diário (gestão do tempo), um ciclo econômico (investimento e retorno) e um ciclo de longo prazo (desenvolvimento da fazenda, pessoas, regiões e competências).

| Escala | Sequência funcional |
|---|---|
| Segundo | Escolher ferramenta/item → selecionar alvo → validar ação → preparar movimento → impacto → feedback → recuperar controle |
| Minuto | Planejar área → executar uma série de tarefas → gastar recursos → navegar → decidir próxima prioridade |
| Dia | Acordar → ler situação da fazenda e previsão → cuidar de plantas/animais → explorar/comercializar/socializar → voltar → descansar → processar resultados |
| Vários dias | Obter sementes → cultivar → colher → vender/transformar/consumir → reinvestir |
| Ciclos longos | Aperfeiçoar ferramentas → aumentar eficiência → expandir produção → desbloquear áreas → aprofundar vínculos → conquistar objetivos pessoais e comunitários |

A graça está na competição pelo mesmo orçamento de tempo, energia, espaço e dinheiro. A aquisição de novos recursos não deve só aumentar números: precisa liberar uma escolha, reduzir repetição ou viabilizar uma atividade antes impossível.

Fontes: [apresentação oficial](https://www.stardewvalley.net/about/), [descrição de sistemas pelo desenvolvedor](https://www.stardewvalley.net/dev-update-25/).

## 2. Tempo, calendário e encerramento do dia

**Referência observável:** ações ocorrem entre o despertar e a noite; o jogador pode dormir antes do limite, e o horário extremo provoca colapso. Em jogo solo, certas interfaces e cenas suspendem o relógio. A data influencia clima, cultivos, disponibilidade de peixe, agendas de moradores e eventos. Stardew utiliza quatro estações de 28 dias; isto não obriga Cerrado a copiar o calendário.

**Proposta Cerrado:** preservar o dia de aproximadamente 20 minutos reais de jogo ativo já implementado. Representar o tempo interno por minutos inteiros e acumular frações na simulação. As pausas de menus, eventos e transições são uma regra explícita, não um efeito colateral do frame rate. O calendário local deve refletir períodos chuvosos e secos, sendo calibrado para a região fictícia. Não representar o Brasil inteiro como se tivesse o mesmo clima.

Estados do relógio:

```
EmJogo → DescansoSolicitado / FimDoDia
       → BloquearNovasAcoes
       → FinalizarOuCancelarAcoesPendentes
       → FechamentoDoDia
       → MostrarBalanco
       → SalvarCheckpoint
       → Amanhecer → EmJogo
```

Ordem determinística proposta para o fechamento (não é reprodução de algoritmo interno):

1. Impedir novas ações e concluir as transações efetivamente confirmadas.
2. Consolidar venda pendente, entregas e consumo.
3. Resolver avanço de culturas a partir da água do **dia que terminou**, condições climáticas registradas e estado da planta.
4. Atualizar animais, máquinas e ordens de melhoria.
5. Avançar calendário, tratar mudança de ciclo, gerar clima e preparar agendas da nova data.
6. Aplicar chuva/irrigação automática **ao novo dia**, recuperar energia e definir posição de despertar.
7. Gerar balanço, persistir checkpoint versionado e liberar controles.

Invariantes: uma data não fecha duas vezes; chuva do dia seguinte não faz a planta crescer retroativamente; dormir cedo não consome o tempo restante; fechar/recarregar não duplica a venda ou a colheita. Em caso de falha de persistência, preservar o último checkpoint íntegro.

Fontes: [Day Cycle](https://stardewvalleywiki.com/Day_Cycle), [Seasons](https://stardewvalleywiki.com/Seasons), [Mobile Saves](https://stardewvalleywiki.com/Mobile_Saves).

## 3. Ações, ferramentas e animação

A ferramenta define elegibilidade e custo; o inventário e o terreno são fontes de verdade. A animação dramatiza o efeito, não decide a regra de negócio.

### Contrato de uma ação

```
Ocioso → Preparando → Contato → Recuperação → Ocioso
             ↘ cancelável          (sem repetir efeito)
```

- Entrada: tipo de ação, ferramenta, célula/entidade-alvo, direção, identificador único de ação.
- Validação inicial: alvo existente, alcance, cenário permitido, recursos suficientes, ausência de bloqueio de interação/porta.
- Preparação: orientar personagem, escolher animação, travar movimentação se aplicável; registrar intenção.
- Contato: revalidar estado e executar alteração atômica; descontar energia/água/item no mesmo commit que produz o efeito.
- Recuperação: terminar a pose; liberar controle; não aplicar novamente, mesmo que a notificação visual se repita.
- Cancelamento antes do contato: não cobrar nem alterar o alvo; depois do contato: efeito já persistiu.
- Hitbox e alvo: usar coordenada lógica e alcance definido, não coordenada da imagem da ferramenta.
- Feedback: som de ação, partícula/célula alterada, pequena indicação negativa quando inválida. Feedback não é autorização para alterar a simulação.

| Ferramenta/ação | Alvo e sequência | Resultado |
|---|---|---|
| Enxada | Solo cultivável livre → golpe → preparar terra | Solo cavado. No Cerrado, repetir golpe é permitido sem desfazer o preparo nem destruir semente/planta. |
| Regador | Solo irrigável → água disponível → contato | Marcar úmido no dia corrente, reduzir água; recarregar em fonte aprovada. |
| Semente | Solo preparado livre → espécie permitida pela data → consumir 1 | Planta em estágio inicial. |
| Foice | Erva capinável ou cultura com colheita por foice | Retirar erva ou colher, segundo o tipo de alvo. |
| Colheita manual | Planta madura e acessível → validar capacidade dos itens → colher | Receber produto; destruir parte colhida ou iniciar rebrote. |
| Picareta | Pedra/depósito → força vs resistência → golpe | Reduz resistência; só no último golpe gerar resultado único. |
| Machado | No Stardew, remove árvores/madeira. **No Cerrado**, não cortar floresta. | Uso futuro restrito, se aprovado, a processamento de madeira já adquirida ou objetos apropriados. |
| Interagir | NPC, porta, cama, baú, objeto | Abrir diálogo, transitar, descansar, guardar/retirar item, etc. |

Referência: ferramentas têm consumo de energia dependente da habilidade; alguns aprimoramentos ampliam área e eficiência. [Tools](https://stardewvalleywiki.com/Tools), [Watering Cans](https://stardewvalleywiki.com/Watering_Cans), [Mining](https://stardewvalleywiki.com/Mining).

**Proposta de balanceamento inicial, não definitiva:** energia máxima 240, enxada/picareta 2 unidades por uso efetivo, regador 1 energia e 1 água por célula, plantar e colher manualmente sem energia no protótipo. Foice e machado devem ter parâmetros próprios. Repetir enxada em terra já preparada custa 0 energia enquanto não houver benefício adicional definido. Temporariamente manter parâmetros atuais de duração/contato do protótipo (0,8 s/0,5 s) até testes de animação. Não transportar os valores do Stardew automaticamente. O campo ampliado precisa de ferramentas em área para não virar trabalho repetitivo; desbloqueá-las após testar o primeiro ciclo e o orçamento de energia.

## 4. Agricultura: estado de cada célula e de cada cultura

Separar estado do **solo** do estado da **planta**. Uma única enumeração combinando todos os estados explode em casos (solo seco/molhado, fertilizante, espécie, maturidade, etc.).

| Dado | Campos sugeridos |
|---|---|
| Célula | tipo de terreno, cultivável, ocupante bloqueador, preparo, umidade, fertilizante, último dia irrigado |
| Cultura | ID da definição, dia do plantio, avanço, estágio, madura, morta, contagem de colheitas, dias de rebrote |
| Definição de cultura | ID estável, item-semente, climas/ciclos válidos, duração por estágio, tipo de colheita, produtos, rebrote, qualidade, sprites e sons próprios |

Sequência:

```
Solo livre → cavar → solo preparado → plantar → planta imatura
     │               ↑               │
     └ regar ────────┴───────────────┤
                                 dia fecha
                                     ↓
                       seco: não cresce | úmido: avança
                                     ↓
                             planta madura
              colher → solo preparado | rebrote → novamente madura
```

- Plantio consome apenas uma semente; repetir o evento de contato não consome outra.
- Regar antes ou depois de plantar deve produzir o mesmo avanço se houver água suficiente e o tile estiver úmido ao fechamento.
- Irrigar repetidamente não acelera a planta: no máximo um incremento de crescimento diário.
- Planta imatura sem água fica no estágio atual; no jogo de referência isso não a mata por si só. A mudança de estação/condição inválida pode afetar a sobrevivência. Cerrado deve definir calendário das espécies em dados.
- Planta madura de colheita única não precisa crescer; espécie de rebrote entra em um novo intervalo de produção após a colheita.
- Fertilizantes, irrigadores e variações de qualidade são camadas posteriores; não modificar a regra básica de maneira implícita.
- Foice/colheita manual só gera produção uma vez por maturação. Se inventário estiver cheio, preservar a planta ou colocar o produto em uma entrega pendente segura; jamais descartar silenciosamente.
- Células ocupadas por construções, rochas ou outros obstáculos não são plantáveis.

Fontes: [Crops](https://stardewvalleywiki.com/Crops), [Watering Cans](https://stardewvalleywiki.com/Watering_Cans), [The Farm](https://stardewvalleywiki.com/The_Farm).

### Culturas iniciais propostas

Não são instruções agronômicas; valores fictícios para teste de diversão. Usar espécies presentes na alimentação brasileira, calibrar identidade regional com pesquisa posterior.

| Cultura | Dias molhados até primeira colheita | Semente | Venda por unidade | Observação |
|---|---:|---:|---:|---|
| Feijão | 4 | 4 | 9 | Colheita única, acessível |
| Milho | 6 | 8 | 16 | Avaliar rebrote em versão seguinte; não assumir biologia a partir da referência |
| Mandioca | 10 | 11 | 28 | Ciclo mais lento, valor maior |
| Abóbora | 8 | 10 | 25 | Colheita única |
| Cheiro-verde | 3 | 3 | 6 | Produto rápido; avaliar rebrote |

Testar inicialmente **uma** cultura com ciclo de 2 dias para regressão e pelo menos uma de 3–4 dias com economia completa. Os números finais dependem de duração do dia, área, tempo de ação, água e capacidade de venda. Fórmula de análise própria: margem por lote = receita total prevista − custos de sementes, insumos e transporte; dividir pelo tempo e pelo esforço para comparar escolhas.

## 5. Inventário, caixa, loja e economia

**Observável na referência:** itens vendidos em caixa específica podem ser liquidados à noite, e o jogo também permite comércio direto. As tarefas e profissões geram recursos e receitas, investimento em ferramentas e novas áreas.

**Sequência Cerrado:**

1. Item entra por colheita, troca, compra, coleta, pesca ou recompensa.
2. Inventário tenta empilhar por ID/qualidade/metadados, respeitando capacidade; excesso permanece na origem ou entra em recuperação explícita.
3. Jogador decide consumir, fabricar, entregar, trocar, presentear ou vender.
4. Venda direta credita ao confirmar; caixa de expedição reserva itens e credita ao fechamento do dia.
5. Comprar verifica saldo, estoque, quantidade e espaço; a transação realiza tudo ou nada.
6. Comércio pode ter estoque diário e sazonal, horários e preços configuráveis.
7. Histórico de transações é auditável para testes; nenhuma compra cria dinheiro por arredondamento.

Dados: ItemDefinition, ItemStack, InventorySlots, Currency, StockEntry, PendingShipment, TradeOffer, TransactionReceipt. Usar inteiros para quantidades e moeda em unidade mínima.

Para a fase seguinte, baús/armazenamento e receitas de processamento: colocar insumo → confirmar custo → máquina ocupada → concluir após tempo definido → retirar produto. Se não houver espaço, produto fica na máquina. A fabricação manual segue o mesmo princípio (validar, consumir, gerar).

Fontes: [The Farm](https://stardewvalleywiki.com/The_Farm), [apresentação oficial](https://www.stardewvalley.net/about/).

## 6. Habilidades, ferramentas e desbloqueios

A referência oficial confirma cinco áreas de habilidade (cultivo, mineração, combate, pesca, coleta), receitas, novas áreas e escolhas de profissão. A progressão deve melhorar o estilo de jogo que o usuário escolheu.

Proposta: Agricultura, Coleta, Pesca, Ofícios e Exploração inicialmente. Não assumir combate como obrigatório; decidir em conjunto com a mitologia do Cerrado.
- XP concedida por resultado válido (colher, capturar peixe, concluir receita, descobrir recurso); não pela repetição de golpe vazio.
- Separar XP acumulada, nível derivado e recompensa pendente; recompensas por nível concedidas uma única vez.
- Desbloqueio define pré-requisitos (nível, missão, recurso, aprovação comunitária); não depende de nome textual do item.
- Melhorias de ferramenta: material consentido + custo + prazo → serviço em andamento → ferramenta melhorada; garantir emprestada/opção de planejamento para não travar a agricultura.
- Automatização: irrigação, armazenamento, transporte, processamento; cada avanço reduz tarefas repetitivas ou cria uma nova decisão.

Fontes: [apresentação oficial](https://www.stardewvalley.net/about/), [Dev Update #25](https://www.stardewvalley.net/dev-update-25/), [Farming](https://stardewvalleywiki.com/Farming).

## 7. Pessoas, comunidade e narrativa

Na referência, moradores possuem rotinas, diálogos, preferências pessoais, datas significativas e eventos desbloqueados por vínculos. Não transplantar personagens, arcos, diálogos, sistema numérico exato nem layout da vila.

Dados propostos: NPC ID, rotina por faixa horária/dia/clima, localizações, ocupação, disponibilidade, relacionamento, flags narrativas, preferências, fila de diálogos, missões e conhecimento do jogador.

```
Localizar NPC → aproximar → interagir
 → checar agenda, contexto, vínculo, eventos pendentes
 → diálogo / comércio / pedido / presente
 → efetivar ação e atualização de vínculo
 → registrar evento observado
 → devolver NPC à rotina
```

Sem vínculo artificial gerado por abrir/fechar o diálogo repetidamente; limites de interações com efeitos, configuráveis. NPCs inesquecíveis devem ter desejos próprios, conflitos e atividades independentes da fazenda. Missões: Disponível → Aceita → Requisitos satisfeitos → Entregue → Concluída; falhas/expiração explicitamente tratadas. Evitar recompensas múltiplas após reload.

**Identidade brasileira:** feira, armazém, vizinhança, culinária, histórias e festas locais. Troca com povos originários não é uma mecânica de extrair recursos de um grupo genérico. Definição de povos/personagens e representação cultural dependem de pesquisa específica e consulta adequada, sem inventar práticas nem misturar povos distintos; autonomia e reciprocidade devem existir na narrativa, não apenas no preço.

Fontes: [apresentação oficial](https://www.stardewvalley.net/about/), [Friendship](https://stardewvalleywiki.com/Friendship), [Quests](https://stardewvalleywiki.com/Quests).

## 8. Recursos, troca, pesca e exploração

### Madeira e preservação — distinção central do projeto

Não implementar a derrubada de árvores como fonte rotineira de madeira. A aquisição ocorre por troca/fornecimento consentido junto aos povos originários, conforme diretriz de Daniel/Wellington; alternativas como reaproveitamento de materiais devem ser discutidas, não assumidas.

Fluxo: conhecer fornecedor → consultar oferta e disponibilidade → selecionar contrapartida → confirmar transferência atômica → receber madeira → usar em receita/construção. Árvores vivas mantêm sprite, colisão e estado; o golpe inadequado deve produzir feedback sem conceder recurso nem destruir árvore. O protótipo agora bloqueia o machado contra árvores vivas nos dois modelos (C++ e HTML). Não inicia golpe, não altera o território nem concede madeira. A troca ainda não foi implementada; partidas antigas são preservadas sem restaurar árvores removidas ou retirar madeira já registrada.

### Pesca
A referência oferece espécies dependentes de local, data, tempo e clima, uso de iscas e equipamento. [Dev Update #25](https://www.stardewvalley.net/dev-update-25/).

Proposta: selecionar vara → validar água e alcance → arremessar → esperar mordida usando distribuição configurável → resposta dentro de janela → minijogo original de tensão da linha → captura/fuga → conceder item e XP apenas na captura. Tabelas próprias por região, época e clima. Evitar copiar a aparência/curva de dificuldade do minijogo original. Salvar apenas em estados seguros ou resolver cancelamento sem duplicação.

### Mineração e coleta
Na referência, exploração e mineração oferecem minério, pedra e recompensas para melhoria de ferramentas e fabricação. [Mining](https://stardewvalleywiki.com/Mining).

Proposta: entrar em área permitida → selecionar depósito → validar resistência e ferramenta → golpes → extrair lote → inventário → processamento/ofício → vender ou investir. Não implantar mineração indiscriminada em áreas culturalmente protegidas. Coleta de frutos, plantas e outros recursos deve ser renovável por regras de região e ciclo; definir restrições e espécies com pesquisa. Combate, se existir, precisa ter função narrativa, não ser obrigatório só porque o jogo de referência possui masmorras.

## 9. Casa, animais, construção e organização espacial

Casa: porta fechada → abertura → transferência de cena → fechar → jogador livre. Em interação, verificar distância e impedir disparos duplicados. Cama inicia fechamento diário, baú permite armazenamento e cozinha posterior utiliza receitas e ingredientes.

Construção: escolher planta e posição → pré-visualizar footprint → validar terreno, acesso e recursos → confirmar → obra em progresso → concluir. Nunca bloquear entrada da casa ou caminho obrigatório. Guardar objetos em coordenadas estáveis independentes de pixels de tela.

Animais (pós-MVP): adquirir → alojar → alimentar/cuidar → atualizar estado diário → produzir → coletar → consumir/processar/vender. Necessitam água/alimento/abrigo; regras de bem-estar devem ser explícitas. A identidade inclui animais e práticas rurais locais, sem caricaturas.

## 10. Arquitetura escalável Unreal C++

O projeto já tem modelo C++ portátil (`Source/FazendaCerrado/Core/FarmModel.hpp`), codec próprio e espelho HTML em JavaScript. Evoluir sem misturar regra de negócio, render, câmera, input e persistência. O HTML é validação paralela, não build Unreal.

| Módulo | Responsabilidade |
|---|---|
| Core/WorldGrid | Células e ocupação, terreno, coordenadas, colisões lógicas |
| Core/Actions | Intenção, validação, execução transacional, contato e resultados |
| Core/Clock | Calendário, clima, fases diárias e eventos |
| Core/Agriculture | Solo, definição/estado de plantas, rega e crescimento |
| Core/Inventory + Economy | Pilhas, transações, estoque, expedição, troca |
| Core/Progression | XP, níveis, serviços, desbloqueios |
| Core/Social + Quest | Agenda, vínculos e fases de história |
| Core/Save | Snapshot versionado, validação, migração, checkpoint |
| Unreal presentation | Paper2D, Enhanced Input, câmera, HUD, animação, áudio e interação |
| WebPreview | Espelho das regras essenciais para teste rápido; sem fonte de verdade própria |

Implementar progressivamente, não criar uma classe para cada tile. Grid compacto por regiões/chunks quando necessário, atualizar somente células sujas e cadenciar agendas distantes. Definições de conteúdo em DataAssets/DataTables versionados, IDs estáveis e referências validadas. Evitar centenas de atores ticking para culturas estáticas; apresentar via tilemap/instâncias/componentes necessários. Usar relógio de simulação como dono do tempo, sem depender de temporizador de uma animação. Seeds de aleatoriedade persistidas; não depender de frame rate nem de ordem indefinida de contêineres.

Persistência proposta: versão de esquema e versão de mapa, data/hora, posição/cenário, inventário/estoques, células alteradas, estados de planta, NPCs, missões, XP, pagamentos, RNG. Nunca salvar ponteiros ou estado visual como verdade. Migração não perde partidas existentes quando mapa cresce; separar mudança de conteúdo de mudança de esquema. Guardar checkpoint anterior e escrever arquivo substituto após validar. Sobre restauração, não repetir ação pendente nem ressuscitar estoque vendido.

## 11. Roteiro de produção (prioridade)

| Prioridade | Entrega | Critério de aceitação |
|---|---|---|
| P0 — fundação | Mapa 36 × 34, terreno cultivável 23 × 23 (529 tiles), movimentação 8 direções, câmera, colisões, enxada repetível, porta | Área útil contínua; contagem de tiles testável; nenhuma regressão de movimento/casa |
| P1 — ciclo funcional | Plantio, água, crescimento, colheita, inventário, compra/venda, descanso, save | 3–4 dias completos jogáveis, sem perdas/duplicações |
| P2 — agricultura com escolhas | Espécies em dados, energia/água, clima, tempos distintos, economia e melhoria de ferramentas | Pelo menos duas estratégias viáveis; produtividade calibrada à área ampliada |
| P3 — vila e materiais | NPCs, agenda, feira, troca de madeira sem derrubar árvores, materiais e armazenamento | Um ciclo real de comércio/reciprocidade, árvore intacta |
| P4 — exploração | Pesca, coleta, depósito mineral, processamento, missões leves | Recurso externo alimenta economia sem bloquear rota inicial |
| P5 — expansão | Animais, construções, irrigadores, especializações, história e eventos | Novas escolhas sustentáveis, narrativa original e identidade brasileira |

P0/P1 já têm uma base parcial no repositório; confirmar testes e build real UE antes de rotular qualquer versão como pronta. A prioridade não é multiplicar sistemas incompletos: é fechar um ciclo pequeno, medir o prazer de jogar, ajustar e só então expandir.

## 12. Casos de teste obrigatórios

- [ ] Ações válidas nas oito direções, alvo fora de alcance não altera mundo.
- [ ] Enxada repetida em solo cavado preserva preparo e não duplica recompensa.
- [ ] Enxada repetida sobre solo plantado não destrói planta, crescimento ou água.
- [ ] Golpe executado uma vez no contato, animação interrompida antes do impacto não consome nada.
- [ ] Plantar sem semente, em célula ocupada ou cenário inválido falha sem consumo.
- [ ] Regar duas vezes, dormir, conferir apenas um avanço.
- [ ] Dia seco sem rega não avança; chuva automática funciona apenas em áreas abertas.
- [ ] Colheita com inventário cheio não perde produto; repetição não duplica.
- [ ] Venda direta não duplica no fechamento; caixa só liquida itens pendentes uma vez.
- [ ] Compra sem saldo não altera nenhum estado.
- [ ] Recuperação de save pré/pós-contato não reaplica golpe.
- [ ] Migração de mapa amplia área sem perder células, inventário ou dia.
- [ ] Caminho até casa, saída e retorno, posição válida após carregamento.
- [x] Árvores vivas não são cortadas nos modelos C++ e HTML.
- [ ] Troca de madeira realiza custo/retorno uma única vez; desenho cultural e econômico pendente.
- [ ] NPC não ocupa parede, conversa não duplica amizade; missão não paga duas vezes.
- [ ] Snapshot inválido, truncado ou versão desconhecida é rejeitado sem sobrescrever partida válida.
- [ ] Core C++ e espelho web coincidem em cenários deterministicamente testados.
- [ ] Verificar build real Unreal, controle teclado/toque, FPS em mapa maior, arte e feedback em escala nativa.

## 13. Fontes e limites

Consulta de referência em 29/12/2026:

- [ConcernedApe — About](https://www.stardewvalley.net/about/): características oficiais, cultivo, habilidades, pessoas, pesca.
- [ConcernedApe — Press](https://www.stardewvalley.net/press/): escopo oficial, interface mobile e vida rural.
- [ConcernedApe — Dev Update #25](https://www.stardewvalley.net/dev-update-25/): visão histórica de ciclos, exploração, comunidade e progressão, não especificação de código.
- [ConcernedApe — alterações 1.6](https://www.stardewvalley.net/stardew-valley-1-6-update-full-changelog/): confirmação de evolução/rebalanceamento de sistemas; detalhes podem variar por versão.
- Wiki comunitária, referência de comportamentos observáveis: [The Farm](https://stardewvalleywiki.com/The_Farm), [Day Cycle](https://stardewvalleywiki.com/Day_Cycle), [Seasons](https://stardewvalleywiki.com/Seasons), [Crops](https://stardewvalleywiki.com/Crops), [Tools](https://stardewvalleywiki.com/Tools), [Watering Cans](https://stardewvalleywiki.com/Watering_Cans), [Farming](https://stardewvalleywiki.com/Farming), [Friendship](https://stardewvalleywiki.com/Friendship), [Quests](https://stardewvalleywiki.com/Quests), [Mining](https://stardewvalleywiki.com/Mining), [Mobile Saves](https://stardewvalleywiki.com/Mobile_Saves).

As sequências e contratos de C++ acima são **especificação original proposta para Fazenda do Cerrado**, inferida a partir dos comportamentos públicos, não descrições da implementação interna de Stardew Valley. Nomes, valores, receitas, narrativa, interface, arte e áudio serão determinados pelo projeto brasileiro e pela avaliação de jogabilidade.
