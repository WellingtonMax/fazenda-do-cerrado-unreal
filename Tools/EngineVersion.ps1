# Validate the installed engine against the project's declared major/minor.
function Assert-CerradoEngineVersion {
    param([string]$EngineRoot, [string]$Project)
    $VersionFile = Join-Path $EngineRoot "Engine/Build/Build.version"
    if (!(Test-Path -LiteralPath $VersionFile -PathType Leaf)) {
        throw "Instalacao Unreal invalida: Build.version nao encontrado em $EngineRoot"
    }
    $Expected = (Get-Content -LiteralPath $Project -Raw | ConvertFrom-Json).EngineAssociation
    $Version = Get-Content -LiteralPath $VersionFile -Raw | ConvertFrom-Json
    $Actual = "$($Version.MajorVersion).$($Version.MinorVersion)"
    if ($Actual -ne $Expected) {
        throw "Engine $Actual encontrada. Este projeto requer Unreal $Expected.x."
    }
    Write-Host "Unreal $Actual.$($Version.PatchVersion) conferido."
}
