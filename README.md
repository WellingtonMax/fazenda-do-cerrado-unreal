# Fazenda do Cerrado · Unreal Engine

Protótipo de produção 2D top-down de uma fazenda brasileira, em **Unreal Engine 5.9, C++ e Paper2D**. Projeto independente da versão Godot e de Roça de Dentro. A direção artística é rural brasileira/neocolonial, com sprites de pixel art editáveis no Aseprite.

![Prévia de composição com os assets reais (não é captura do Unreal)](Docs/Previa_integracao.png)

A migração para 5.9 preserva a base 5.5 no [commit anterior](https://github.com/WellingtonMax/fazenda-do-cerrado-unreal/tree/5976de931d2600b1873c88fb4a5a549590111d64). Veja [o plano de migração](Docs/MIGRACAO_UE59.md). A configuração foi atualizada; ainda não foi compilada no motor.

## Testar agora no navegador

**[Baixar protótipo HTML autocontido](https://github.com/WellingtonMax/fazenda-do-cerrado-unreal/releases/download/teste-atual/Fazenda_do_Cerrado_Teste.html)**. Se baixou o ZIP do código-fonte, extraia e abra `Fazenda_do_Cerrado_Teste.html`, na raiz ao lado de `FazendaCerrado.uproject`. Funciona offline; não é o executável Unreal.

## Abrir no Windows

Pré-requisitos: Unreal Engine 5.9.x instalado, Visual Studio 2026 (recomendado pela Epic) ou Visual Studio 2022 17.14+, com desenvolvimento de jogos em C++, MSVC e Windows SDK 10.0.22621.0 ou superior (preferencialmente 10.0.26100.0). Não há dependência de marketplace ou plugin pago.

1. Clone o repositório com Git (recomendado; obrigatório para empacotar o executável). O ZIP de código-fonte serve para a prévia HTML e preparação do editor.
2. No PowerShell, na raiz, execute (ajuste a localização do motor):
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\Tools\Setup.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.9" -Open
   ```
3. O script compila o alvo Editor, executa a importação Paper2D de 99 entradas e gera `/Game/Maps/Fazenda`. Depois abre o editor. Pressione Play no mapa Fazenda.
4. Para recompilar/reimportar, repita o script. No Linux com a engine compilada, use `bash Tools/setup.sh /caminho/UnrealEngine`.

**Estado de validação:** lógica C++ e arquivos de arte testados; o SDK do Unreal não estava disponível no ambiente de desenvolvimento. A primeira compilação UBT, importação de .uasset/.umap e execução com teclado/visual no editor ainda precisam ser confirmadas. A prévia acima é composição estática, não captura do motor. O repositório não contém binário executável.

## Jogabilidade implementada no código

| Controle | Ação |
| --- | --- |
| WASD / setas | Mover em oito direções, com colisões |
| 1 / 2 / 3 / 4 / 5 / 6 | Enxada / machado / picareta / foice / regador / sementes |
| Espaço ou clique esquerdo | Usar item na célula em frente |
| E | Entrar/sair da casa, dormir perto da cama |
| N | Avançar um dia (atalho de teste) |
| V / B | Vender colheita / comprar semente |
| F5 / F9 | Salvar / carregar |

O mapa exterior tem 36 × 34 células de 64 px, com um terreno quadrado de 23 × 23 (529 células cultiváveis, 8,14 vezes as 65 anteriores). A casa tem interior de 12 × 8 células, mobília e porta em quatro estados. A enxada pode ser aplicada repetidamente no solo sem plantas, inclusive já cavado e molhado; as culturas plantadas são protegidas; sementes são consumidas; plantas precisam de dois dias regados; a foice colhe ou remove mato; a picareta remove pedras. Árvores vivas não podem ser cortadas, mantêm colisão e não fornecem madeira; o machado permanece no inventário, sem função de corte. A aquisição de madeira por troca ainda será implementada. Cada dia dura 20 minutos de jogo real. O inventário e o progresso são persistidos, sem repetir golpes ao carregar. Partidas V1 são migradas para a área ampliada, preservando inventário, culturas e recursos removidos; os três tiles cultiváveis da antiga borda norte, se utilizados, são transferidos para a borda sul.

## Arquitetura e arte

- `Source/FazendaCerrado/Core`: simulação determinística e serialização em C++ puro.
- `Source/FazendaCerrado/Private`: adaptação de input/tempo, renderização Paper2D, persistência Unreal e HUD em unidades separadas.
- `Source/FazendaCerradoEditor`: commandlet de importação reproduzível.
- `ArtSource`: originais e fontes Aseprite, matrizes dos pixels e estudos; personagem V03, solo V06 e casa V03 preservados.
- `ArtRuntime`: PNG RGBA e WAV originais; manifesto de dimensões, pivôs e hashes.
- `Tools` e `Tests`: scripts de importação, geração determinística, prévia e verificação.

A caminhada de quatro quadros por direção, as poses de ferramentas não cobertas pelo piloto sudeste da enxada, interior, efeitos sonoros, sombra e porta são **candidatos de integração**, sujeitos à revisão artística. As 22 poses sudeste foram preservadas; não se afirma que todas as ferramentas têm coreografia final.

## Verificar a base sem Unreal

Com C++17, Python 3 e Pillow:
```bash
python -m pip install -r requirements.txt
bash Tools/verify.sh
```

Veja [arquitetura e próximos marcos](Docs/ARQUITETURA.md) e [roteiro de testes](Docs/QA.md). Não publique ou reutilize a arte fora do projeto sem autorização do autor.

## Prévia HTML independente

Uma versão de teste baseada em Canvas e JavaScript espelha a lógica C++ e usa os mesmos arquivos de arte e áudio. Não é uma exportação Unreal e não substitui o teste do motor. O HTML autocontido já está na raiz do repositório. Após alterações nos recursos web ou assets, regenere com `python Tools/build_web.py`, inclua o HTML no commit (o CI verifica a sincronização) e abra o arquivo Fazenda_do_Cerrado_Teste.html no navegador. Há controles de teclado e toque. Rodar `node Tests/web_model_test.js` e `node Tests/web_runtime_test.js` depois de gerar o HTML verifica regras e integração sem navegador; `python Tests/web_smoke.py` é o teste real com Playwright, que exige Chromium instalado.

### Build distribuível (.exe Win64)

Em um Windows com Unreal Engine 5.9, Visual Studio C++/Windows SDK e Git, partindo de um clone do repositório (não do ZIP de código-fonte):
```powershell
powershell -ExecutionPolicy Bypass -File .\Tools\Package-Windows.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.9" -SmokeTest
```
O script compila o editor, importa os assets e mapa, executa o BuildCookRun e cria um ZIP da distribuição em `Packages` com SHA-256. Extraia todo o ZIP e execute `FazendaCerrado.exe`; não copie só o .exe. **Nenhum build Win64 foi validado ainda.** O teste opcional verifica que o processo permanece aberto por 12 s; não substitui QA jogável.

O workflow Unreal Engine Windows package fica pronto para um runner Windows com rótulo `unreal-5.9` e `UE_ENGINE_ROOT`, após ativar explicitamente a variável de repositório `UE_WINDOWS_RUNNER_READY=true`. A prévia web é reconstruída a cada atualização testada da main e publicada em [Prévia HTML atual](https://github.com/WellingtonMax/fazenda-do-cerrado-unreal/releases/tag/teste-atual) quando o workflow concluir. O espelhamento de mudanças exclusivamente Unreal para o HTML permanece manual.

## Design e referência de mecânicas

- [Documento de referência de Stardew Valley e especificação original do Cerrado](Docs/Referencia_Mecanicas_Stardew_Valley.md): sequência de ações, agricultura, calendário, economia, relações, progressão e roteiro de produção.
