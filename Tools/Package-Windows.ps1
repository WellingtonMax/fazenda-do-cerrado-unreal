[CmdletBinding()]
param(
  [string]$EngineRoot = $env:UE_ENGINE_ROOT,
  [ValidateSet("Development","Shipping")][string]$Configuration = "Development",
  [string]$OutputRoot,
  [switch]$SmokeTest
)
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if (!$EngineRoot) { $EngineRoot = "C:\Program Files\Epic Games\UE_5.9" }
if (!$OutputRoot) { $OutputRoot = Join-Path $Root "Packages" }
$Project = Join-Path $Root "FazendaCerrado.uproject"
. (Join-Path $PSScriptRoot "EngineVersion.ps1")
Assert-CerradoEngineVersion -EngineRoot $EngineRoot -Project $Project
$Uat = Join-Path $EngineRoot "Engine\Build\BatchFiles\RunUAT.bat"
$Build = Join-Path $EngineRoot "Engine\Build\BatchFiles\Build.bat"
$Editor = Join-Path $EngineRoot "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
foreach ($File in @($Project,$Uat,$Build,$Editor)) {
  if (!(Test-Path -LiteralPath $File -PathType Leaf)) { throw "Arquivo obrigatório não encontrado: $File" }
}
$Commit = & git -C $Root rev-parse --short HEAD
if ($LASTEXITCODE -ne 0) { throw "Não foi possível identificar o commit." }
$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$Work = Join-Path $OutputRoot "Win64-$Configuration-$Commit-$Stamp"
$Archive = Join-Path $Work "Game"
New-Item -ItemType Directory -Force -Path $Archive | Out-Null
# First build the editor and generate Paper2D .uassets and the map.
& (Join-Path $PSScriptRoot "Setup.ps1") -EngineRoot $EngineRoot
if (!(Test-Path (Join-Path $Root "Content\Maps\Fazenda.umap"))) {
  throw "Importador terminou sem gerar o mapa Fazenda.umap."
}
& $Uat BuildCookRun "-project=$Project" -noP4 -unattended -utf8output -platform=Win64 "-clientconfig=$Configuration" -build -cook -stage -pak -package -archive "-archivedirectory=$Archive" -prereqs
if ($LASTEXITCODE -ne 0) { throw "RunUAT BuildCookRun falhou: $LASTEXITCODE" }
$Launchers = @(Get-ChildItem -Path $Archive -Filter "FazendaCerrado.exe" -File -Recurse | Where-Object { $_.DirectoryName -notmatch '[\\/]Binaries[\\/]' })
if ($Launchers.Count -ne 1) { throw "Launcher esperado ausente ou ambíguo." }
$Launcher = $Launchers[0]
$PackageRoot = $Launcher.DirectoryName
$Cooked = @(Get-ChildItem -Path $PackageRoot -File -Recurse | Where-Object { $_.Extension -in @(".pak",".ucas") })
if (!$Cooked.Count) { throw "Conteúdo cozido ausente." }
if ($SmokeTest) {
  $Process = Start-Process -FilePath $Launcher.FullName -WorkingDirectory $PackageRoot -ArgumentList "-windowed -ResX=960 -ResY=540 -nosound" -PassThru
  try {
    Start-Sleep -Seconds 12
    if ($Process.HasExited) { throw "O jogo encerrou antes do teste de inicialização: $($Process.ExitCode)" }
  } finally {
    if (!$Process.HasExited) { Stop-Process -Id $Process.Id }
  }
}
$Zip = Join-Path $Work "FazendaCerrado-Win64-$Commit.zip"
# ZIP the whole packaged distribution, not just the root bootstrap .exe.
Compress-Archive -Path (Join-Path $PackageRoot "*") -DestinationPath $Zip -CompressionLevel Optimal
$SHA = (Get-FileHash -Algorithm SHA256 -LiteralPath $Zip).Hash.ToLowerInvariant()
"$SHA  $([IO.Path]::GetFileName($Zip))" | Set-Content -Encoding ascii "$Zip.sha256"
Write-Output "Pacote validado: $Zip"
Write-Output "SHA256: $SHA"
