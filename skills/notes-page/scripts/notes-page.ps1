# Builds one self-contained HTML page from the notes and change log written by
# the self-improve plugin. It only reads those files and writes a single file:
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
  $template = Join-Path $PSScriptRoot 'notes-page.template.html'

  $files = @()
  if (Test-Path $rulesDir) {
    foreach ($f in (Get-ChildItem -Path $rulesDir -Filter '*.md' | Sort-Object Name)) {
      $lines = [System.IO.File]::ReadAllLines($f.FullName)
      if ($lines.Length -eq 0) { continue }
      if ($lines[0] -notmatch 'managed by self-improve') { continue }
      $files += [pscustomobject]@{ name = $f.BaseName; path = $f.FullName; lines = $lines }
    }
  }

  $repo = $null
  $localFile = Join-Path (Get-Location).Path 'CLAUDE.local.md'
  if (Test-Path $localFile) {
    $repo = [pscustomobject]@{ name = 'this-repo'; path = $localFile; lines = [System.IO.File]::ReadAllLines($localFile) }
  }

  $logLines = @()
  if (Test-Path $logFile) { $logLines = [System.IO.File]::ReadAllLines($logFile) }

  $data = [pscustomobject]@{
    generated = (Get-Date).ToString('yyyy-MM-dd HH:mm')
    cap = 30
    files = $files
    repo = $repo
    log = $logLines
    logPath = $logFile
  }
  $json = ConvertTo-Json -InputObject $data -Depth 6 -Compress
  $json = $json.Replace('</', '<\/')

  $html = [System.IO.File]::ReadAllText($template).Replace('__DATA__', $json)
  [System.IO.Directory]::CreateDirectory($stateDir) | Out-Null
  [System.IO.File]::WriteAllText($outFile, $html, (New-Object System.Text.UTF8Encoding($false)))

  if ($Open) { Start-Process $outFile }
  if (-not $Quiet) { Write-Output "Notes page: $outFile" }
}
catch {
  if (-not $Quiet) { Write-Output ("Notes page could not be built: " + $_.Exception.Message) }
}
exit 0
