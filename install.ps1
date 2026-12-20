# Install the anki-deck skill as a personal Claude Code or Codex skill, plus its Python dependencies.
#
#   powershell -ExecutionPolicy Bypass -File install.ps1             # skill + deps
#   powershell -ExecutionPolicy Bypass -File install.ps1 -SkipDeps   # skill only
#   ... -Target D:\somewhere\skills                                  # custom skills folder
param(
    [string]$Target,
    [switch]$SkipDeps,
    [ValidateSet("anthropic", "codex")]
    [string]$Provider = "anthropic"
)
$ErrorActionPreference = "Stop"

if (-not $Target) {
    if ($Provider -eq "codex") {
        $codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
        $Target = Join-Path $codexHome "skills"
    } else {
        $Target = Join-Path $HOME ".claude/skills"
    }
}
$src = Join-Path $PSScriptRoot "$($Provider.ToLowerInvariant())/skills/anki-deck"
$dest = Join-Path $Target "anki-deck"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Get-ChildItem -Path $src -Recurse -File | ForEach-Object {
    $rel = $_.FullName.Substring($src.Length).TrimStart('\', '/')
    $out = Join-Path $dest $rel
    New-Item -ItemType Directory -Force -Path (Split-Path $out -Parent) | Out-Null
    Copy-Item -Path $_.FullName -Destination $out -Force
}
Write-Host "Installed skill -> $dest"

if ($SkipDeps) { return }

$venv = Join-Path $HOME ".codex/venvs/anki-deck/Scripts/python.exe"
$py = if (Test-Path $venv) { Get-Command $venv } else { Get-Command python -ErrorAction SilentlyContinue }
if (-not $py) { $py = Get-Command python3 -ErrorAction SilentlyContinue }
if (-not $py) {
    Write-Error "Python 3.9+ was not found. Install it, then rerun this script (or run the pip commands in README.md)."
}
Write-Host "Installing Python dependencies with $($py.Source) ..."
& $py.Source -m pip install --upgrade pymupdf chevron frozendict cached-property
if ($LASTEXITCODE) { throw "Failed to install dependencies" }
# genanki's pyyaml dependency often fails to build on new Python versions and isn't needed
# here (build_deck.py stubs it), so install genanki without dependencies.
& $py.Source -m pip install --upgrade --no-deps genanki
if ($LASTEXITCODE) { throw "Failed to install genanki" }
Write-Host "Installed Python dependencies."
