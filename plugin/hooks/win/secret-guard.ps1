# self-improve secret guard on Windows without Git Bash: ../secret-guard.sh for PowerShell. hooks.json starts it where Claude Code runs hooks in PowerShell.
# It reads the hook's JSON from stdin and refuses, by printing a decision, a call that would write something like a secret into the notes, the
# personal skills, the plugin's own folder, CLAUDE.local.md or Claude Code's own memory. It never prints the secret and always exits 0.
# Stricter than the bash script in two things: every kind of blank counts as one, and a text whose check fails is refused, as one that takes too long is.
# In ask mode it also refuses a call that would lose a line the user told, without their answer: own.ps1.
#   secret-guard.ps1 --self-test     the cases of the bash script's own self-test
#   secret-guard.ps1 --<app>         the hook of another app, which has a file in apps/
param([string]$Mode)
function Read-Input { return (New-Object IO.StreamReader([Console]::OpenStandardInput(), (New-Object Text.UTF8Encoding($false)))).ReadToEnd() }      # as bytes: the console's own encoding is an old code page on most machines
$App = if ($Mode -cmatch '\A--[a-z]+\z') { $Mode.Substring(2) }
if ($App) { $json = Read-Input; if (-not $env:CLAUDE_CONFIG_DIR -and $json -notmatch '\.claude|CLAUDE\.local|CLAUDE~\d') { exit 0 } }      # it asks at every edit and command: out before the rules are loaded. CLAUDE~1: the short name Windows gives .claude; the app's file writes it out
. "$PSScriptRoot/find-secret.ps1"

$E = '[^A-Za-z0-9]{1,4}'; $END = '([^A-Za-z0-9.-]|\z)'
# The folder Claude Code uses, as a pattern: .claude, or the one CLAUDE_CONFIG_DIR names, by its last name (behind a link by both), as in ../secret-guard.sh. $CIn: with nothing behind it, asked more strictly
$C = '\.claude'; $CIn = $C; $CWord = $C      # $CWord: the whole name, for "work" is not named by \workspace
if ($env:CLAUDE_CONFIG_DIR) {
  $n = @($env:CLAUDE_CONFIG_DIR); $c1 = $n[0]; if ($c1 -notmatch '\A([/\\]|[a-z]:)' -and $env:CLAUDE_PROJECT_DIR) { $c1 = "$env:CLAUDE_PROJECT_DIR/$c1" }
  try { $i = Get-Item -LiteralPath $c1 -Force -ErrorAction Stop; $n += $i.Name; if ($i.LinkType) { $n += @($i.Target) } } catch { }
  $n = @($n | ForEach-Object { ([string]$_).Replace('\', '/').TrimEnd('/') -creplace '\A.*/', '' } | Where-Object { $_ -notmatch '\A[.]{0,2}\z' } | ForEach-Object {
    if ($_ -cmatch '[A-Za-z0-9]') { $_ -creplace '[^A-Za-z0-9]+', '[^A-Za-z0-9]+' } else { ($_ -creplace '[^ -~]+', 'X' -creplace '[^X]', 'P').Replace('P', $(if ($_ -match '[^!-~]') { '[^A-Za-z0-9]+' } else { '[^A-Za-z0-9 \t\r\n]' })).Replace('X', '[^ -~\t\r\n]+') } } | Select-Object -Unique)      # the second for a name without one plain letter or digit
  $n = if ($n.Count) { $n -join '|' } else { 'CLAUDE_CONFIG_DIR' }
  $C = "(\.claude|CLAUDE_CONFIG_DIR[}]?|(\A|[^A-Za-z0-9_.-])($n))"; $CIn = "(\.claude|CLAUDE_CONFIG_DIR[}]?|([/\\]|(cd|pushd|Set-Location)$E)($n))"; $CWord = "\.claude|CLAUDE_CONFIG_DIR|(\A|[^A-Za-z0-9_.-])($n)[.]*([^A-Za-z0-9_.-]|\z)"
}
$RScope = Rx "$C$E(rules|skills|self-improve)$END|CLAUDE\.local\.md|$C${E}projects$E[^/\\ \t\n\r\f\v]+${E}memory$END" -i
$RVarScope = Rx "\$[{]?[A-Za-z_][A-Za-z0-9_:]*[}]?$E(rules|skills|self-improve)$END" -i      # "$d\rules\x.md", where $d may hold the .claude folder
$RDotClaude = Rx $CWord -i
# The folder itself, and behind it a path that begins inside: "cd ~\.claude; ... > rules\x.md". The folder the command runs in counts too.
# The folder CLAUDE_CONFIG_DIR names, with a quote right in front of its name: ~\'work', ~\"work"\projects. What follows the closing quote counts as well: ~\'work'\x.json is not the folder
$QuoteIn = "\\?[`"']"; $CQuote = if ($env:CLAUDE_CONFIG_DIR) { "|(/|[A-Za-z0-9_.~}`"']\\\\)$QuoteIn($n)($QuoteIn)?([/\\]+($QuoteIn)?projects([/\\]+[^/\\ \t\n\r\f\v]+)?)?[/\\]*($QuoteIn)?(\\[nrt]|[^A-Za-z0-9_./\\`"'-]|\z)" }
$RInFolder = Rx ($CIn + '([/\\]+projects([/\\]+[^/\\ \t\n\r\f\v]+)?)?[/\\]*(\\[nrt"]|[^A-Za-z0-9_./\\-]|\z)' + $CQuote) -i
$RShortPath = Rx "(^|[^A-Za-z0-9_./\\`$}-])([.][/\\]+)*(rules|skills|self-improve|(-|[A-Za-z]--)[A-Za-z0-9._-]*[/\\]+memory|memory)$END" -i
# Into the folder of the projects: behind it every ...\memory counts, however the project's own folder is written (a star, a variable, in quotes). A quote can end or begin in front of it: '/home/kr/.claude'/projects.
$RInProjects = Rx "($C[/\\`"']+|(^|[^A-Za-z0-9_./\\`$}-])([.][/\\]+)*)projects$END" -i; $RMemoryPath = Rx "[/\\]memory$END" -i
function Test-Scope([string]$t) {      # does a command, or the whole input, name one of the plugin's folders
  try {
    if ($RScope.IsMatch($t)) { return $true }
    if (-not $RDotClaude.IsMatch($t)) { return $false }
    if ($RVarScope.IsMatch($t)) { return $true }
    $x = $RInFolder.Match($t)
    if (-not $x.Success) { return $false }
    if ($RShortPath.IsMatch($t.Substring($x.Index + $x.Length))) { return $true }
    $y = $RInProjects.Match($t, $x.Index)
    return $y.Success -and $RMemoryPath.IsMatch($t.Substring($y.Index + $y.Length))
  } catch { return $true }      # took too long: then the text is checked
}
# The input as a row of JSON strings: a name we look for with its value, or any other string.
$RString = New-Object Text.RegularExpressions.Regex('"(tool_name|file_path|notebook_path|cwd|command|content|new_string|new_source)"[ \t\r\n]*:[ \t\r\n]*"((?>[^"\\]+|\\.)*)"|"(?>[^"\\]+|\\.)*"', 'Singleline')

