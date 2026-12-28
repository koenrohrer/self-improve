# self-improve helper on Windows without Git Bash: the part of ../si.sh that saves, loads and takes back notes, for Windows PowerShell 5.1 and 7.
#   si.ps1 rules | session-start | prompt | page-refresh | <app>-start      hooks (JSON on stdin); <app>: another app, which has a file in apps/
#   <facts> | si.ps1 note <topic|repo> [...]         the options of si.sh note; also history [N], undo [N], pause|resume <session>, track [topic|repo], checked
# Same files, same formats and same answers as the bash script, so either can go on where the other stopped (dev/test_windows.py runs both side by side).
# Not here: everything else si.sh does; session-start says so. Texts the two share are read from si.sh. This file is plain ASCII, see find-secret.ps1.
if ($args[0] -cne 'prompt') { try { $null = . "$PSScriptRoot/find-secret.ps1" } catch { } }      # gone or broken: Test-Secret says so, and the rest goes on. A request needs nothing of it, and waits
$ErrorActionPreference = 'Stop'
$cmd = [string]$args[0]
$piped = if ($cmd -cin 'note', 'checked') { @($input) } else { @() }
$rest = @($args | Select-Object -Skip 1 | ForEach-Object { [string]$_ })

$H = if ($env:USERPROFILE) { $env:USERPROFILE } else { $env:HOME }
if (-not $H) { 'self-improve: no home folder found (HOME and USERPROFILE are both empty)'; exit 1 }
$H = $H.Replace('\', '/'); $CONF = "$H/.claude"; $CONF_SHOWN = '~/.claude'; $CONF_OLD = ''
if ($env:CLAUDE_CONFIG_DIR) {      # the folder Claude Code uses in place of ~/.claude: it loads notes and skills from that one alone. As in ../si.sh
  $CONF_OLD = $CONF; $CONF = $env:CLAUDE_CONFIG_DIR.Replace('\', '/')
  if ($CONF -notmatch '\A(/|[a-z]:/)') {      # not a full path: from the folder Claude Code was started in, which is the project or lies above the one a command runs in
    $from = $(if ($env:CLAUDE_PROJECT_DIR) { $env:CLAUDE_PROJECT_DIR } else { (Get-Location).ProviderPath }).Replace('\', '/').TrimEnd('/'); $up = $from; $CONF = $CONF -replace '\A\./', ''
    while (-not [IO.Directory]::Exists("$up/$CONF") -and $up.Contains('/')) { $up = $up.Substring(0, $up.LastIndexOf('/')) }
    $CONF = $(if ([IO.Directory]::Exists("$up/$CONF")) { $up } else { $from }) + "/$CONF"
  }
  $CONF = $CONF.TrimEnd('/')
  if ($CONF -eq $CONF_OLD) { $CONF = $CONF_OLD; $CONF_OLD = '' } elseif ($CONF.StartsWith("$H/", [StringComparison]::OrdinalIgnoreCase)) { $CONF_SHOWN = '~' + $CONF.Substring($H.Length) } else { $CONF_SHOWN = $CONF }
}
$SI = "$CONF/self-improve"; $RULES = "$CONF/rules"; $COLD = "$SI/notes"; $SETTINGS = "$SI/settings.md"; $LOG = "$SI/log.md"; $HIST = "$SI/history.md"
$ROOT = [IO.Path]::GetFullPath("$PSScriptRoot/../..").Replace('\', '/'); $MARK = 'managed by self-improve'
$TODAY = if ($env:SELF_IMPROVE_TODAY) { $env:SELF_IMPROVE_TODAY } else { [DateTime]::Now.ToString('yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture) }
$UTF8 = New-Object Text.UTF8Encoding($false, $true)      # no byte-order mark, and an error where a file is not UTF-8
$BLANKS = " `t`n`r`f`v".ToCharArray()
if ($CONF_OLD -and -not [IO.File]::Exists($SETTINGS) -and [IO.File]::Exists("$CONF_OLD/self-improve/settings.md")) {      # the user's choices (ask mode, no_save) hold in the new folder too
  try { [void][IO.Directory]::CreateDirectory($SI); [IO.File]::Copy("$CONF_OLD/self-improve/settings.md", $SETTINGS) } catch { if (-not [IO.File]::Exists($SETTINGS)) { throw } }      # another hook was first
}

# ---------- files ----------
function When-Free([scriptblock]$do) {      # Windows may have a file in use for a moment, or it is gone for an instant while another session replaces it: wait for up to about 2 seconds, then say so
  for ($n_ = 0; ; $n_++) { try { return & $do } catch { if ($n_ -ge 40 -or ($_.Exception.GetBaseException().HResult -band 0xFFFF) -notin 2, 32, 33) { throw } }; [Threading.Thread]::Sleep(50) }
}
function Read-Note([string]$f) {      # the lines of a note file, and its form: byte-order mark, Windows line ends, no line end at the end; written back the same way
  $r = @{ lines = @(); bom = $false; crlf = $false; open = $false }
  if (-not [IO.File]::Exists($f)) { return $r }
  $b = When-Free { , [IO.File]::ReadAllBytes($f) }
  try { $t = $UTF8.GetString($b) } catch { throw "$f is not saved as UTF-8, so it was left alone. Save it as UTF-8 in an editor first." }
  if ($t.StartsWith([string][char]0xFEFF, [StringComparison]::Ordinal)) { $r.bom = $true; $t = $t.Substring(1) }
  if ($t -eq '') { return $r }
  $l = $t.Split([char]10); $r.open = $l[-1] -ne ''
  if (-not $r.open) { $l = @($l | Select-Object -First ($l.Count - 1)) }
  $cr = @($l | Where-Object { $_.EndsWith("`r", [StringComparison]::Ordinal) }).Count
  $r.crlf = $cr -gt 0 -and ($cr -eq $l.Count -or ($r.open -and $cr + 1 -eq $l.Count))
  $r.lines = @($l | ForEach-Object { if ($_.EndsWith("`r", [StringComparison]::Ordinal)) { $_.Substring(0, $_.Length - 1) } else { $_ } })
  return $r
}
function Is-Link([string]$f) { try { return [IO.File]::GetAttributes($f).HasFlag([IO.FileAttributes]::ReparsePoint) -and (Get-Item -LiteralPath $f -Force).LinkType -eq 'SymbolicLink' } catch { return $false } }      # a file in OneDrive has the same attribute. A save through a link keeps it as it is (seen in 5.1 and 7, experiment 328)
function Write-Note([string]$f, $lines, $form = @{}) {      # through a file beside the notes, so that nobody reads half of one
  $nl = if ($form.crlf) { "`r`n" } else { "`n" }
  $t = @($lines) -join $nl; if (@($lines).Count) { if (-not $form.open) { $t += $nl }; if ($form.bom) { $t = [string][char]0xFEFF + $t } }
  $tmp = "$SI/write.tmp.$PID"
  try {
    [IO.File]::WriteAllText($tmp, $t, $UTF8)
    When-Free {
      if (-not [IO.File]::Exists($f)) { [IO.File]::Move($tmp, $f) }
      else { try { [IO.File]::Replace($tmp, $f, [NullString]::Value) } catch { [IO.File]::Copy($tmp, $f, $true) } }      # another drive: Replace cannot
    }
    if ($f -cne $LOG) { $script:WROTE = $true }
  } finally { if ([IO.File]::Exists($tmp)) { When-Free { [IO.File]::Delete($tmp) } } }
}
function Add-Log([string]$l) { When-Free { [IO.File]::AppendAllText($LOG, $l + "`n", $UTF8) } }
function Lines([string]$f) {      # for files that are only read. A line ends at a line feed and nowhere else: ReadAllLines would also end one at a lone carriage return inside a note
  if (-not [IO.File]::Exists($f)) { return }
  $l = (When-Free { [IO.File]::ReadAllText($f) }).Split([char]10); if ($l[-1] -eq '') { $l = @($l | Select-Object -First ($l.Count - 1)) }
  return @($l | ForEach-Object { if ($_.EndsWith("`r", [StringComparison]::Ordinal)) { $_.Substring(0, $_.Length - 1) } else { $_ } })
}
function Setting([string]$k, [string]$v) { foreach ($l in (Lines $SETTINGS)) { if ($l -cmatch "^\s*-?\s*${k}:\s*(.*\S)\s*`$") { $v = $Matches[1] } }; return $v }
function Shared([string]$name) { return [regex]::Match([IO.File]::ReadAllText("$ROOT/hooks/si.sh"), "(?m)^$name='([^'\n]*)'\r?`$").Groups[1].Value }      # NAME='...' in si.sh
function Lock-Notes {      # the bash script's lock: a file that only one can create. Waits up to 15 seconds for its turn and 7 for the file, and takes over one older than a minute
  [void][IO.Directory]::CreateDirectory($SI); [void][IO.Directory]::CreateDirectory($RULES)
  $m = $null      # first a place in Windows' own queue: with a slow disk, one that only looked for the file was left out while the others took turn after turn
  try { $m = New-Object Threading.Mutex($false, "self-improve $($SI.ToLowerInvariant())"); $mine = $m.WaitOne(15000) } catch { $mine = $_.Exception.GetBaseException() -is [Threading.AbandonedMutexException] }      # the one before was stopped: it is this one's turn. No queue to be had: the file alone decides
  $script:TURN = if ($mine) { $m }; $w = [Diagnostics.Stopwatch]::StartNew()
  do {
    try { [IO.File]::Open("$SI/note.lock", 'CreateNew').Close(); return $true } catch { }
    $at = [IO.File]::GetLastWriteTimeUtc("$SI/note.lock")      # the year 1601 when it has just been given back: then it is not an old one
    if ($at.Year -gt 1601 -and ([DateTime]::UtcNow - $at).TotalSeconds -gt 60) { if ([IO.Directory]::Exists("$SI/note.lock")) { [IO.Directory]::Delete("$SI/note.lock") } else { [IO.File]::Delete("$SI/note.lock") }; continue }      # a folder: the lock of 0.2.112 and before
    [Threading.Thread]::Sleep(25)
  } while ($w.ElapsedMilliseconds -lt 7500)
  Next-Turn; return $false
}
function Next-Turn {
  if ($script:TURN) { $script:TURN.ReleaseMutex(); $script:TURN = $null }
}
function Unlock-Notes {
  try { When-Free { [IO.File]::Delete("$SI/note.lock") } } finally { Next-Turn }
}

# ---------- a note ----------
function Test-Fact([string]$l) { return $l -cmatch '^- .*\(.*20[0-9][0-9]-[0-9][0-9].*, (told by user|found by Claude).*\)' }
function Fact([string]$l) {      # without its "- " and its closing "(2026-12, told by user)"
  $l = $l -creplace '^- ', ''
  if ($l -cmatch '^(.*\S)\s*\(20[0-9][0-9]-[0-9][0-9], (told by user[^)]*|found by Claude[^)]*)\)\s*\z') { return $Matches[1] }
  return $l
}
function One-Line([string]$l) { return ($l -creplace '^\ufeff', '' -creplace '[\x00-\x1f\x7f]', ' ').Trim($BLANKS) }      # one PowerShell that pipes into another puts a byte-order mark in front
function Test-Secret([string]$l) {      # the kind of secret in L, '' for none, '?' when the check gave no answer: it has to know a made-up password first
  try {
    $script:Since = [DateTime]::Now
    $known, $kind = foreach ($t in ('password: 8f14e45fceea167a' + '5a36dedd4bea2543'), $l) { [string](Find-InEscaped (ConvertTo-JsonText $t)) }
    if ($known -and $known -cne $script:Late -and $kind -cne $script:Late) { return $kind }
  } catch { }
  return '?'
}
function Test-Managed([string]$f) { $l = @(Lines $f); return $l.Count -gt 0 -and $l[0].Contains($MARK) }
function Target([string]$topic) {      # where the topic's notes live
  $f = "$RULES/$topic.md"
  if ([IO.File]::Exists($f) -and -not (Test-Managed $f)) { $topic = "$topic-notes"; $f = "$RULES/$topic.md" }      # the user's own file: leave it alone
  $shown = "$CONF_SHOWN/rules/$topic.md"
  if (-not [IO.File]::Exists($f) -and [IO.File]::Exists("$COLD/$topic.md")) { $f = "$COLD/$topic.md"; $shown = "$CONF_SHOWN/self-improve/notes/$topic.md" }
  return @{ file = $f; shown = $shown; name = "$topic.md"; repo = $false }
}
function Where-Is([string]$where) { if ($where.EndsWith('/CLAUDE.local.md', [StringComparison]::Ordinal)) { return @{ file = $where; shown = 'CLAUDE.local.md'; name = 'CLAUDE.local.md'; repo = $true } }; return Target ($where -creplace '[^a-z0-9-]', '-') }      # the history names it: never a path of another kind
function Heading([string]$name) {
  $title = switch -CaseSensitive ($name) {
    'working-style.md' { '# Working style' } 'about-me.md' { '# About me: what I prefer and avoid, whatever the task or repo' } 'conventions.md' { '# Conventions' }
    default { $t = ($name -creplace '\.md\z', '' -creplace '-notes\z', '').Replace('-', ' '); '# ' + $t.Substring(0, 1).ToUpperInvariant() + $t.Substring(1) + ': how we use it' }
  }
  return @("<!-- $MARK -->", $title)
}
function Norm([string]$p) { return (($p.Replace('\', '/') -replace '/{2,}', '/').ToLowerInvariant() -replace '^/([a-z])(?=/|$)', '$1:').TrimEnd('/') }
function Clean-Id([string]$s) { $s = $s -creplace '[^A-Za-z0-9_-]', ''; return $s.Substring(0, [Math]::Min(80, $s.Length)) }
function Test-Paused([string]$sid) { return $sid -and ([string]@(Lines "$SI/paused/$sid")[0]).StartsWith('paused', [StringComparison]::Ordinal) }
function Real([string]$p) {      # PATH with every link in it followed, as far as that goes; short names such as RUNNER~1 stay
  $p = $p.Replace('\', '/').TrimEnd('/'); $left = 40
  $k = $p.IndexOf('/')
  while ($k -ge 0) {
    $k = $p.IndexOf('/', $k + 1); $head = if ($k -lt 0) { $p } else { $p.Substring(0, $k) }
    $i = Get-Item -LiteralPath $head -Force -ErrorAction SilentlyContinue
    if ($i -and $i.LinkType -cin 'Junction', 'SymbolicLink' -and $left-- -gt 0) {
      $to = ([string]@($i.Target)[0]) -creplace '^\\[\\?]\?\\', ''
      if (-not [IO.Path]::IsPathRooted($to)) { $to = [IO.Path]::GetFullPath([IO.Path]::GetDirectoryName($head) + '/' + $to) }
      $p = $to.Replace('\', '/').TrimEnd('/') + $p.Substring($head.Length); $k = $p.IndexOf('/')
    }
  }
  return $p
}
function Off-Repo([string]$dir) {      # the no_save line that covers DIR, or ''; first as the paths are written, then with their links followed
  $off = @(foreach ($l in (Lines $SETTINGS)) { if ($l -cmatch '^\s*-?\s*no_save:\s*(.*\S)\s*$') { $Matches[1] } })
  if (-not $off.Count -or -not $dir) { return '' }
  $here = (Norm $dir) + '/'; foreach ($o in $off) { if ($here.StartsWith((Norm $o) + '/', [StringComparison]::Ordinal)) { return $o } }
  $here = (Norm (Real $dir)) + '/'; foreach ($o in $off) { if ($here.StartsWith((Norm (Real $o)) + '/', [StringComparison]::Ordinal)) { return $o } }
  return ''
}
function Test-Off([string]$sid, [string]$dir) {
  if (Test-Paused $sid) { return @('saving is paused for this session', 'Saving is otherwise paused.') }
  if (Off-Repo $dir) { return @('saving is switched off for this repo', 'Saving is otherwise off in this repo.') }
}
function Main-Of([string]$top) { if ([IO.File]::Exists("$top/.git") -and [IO.File]::ReadAllText("$top/.git").Replace('\', '/') -match '^gitdir: (.+?)/\.git/worktrees/') { $m = $Matches[1]; if (-not [IO.Path]::IsPathRooted($m)) { $m = [IO.Path]::GetFullPath("$top/$m").Replace('\', '/') }; return $m } }      # the main folder that a worktree belongs to
function Get-RepoFile([string]$dir) {      # the CLAUDE.local.md of this repo, which git is made to ignore; or a line that says why not
  $git = @(Get-Command git -CommandType Application -ErrorAction SilentlyContinue)[0]
  $top = $dir.TrimEnd('/'); $p = $dir; while ($p -and -not (Test-Path -LiteralPath "$p/.git")) { $p = [IO.Path]::GetDirectoryName($p) }
  if ($p) {
    if (-not $git) { return @{ no = 'Not saved: this folder is a git repository, and git is not on the PATH here, so it cannot be checked whether git tracks CLAUDE.local.md. Save the fact under a topic, with the name of this repo in the line.' } }
    $ErrorActionPreference = 'Continue'      # git writes to stderr, which PowerShell 5.1 would take for an error
    $was = [Console]::OutputEncoding; try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding($false) } catch { }      # git's paths are UTF-8
    try {
      $top = ([string](& $git -C $dir rev-parse --show-toplevel 2>$null)).TrimEnd('/')
      if (-not $top) { return @{ no = 'Not saved: git gives no answer for this repository, so it cannot be checked whether it tracks CLAUDE.local.md.' } }
      $main = Main-Of $top      # a worktree inside the repo's main folder goes away with all that git ignores: see mode_repo_notes in lib/switches.sh. Only where that file has text in it: a new one would end the loading of the repo's AGENTS.md files
      if ($main -and -not [IO.File]::Exists("$top/CLAUDE.local.md") -and $top.StartsWith("$main/", [StringComparison]::OrdinalIgnoreCase) -and $(try { Has-Text "$main/CLAUDE.local.md" } catch { $false })) { $top = $main }
      if (& $git -C $top ls-files CLAUDE.local.md 2>$null) { return @{ no = "Not saved: git tracks CLAUDE.local.md in this repo, so it is the team's file. Show the user the line and wait for their OK before writing it there." } }
      [void](& $git -C $top check-ignore -q CLAUDE.local.md 2>$null)
      if ($LASTEXITCODE -ne 0) {
        $x = [string](& $git -C $top rev-parse --git-path info/exclude 2>$null); if (-not [IO.Path]::IsPathRooted($x)) { $x = "$top/$x" }
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($x))
        $gap = if ([IO.File]::Exists($x) -and [IO.File]::ReadAllText($x) -match '[^\n]\z') { "`n" } else { '' }
        When-Free { [IO.File]::AppendAllText($x, $gap + "CLAUDE.local.md`n", $UTF8) }
      }
    } finally { try { [Console]::OutputEncoding = $was } catch { } }
  }
  $list = "$SI/repos.list"; [void][IO.Directory]::CreateDirectory($SI)
  if (@(Lines $list) -cnotcontains $top) { When-Free { [IO.File]::AppendAllText($list, "$top`n", $UTF8) } }
  return @{ file = "$top/CLAUDE.local.md" }
}

function Has-Text([string]$f) { return [regex]::Replace([IO.File]::ReadAllText($f), '(?s)\A(---[^\S\n]*\n.*?---)?\s*(<!--.*?-->\s*)*', '') -match '\S' }      # more than front matter, blanks and comments (has_text in lib/note.sh)
function Test-EndsAgents([string]$dir, [string]$d, [string]$mine, [string]$old) {      # ends_agents in lib/note.sh
  foreach ($s in 'CLAUDE.md', '.claude/CLAUDE.md', 'CLAUDE.local.md') {
    if ([IO.File]::Exists("$d/$s") -and ($r = Norm (Real "$d/$s")) -cne $mine -and ("$d/".StartsWith("$dir/", [StringComparison]::Ordinal) -or $r -cne $old) -and $(try { Has-Text "$d/$s" } catch { $true })) { return $true }
  }
  return $false
}
function Get-AgentsFar([string]$dir, [string]$mine, [string]$old, [string]$tree) {      # agents_far in lib/note.sh
  $all = @(); $lost = @(); $ErrorActionPreference = 'Continue'      # git writes to stderr
  $was = [Console]::OutputEncoding; try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding($false) } catch { }      # git's paths are UTF-8
  $roots = @($dir); foreach ($trees in "$dir/.claude/worktrees", "$dir/.worktrees") { if ([IO.Directory]::Exists($trees)) { $roots += @([IO.Directory]::GetDirectories($trees) | Sort-Object | ForEach-Object { $_.Replace('\', '/') }) } }
  try { foreach ($r in $roots) { $all += @(& git -C $r -c core.quotepath=off ls-files -- AGENTS.md '*/AGENTS.md' 2>$null | ForEach-Object { , @($r, "$r/$_") }) } } catch { } finally { try { [Console]::OutputEncoding = $was } catch { } }
  foreach ($x in $all) {
    $top, $f = $x; if ($top -ceq $dir) { $top = $null }
    $d = $f -creplace '(/\.claude)?/AGENTS\.md\z', ''; if ($d -ceq $dir -or -not [IO.File]::Exists($f)) { continue }
    $kept = $false
    while ($d -and -not $kept) {
      $kept = Test-EndsAgents $dir $d $mine $old
      if ($d -ceq $top) { $d = $dir }
      if ($d -ceq $dir -and $tree -and $dir.StartsWith("$tree/", [StringComparison]::Ordinal)) { $d = $tree }
      $k = $d.LastIndexOf('/'); $d = if ($k -gt 0) { $d.Substring(0, $k) }
    }
    if (-not $kept) { $lost += $f }
  }
  if ($lost.Count) { return $lost[0] + $(if ($lost.Count -gt 1) { " (and $($lost.Count - 1) more)" }) }
}
function Get-AgentsMd([string]$dir, [string]$tree) {      # before the first CLAUDE.local.md in DIR: with one, Claude Code no longer loads AGENTS.md by itself (agents_md in lib/note.sh). The lines that load it again, one in a folder further up, and one that a session in a subfolder or in a worktree inside the repo loses. TREE = the main folder, when DIR is a worktree
  $ag = @(); $above = ''; $mine = Norm (Real "$CONF/CLAUDE.md"); $old = Norm (Real "$H/.claude/CLAUDE.md"); $d = $dir
  while ($d) {
    if (Test-EndsAgents $dir $d $mine $old) { $ag = @(); $above = ''; break }      # it was not loaded before either
    foreach ($s in 'AGENTS.md', '.claude/AGENTS.md') { if ([IO.File]::Exists("$d/$s")) { if ($d -ceq $dir) { $ag += "@$s" } elseif (-not $above) { $above = "$d/$s" } } }
    if ($d -ceq $dir -and $tree -and $dir.StartsWith("$tree/", [StringComparison]::Ordinal)) { $d = $tree }
    $k = $d.LastIndexOf('/'); $d = if ($k -gt 0) { $d.Substring(0, $k) }
  }
  $far = if (-not $ag.Count -and -not $above) { Get-AgentsFar $dir $mine $old $tree }
  if (($ag.Count -or $above -or $far) -and [IO.File]::Exists("$CONF/settings.json") -and [IO.File]::ReadAllText("$CONF/settings.json") -cmatch '"instructionFiles"\s*:\s*"([^"]*)"' -and $Matches[1] -cne 'claude-md-or-agents-md') { return @{ lines = @(); above = ''; far = '' } }      # the user chose which of the two files load
  return @{ lines = $ag; above = $above; far = $far }
}

# ---------- the history: "@ID DATE OP LINE UNDOES WHERE", then "-old", "+new", " what else an emptied file held", "=its form"; see lib/history.sh ----------
function Read-History {
  $script:HI = @(Lines $HIST); $script:NEW = @(); $script:MAX = 0; $script:E = @()
  foreach ($l in $script:HI) {
    if ($l -cmatch '^@([0-9]+) ([0-9-]+) (add|replace|remove) ([0-9]+) ([0-9]+) (.*)$') {
      $script:MAX = [int]$Matches[1]
      $script:E += @{ id = [int]$Matches[1]; date = $Matches[2]; op = $Matches[3]; line = [int]$Matches[4]; undoes = [int]$Matches[5]; where = $Matches[6]; old = ''; new = ''; rest = @(); form = '' }
    } elseif ($script:E.Count -and $l) {
      $e = $script:E[-1]; $v = $l.Substring(1)
      switch ($l[0]) { '-' { $e.old = $v } '+' { $e.new = $v } '=' { $e.form = $v } ' ' { $e.rest += $v } }
    }
  }
  $script:GONE = @{}      # the changes that were taken back and not brought back
  for ($i = $script:E.Count - 1; $i -ge 0; $i--) { $e = $script:E[$i]; if ($e.undoes -and -not $script:GONE[$e.id]) { $script:GONE[$e.undoes] = $true } }
}
function Add-History([string]$op, [int]$line, [int]$undoes, [string]$where, [string]$old, [string]$new, $left = $null) {
  $script:NEW += "@$($script:MAX) $TODAY $op $line $undoes $where"
  if ($op -cne 'add') { $script:NEW += "-$old" }; if ($op -cne 'remove') { $script:NEW += "+$new" }
  if ($left) { Add-Rest $left }
}
function Add-Rest($left) {      # what a removal left of an emptied file, behind its block
  foreach ($l in $left.lines) { $script:NEW += " $l" }; $f = $(if ($left.bom) { 'b' }) + $(if ($left.crlf) { 'c' }) + $(if ($left.open) { 'n' }); if ($f) { $script:NEW += "=$f" }
}
function Save-History([string]$to = $HIST) {      # the last 100 changes stay
  $on = $true
  Write-Note $to @(foreach ($l in $script:HI + $script:NEW) { if ($l -cmatch '^@([0-9]+) ') { $on = [int]$Matches[1] -ge $script:MAX - 99 }; if ($on) { $l } })
}
function Old-Line([string]$l) {      # a line that goes, for the log and the answer; one that looks like a secret is not repeated, and is taken out of what the log and the history say
  $kind = Test-Secret $l
  if (-not $kind) { return $l }
  if ($kind -ceq '?') { return '(not repeated: the secret guard could not check the line)' }
  $say = "(not repeated: the line looked like it contained $kind)"; $f = Fact $l
  if ($f) {
    if ([IO.File]::Exists($LOG)) { Write-Note $LOG @(Lines $LOG | ForEach-Object { $_.Replace($f, $say) }) }
    $script:HI = @($script:HI | ForEach-Object { $_.Replace($f, $say) })
  }
  return $say
}
function Test-Emptied($t, $n) {      # a topic file that holds nothing but its title any more goes away. Words of the user's own keep it
  return -not $t.repo -and -not (Is-Link $t.file) -and -not @($n.lines | Where-Object { (Test-Fact $_) -or ($_.Trim($BLANKS) -and -not $_.StartsWith('# ', [StringComparison]::Ordinal) -and -not $_.Contains($MARK)) }).Count
}
function Put-Note($t, $n) {      # write the lines, or take the emptied file away: then that is given back
  if (Test-Emptied $t $n) { When-Free { [IO.File]::Delete($t.file) }; $script:WROTE = $true; return $n }
  Write-Note $t.file $n.lines $n
}
function Write-Undo($files, $say) {      # the files and the history as one (undo_write in lib/history.sh): from the moment undo.to stands there with its last line, "end", the undo holds, and whoever has the lock next brings it to its end
  $to = @(for ($i = 0; $i -lt $files.Count; $i++) { if ($files[$i].gone) { "d $($files[$i].where)" } else { Write-Note "$SI/undo.$i" $files[$i].n.lines $files[$i].n; "w $($files[$i].where)" } }) + @($say | ForEach-Object { "s $_" })      # and what the reply says
  Save-History "$HIST.next"; Write-Note "$SI/undo.to" ($to + 'end'); $script:WROTE = $false; [void](Mend-Undo $true)
}
function Drop-Undo { foreach ($d in @("$SI/undo.to", "$HIST.next") + [IO.Directory]::GetFiles($SI, 'undo.*')) { When-Free { [IO.File]::Delete($d) } } }
function Mend-Undo([bool]$now) {      # undo_mend in lib/history.sh: with the lock, before anything is read. $now: by the undo itself. WAITS: the files that could not be written; the list stays for them
  $script:WAITS = @()
  if (-not [IO.File]::Exists("$SI/undo.to")) { Drop-Undo; return }
  $at = [IO.File]::GetLastWriteTimeUtc("$SI/undo.to"); $to = @(Lines "$SI/undo.to")
  if ($to.Count -lt 2 -or $to[-1] -cne 'end') { Drop-Undo; return }; $to = @($to | Select-Object -First ($to.Count - 1))
  for ($i = 0; $i -lt $to.Count; $i++) {
    if ($to[$i].StartsWith('s ', [StringComparison]::Ordinal)) { continue }
    $t = Where-Is $to[$i].Substring(2); $f = $t.file; $tmp = "$SI/undo.$i"
    if (-not $now -and [IO.File]::Exists($f) -and [IO.File]::GetLastWriteTimeUtc($f) -gt $at) { continue }      # changed by hand since the undo was stopped: that stays
    try {
      if ($to[$i].StartsWith('d ', [StringComparison]::Ordinal)) { When-Free { [IO.File]::Delete($f) }; $script:WROTE = $true; continue }
      if (-not [IO.File]::Exists($tmp)) { continue }      # in place already
      [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($f))
      if (Is-Link $f) { $n = Read-Note $tmp; Write-Note $f $n.lines $n }
      else { When-Free { if (-not [IO.File]::Exists($f)) { [IO.File]::Move($tmp, $f) } else { try { [IO.File]::Replace($tmp, $f, [NullString]::Value) } catch { [IO.File]::Copy($tmp, $f, $true) } } } }
      $script:WROTE = $true; When-Free { [IO.File]::Delete($tmp) }
    } catch { $bad = $_; if (-not $i -and $now) { Drop-Undo; throw $bad }; $script:WAITS += $t }      # the first one: nothing was done
  }
  if ([IO.File]::Exists("$HIST.next")) { Write-Note $HIST @(Lines "$HIST.next"); When-Free { [IO.File]::Delete("$HIST.next") } }
  if ($now -or $script:WAITS.Count) { return }      # Invoke-Undo has more to do and drops it at its end
  Drop-Undo
  return @($to | Where-Object { $_.StartsWith('s ', [StringComparison]::Ordinal) } | ForEach-Object { $_.Substring(2) })
}

# ---------- commands ----------
function Invoke-Note {
  $where = [string]$rest[0]; $o = @{ found = ''; replace = ''; remove = ''; from = ''; with = ''; session = ''; answer = ''; dir = $PWD.ProviderPath }; $ok = $false; $asked = $false
  for ($i = 1; $i -lt $rest.Count; $i++) {      # --with is known, so that the command runs; nothing is done with it here
    if ($rest[$i] -cmatch '^--(found|replace|remove|from|with|session|dir|answer)$') { $o[$Matches[1]] = [string]$rest[++$i] }
    elseif ($rest[$i] -ceq '--ok') { $ok = $true } elseif ($rest[$i] -ceq '--asked') { $asked = $true }
    else { return "Not saved: unknown option $($rest[$i]). Usage: si.ps1 note <topic|repo> [--found `"<check>`"] [--replace `"<part of the old line>`"] [--remove `"<part of the line>`"] [--from `"<where it came from>`"] [--ok] [--answer `"<the user's words>`"] [--asked], with the fact piped in." }
  }
  $sid = Clean-Id $o.session
  $dir = $o.dir.Replace('\', '/'); if ($dir -cmatch '^[a-z]:') { $dir = $dir.Substring(0, 1).ToUpperInvariant() + $dir.Substring(1) }
  $refuse = { param($x) "Not saved: $($x[0]). If the user asked in so many words for this one thing to be remembered, run the command again with --asked." }
  $off = Test-Off $sid $dir
  if ($off -and -not $asked) { return & $refuse $off }
  $cap = Setting 'cap' '30'; if ($cap -cnotmatch '^[0-9]{1,6}$') { $cap = '30' }

  $facts = @()
  if (-not $o.remove) {
    $facts = @((($piped | ForEach-Object { [string]$_ }) -join "`n").Split([char]10) | ForEach-Object { One-Line $_ } | Where-Object { $_ } | ForEach-Object { Fact $_ } | Where-Object { $_ })
    if (-not $facts.Count) { return 'Not saved: no fact was given. Pipe it in, one fact per line.' }
    $o.from = One-Line $o.from; $o.found = $o.found -creplace '[\x00-\x1f\x7f-\x9f\u2028\u2029]', ' ' -creplace '[\u202a-\u202e\u2066-\u2069]', ''; if ($o.from.Length -gt 120) { $o.from = $o.from.Substring(0, 120) }
    $unguarded = try { Test-GuardOff } catch { (Setting 'secret_guard' 'on') -ceq 'off' }
    if (-not $unguarded) {
      foreach ($l in $facts + $o.found + $o.from) {
        $kind = if ($l) { Test-Secret $l }
        if ($kind -ceq '?') { return 'Not saved: the check for secrets did not answer, and nothing is saved unchecked. Tell the user in one line; /self-improve:doctor finds the cause.' }
        if ($kind) { return "Not saved: the text looks like it contains $kind. A secret value is never saved. Save where it lives instead (the name of the variable, or the vault path), and tell the user in one line that the value was left out." }
      }
    }
    if ($o.replace -and $facts.Count -gt 1) { return 'Not saved: --replace takes one fact.' }
  }

  if ($where -eq 'repo') {
    $g = Get-RepoFile $dir; if ($g.no) { return $g.no }
    $topic = $g.file
  } else {
    $topic = ($where -creplace '\.md\z', '').ToLowerInvariant() -creplace '[^a-z0-9]+', '-' -creplace '^-|-\z', ''
    if ($topic -cin '', 'self-improve-state', 'claude') { return 'Not saved: name the topic (the tool or activity the fact is about, such as portkey or releases), or repo for a fact that holds only in this repo.' }
  }
  $src = if ($o.found) { "found by Claude, check: ``$($o.found)``" } else { 'told by user' }
  $new = @($facts | ForEach-Object { "- $_ ($($TODAY.Substring(0, 7)), $src)" })
  $t = Where-Is $topic
  $mode = Setting 'mode' 'auto'
  $me = Clean-Id $(if ($env:CLAUDE_CODE_SESSION_ID) { $env:CLAUDE_CODE_SESSION_ID } else { $sid }); $for = if ($o.replace) { " (replacing the line containing `"$($o.replace)`")" }
  if ($mode -ceq 'ask' -and -not $o.remove -and -not ($ok -and $o.replace)) {      # with --ok a new fact is written only after a yes (Ok-Given in own.ps1; with --replace below, once the old line is known); each one proposed is written down for the next message
    $yes = @(); $why = ''
    if ($ok) { $told = if ($me) { Ok-Read $me } else { @{ sid = '' } } }
    for ($i = 0; $i -lt $facts.Count; $i++) {
      if ($ok) { if (Ok-Given $facts[$i] $told) { $yes += $new[$i]; continue }; $why = $script:WHY }
      "Proposed: $($new[$i].Substring(2)) -> $($t.shown)$for"; Ok-Proposed $facts[$i] $me
    }
    if (-not $ok) { return 'Ask mode: nothing was written. End your reply with the Proposed line and run this again with --ok after the user agrees' + $(if ($o.replace) { ', and with --answer "<their words>" when the old line is one they told you' }) + '.' }
    if ($why) { "Ask mode: what is Proposed here was not written. $why" }
    if (-not $yes.Count) { return }
    $new = $yes
  } elseif ($mode -ceq 'ask' -and -not $ok) {
    "Proposed: remove the line containing `"$($o.remove)`" -> $($t.shown)"
    return 'Ask mode: nothing was written. End your reply with the Proposed line and run this again with --ok after the user agrees, and with --answer "<their words>" when the old line is one they told you.'
  }

  if (-not (Lock-Notes)) { return 'Not saved: another session is writing notes and did not finish. Try again.' }
  try {
    [void](Mend-Undo)      # an undo that was stopped halfway comes first
    # the lock may have been waited for: look again at what may have changed since
    if (-not $off) { $off = Test-Off $sid $dir; if ($off -and -not $asked) { return & $refuse $off } }
    Track-Write $dir      # what came up until now belongs to the notes as they are now
    $t = Where-Is $topic; if (@($script:WAITS | Where-Object { $_.file -ceq $t.file }).Count) { return "Not saved: $($t.shown) could not be written, and an undo still waits for it. Another program may hold it. Try again." }
    $n = Read-Note $t.file; $k = -1
    if (-not [IO.File]::Exists($LOG)) { [IO.File]::WriteAllText($LOG, '') }
    $part = $o.remove + $o.replace
    if ($part) {
      $hits = @(for ($i = 0; $i -lt $n.lines.Count; $i++) { if ((Test-Fact $n.lines[$i]) -and $n.lines[$i].IndexOf($part, [StringComparison]::OrdinalIgnoreCase) -ge 0) { $i } })
      if ($hits.Count -ne 1) {
        if ($hits.Count) { "Not changed: $($hits.Count) notes in $($t.shown) contain `"$part`". Give a part that only one of them has:" } else { "Not changed: no note in $($t.shown) contains `"$part`". Its notes:" }
        foreach ($l in $n.lines) { if (Test-Fact $l) { "  $l" } }
        return
      }
      $k = $hits[0]
      if ($mode -ceq 'ask' -and (Own-Line $n.lines[$k]) -and -not (Own-Asked $o.answer $sid $n.lines[$k] $(if (-not $t.repo) { $topic }))) {
        return "Not changed: the user told you this line, and in ask mode it changes only after their answer: `"$(Own-Shown $n.lines[$k])`" ($($t.shown)). $($script:WHY)"
      }
      if ($mode -ceq 'ask' -and $o.replace -and -not (Own-Line $n.lines[$k]) -and -not ($me -and (Own-Talk $me) -and (Own-Request $n.lines[$k] $(if (-not $t.repo) { $topic })))) {      # a line Claude found needs no answer of its own, but the new one is a new fact, unless the user asks for the change
        $told = if ($me) { Ok-Read $me } else { @{ sid = '' } }; $why = ''
        foreach ($f in $facts) { if (-not (Ok-Given $f $told)) { $why = $script:WHY; break } }
        if ($why) {
          for ($i = 0; $i -lt $facts.Count; $i++) { "Proposed: $($new[$i].Substring(2)) -> $($t.shown)$for"; Ok-Proposed $facts[$i] $me }
          return "Ask mode: nothing was written. $why"
        }
      }
    }
    $twin = ''      # as in lib/note.sh: --replace with words that another line of the file has already; that line stays and the old one goes
    if ($o.replace -and $o.from -cne 'the notes page') {
      for ($i = 0; $i -lt $n.lines.Count; $i++) { if ($i -ne $k -and (Test-Fact $n.lines[$i]) -and [string]::Equals((Fact $n.lines[$i]), $facts[0], [StringComparison]::OrdinalIgnoreCase) -and ((Own-Line $n.lines[$i]) -or -not (Own-Line $n.lines[$k]))) { $twin = Fact $n.lines[$i] } }
    }
    Read-History; $script:MAX++
    if ($o.remove -or $twin) {
      $gone = $n.lines[$k]; $n.lines = @(for ($i = 0; $i -lt $n.lines.Count; $i++) { if ($i -ne $k) { $n.lines[$i] } })
      $left = Put-Note $t $n; $old = Old-Line $gone
      Add-History 'remove' $k 0 $topic $old '' $left; Save-History; Add-Log "- $TODAY $($t.name): removed `"$old`""; Track-Write $dir -Tidy
      return "Removed: $(Fact $old) -> $($t.shown)" + $(if ($left) { ' (the file held nothing else and is gone)' }) + $(if ($twin) { " (this one stays: $twin)" })
    }
    if (-not [IO.File]::Exists($t.file) -and -not $t.repo) { $n.lines = Heading $t.name }
    $tree = if ($t.repo -and -not (Test-Path -LiteralPath $t.file)) { Main-Of ($t.file -creplace '/[^/]*\z', '') }
    $ag = if ($t.repo -and -not (Test-Path -LiteralPath $t.file)) { Get-AgentsMd ($t.file -creplace '/[^/]*\z', '') $tree } else { @{ lines = @(); above = '' } }
    if ($ag.lines.Count) { $n.lines = @($ag.lines) + '' }
    $said = @(); $logged = @(); $ops = @(); $from = if ($o.from) { " (from $($o.from))" } else { '' }
    foreach ($l in $new) {
      $f = Fact $l; $there = $false
      for ($i = 0; $i -lt $n.lines.Count; $i++) { if ($i -ne $k -and (Test-Fact $n.lines[$i]) -and [string]::Equals((Fact $n.lines[$i]), $f, [StringComparison]::OrdinalIgnoreCase)) { $there = $true } }
      if ($there) { $said += "Already saved, nothing written: $f -> $($t.shown)"; continue }
      if ($o.replace) {
        $old = Old-Line $n.lines[$k]; $ops = , @(1, $n.lines[$k], $l); $n.lines[$k] = $l
        $logged += "- $TODAY $($t.name): replaced `"$old`" with `"$l`"$from"; $said += "Saved: $f -> $($t.shown) (replaced: $(Fact $old))"; Add-History 'replace' $k 0 $topic $old $l
      } else {
        Add-History 'add' $n.lines.Count 0 $topic '' $l; $n.lines = @($n.lines) + $l
        $logged += "- $TODAY $($t.name): added `"$f`"$from"; $said += "Saved: $f -> $($t.shown)"
      }
    }
    if ($logged.Count) { Write-Note $t.file $n.lines $n; Save-History; $logged | ForEach-Object { Add-Log $_ }; if ($ops.Count) { Track-Write $dir $ops } }
  } finally { Unlock-Notes }
  $said
  if ($ag.lines.Count) { "Say so in half a sentence: CLAUDE.local.md is new, and with one Claude Code no longer loads this repo's AGENTS.md by itself. Its first line, $($ag.lines -join ' '), loads it as before, but not in a session started in a subfolder or in a worktree inside the repo. In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads it there too; that setting holds for all of the user's repos." }
  if ($ag.above) { "Say so in one sentence: this repo now has a CLAUDE.local.md, and with one Claude Code no longer loads $($ag.above) here. In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads both; that setting holds for all of the user's repos." }
  if ($ag.far) { "Say so in one sentence: this repo now has a CLAUDE.local.md, and with one Claude Code no longer loads $($ag.far) in a session started there. In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads both; that setting holds for all of the user's repos." }
  if ($tree) { "Say so in one sentence: this note is kept in this worktree and goes when the worktree is removed; a repo note saved in $tree itself stays." }
  if ($off) { $off[1] }
  $all = @($n.lines | Where-Object { Test-Fact $_ })
  if ($all.Count -gt [int]$cap) { "Note for your reply: $($t.shown) now holds $($all.Count) notes, over the cap of $cap. Say so in the Saved line and mention the notes check." }
  if ($logged.Count -and -not $o.replace -and $all.Count -gt $new.Count -and $all.Count -le 40) {
    'The other notes in this file. If the new fact makes one of them untrue, run the command again with --replace "<part of that line>":'
    foreach ($l in $all) { if ($new -cnotcontains $l) { "  $l" } }
  }
}
function Invoke-History {
  $max = if ($rest[0] -cmatch '^[0-9]{1,6}$') { [int]$rest[0] } else { 10 }
  Read-History; $seen = @()
  if (-not $script:E.Count) { return 'No change is recorded yet. Changes are recorded since 0.2.121, when they were made with the note command.' }
  for ($i = $script:E.Count - 1; $i -ge 0; $i--) {
    $e = $script:E[$i]
    if ($seen -notcontains $e.id) { $seen += $e.id; if ($seen.Count -gt $max) { break } }
    $what = if ($e.new) { Fact $e.new } else { Fact $e.old }; if ($e.op -ceq 'replace') { $what += " (was: $(Fact $e.old))" }
    "$($e.id)  $($e.date)  $($e.op)  $($e.where.Split('/')[-1])  $what" + $(if ($e.undoes) { "  [undoes $($e.undoes)]" }) + $(if ($script:GONE[$e.id]) { '  [undone]' })
  }
  'To take one back: undo <number>. Without a number: the latest that still stands.'
}
function Test-Counts($a, $b, [int]$want) { return $a.where -ceq $b.where -and $a.undoes -le $want -and -not $script:GONE[$a.id] }      # does change a, later than b in the same file, still count
function Invoke-Undo {
  $o = @{ session = ''; answer = '' }; $left = @(); for ($i = 0; $i -lt $rest.Count; $i++) { if ($rest[$i] -cmatch '^--(session|answer)$') { $o[$Matches[1]] = [string]$rest[++$i] } else { $left += [string]$rest[$i] } }; $rest = $left
  $ask = (Setting 'mode' 'auto') -ceq 'ask' -and "$($o.session)$env:CLAUDE_CODE_SESSION_ID$env:CLAUDECODE"      # typed by the user in a terminal, there is no session
  if ([string]$rest[0] -cnotmatch '^[0-9]{0,9}$') { return 'Use: undo, or undo <number> with a number that history shows.' }
  if (-not (Lock-Notes)) { return 'Not undone: another session is writing notes and did not finish. Try again.' }
  try {
    $again = @(Mend-Undo); if ($script:WAITS.Count) { return "Not undone: an undo before this one still waits for $(@($script:WAITS | ForEach-Object { $_.shown }) -join ', '), which could not be written. It is finished as soon as that works; until then nothing else is taken back. Say so in one line." }
    if ($again.Count -and -not $rest[0]) { return @("An undo that was cut short before is finished now. Nothing older was taken back; for that, undo is asked for again.") + $again }      # asked again after a stop: that undo is done now, and no older change goes with it
    Read-History; $all = $script:E; $want = 0
    if ($rest[0]) { $want = [int]$rest[0] } else {
      for ($i = $all.Count - 1; $i -ge 0 -and -not $want; $i--) { if (-not $all[$i].undoes -and -not $script:GONE[$all[$i].id]) { $want = $all[$i].id } }
      if (-not $want) { return 'Not undone: no change is left that could be taken back.' }
    }
    $ids = @(for ($i = $all.Count - 1; $i -ge 0; $i--) { if ($all[$i].id -eq $want) { $i } })      # the last line of the command first
    if (-not $ids.Count) { return "Not undone: there is no change $want. history shows them." }
    if ($script:GONE[$want]) { return "Not undone: change $want has been taken back already." }
    foreach ($i in $ids) {      # all of the command or nothing
      $e = $all[$i]
      if (($e.old + $e.new).Contains('(not repeated:')) { return "Not undone: the old line of change $want was not kept, because it looked like it held a secret or could not be checked for one." }
      if ($e.op -ceq 'remove') { continue }
      $t = Where-Is $e.where
      if ((Read-Note $t.file).lines -cnotcontains $e.new) { return "Not undone: `"$(Fact $e.new)`" is not in $($t.shown) any more as it was saved. It was changed or removed since; history shows what came after change $want." }
      if ($ask -and (Own-Line $e.new) -and -not (Own-Asked $o.answer $o.session $e.new ($t.name -creplace '\.md\z', '') $true ([string]$rest[0]))) {
        return "Not undone: the user told you this line, and in ask mode it goes only when they say so: `"$(Own-Shown $e.new)`" ($($t.shown)). $($script:WHY)"
      }
    }
    foreach ($i in $ids) {      # what comes back is checked like a new fact, and so is what else was in a file that is gone
      $e = $all[$i]; $t = Where-Is $e.where; $back = @($e.old); $what = 'the line that would come back'
      if (-not $e.old -or $(try { Test-GuardOff } catch { (Setting 'secret_guard' 'on') -ceq 'off' })) { continue }
      if ($e.op -ceq 'remove' -and -not $t.repo -and -not [IO.File]::Exists($t.file)) {
        $x = $null; for ($j = $i; $j -lt $all.Count; $j++) { if ($all[$j].rest.Count -and (Test-Counts $all[$j] $e $want)) { $x = $all[$j] } }
        if ($x) { $back += ($x.rest -join "`n") }
      }
      foreach ($l in $back) {
        $kind = Test-Secret $l
        if ($kind -ceq '?') { return 'Not undone: the check for secrets did not answer, and nothing is saved unchecked. Tell the user in one line; /self-improve:doctor finds the cause.' }
        if ($kind) { return "Not undone: $what looks like it contains $kind. A secret value is never saved. Tell the user in one line." }
        $what = 'the note itself did not come back either, because another line of its file'
      }
    }
    $script:MAX++; $here = $PWD.ProviderPath.Replace('\', '/'); $ops = @(); Track-Write $here
    # stopped halfway it has to leave nothing half done: what takes long comes first and in memory, the check of each line that goes and the files as they will be
    $olds = @{}; foreach ($i in $ids) { if ($all[$i].op -cne 'remove') { $olds[$i] = Old-Line $all[$i].new } }
    $files = @(); $c = $null; $said = @(); $logs = @()
    foreach ($i in $ids) {
      $e = $all[$i]; $t = Where-Is $e.where; $pos = $e.line      # where the line stands now: later changes to the same file have moved it
      for ($j = $i + 1; $j -lt $all.Count; $j++) {
        $x = $all[$j]; if ($x.id -eq $want -or -not (Test-Counts $x $e $want)) { continue }
        if ($x.op -ceq 'add' -and $x.line -le $pos -and $x.undoes) { $pos++ } elseif ($x.op -ceq 'remove' -and $x.line -lt $pos) { $pos-- }
      }
      if (-not $c -or $c.t.file -cne $t.file) {
        if ($c -and $c.cut -and (Test-Emptied $c.t $c.n)) { $c.gone = $true; Add-Rest $c.n }
        $c = @{ where = $e.where; t = $t; n = Read-Note $t.file; miss = -not [IO.File]::Exists($t.file); cut = $false; gone = $false }; $files += $c
      }
      $n = $c.n; $k = -1
      if ($e.op -cne 'remove') {
        if ($pos -lt $n.lines.Count -and $n.lines[$pos] -ceq $e.new) { $k = $pos } else { $k = [Array]::LastIndexOf([object[]]$n.lines, $e.new) }
        $old = $olds[$i]; $say = Fact $old
      } else { $say = Fact $e.old }
      switch -CaseSensitive ($e.op) {
        'add' {
          $n.lines = @(for ($j = 0; $j -lt $n.lines.Count; $j++) { if ($j -ne $k) { $n.lines[$j] } })
          $c.cut = $true; Add-History 'remove' $k $want $e.where $old ''
          $done = "Undone: no longer saved: $say -> $($t.shown)"
        }
        'replace' {
          $n.lines[$k] = $e.old; Add-History 'replace' $k $want $e.where $old $e.old
          $by = -1; $u = $e.undoes; for ($j = $i - 1; $j -ge 0 -and $u; $j--) { if ($all[$j].id -eq $u) { $by = -$by; $u = $all[$j].undoes } }; $ops += , @($by, $e.new, $e.old)      # the correction is taken back; when the change was itself an undo, it counts again
          $done = "Undone: `"$say`" is `"$(Fact $e.old)`" again -> $($t.shown)"
        }
        'remove' {
          if ($c.miss -and -not $t.repo) {      # a removal emptied the file and took it away, this one or a later one, which kept what else was in it
            $x = $null; for ($j = $i; $j -lt $all.Count; $j++) { if ($all[$j].rest.Count -and (Test-Counts $all[$j] $e $want)) { $x = $all[$j] } }
            if ($x) { $n = @{ lines = $x.rest; bom = $x.form.Contains('b'); crlf = $x.form.Contains('c'); open = $x.form.Contains('n') } } else { $n.lines = Heading $t.name; $pos = 2 }
          }
          $c.miss = $false; $c.n = $n; $pos = [Math]::Min($pos, $n.lines.Count)
          $n.lines = @($n.lines | Select-Object -First $pos) + $e.old + @($n.lines | Select-Object -Skip $pos)
          Add-History 'add' $pos $want $e.where '' $e.old
          $done = "Undone: saved again: $say -> $($t.shown)"
        }
      }
      $logs += "- $TODAY $($t.name): undid change $want ($say)"; $said += $done
    }
    if ($c.cut -and (Test-Emptied $c.t $c.n)) { $c.gone = $true; Add-Rest $c.n }
    Write-Undo $files $said; $logs | ForEach-Object { Add-Log $_ }; $said
    Track-Write $here $ops -Tidy; if ($script:WAITS.Count) { "But not yet in $(@($script:WAITS | ForEach-Object { $_.shown }) -join ', '): it could not be written, another program may hold it. The next save or undo finishes that; until then undo takes back nothing else. Say so in one line."; return }
    Drop-Undo      # only now: stopped before this, undo asked again must not take back an older change
  } finally { Unlock-Notes }
}
function Invoke-Pause([string]$word) {
  $sid = Clean-Id $rest[0]
  if (-not $sid) { return 'self-improve: no session id given, nothing written' }
  $held = $word -ceq 'paused' -and (Lock-Notes)      # so that no note is written after this has answered
  try { [void][IO.Directory]::CreateDirectory("$SI/paused"); When-Free { [IO.File]::WriteAllText("$SI/paused/$sid", "$word $TODAY`n") } } finally { if ($held) { Unlock-Notes } }
  if ($word -ceq 'paused') { 'Saving paused for this session. Say "resume saving" to turn it back on.' } else { 'Saving resumed.' }
}

# ---------- hooks ----------
function Read-Hook { $script:HOOK = (New-Object IO.StreamReader([Console]::OpenStandardInput(), (New-Object Text.UTF8Encoding($false)))).ReadToEnd() }      # as bytes: the console's own encoding is an old code page
function Field([string]$k) { return [regex]::Match($script:HOOK, "`"$k`"\s*:\s*`"((?>[^`"\\]+|\\.)*)`"").Groups[1].Value.Replace('\\', '/') }
function Say([string]$t) { $b = $UTF8.GetBytes($t.TrimEnd() + "`n"); $o = [Console]::OpenStandardOutput(); $o.Write($b, 0, $b.Length); $o.Flush() }
function Mark-Session([string]$sid, [int]$days) {      # that there is such a session, for win/own.ps1. The marks go after a week, and DAYS more
  if ($sid -and [IO.Directory]::Exists($SI)) { try { [void][IO.Directory]::CreateDirectory("$SI/fails"); [IO.File]::WriteAllText("$SI/fails/$sid.at", ''); [IO.File]::SetLastWriteTimeUtc("$SI/fails/$sid.at", [DateTime]::UtcNow.AddDays($days)) } catch { } }
}
function Get-Welcome([string]$here) {      # on the first session: the settings file, and the text that shows the welcome with the line HERE in it
  if ([IO.File]::Exists($SETTINGS) -or [IO.File]::Exists($LOG)) { return '' }      # notes without either: kept from an earlier install, or from another computer; nothing was chosen here (mode_session_start in lib/session-start.sh)
  [void][IO.Directory]::CreateDirectory($SI); [void][IO.Directory]::CreateDirectory($RULES)
  [IO.File]::WriteAllText($SETTINGS, "mode: ask`ncap: 30`npage_refresh: on`nsecret_guard: on`n")
  return "self-improve: this is the first session since the plugin was installed. Do what the user asks as usual. Then end your first reply with the welcome below, word for word, once. Do not show it again in later replies.`n`n" +
    (Shared 'W1') + "`n$here`n" + (Shared 'W2') + "`n" + (Shared 'W3') +
    "`n`nThe setting is already ``mode: ask`` in $CONF_SHOWN/self-improve/settings.md, " + (Shared 'WELCOME_ASK') + " " + (Shared 'WELCOME_ANSWER')
}
$NO_BASH = 'This computer has no Git Bash: saving, undo and the check for secrets work, the weekly digest and some other parts need Git for Windows.'
function Old-Notes {      # notes in ~/.claude although Claude Code uses another folder: said once. ../lib/old-notes.sh copies them, here the note command does
  if ([IO.File]::Exists("$SI/old-notes.txt")) { return '' }
  $f = @(foreach ($d in "$CONF_OLD/rules", "$CONF_OLD/self-improve/notes") { if ([IO.Directory]::Exists($d)) { [IO.Directory]::GetFiles($d, '*.md') | Where-Object { (Test-Managed $_) -and @(Lines $_ | Where-Object { $_ -cmatch '\A- .*(told by user|found by Claude)' }).Count } } })
  if (-not $f.Count) { return '' }
  [void][IO.Directory]::CreateDirectory($SI); [IO.File]::WriteAllText("$SI/old-notes.txt", "asked $TODAY`n")
  return "`nself-improve: $($f.Count) files with notes lie in $CONF_OLD, which Claude Code does not load while CLAUDE_CONFIG_DIR is set. Up to version 0.2.138 the plugin saved there by mistake; they may also belong to the user's other setup, without that variable. End your first reply in this session with one or two lines that say so and ask whether to copy them to $CONF_SHOWN. Copy nothing before the user says yes. Then read these files and save each note with the note command under the same topic, a line found by Claude with --found and its check; never change or delete the originals: $($f -join ', ')"
}
function Invoke-SessionStart {
  Read-Hook; if ($script:HOOK.Contains('"agent_id"')) { return }
  $me = "$ROOT/hooks/win/si.ps1"
  $text = @"
self-improve: this computer has no Git Bash. Where one of its skills says ``bash ".../hooks/si.sh" <command> ...``, run ``& "$me" <command> ...`` in the PowerShell tool with the same options, before any other way the skill names. A fact goes in through a pipe:
@'
<the fact>
'@ | & "$me" note <topic> --session <session id>
Only note, history, undo, pause, resume, track, checked and try-skill are there (the steps of a skill are then PowerShell commands, as you ran them). For another command do what the skill says for a computer without bash; if it says nothing, tell the user in one line that this needs Git for Windows (https://git-scm.com/downloads/win). Otherwise do not mention any of this.
"@
  if ([IO.Directory]::Exists("$SI/fails")) { foreach ($f in [IO.Directory]::GetFiles("$SI/fails")) { if (([DateTime]::UtcNow - [IO.File]::GetLastWriteTimeUtc($f)).TotalDays -ge 8) { try { [IO.File]::Delete($f) } catch { } } } }      # marks of old sessions, as the bash script does
  $w = Get-Welcome $NO_BASH
  if ($w) { $text += "`n`n$w" }
  if ($CONF_OLD) { $text += "`nself-improve: CLAUDE_CONFIG_DIR is set, so Claude Code's folder here is $CONF. Wherever this plugin's rules, skills or reminders say ~/.claude or %USERPROFILE%\.claude, use $CONF instead." + (Old-Notes) }
  Say $text; Start-Track
}
function Came-Up([string]$m) {      # for the track record: which words of loaded topics the request M has. Which topics that makes is worked out when the turn ends (Topics-Of in track.ps1), so that nobody waits for it; the pattern in track.look is made there too
  if (-not [IO.File]::Exists("$SI/track.look")) { return }
  if ($m.Length -gt 40000) { $m = $m.Substring(0, 16000) + ' ' + $m.Substring($m.Length - 16000) }
  $has = [regex]::Matches($m, [IO.File]::ReadAllText("$SI/track.look")) -join ' . '
  if ($has) { $l = "$TODAY`t?`t$(Field 'cwd')`t$has`n"; try { [IO.File]::AppendAllText("$SI/track.new", $l) } catch { When-Free { [IO.File]::AppendAllText("$SI/track.new", $l) } } }
}
function Invoke-Prompt {      # the fixed reminder: what the bash script finds out about a request is not known here
  Read-Hook; $repo = Off-Repo (Field 'cwd'); $sid = Clean-Id (Field 'session_id')
  $owed = "$SI/welcome-pending"; try { $w = Get-Welcome $NO_BASH; if ($w) { [IO.File]::WriteAllText($owed, "owed`n$w") } } catch { }      # installed while this session was open: /reload-plugins starts no session, so the first message is the first run, also one that Claude Code sends, which starts a turn too; the welcome comes with the next request
  if ($script:HOOK -cmatch ('"prompt"\s*:\s*"' + (Shared 'SENT')) -or $script:HOOK.Contains((Shared 'SENT_END') + '"')) { return }      # sent by Claude Code or another session: no request, and no answer to what was proposed
  Mark-Session $sid 0; $yes = ''; $m = [regex]::Match($script:HOOK, '"prompt"\s*:\s*"((?>[^"\\]+|\\.)*)"').Groups[1].Value.Replace('\n', '\n ').Replace([string][char]0x2019, "'")
  if ($sid -and [IO.Directory]::Exists("$SI/fails")) {      # for Ok-Given in own.ps1: a new message, and whether it is itself a yes ("remember that ..."; the same patterns as in lib/prompt.sh)
    $s = '[ \t\n\r\f\v]'
    if ((Setting 'mode' 'auto') -ceq 'ask' -and $m -match "\A$s*((please|pls|ok|okay|also|and)(,|$s)+)*remember($s+this|$s+that)?(:|$s+(we$s+)?(never|always)$s|$s+that$s)" -and
        $m -notmatch "\A[^.!?]*\?|remember$s+that$s+(one|time|thing|day|bug|issue|problem|error|file|script|command|talk|idea|question|mistake)([^a-z]|\z)|(\A|[^a-z])(today|tonight|tomorrow|this$s+(time|once|week|session)|for$s+now|right$s+now)([^a-z]|\z)") { $yes = "yes`n" }
    try { [IO.File]::AppendAllText("$SI/fails/$sid.asks", "=`n$yes") } catch { $yes = '' }
  }
  if (Test-Paused $sid) { $off = 'saving is paused for this session' } elseif ($repo) { $off = "saving is switched off for this repo ($repo)" } else { $off = '' }
  $w = ''; if (-not $off -and [IO.File]::Exists($owed) -and [IO.File]::ReadAllText($owed) -cmatch '(?s)\Aowed\n(.+)') { $w = "`n`n" + $Matches[1]; [IO.File]::WriteAllText($owed, '') }
  if ($off) { Say "self-improve: $off at the user's request. Write nothing to notes, skills, the change log or the state file, and do not bring the plugin up. If the user tells you a fact you would normally save, add the one line ``Not saved: $off.`` and nothing more about it. One exception: if the user explicitly asks you to remember or save something, save that one thing with the note command and its ``--asked`` option, and end with the lines it prints." }
  else { Say ((Shared 'FALLBACK_HEAD') + (Shared 'FALLBACK_TAIL') + $(if ($yes) { ' This message asks you to remember something: save that with the capture-knowledge skill ' + (Shared 'ASKED_YES') + '.' }) + (Shared 'SILENCE') + $w); try { Came-Up $m } catch { } }
}

try {
  if ($cmd -cin 'note', 'undo', 'own-edit') { . "$PSScriptRoot/own.ps1" }
  if ($cmd -cin 'note', 'undo', 'session-start', 'page-refresh', 'track', 'checked') { . "$PSScriptRoot/track.ps1" }
  switch -CaseSensitive ($cmd) {
    'rules' { Say ([IO.File]::ReadAllText("$ROOT/context/standing-rules.md")) }
    'session-start' { Invoke-SessionStart }
    'prompt' { Invoke-Prompt }
    'page-refresh' { Invoke-TurnEnd }      # there is no page here, but a turn ends for the track record too
    { $_ -cmatch '\A[a-z]+-start\z' -and $_ -cnotin 'session-start', 'agent-start' } { . "$PSScriptRoot/apps/$($cmd -creplace '-start').ps1"; Invoke-AppStart }      # another app, with hooks of its own; agent-start is a command of si.sh
    'note' { Invoke-Note }
    'history' { Invoke-History }
    'undo' { Invoke-Undo }
    'pause' { Invoke-Pause 'paused' }
    'resume' { Invoke-Pause 'resumed' }
    'own-edit' { $script:OwnSince = $args[2]; Own-Edit ([string]$args[1]) }      # called by secret-guard.ps1 in ask mode: why the call has to be refused, or ''
    'try-skill' { . "$PSScriptRoot/try.ps1"; Invoke-Try }
    'track' { Invoke-Track }
    'checked' { Invoke-Checked }
    'sync' { 'Notes are not kept in step with other computers here: that needs Git for Windows (https://git-scm.com/downloads/win). Nothing was sent or fetched; what is saved here stays here.'; exit 64 }
    'stale' { 'No list is made here: that needs Git for Windows. Read the notes yourself: which ran out, name a file or command this repo no longer has, or are contradicted by a newer one?' }
    default { "This part of the plugin needs Git for Windows (https://git-scm.com/downloads/win). Here: note, history, undo, pause, resume, track, checked, try-skill."; exit 64 }
  }
} catch {
  if ($cmd -cin 'note', 'undo') { $(if ($script:WROTE) { 'The notes were changed, but the save did not finish, so undo may not know this change. Look at the file before you try again, and tell the user in one line: ' } else { 'Nothing changed: ' }) + $_.Exception.Message; exit 1 }
  throw
}
