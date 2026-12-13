# SPDX-License-Identifier: Apache-2.0
# Portable testing-release installer. Default is read-only; never formats userdata or installs the OTA.
param(
    [Parameter(Mandatory=$true)][string]$Serial,
    [ValidateSet('gms','vanilla')][string]$Flavour='gms',
    [string]$FastbootPath='fastboot.exe',
    [string]$ManifestPath='MANIFEST.json',
    [switch]$FlashRecovery
)
$ErrorActionPreference='Stop'
if ($Serial -notmatch '^[A-Za-z0-9._:-]+$') { throw 'Invalid target serial' }
$manifestPathRelease=if ([IO.Path]::IsPathRooted($ManifestPath)) { $ManifestPath }
    else { Join-Path $PSScriptRoot $ManifestPath }
$manifestRelease = Get-Content -LiteralPath $manifestPathRelease -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
if ($null -eq $manifestRelease) { throw 'Invalid manifest' }
$rolesRelease=@('boot','dtbo','vendor_boot','recovery','vbmeta','vbmeta_system')
if ($null -ne $manifestRelease.PSObject.Properties['variants']) {
    if ($null -eq $manifestRelease.variants -or $null -eq $manifestRelease.variants.PSObject.Properties[$Flavour]) {
        throw 'Missing matching candidate'
    }
    $candidateRelease=$manifestRelease.variants.$Flavour
    if ($null -eq $candidateRelease -or $candidateRelease.flavour -cne $Flavour) {
        throw 'Missing matching candidate'
    }
    if ($null -ne $manifestRelease.PSObject.Properties['batch'] -and $null -ne $candidateRelease.PSObject.Properties['batch'] -and
        $manifestRelease.batch -cne $candidateRelease.batch) {
        throw 'Manifest batch mismatch'
    }
    $filesRelease=@($candidateRelease.files)
    $otaRowsRelease=@($filesRelease | Where-Object { $_.role -ceq 'full-ota' })
    if ($filesRelease.Count -ne 7 -or $otaRowsRelease.Count -ne 1 -or [string]::IsNullOrWhiteSpace($otaRowsRelease[0].file)) {
        throw 'Missing or invalid full OTA'
    }
    $otaFileRelease=[string]$otaRowsRelease[0].file
    foreach ($roleRelease in $rolesRelease) {
        $rowsRelease=@($filesRelease | Where-Object { $_.role -ceq $roleRelease })
        if ($rowsRelease.Count -ne 1 -or $rowsRelease[0].file -cne "$Flavour/$roleRelease.img") {
            throw "Invalid image role: $roleRelease"
        }
    }
    $assetRowsRelease=@($filesRelease | ForEach-Object {
        if ($null -ne $_.PSObject.Properties['flavour'] -and $_.flavour -cne $Flavour) {
            throw 'Cross-flavour asset mismatch'
        }
        [pscustomobject]@{
            path=[string]$_.file
            bytes=$_.bytes
            sha256=$_.sha256
        }
    })
} else {
    $candidatesRelease = @($manifestRelease.candidates | Where-Object { $_.flavour -ceq $Flavour })
    if ($candidatesRelease.Count -ne 1) { throw 'Missing matching candidate' }
    $candidateRelease=$candidatesRelease[0]
    if ([string]::IsNullOrWhiteSpace($candidateRelease.file)) { throw 'Missing or invalid full OTA' }
    $otaFileRelease=[string]$candidateRelease.file
    $assetRowsRelease=if ($null -ne $candidateRelease.PSObject.Properties['assets'] -and $null -ne $candidateRelease.assets) {
        @($candidateRelease.assets)
    } else {
        @($manifestRelease.assets | Where-Object { $_.flavour -ceq $Flavour })
    }
    foreach ($legacyAssetRelease in $assetRowsRelease) {
        if ($null -ne $legacyAssetRelease.PSObject.Properties['flavour'] -and $legacyAssetRelease.flavour -cne $Flavour) {
            throw 'Cross-flavour asset mismatch'
        }
    }
}
if ($otaFileRelease -cnotmatch ('^(?:' + [regex]::Escape($Flavour) + '/)?[A-Za-z0-9._-]+\.zip$') -or
    $otaFileRelease.Contains('..') -or [IO.Path]::IsPathRooted($otaFileRelease)) {
    throw 'Invalid full OTA path'
}
$assetNamesRelease=@($assetRowsRelease | ForEach-Object { [string]$_.path } | Sort-Object)
$expectedNamesRelease=@($otaFileRelease) + @($rolesRelease | ForEach-Object { "$Flavour/$_.img" })
if ($assetRowsRelease.Count -ne 7 -or ($assetNamesRelease -join '|') -cne (($expectedNamesRelease | Sort-Object) -join '|')) {
    throw 'Unexpected or incomplete asset set'
}
foreach ($assetRelease in $assetRowsRelease) {
    $relPathRelease=[string]$assetRelease.path
    if ([string]::IsNullOrWhiteSpace($relPathRelease) -or $relPathRelease.Contains('\') -or $relPathRelease.Contains('..') -or
        $relPathRelease.Contains(':') -or [IO.Path]::IsPathRooted($relPathRelease)) {
        throw "Invalid asset path: $relPathRelease"
    }
    if (-not ($assetRelease.bytes -is [int] -or $assetRelease.bytes -is [long]) -or [int64]$assetRelease.bytes -le 0) {
        throw "Invalid asset size: $relPathRelease"
    }
    if ($null -eq $assetRelease.sha256 -or ([string]$assetRelease.sha256) -cnotmatch '^[0-9a-f]{64}$') {
        throw "Invalid asset sha256: $relPathRelease"
    }
    $pathRelease=Join-Path $PSScriptRoot $relPathRelease
    if (-not (Test-Path -LiteralPath $pathRelease -PathType Leaf)) {
        throw "Missing required asset: $relPathRelease"
    }
    if ([int64](Get-Item -LiteralPath $pathRelease).Length -ne [int64]$assetRelease.bytes -or
        (Get-FileHash -LiteralPath $pathRelease -Algorithm SHA256).Hash.ToLowerInvariant() -cne [string]$assetRelease.sha256) {
        throw "Asset size/hash mismatch: $relPathRelease"
    }
}
function Invoke-ReleaseFastboot([string[]]$Arguments) {
    $argumentsRelease=@('-s',$Serial)+$Arguments
    foreach ($argumentRelease in $argumentsRelease) {
        if ($argumentRelease -match '["\r\n]' -or $argumentRelease.EndsWith('\')) { throw 'Unexpected process argument' }
    }
    $infoRelease=New-Object System.Diagnostics.ProcessStartInfo
    $infoRelease.FileName=$FastbootPath
    $infoRelease.Arguments=(($argumentsRelease | ForEach-Object { '"'+$_+'"' }) -join ' ')
    $infoRelease.UseShellExecute=$false
    $infoRelease.CreateNoWindow=$true
    $infoRelease.RedirectStandardOutput=$true
    $infoRelease.RedirectStandardError=$true
    $processRelease=[Diagnostics.Process]::Start($infoRelease)
    try {
        $stdoutRelease=$processRelease.StandardOutput.ReadToEndAsync()
        $stderrRelease=$processRelease.StandardError.ReadToEndAsync()
        if (-not $processRelease.WaitForExit(60000)) {
            $processRelease.Kill()
            throw 'Fastboot timed out. Preserve the current phone mode and stop further writes.'
        }
        if (-not [Threading.Tasks.Task]::WaitAll([Threading.Tasks.Task[]]@($stdoutRelease,$stderrRelease),5000)) {
            throw 'Fastboot output timed out. Stop further writes.'
        }
        $outputRelease=$stdoutRelease.Result+"`n"+$stderrRelease.Result
        if ($processRelease.ExitCode -ne 0) { throw "Fastboot failed: $($Arguments -join ' ')`n$outputRelease" }
        return $outputRelease
    } finally {
        $processRelease.Dispose()
    }
}
function Read-ReleaseVariable([string]$Name) {
    $outputRelease=Invoke-ReleaseFastboot @('getvar',$Name)
    $matchRelease=[regex]::Match($outputRelease,'(?m)^(?:\(bootloader\)[ \t]*)?' + [regex]::Escape($Name) + ':[ \t]*(\S+)')
    if (-not $matchRelease.Success) { throw "Cannot parse Fastboot variable: $Name" }
    return $matchRelease.Groups[1].Value
}
function Assert-ReleaseTarget([string]$ExpectedSlot) {
    if ((Read-ReleaseVariable 'product') -cne 'diting' -or
        (Read-ReleaseVariable 'unlocked') -cne 'yes' -or
        (Read-ReleaseVariable 'is-userspace') -cne 'no' -or
        (Read-ReleaseVariable 'current-slot') -cne $ExpectedSlot) {
        throw 'Target, unlock, mode or slot changed; stop before further writes'
    }
}
$slotRelease=Read-ReleaseVariable 'current-slot'
if ($slotRelease -cnotmatch '^[ab]$') { throw 'Unknown current A/B slot' }
Assert-ReleaseTarget $slotRelease
$imagesRelease=@()
foreach ($nameRelease in $rolesRelease) {
    $partitionRelease=$nameRelease + '_' + $slotRelease
    $sizeRelease=Read-ReleaseVariable ('partition-size:'+$partitionRelease)
    $rowRelease=@($assetRowsRelease | Where-Object { $_.path -ceq "$Flavour/$nameRelease.img" })
    if ($rowRelease.Count -ne 1 -or $sizeRelease -notmatch '^0x[0-9a-fA-F]+$' -or
        [int64]$rowRelease[0].bytes -gt [Convert]::ToInt64($sizeRelease.Substring(2),16) -or
        (Read-ReleaseVariable ('partition-type:'+$partitionRelease)) -cne 'raw') {
        throw "Unexpected partition layout or oversized image: $partitionRelease"
    }
    $imagesRelease += [pscustomobject]@{partition=$partitionRelease;asset=$rowRelease[0]}
}
if (-not $FlashRecovery) {
    Write-Output "Verified $Flavour assets and unlocked diting current slot $slotRelease. No flash, erase or reboot performed."
    exit 0
}
foreach ($imageRelease in $imagesRelease) {
    Assert-ReleaseTarget $slotRelease
    $imagePathRelease=Join-Path $PSScriptRoot $imageRelease.asset.path
    if ((Get-FileHash -LiteralPath $imagePathRelease -Algorithm SHA256).Hash.ToLowerInvariant() -cne [string]$imageRelease.asset.sha256) { throw 'Image changed after verification' }
    Write-Output (Invoke-ReleaseFastboot @('flash',$imageRelease.partition,$imagePathRelease))
}
Assert-ReleaseTarget $slotRelease
Write-Output (Invoke-ReleaseFastboot @('reboot','recovery'))
Write-Output 'Wait for AviumUI Recovery. Follow INSTALL.md to clean install the matching full OTA before booting system.'
Write-Output 'Userdata has NOT been formatted and the OTA has NOT been installed. Do not relock the bootloader.'
