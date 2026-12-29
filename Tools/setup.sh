#!/usr/bin/env bash
set -euo pipefail
engine=${1:?Informe a pasta de instalação do Unreal Engine 5.9}
root="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$root/Tools/check_engine_version.py" "$engine" "$root/FazendaCerrado.uproject"
"$engine/Engine/Build/BatchFiles/Linux/Build.sh" FazendaCerradoEditor Linux Development "-Project=$root/FazendaCerrado.uproject" -WaitMutex
"$engine/Engine/Binaries/Linux/UnrealEditor-Cmd" "$root/FazendaCerrado.uproject" -run=CerradoImport -unattended -nop4 -nosplash -NullRHI -UTF8Output