function Get-Refusal([string]$json) {      # the reason to refuse the call, or ''
  if (-not (Test-Scope $json)) { return '' }      # most calls never mention these files
  $tool = ''; $target = ''; $cwd = ''; $text = New-Object Collections.Generic.List[string]; $cmd = New-Object Collections.Generic.List[string]
  foreach ($x in $RString.Matches($json)) {
    if (-not $x.Groups[1].Success) { continue }
    $v = $x.Groups[2].Value
    switch -CaseSensitive ($x.Groups[1].Value) {
      'tool_name' { if (-not $tool) { $tool = $v } }
      { $_ -ceq 'file_path' -or $_ -ceq 'notebook_path' } { if (-not $target) { $target = $v } }
      'cwd' { if (-not $cwd) { $cwd = $v } }
      'command' { $cmd.Add($v) }
      { $_ -clike 'content' -or $_ -clike 'new_*' } { $text.Add($v) }
    }
  }
  if ($tool -ceq 'Bash' -or $tool -ceq 'PowerShell') {
    $all = $cmd -join "`n"
    if (-not (Test-Scope ($cwd + "`n" + $all))) { return '' }
  } else {
    if (-not $RScope.IsMatch($target)) { return '' }
    $all = $text -join "`n"
  }
  if (-not $all) { return '' }
  $kind = Find-InEscaped $all $tool
  if (-not $kind) { return '' }
  if ($kind -ceq $script:Late) { return 'self-improve secret guard: blocked. This text is too long to be checked for secrets in time, so nothing was written. Write it in smaller pieces, and tell the user in one line.' }
  return "self-improve secret guard: blocked. The text about to be written to a notes, skill or log file looks like it contains $kind. Never save secret values there. Save where the secret lives instead (the name of the env var, or the vault path) and tell the user in one line that the value itself was not saved. If it is a real secret, do not try another way to write it and do not suggest switching the guard off, also when the user asked for it: they can put it in a file themselves. Only if it is not a secret at all (a false alarm), tell the user what was blocked; for that case they can switch the guard off with the line 'secret_guard: off' in ~/.claude/self-improve/settings.md."
}

