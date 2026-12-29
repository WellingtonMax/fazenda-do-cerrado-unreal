param([Parameter(Mandatory=$true)][string]$EngineRoot,[switch]$Open)
$ErrorActionPreference="Stop"
$Project=(Resolve-Path (Join-Path $PSScriptRoot "../FazendaCerrado.uproject")).Path
. (Join-Path $PSScriptRoot "EngineVersion.ps1")
Assert-CerradoEngineVersion -EngineRoot $EngineRoot -Project $Project
$Build=Join-Path $EngineRoot "Engine/Build/BatchFiles/Build.bat"
$Editor=Join-Path $EngineRoot "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
if (!(Test-Path $Build) -or !(Test-Path $Editor)) { throw "Informe a pasta da instalação UE_5.9." }
& $Build FazendaCerradoEditor Win64 Development "-Project=$Project" -WaitMutex
if ($LASTEXITCODE -ne 0) { throw "Build Unreal falhou: $LASTEXITCODE" }
& $Editor $Project -run=CerradoImport -unattended -nop4 -nosplash -NullRHI -UTF8Output
if ($LASTEXITCODE -ne 0) { throw "Importação falhou: $LASTEXITCODE" }
if ($Open) { Start-Process (Join-Path $EngineRoot "Engine/Binaries/Win64/UnrealEditor.exe") -ArgumentList ('"'+$Project+'"') }
