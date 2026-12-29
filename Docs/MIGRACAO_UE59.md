# Migração Unreal Engine 5.5 → 5.9 (29/12/2026)

A versão anterior permanece no commit [5976de9](https://github.com/WellingtonMax/fazenda-do-cerrado-unreal/tree/5976de931d2600b1873c88fb4a5a549590111d64), sem alteração dos assets ou saves. A versão-alvo agora é UE 5.9.x.

## Decisões

- Preservar o núcleo C++ determinístico, Paper2D, fontes Aseprite, PNG/WAV, matriz de pixels e o formato de save. Não converter a arte em 3D nem trocar de framework.
- Atualizar associação do projeto, caminhos de instalação e runner Win64. Os scripts verificam a versão real do motor antes de compilar ou importar.
- Manter os padrões explícitos de compilação V5 inicialmente. Alterar os padrões somente após a primeira compilação UBT, tratando avisos/erros e revisando APIs retiradas; não adotar Latest silenciosamente.
- A UE 5.9 foi publicada em 10/12/2026. A integração de agentes e o alvo Web/Wasm são experimentais; não são requisitos para a build Win64. A prévia HTML existente continua disponível e não finge ser uma exportação Unreal. Avaliar a exportação nativa separadamente após validar o jogo Windows.

## Instalação e validação

1. UE 5.9.x com componentes principais e destino Windows x64.
2. Visual Studio 2026 preferencialmente, ou VS 2022 17.14+, workload Desenvolvimento de jogos com C++, MSVC (14.50 recomendado; mínimo 14.38) e Windows SDK 10.0.26100.0 (mínimo 10.0.22621.0).
3. Em cópia limpa do projeto, executar `Tools/Setup.ps1`: compilar Editor, importar assets, criar mapa e verificar eventuais erros de integração Paper2D.
4. Abrir o mapa Fazenda, validar câmera ortográfica, arte sem interpolação, colisões, ações, sombras, sons, interior, porta, inventário, saves e progressão.
5. Executar `Tools/Package-Windows.ps1 -SmokeTest`, testar a distribuição extraída e publicar o ZIP Win64 somente após a compilação real e o teste.

**Estado:** configuração preparada e testes portáveis executados; ainda falta a instalação UE 5.9/SDK Windows acessível para compilar e testar Unreal. Não há um executável Windows validado.

Referências oficiais:
- [Anúncio UE 5.9](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available)
- [Notas de versão e requisitos de SDK](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- [Paper2D na UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/paper-2d-overview-in-unreal-engine?application_version=5.9)
- [Atualização de projetos](https://dev.epicgames.com/documentation/unreal-engine/updating-projects-to-newer-versions-of-unreal-engine)
