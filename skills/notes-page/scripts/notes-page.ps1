# Builds one self-contained HTML page from the notes and change log written by
# the self-improve plugin, plus the first lines of each personal skill's SKILL.md.
# It only reads those files and writes a single file:
#   <home>\.claude\self-improve\notes.html
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File notes-page.ps1 [-Open] [-Quiet]
# Written for Windows PowerShell 5.1 and PowerShell 7. It never fails the caller.
# The script only collects raw lines; all parsing happens in the page itself.
param([switch]$Open, [switch]$Quiet)

$ErrorActionPreference = 'Stop'

try {
  $homeDir = $env:USERPROFILE
  if (-not $homeDir) { $homeDir = $HOME }
  $claudeDir = Join-Path $homeDir '.claude'
  $rulesDir = Join-Path $claudeDir 'rules'
  $stateDir = Join-Path $claudeDir 'self-improve'
  $outFile = Join-Path $stateDir 'notes.html'
  $logFile = Join-Path $stateDir 'log.md'

  # The line cap comes from the settings file when it has one; otherwise 30.
  $cap = 30
  $settingsFile = Join-Path $stateDir 'settings.md'
  if (Test-Path -LiteralPath $settingsFile -PathType Leaf) {
    foreach ($line in [System.IO.File]::ReadAllLines($settingsFile)) {
      if ($line -match '^\s*cap\s*:\s*(\d{1,4})\s*$' -and [int]$Matches[1] -ge 5) { $cap = [int]$Matches[1] }
    }
  }
  $template = Join-Path $PSScriptRoot 'notes-page.template.html'

  $files = @()
  if (Test-Path -LiteralPath $rulesDir -PathType Container) {
    foreach ($f in (Get-ChildItem -LiteralPath $rulesDir -Filter '*.md' -File | Sort-Object Name)) {
      try {
        $lines = [System.IO.File]::ReadAllLines($f.FullName)
        if ($lines.Length -eq 0) { continue }
        if ($lines[0] -notmatch 'managed by self-improve') { continue }
        $files += [pscustomobject]@{ name = $f.BaseName; path = $f.FullName; lines = $lines }
      }
      catch { }
    }
  }

  $repo = $null
  $localFile = Join-Path (Get-Location).ProviderPath 'CLAUDE.local.md'
  if (Test-Path -LiteralPath $localFile -PathType Leaf) {
    $repo = [pscustomobject]@{ name = 'this-repo'; path = $localFile; lines = [System.IO.File]::ReadAllLines($localFile) }
  }

  # Personal skills: each folder directly under <home>\.claude\skills that has a SKILL.md.
  # A folder with a .claude-plugin folder inside is a plugin, not a personal skill.
  $skills = @()
  $skillsDir = Join-Path $claudeDir 'skills'
  if (Test-Path -LiteralPath $skillsDir -PathType Container) {
    foreach ($d in (Get-ChildItem -LiteralPath $skillsDir -Directory | Sort-Object Name)) {
      try {
        $skillFile = Join-Path $d.FullName 'SKILL.md'
        if (-not (Test-Path -LiteralPath $skillFile -PathType Leaf)) { continue }
        if (Test-Path -LiteralPath (Join-Path $d.FullName '.claude-plugin') -PathType Container) { continue }
        $head = [System.IO.File]::ReadAllLines($skillFile)
        if ($head.Length -gt 25) { $head = $head[0..24] }
        $skills += [pscustomobject]@{ name = $d.Name; path = $skillFile; lines = $head }
      }
      catch { }
    }
  }

  $logLines = @()
  if (Test-Path -LiteralPath $logFile -PathType Leaf) { $logLines = [System.IO.File]::ReadAllLines($logFile) }

  $data = [pscustomobject]@{
    generated = (Get-Date).ToString('yyyy-MM-dd HH:mm', [System.Globalization.CultureInfo]::InvariantCulture)
    cap = $cap
    files = $files
    repo = $repo
    log = $logLines
    logPath = $logFile
    skills = $skills
  }
  $json = ConvertTo-Json -InputObject $data -Depth 6 -Compress
  # Keep the JSON inert inside the page's script element (PowerShell 7 does not escape '<').
  $json = $json.Replace('<', '\u003c')

  $html = [System.IO.File]::ReadAllText($template).Replace('__DATA__', $json)
  [System.IO.Directory]::CreateDirectory($stateDir) | Out-Null
  [System.IO.File]::WriteAllText($outFile, $html, (New-Object System.Text.UTF8Encoding($false)))

  if (-not $Quiet) { Write-Output "Notes page: $outFile" }
  if ($Open) {
    try { Start-Process -FilePath $outFile }
    catch { if (-not $Quiet) { Write-Output ("Could not open it: " + $_.Exception.Message) } }
  }
}
catch {
  if (-not $Quiet) { Write-Output ("Notes page could not be built: " + $_.Exception.Message) }
}
exit 0
