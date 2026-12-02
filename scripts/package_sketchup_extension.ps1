[CmdletBinding()]
param(
    [string]$OutputDirectory
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
    $OutputDirectory = Join-Path $repoRoot 'dist'
}
$extensionRoot = Join-Path $repoRoot 'sketchup_extension'
$outputPath = Join-Path $OutputDirectory 'PhuDong-SketchUp-MCP-Bridge-1.6.0.rbz'

$requiredFiles = @(
    @{ Source = (Join-Path $extensionRoot 'su_mcp.rb'); Entry = 'su_mcp.rb' },
    @{ Source = (Join-Path $extensionRoot 'su_mcp\extension.json'); Entry = 'su_mcp/extension.json' },
    @{ Source = (Join-Path $extensionRoot 'su_mcp\su_mcp\main.rb'); Entry = 'su_mcp/su_mcp/main.rb' },
    @{ Source = (Join-Path $extensionRoot 'THIRD_PARTY_NOTICES.md'); Entry = 'THIRD_PARTY_NOTICES.md' }
)

foreach ($file in $requiredFiles) {
    if (-not (Test-Path -LiteralPath $file.Source -PathType Leaf)) {
        throw "Required SketchUp extension file is missing: $($file.Source)"
    }
}

New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
if (Test-Path -LiteralPath $outputPath) {
    Remove-Item -LiteralPath $outputPath -Force
}

$archive = [System.IO.Compression.ZipFile]::Open(
    $outputPath,
    [System.IO.Compression.ZipArchiveMode]::Create
)
try {
    foreach ($file in $requiredFiles) {
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
            $archive,
            $file.Source,
            $file.Entry,
            [System.IO.Compression.CompressionLevel]::Optimal
        ) | Out-Null
    }
}
finally {
    $archive.Dispose()
}

$checkArchive = [System.IO.Compression.ZipFile]::OpenRead($outputPath)
try {
    $actualEntries = @($checkArchive.Entries | ForEach-Object FullName)
    foreach ($file in $requiredFiles) {
        if ($file.Entry -notin $actualEntries) {
            throw "RBZ archive is missing expected entry: $($file.Entry)"
        }
    }
}
finally {
    $checkArchive.Dispose()
}

Write-Output "Created SketchUp install package: $outputPath"
Write-Output "Archive entries: $($requiredFiles.Entry -join ', ')"
