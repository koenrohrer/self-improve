# Builds one self-contained HTML page from the notes and change log written by
# the self-improve plugin, plus the first lines of each personal skill's SKILL.md.
# It only reads those files and writes a single file:
#   <home>\.claude\self-improve\notes.html, or in the folder CLAUDE_CONFIG_DIR names
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File notes-page.ps1 [-Open] [-Quiet]
# Written for Windows PowerShell 5.1 and PowerShell 7. It never fails the caller.
# The script only collects raw lines; all parsing happens in the page itself.
param([switch]$Open, [switch]$Quiet)

$ErrorActionPreference = 'Stop'

try {
  $homeDir = $env:USERPROFILE
  if (-not $homeDir) { $homeDir = $HOME }
  $claudeDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $homeDir '.claude' }
  $rulesDir = Join-Path $claudeDir 'rules'
  $stateDir = Join-Path $claudeDir 'self-improve'
  $outFile = Join-Path $stateDir 'notes.html'
  $logFile = Join-Path $stateDir 'log.md'

  # The line cap, the mode and the digest switch come from the settings file when it has them.
  $cap = 30
  $mode = 'auto'
  $digest = 'on'
  $settingsFile = Join-Path $stateDir 'settings.md'
  if (Test-Path -LiteralPath $settingsFile -PathType Leaf) {
    foreach ($line in [System.IO.File]::ReadAllLines($settingsFile)) {
      if ($line -match '^\s*-?\s*cap\s*:\s*(\d{1,4})\s*$' -and [int]$Matches[1] -ge 5) { $cap = [int]$Matches[1] }
      if ($line -match '^\s*-?\s*mode\s*:\s*(\S+)') { $mode = $Matches[1] }
      if ($line -match '^\s*-?\s*digest\s*:\s*(\S+)') { $digest = $Matches[1] }
    }
  }

  # The two dates and the workflows seen once, from the state file.
  $cleanupDue = ''
  $digestDue = ''
  $once = @()
  $stateFile = Join-Path $rulesDir 'self-improve-state.md'
  if (Test-Path -LiteralPath $stateFile -PathType Leaf) {
    $inOnce = $false
    foreach ($line in [System.IO.File]::ReadAllLines($stateFile)) {
      if ($line -match '^\s*-?\s*cleanup_due:\s*(\S+)') { $cleanupDue = $Matches[1] }
      elseif ($line -match '^\s*-?\s*digest_due:\s*(\S+)') { $digestDue = $Matches[1] }
      elseif ($line -like '## Done once*') { $inOnce = $true }
      elseif ($line -like '## *') { $inOnce = $false }
      elseif ($inOnce -and $line -like '- *') { $once += $line }
    }
  }
  $template = Join-Path $PSScriptRoot 'notes-page.template.html'

  $files = @()
  foreach ($folder in $rulesDir, (Join-Path $stateDir 'notes')) {      # the second one holds the topics that are not always loaded
    if (-not (Test-Path -LiteralPath $folder -PathType Container)) { continue }
    foreach ($f in (Get-ChildItem -LiteralPath $folder -Filter '*.md' -File | Sort-Object Name)) {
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
  $hereDir = (Get-Location).ProviderPath
  $localFile = Join-Path $hereDir 'CLAUDE.local.md'
  if (Test-Path -LiteralPath $localFile -PathType Leaf) {
    $repo = [pscustomobject]@{ name = 'this-repo'; folder = (Split-Path -Leaf $hereDir); path = $localFile; lines = [System.IO.File]::ReadAllLines($localFile) }
  }

  # Notes kept in other repos: the folders listed in repos.list. The list holds
  # forward slashes, so both spellings of the current folder are compared.
  $repos = @()
  $listFile = Join-Path $stateDir 'repos.list'
  if (Test-Path -LiteralPath $listFile -PathType Leaf) {
    $hereKey = $hereDir.Replace('\', '/').TrimEnd('/')
    foreach ($entry in [System.IO.File]::ReadAllLines($listFile)) {
      try {
        $dir = $entry.Trim().TrimEnd('/', '\')
        if (-not $dir) { continue }
        if ($dir.Replace('\', '/') -ieq $hereKey) { continue }
        $other = Join-Path $dir 'CLAUDE.local.md'
        if (-not (Test-Path -LiteralPath $other -PathType Leaf)) { continue }
        $otherLines = [System.IO.File]::ReadAllLines($other)
        if (-not ($otherLines | Where-Object { $_ -match '^- .*\(.*20\d\d-\d\d.*, (told by user|found by Claude).*\)' })) { continue }
        $repos += [pscustomobject]@{ name = (Split-Path -Leaf $dir); path = $other; lines = $otherLines }
      }
      catch { }
    }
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

  # An id for this build. The stamp file beside the page carries the same id; an open page reads it to learn of a newer build.
  $buildId = [string](Get-Date).Ticks

  $data = [pscustomobject]@{
    build = $buildId
    generated = (Get-Date).ToString('yyyy-MM-dd HH:mm', [System.Globalization.CultureInfo]::InvariantCulture)
    cap = $cap
    files = $files
    repo = $repo
    repos = $repos
    log = $logLines
    logPath = $logFile
    skills = $skills
    mode = $mode
    digest = $digest
    cleanupDue = $cleanupDue
    digestDue = $digestDue
    once = $once
  }
  $json = ConvertTo-Json -InputObject $data -Depth 6 -Compress
  # Keep the JSON inert inside the page's script element (PowerShell 7 does not escape '<').
  $json = $json.Replace('<', '\u003c')

  # Where this script builds the page there is no Git Bash, so no hook rebuilds it: the page must not say so.
  $html = [System.IO.File]::ReadAllText($template) -replace 'After a turn that changed something this page is rebuilt,[^<]*', 'This page is not rebuilt by itself on a computer without Git Bash. To see later changes, ask your agent for your notes page.'
  $html = $html.Replace('__DATA__', $json)
  [System.IO.Directory]::CreateDirectory($stateDir) | Out-Null
  [System.IO.File]::WriteAllText($outFile, $html, (New-Object System.Text.UTF8Encoding($false)))
  try { [System.IO.File]::WriteAllText((Join-Path $stateDir 'notes.stamp.js'), ('window.siStamp&&window.siStamp("' + $buildId + '");'), (New-Object System.Text.UTF8Encoding($false))) } catch { }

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
