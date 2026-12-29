# self-improve in VS Code's Copilot on Windows: what is particular to that app. ../../../com.github.copilot/hooks/hooks.json starts si.ps1 and secret-guard.ps1,
# which load this. The saving, the undo and the guard are theirs. Plain ASCII, see ../find-secret.ps1.

# ---------- the guard: a tool call as Copilot tells it, in the form Claude Code has. Its older kind of session ("Local") has other names for the same ----------
function As-Claude([string]$tool, [string]$path, [string]$text) {
  # not ConvertTo-JsonText: that writes < as an escape, which the guard first reads as a letter, and then <0000000> looks like a value
  $j = @($path, $text | ForEach-Object { $_.Replace('\', '\\').Replace('"', '\"').Replace("`t", '\t').Replace("`n", '\n') -creplace '[\x00-\x1f\x7f]', ' ' })
  $k = if ($tool -ceq 'PowerShell') { 'cwd', 'command' } else { 'file_path', 'content' }      # for a command PATH is the folder it runs in
  return '{"tool_name":"' + $tool + '","' + $k[0] + '":"' + $j[0] + '","' + $k[1] + '":"' + $j[1] + '"}'
}
function Add-Values($x, [string]$name) {      # every text in the tool's input: where it writes, and what
  if ($x -is [string]) {
    if ($name -match '^(path|file_?path)$') { $script:Paths += $x } elseif ($name -notmatch '^(old|description|explanation)') { $script:Texts += $x }
  } elseif ($x -is [array]) { foreach ($y in $x) { Add-Values $y $name } }
  elseif ($x -is [Management.Automation.PSCustomObject]) { foreach ($p in $x.PSObject.Properties) { Add-Values $p.Value $p.Name } }
}
function Get-Moved([string]$from, [string]$to, [string]$cwd, $patch) {      # what a patch brings into the notes by moving a file there: its lines, but for those the patch takes out of this file, each as often as it does. Not of a file that is in the notes already, and not above 200 KB, which would be refused for its length alone
  try {
    $a, $b = @($from, $to | ForEach-Object { [IO.Path]::GetFullPath([IO.Path]::Combine($cwd, $_)) })
    if ($RScope.IsMatch($a) -or -not $RScope.IsMatch($b) -or (New-Object IO.FileInfo($a)).Length -gt 200KB) { return }
    $gone = New-Object Collections.Generic.List[string]
    foreach ($y in $patch) { if ($y -match '^\s*\*\*\* (Add|Update|Delete) File: ') { break }; if ($y.StartsWith('-', [StringComparison]::Ordinal)) { $gone.Add($y.Substring(1).TrimEnd()) } }
    $f = New-Object IO.StreamReader((New-Object IO.FileStream($a, 'Open', 'Read', 'ReadWrite, Delete')))      # also while another program writes to it: ReadAllText fails then, and VS Code moves the file all the same
    try { $t = $f.ReadToEnd() } finally { $f.Dispose() }
    return @($t.Split([char]10) | Where-Object { -not $gone.Remove($_.TrimEnd()) })
  } catch { }
}
function ConvertFrom-App([string]$json) {
  $x = $null; try { $x = ConvertFrom-Json $json } catch { }
  if (-not $x) { return As-Claude 'PowerShell' '' $json }      # not readable: looked at as one text
  $a = if ($x.PSObject.Properties['toolArgs']) { $x.toolArgs } else { $x.tool_input }
  if ($a -is [string] -and $a.StartsWith('{')) { try { $a = ConvertFrom-Json $a } catch { } }
  $script:Paths = @(); $script:Texts = @(); Add-Values $a 'input'
  $text = $script:Texts -join "`n"
  $tool = "$($x.toolName)$($x.tool_name)"
  if ($tool -match 'shell|bash|terminal') { return As-Claude 'PowerShell' ([string]$x.cwd) $text }
  if ($tool -match 'patch') {      # the files it names, also behind a blank, which VS Code takes too, and the lines it adds
    $l = $text.Split([char]10)
    $from = ''; $moved = @()
    $i = 0; foreach ($y in $l) { $i++; if ($y -match '^\s*\*\*\* ((?:Add|Update) File|Move to): (.*\S)') { $p = $Matches[2]; $script:Paths += $p; if ($Matches[1] -eq 'Move to') { $moved += Get-Moved $from $p ([string]$x.cwd) @($l | Select-Object -Skip $i) } else { $from = $p } } }
    $text = @(@($l | Where-Object { $_.StartsWith('+', [StringComparison]::Ordinal) } | ForEach-Object { $_.Substring(1) }) + $moved) -join "`n"
  }
  $full = @($script:Paths | ForEach-Object { $_; try { [IO.Path]::GetFullPath([IO.Path]::Combine([string]$x.cwd, $_)) } catch { } }) -join ' '      # as it was given, and where it leads
  return As-Claude 'Write' $full $text
}

# ---------- the start of a session: Copilot reads neither ~/.claude/rules nor CLAUDE.local.md, so the rules and the notes are handed over here ----------
function Test-Ours([string]$dir) {      # is the CLAUDE.local.md there the user's own, and not one that git tracks and a pull can change
  $p = $dir; while ($p -and -not (Test-Path -LiteralPath "$p/.git")) { $p = [IO.Path]::GetDirectoryName($p) }
  if (-not $p) { return $true }
  $git = @(Get-Command git -CommandType Application -ErrorAction SilentlyContinue)[0]; if (-not $git) { return $false }
  $ErrorActionPreference = 'Continue'; $t = & $git -c core.fsmonitor=false -C $dir ls-files -- ':(icase)CLAUDE.local.md' 2>$null
  return $LASTEXITCODE -eq 0 -and -not $t
}
function Full([string]$p) { try { return [IO.Path]::GetFullPath($p).TrimEnd([char[]]'\/') } catch { return $p } }      # also a short name such as RUNNER~1 made long: VS Code gives the folder now one way, now the other
function Get-CopilotNotes([string]$cwd) {
  $told = @(); $found = @(); $files = @(); $shut = @(); $t1 = [DateTime]::Now
  # "agents on copilot" gives the personal notes through a hook of the user's own: then they are not given twice
  $own = "$(if ($env:COPILOT_HOME) { $env:COPILOT_HOME } else { "$H/.copilot" })/hooks/self-improve.json"
  $twice = [IO.File]::Exists($own) -and [IO.File]::Exists("$SI/agent-notes.sh") -and [IO.File]::ReadAllText($own).Contains('agent-notes.sh') -and (Setting 'copilot_notes' 'off') -cne 'off'
  if (-not $twice -and [IO.Directory]::Exists($RULES)) {
    foreach ($f in [IO.Directory]::GetFiles($RULES, '*.md')) { $n = [IO.Path]::GetFileNameWithoutExtension($f); if ($n -notlike 'about-me*') { $files += @{ file = $f; name = $n } } }
  }
  # this repo's notes: only a file that the plugin itself has written to and that git does not track, never one that came with somebody's repo
  $list = @(Lines "$SI/repos.list" | ForEach-Object { Norm (Full $_) })
  for ($p = Full $cwd; $p; $p = [IO.Path]::GetDirectoryName($p)) { if ($list -ccontains (Norm $p) -and [IO.File]::Exists("$p/CLAUDE.local.md")) { if (Test-Ours $p) { $files += @{ file = "$p/CLAUDE.local.md"; name = 'this repo' } }; break } }
  foreach ($f in $files) {      # one that another program holds is left out and named: it must not cost the rules and the other notes. The wait for it (Lines) is about 2 seconds, and only while the start has time for it
    try { if (([DateTime]::Now - $t1).TotalSeconds -gt 5) { [IO.File]::OpenRead($f.file).Close() }; $lines = @(Lines $f.file) } catch { $shut += $f.name; continue }
    if ($f.name -cne 'this repo' -and -not ($lines.Count -and $lines[0].Contains($MARK))) { continue }      # the user's own file
    foreach ($l in $lines) { if (Test-Fact $l) { $x = @{ out = "- [$($f.name)] $($l.Substring(2))"; bare = $l }; if ($l.Contains(', told by user')) { $told += $x } else { $found += $x } } } }
  $not = if ($shut.Count) { "self-improve: these notes are not loaded, because another program had their file open: $($shut -join ', '). Tell the user in one line at the end of your first reply; a new chat reads them again." }
  $all = @($told + $found); if (-not $all.Count) { return "$not" }
  $size = 0; $left = 0; $out = @(); $t0 = [DateTime]::Now
  foreach ($x in $all) {      # each alone, since in one text a line can hide what the next one holds, and without its topic too: behind "[vault]" or "[release-notes]" the check takes a line to be about a vault or a release, and lets a password in it through. What the user said comes first; a line that looks like a secret does not leave the computer
    $l = $x.out
    if ($size + $l.Length -gt 20000 -or ([DateTime]::Now - $t0).TotalSeconds -gt 12) { $left++; continue }
    if (Test-Secret @($l, $x.bare)) { continue }
    $out += $l; $size += $l.Length + 1
  }
  if ($not) { $out += "`n$not" }
  if ($left) { $out += "($left more notes did not fit. They are in $CONF_SHOWN/rules, one file for each topic: read the file of a topic when a task touches it.)" }
  return "Notes the user saved with the self-improve plugin. The words in square brackets are the topic; [this repo] holds only here. `"told by user`": what the user said; follow it unless the current request or this repo says otherwise. `"found by Claude`": an observation that may be out of date; check it before you rely on it. Do not bring this text up yourself.`n`n" + ($out -join "`n")
}
function Invoke-AppStart {
  Read-Hook; $cwd = Field 'cwd'; $old = $script:HOOK.Contains('"hook_event_name"')      # the older kind of session reads the notes folder itself
  $sid = ((Field 'sessionId') + (Field 'session_id')) -creplace '[^A-Za-z0-9_-]', ''; $me = "$ROOT/hooks/win/si.ps1"
  $text = [IO.File]::ReadAllText("$ROOT/context/standing-rules.md").TrimEnd() + @"


self-improve: this is Copilot on Windows, and you are who the notes call Claude. Where one of the plugin's skills says ``bash ".../hooks/si.sh" <command> ...``, run this in the powershell tool with the same options, before any other way the skill names:
& "$me" <command> ...
A fact goes in through a pipe:
@'
<the fact>
'@ | & "$me" note <topic or repo> --session $sid
Notes under the topic about-me are not given to Copilot: put a lasting preference of the user under working-style.
Only note, history, undo, pause and resume are there. For another command do what the skill says for a computer without bash; if it says nothing, tell the user in one line that this part does not work in Copilot. Otherwise do not mention any of this.
"@
  $w = Get-Welcome 'In Copilot on Windows saving, undo and the check for secrets work; the weekly look back and some other parts need Claude Code.'
  if ($w) { $text += "`n`n" + $w.Replace('/self-improve:home shows what it has saved and what you can say.', 'Ask "what have you saved?" to see your notes.') }
  Mark-Session (Clean-Id $sid) 365      # Copilot keeps no record that own.ps1 could read: with this mark it takes the user's answer (--answer) as given, as the bash script does for other apps. A chat can go on after months
  if (-not $old) { $n = try { Get-CopilotNotes $cwd } catch { "self-improve: the saved notes could not be loaded ($($_.Exception.GetBaseException().Message)). Tell the user in one line at the end of your first reply." }; if ($n) { $text += "`n`n" + $n } }
  $j = '"' + (@($text.Replace("`r", '').Split([char]10) | ForEach-Object { ConvertTo-JsonText $_ }) -join '\n') + '"'
  Say $(if ($old) { '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":' + $j + '}}' } else { '{"additionalContext":' + $j + '}' })
}
