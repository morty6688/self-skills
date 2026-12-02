[CmdletBinding()]
param(
    [ValidateSet('Status', 'Apply', 'Restore')]
    [string]$Action = 'Status',
    [string]$InstallDir = (Join-Path ${env:ProgramFiles(x86)} 'NeatReader'),
    [string]$Python = 'python'
)

$ErrorActionPreference = 'Stop'
$installRoot = (Get-Item -LiteralPath $InstallDir).FullName
$resourcesDir = Join-Path $installRoot 'resources'
$archive = Join-Path $resourcesDir 'app.asar'
$archiveScript = Join-Path $PSScriptRoot 'theme-archive.py'

function Invoke-ThemeArchive {
    param([string[]]$Arguments)
    $result = & $Python $archiveScript @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw 'The theme archive command failed. See the preceding error for details.'
    }
    $result | ConvertFrom-Json
}

$current = Invoke-ThemeArchive -Arguments @('status', $archive)
$target = if ($Action -eq 'Apply') { 'enhanced' } else { 'original' }
if ($Action -eq 'Status' -or $current.state -eq $target) {
    [pscustomobject]@{ State = $current.state; Archive = $archive; SHA256 = $current.sha256 }
    return
}
if ($current.state -eq 'unsupported') {
    throw "Unsupported Neat Reader resource archive. SHA-256: $($current.sha256)"
}

$executable = Join-Path $installRoot 'NeatReader.exe'
$running = Get-Process -Name NeatReader -ErrorAction SilentlyContinue | Where-Object Path -eq $executable
if ($running) {
    throw 'Close Neat Reader before replacing its resource archive.'
}

$operationId = [Guid]::NewGuid().ToString('N')
$stagedArchive = Join-Path $resourcesDir "app.asar.neat-reader-enhancement.$operationId.tmp"
$backup = Join-Path $resourcesDir "app.asar.neat-reader-enhancement.$($current.state).$operationId.bak"
try {
    $prepared = Invoke-ThemeArchive -Arguments @('stage', $archive, $stagedArchive, '--target', $target)
    $running = Get-Process -Name NeatReader -ErrorAction SilentlyContinue | Where-Object Path -eq $executable
    if ($running) {
        throw 'Neat Reader opened during preparation. Close it and retry.'
    }
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $current.sha256 -or
        $prepared.source_sha256 -ne $current.sha256 -or
        (Get-FileHash -LiteralPath $stagedArchive -Algorithm SHA256).Hash -ne $prepared.sha256) {
        throw 'The source or staged archive changed during preparation. The installed archive was not replaced.'
    }

    [System.IO.File]::Replace($stagedArchive, $archive, $backup)
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $prepared.sha256 -or
        (Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash -ne $current.sha256) {
        throw "Could not verify the installed archive and its backup after replacement. Backup path: $backup"
    }
    [pscustomobject]@{ State = $target; Archive = $archive; SHA256 = $prepared.sha256; Backup = $backup }
} finally {
    if (Test-Path -LiteralPath $stagedArchive) {
        Remove-Item -LiteralPath $stagedArchive
    }
}
