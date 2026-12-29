# Arquitetura · decisões para evolução

## Fronteiras de responsabilidade
1. **Domínio**: FarmModel.hpp mantém as regras e coordenadas em pixels, validade de terreno, colisões, uso de ferramentas, cultivo, relógio e inventário. Não conhece Unreal, áudio nem arquivos. FarmCodec.hpp define o formato de salvamento versionado, valida limites e descarta estados transitórios.
2. **Runtime Unreal**: CerradoWorld.cpp recebe input, executa o domínio e reage a mudanças (células, cenas, efeitos); CerradoPresentation.cpp trata exclusivamente câmera, mapas, sprites, pivô, sombra e animações; CerradoPersistence.cpp adapta o save para o slot Unreal; CerradoUI.cpp isola HUD e modo de jogo.
3. **Pipeline editor**: CerradoImportCommandlet cria/verifica assets Paper2D com filtragem nearest, sem mipmaps e 64 px por tile. O mapa é gerado no primeiro setup. Originais ficam em ArtSource, derivados em ArtRuntime. Os editáveis de integração são produzidos pelo script export_editables.py.
4. **Testes**: verificação nativa de regras, transições, save malformado, arquivos de arte e identidade dos originais. CI sem engine mede apenas essa camada.

## Caminho de escala
- M2: concluir compilação e teste no motor, validar grid, profundidade, colisão, pivôs e posição do personagem em todas as direções. Separar input Enhanced Input/Controller e eventos de interação após validar o protótipo.
- M3: externalizar definições de ferramentas, mapas, cultivos, inventário e animações em Data Assets (IDs estáveis), remover coordenadas e tabelas fixas do adaptador; tornar mapas editáveis em editor, particionar por áreas e reduzir atualizações de tile a dirty regions. Salva-se somente o estado mutável, não toda representação visual.
- M4: componentes e serviços para economia, NPCs, relações, calendário, diálogos e quests; expansão de mapas como níveis/zonas. UMG para inventário e menus; audio cues e animações por ferramenta/direção.
- M5: arte final coerente, testes de editor automatizados, build empacotado, cobertura de migração de save, desempenho e controles.

Não há afirmação de mundo infinito, multiplayer, data assets completos ou arquitetura de produção pronta. A estrutura inicial separa a regra da apresentação para permitir essa evolução sem reescrever o loop.