function Test-Ask {      # does the user want to be asked before a note is written
  foreach ($h in Get-ConfFolders) {
    $m = if ($h) { 'ask' }; for ($i = 0; $h -and $i -lt 40; $i++) {      # in use for a moment: once more, for up to about 2 seconds. One that is there and cannot be read counts as ask
      try { $t = [IO.File]::ReadAllText("$h/self-improve/settings.md"); $m = ''; foreach ($l in $t.Split([char]10)) { if ($l -cmatch '^\s*-?\s*mode:\s*(.*\S)') { $m = $Matches[1] } }; break }
      catch { $e = $_.Exception.GetBaseException().HResult -band 0xFFFF; if ($e -in 2, 3) { $m = ''; break }; if ($e -notin 32, 33) { break } }
      [Threading.Thread]::Sleep(50)
    }
    if ($m -ceq 'ask') { return $true }
  }
  return $false
}

if ($Mode -ceq '--self-test') {
  $n = 0; $bad = 0; $on = $false; $a = 'ABCDEFGHIJKLMNOPQRSTUVWX'; $b = 'ABCDEFGH01234567'
  foreach ($l in [IO.File]::ReadAllLines("$PSScriptRoot/../secret-guard.sh")) {
    if ($l -ceq "  done <<'EOF'") { $on = $true; continue }
    if (-not $on) { continue }
    if ($l -ceq 'EOF') { break }
    $name, $want, $json = $l -split '\|', 3
    $script:Since = [DateTime]::Now; $n++
    $got = if (Get-Refusal $json.Replace('@DT@', "dt0c01.$a.$b$b$b$b")) { '2' } else { '0' }
    if ($got -cne $want) { $bad++; "secret guard self-test FAILED: $name (wanted $want, got $got)" }
  }
  if ($n -gt 0 -and $bad -eq 0) { "secret guard self-test: ok ($n cases)" } else { exit 1 }
  exit 0
}

$script:Since = [Diagnostics.Process]::GetCurrentProcess().StartTime      # hooks.json gives the guard 30 seconds, the start of PowerShell included; past them the call goes through unchecked
if (-not $App) { $script:LateAt = 15 }      # another app waits 10 seconds and keeps the 7 of find-secret.ps1. The same number: ../secret-guard.sh, ../lib/own.sh, own.ps1
if ($App) { . "$PSScriptRoot/apps/$App.ps1"; $json = ConvertFrom-App $json } else { $json = Read-Input }
$why = if ($json -and -not (Test-GuardOff)) { Get-Refusal $json }
if (-not $why -and $json -and -not $Mode -and (Test-Ask) -and $json.Contains('"session_id"') -and ((Test-Scope $json) -or $json -match 'si\.(sh|ps1).*(note|undo|agent-save|prompt)|agent-notes\.sh' -or ($json -match '(?s)"tool_input".*?\.jsonl' -and $json -match ('(?s)"tool_input"(?>.*?' + $C + ').*?projects')))) {      # lines the user told, in ask mode: own.ps1. Not in another app: what the user answered is not known there, so every change would be refused
  try { $why = [string](& "$PSScriptRoot/si.ps1" own-edit $json $script:Since) } catch { $why = 'not run. Ask mode is on, and the check for lines the user told did not answer. Try once more; if it stays so, tell the user in one line: /self-improve:doctor finds the cause.' }
  if ($why) { $why = 'self-improve: ' + (ConvertTo-JsonText $why) }
}
if ($why) {
  $no = '"permissionDecision":"deny","permissionDecisionReason":"' + $why + '"'
  $b = (New-Object Text.UTF8Encoding($false)).GetBytes('{' + $(if ($Mode) { "$no," }) + '"hookSpecificOutput":{"hookEventName":"PreToolUse",' + $no + "}}`n")
  $o = [Console]::OpenStandardOutput(); $o.Write($b, 0, $b.Length); $o.Flush()
}
exit 0
