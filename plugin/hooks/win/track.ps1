# self-improve on Windows without Git Bash: the track record of each note, ../lib/track.sh for PowerShell. si.ps1 loads it for the commands that need it.
# Same files and same counts: track.new (what came up since the last count), track.tsv (the record), track.keys (the telling words of each topic).
# Only here: track.look, those words as a pattern for the prompt hook, which writes down what it found of them (Came-Up in si.ps1); such a line has a "?" after its day.
# Plain ASCII, see find-secret.ps1.
$TRACK = "$SI/track.tsv"; $TNEW = "$SI/track.new"; $TKEYS = "$SI/track.keys"; $TLOOK = "$SI/track.look"

function Note-Key([string]$l) {      # the words a note is known by: without its "- " and its bracket
  $l = $l -creplace '^- ', ''; $m = [regex]::Matches($l, '\(20[0-9][0-9]-[0-9][0-9], (told by user|found by Claude)')
  if ($m.Count) { $l = $l.Substring(0, $m[$m.Count - 1].Index) }
  return $l.TrimEnd(' ', "`t")
}
function Track-Files([string]$dir) {      # every notes file, loaded, waiting or kept in a repo: @{ top = its topic, or its path; path }
  foreach ($d in $RULES, $COLD) { if ([IO.Directory]::Exists($d)) { foreach ($f in @([IO.Directory]::GetFiles($d, '*.md') | Sort-Object)) { @{ top = [IO.Path]::GetFileNameWithoutExtension($f); path = $f.Replace('\', '/') } } } }
  $seen = @{}
  foreach ($d in @(Lines "$SI/repos.list") + $dir.TrimEnd('/')) {
    $f = "$d/CLAUDE.local.md"; if (-not $d -or -not [IO.File]::Exists($f)) { continue }
    $k = Norm (Real $f); if (-not $seen[$k]) { $seen[$k] = $true; @{ top = $f; path = $f } }
  }
}
function Rec([string]$t) {      # the record of the note T, a new one when it has none
  $r = $null; if (-not $script:REC.TryGetValue($t, [ref]$r)) { $r = @{ note = $t; up = 0; last = ''; fixed = 0; checked = 0; when = '' }; $script:REC.Add($t, $r); $script:ORDER.Add($r) }
  return $r
}
function Later([string]$a, [string]$b) { if ([string]::CompareOrdinal($a, $b) -gt 0) { return $a }; return $b }
function Topics-Of([string]$found, [string]$cwd) {      # the loaded topics that a request with these words is about: it has the topic's name or two of its telling words (topic_hit and track_came in ../lib/related.sh)
  if ($found.StartsWith(' ', [StringComparison]::Ordinal)) { return }      # an empty match in front: a request to the plugin itself, see Write-Look
  $flat = " $($found.Replace('.', ' ')) "; $has = New-Object 'Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
  foreach ($w in $flat.Split(' ')) { if ($has.Add($w) -and $w -match 's\z') { [void]$has.Add($w.Substring(0, $w.Length - 1)) } }      # a word counts with or without a plural s
  foreach ($l in @(Lines $TKEYS)) {
    $name, $keys = $l.Split([char]9); if (-not $name) { continue }
    $repo = $name.Contains('/'); if ($repo -and -not "$cwd/".StartsWith(($name -creplace 'CLAUDE\.local\.md\z', ''), [StringComparison]::OrdinalIgnoreCase)) { continue }      # notes of one repo count there only
    if (-not ($has.Contains($name) -or $has.Contains(($name -replace 's\z', '')) -or ($name.Contains('-') -and $flat.IndexOf(" $($name.Replace('-', ' ')) ", [StringComparison]::OrdinalIgnoreCase) -ge 0))) {
      $hits = 0; foreach ($k in ([string]$keys).Split(' ')) { if ($k -and ($has.Contains($k) -or ($k.EndsWith('s') -and $has.Contains($k.Substring(0, $k.Length - 1))))) { $hits++ } }
      if ($hits -lt 2) { continue }
    }
    if ($repo -or [IO.File]::Exists("$RULES/$name.md")) { $name }
  }
}
function Write-Look($lines) {      # one pattern, since each step more costs a request a millisecond. At the start of a request to the plugin itself (the patterns of lib/prompt.sh) it matches nothing at all; then it takes names and telling words, those side by side as one, since a name may be written with blanks
  $words = @(foreach ($l in $lines) { $name, $keys = $l.Split([char]9); if (-not $name.Contains('/')) { $name; $name.Split('-') }; ([string]$keys).Split(' ') }) | Where-Object { $_ } | Sort-Object -Unique | ForEach-Object { [regex]::Escape($_) -replace 's\z', 's?' }
  if (-not $words) { if ([IO.File]::Exists($TLOOK)) { [IO.File]::Delete($TLOOK) }; return }
  $says = [IO.File]::ReadAllText("$ROOT/hooks/lib/prompt.sh"); $self = foreach ($k in 'page', 'plugin') { [regex]::Match($says, "(?m)^SAYS_$k='([^'\n]*)'").Groups[1].Value.Replace('[:space:]', ' \t\n\r\f\v') }
  $one = "(?:$($words -join '|'))s?(?![a-z0-9_-])"; Write-Note $TLOOK "(?i)\A(?=[\s\S]*?(?:$($self -join '|')))|(?<![a-z0-9_-])$one(?: $one)*" @{ open = $true }
}
function Read-Track([string]$dir, [string]$new, $ops) {      # the record with the lines of the file NEW counted in, then the operations: @(1 | -1 | 'check', old line, new line)
  $script:REC = New-Object 'Collections.Generic.Dictionary[string,object]' ([StringComparer]::Ordinal); $script:ORDER = New-Object Collections.Generic.List[object]; $script:SINCE = ''
  $first = $true
  foreach ($l in (Lines $TRACK)) {
    if ($first) { $first = $false; $script:SINCE = [string]$l.Split(' ')[2]; continue }
    $x = $l.Split([char[]]"`t", 6); if ($x.Count -lt 6) { continue }
    $r = Rec $x[5]; $r.up = [int]$x[0]; $r.last = $x[1]; $r.fixed = [int]$x[2]; $r.checked = [int]$x[3]; $r.when = $x[4]
  }
  if (-not $script:SINCE) { $script:SINCE = $TODAY }
  $script:LIVE = New-Object 'Collections.Generic.HashSet[string]' ([StringComparer]::Ordinal); $script:AT = New-Object 'Collections.Generic.Dictionary[string,object]' ([StringComparer]::Ordinal); $script:SEEN_FILES = @()
  foreach ($f in @(Track-Files $dir)) {
    $l = @(Lines $f.path); $own = @()
    if ($l.Count -and ($f.top.Contains('/') -or $l[0].Contains($MARK))) { foreach ($n in $l) { if (Test-Fact $n) { $k = Note-Key $n; [void]$script:LIVE.Add($k); $own += , @($k, $n) } } }
    if ($script:AT.ContainsKey($f.top)) { $script:AT[$f.top] += $own } else { $script:AT.Add($f.top, $own); $script:SEEN_FILES += $f.top }
  }
  foreach ($l in (Lines $new)) {
    $x = $l.Split([char]9); $once = New-Object 'Collections.Generic.HashSet[string]' ([StringComparer]::Ordinal)
    foreach ($t in $(if ($x.Count -gt 3 -and $x[1] -ceq '?') { Topics-Of $x[3] $x[2] } else { $x | Select-Object -Skip 1 })) {
      foreach ($k in $(if ($t.StartsWith('=', [StringComparison]::Ordinal)) { $t.Substring(1) } elseif ($script:AT.ContainsKey($t)) { foreach ($n in $script:AT[$t]) { $n[0] } })) {
        if ($script:LIVE.Contains($k) -and $once.Add($k)) { $r = Rec $k; $r.up++; $r.last = Later $r.last $x[0] }
      }
    }
  }
  foreach ($o in $ops) {
    $a = Note-Key $o[1]
    if ($o[0] -ceq 'check') { $r = Rec $a; $r.checked++; $r.when = $TODAY; continue }
    $b = Note-Key $o[2]; $r = Rec $b                      # a correction (1), or one taken back (-1): the record goes on under the new words
    if ($a -cne $b -and $script:REC.ContainsKey($a)) {
      $w = Rec $a; foreach ($k in 'up', 'fixed', 'checked') { $r[$k] = [Math]::Max($r[$k], $w[$k]) }; foreach ($k in 'last', 'when') { $r[$k] = Later $r[$k] $w[$k] }
      if (-not $script:LIVE.Contains($a)) { $w.up = $w.fixed = $w.checked = 0 }
    }
    $r.fixed = [Math]::Max($r.fixed + $o[0], 0)
  }
}
function Track-Write([string]$dir, $ops = @(), [switch]$Tidy) {      # count what came up since the last time, then the operations; Tidy only lets go of notes that are gone. The caller holds the note lock. A record that cannot be kept never stops a save
  $old = "$SI/track.old"; $moved = $false
  try {
    $came = [IO.File]::Exists($TNEW) -and (New-Object IO.FileInfo $TNEW).Length
    if (-not ($came -or $ops.Count -or ($Tidy -and [IO.File]::Exists($TRACK)))) { return }
    [IO.File]::Delete($old); if ($came) { When-Free { [IO.File]::Move($TNEW, $old) }; $moved = $true }      # out of the way first: a request that comes now starts a new file
    Read-Track $dir $old $ops
    $keep = New-Object 'Collections.Generic.HashSet[string]' ([StringComparer]::Ordinal); foreach ($l in (Lines $HIST)) { if ($l -cmatch '^[-+]- ') { [void]$keep.Add((Note-Key $l.Substring(1))) } }
    $was = $script:WROTE
    Write-Note $TRACK (@("# since $($script:SINCE)") + @(foreach ($r in $script:ORDER) { if (($script:LIVE.Contains($r.note) -or $keep.Contains($r.note)) -and $r.up + $r.fixed + $r.checked -gt 0) { "$($r.up)`t$($r.last)`t$($r.fixed)`t$($r.checked)`t$($r.when)`t$($r.note)" } }))
    $moved = $false; $script:WROTE = $was; [IO.File]::Delete($old)
  } catch { if ($moved) { try { [IO.File]::AppendAllText($TNEW, [IO.File]::ReadAllText($old), $UTF8); [IO.File]::Delete($old) } catch { } } }
}
function Track-Keys([string]$dir) {      # up to ten telling words of each topic that is loaded, for the next request; topic_keys in ../lib/layers.sh
  $stop = [regex]::Match([IO.File]::ReadAllText("$ROOT/hooks/lib/layers.sh"), "(?m)^STOP_WORDS='([^']*)'").Groups[1].Value; $out = @()
  $was = @(Lines $TKEYS); $when = [IO.File]::GetLastWriteTimeUtc($TKEYS); $again = $false      # only a file that changed is read again, or one whose folder did: an older copy put in its place brings its old date along
  foreach ($f in @(Track-Files $dir)) {
    if ($f.path.StartsWith("$COLD/", [StringComparison]::OrdinalIgnoreCase) -or $f.top -cmatch '^(self-improve-.*|(working-style|conventions|about-me)(-notes)?)$') { continue }
    if ([IO.File]::GetLastWriteTimeUtc($f.path) -lt $when -and [IO.Directory]::GetLastWriteTimeUtc([IO.Path]::GetDirectoryName($f.path)) -lt $when) { $same = @($was | Where-Object { $_.StartsWith("$($f.top)`t", [StringComparison]::Ordinal) }); if ($same.Count) { $out += $same[0]; continue } }
    $l = @(Lines $f.path); if (-not $l.Count -or -not ($f.top.Contains('/') -or $l[0].Contains($MARK))) { continue }
    $again = $true; $seen = " $($f.top) $($f.top.Replace('-', ' ')) "; $keys = @(); $facts = 0
    foreach ($n in $l) {
      if (-not (Test-Fact $n)) { continue }
      $facts++; $picked = 0
      foreach ($w in ((Fact $n) -creplace '[^A-Za-z0-9_]', ' ').ToLowerInvariant().Split([char[]]' ', [StringSplitOptions]::RemoveEmptyEntries)) {
        if ($w.Length -lt 4 -or $w -cmatch '^[0-9_]+$' -or $stop.Contains(" $w ") -or $seen.Contains(" $w ") -or $seen.Contains(" ${w}s ") -or $seen.Contains(" $($w -creplace 's\z', '') ")) { continue }
        $seen += "$w "; $keys += $w; $picked++; if ($picked -ge 3) { break }
      }
    }
    if ($facts) { $out += "$($f.top)`t" + (@($keys | Select-Object -First 10) -join ' ') }
  }
  if ($again -or ($out -join "`n") -cne ($was -join "`n")) { Write-Note $TKEYS $out; Write-Look $out } elseif ($out.Count -and -not [IO.File]::Exists($TLOOK)) { Write-Look $out }      # also with the same words: its date says which files were read
}

# ---------- commands ----------
function Top-Of([string]$dir) {      # the repo's folder, or DIR itself
  $p = $dir; while ($p -and -not (Test-Path -LiteralPath "$p/.git")) { $p = ([string][IO.Path]::GetDirectoryName($p)).Replace('\', '/').TrimEnd('/') }
  if ($p) { return $p }; return $dir
}
function Invoke-Track {      # track [topic|repo] [dir]: each note as it stands in its file, with its record; reads only
  $want = ([string]$rest[0]) -creplace '\.md\z', ''; $dir = $(if ($rest[1]) { $rest[1] } else { $PWD.ProviderPath }).Replace('\', '/').TrimEnd('/')
  if ($want -ceq 'repo') { $dir = Top-Of $dir; $want = "$dir/CLAUDE.local.md" }
  Read-Track $dir $TNEW @(); $times = { param($n) "$n time" + $(if ($n -ne 1) { 's' }) }
  "Track record since $($script:SINCE). Came up: in requests that name the topic or two of its telling words."
  foreach ($t in $script:SEEN_FILES) {
    if (-not $script:AT[$t].Count -or ($want -and $want -cne $t)) { continue }
    "`n[$t" + $(if (-not $t.Contains('/')) { '.md' }) + ']'
    foreach ($n in $script:AT[$t]) {
      $r = $null; $o = @(if ($t -cmatch '^(working-style|conventions|about-me)(-notes)?$') { 'holds for every request' })
      if ($script:REC.TryGetValue($n[0], [ref]$r)) {
        if ($r.up) { $o += "came up $(& $times $r.up), last $($r.last)" }; if ($r.fixed) { $o += "corrected $(& $times $r.fixed)" }; if ($r.checked) { $o += "re-checked $(& $times $r.checked), last $($r.when)" }
      }
      "$($n[1]) [" + $(if ($o.Count) { $o -join '; ' } else { 'has not come up yet' }) + ']'
    }
  }
}
function Invoke-Checked {      # checked [dir]: the notes piped in, one per line as they stand in their files, were compared with the repo just now and still hold
  $give = @(); foreach ($l in (($piped | ForEach-Object { [string]$_ }) -join "`n").Split([char]10)) { $k = Note-Key ($l -creplace '^\ufeff', '').TrimEnd("`r"); if ($k -and $give -cnotcontains $k) { $give += $k } }
  if (-not $give.Count) { return 'Nothing noted: pipe in the notes that still hold, one per line.' }
  $dir = Top-Of $(if ($rest[0]) { $rest[0] } else { $PWD.ProviderPath }).Replace('\', '/').TrimEnd('/'); $hit = @()
  if (-not (Lock-Notes)) { return 'Nothing noted: another session is writing notes and did not finish. Try again.' }
  try {
    foreach ($f in @(Track-Files $dir)) {
      $n = Read-Note $f.path; $changed = $false; if (-not $n.lines.Count -or -not ($f.top.Contains('/') -or $n.lines[0].Contains($MARK))) { continue }
      for ($i = 0; $i -lt $n.lines.Count; $i++) {
        if (-not (Test-Fact $n.lines[$i])) { continue }
        $k = Note-Key $n.lines[$i]; if ($give -cnotcontains $k) { continue }
        if ($hit -cnotcontains $k) { $hit += $k }
        if ($n.lines[$i].Substring(2 + $k.Length) -cmatch '^(\s*\()20[0-9][0-9]-[0-9][0-9](, found by Claude.*)$') {      # the month of a found line says when it was last true; that of a told line when it was told
          $new = "- $k$($Matches[1])$($TODAY.Substring(0, 7))$($Matches[2])"; if ($new -cne $n.lines[$i]) { $n.lines[$i] = $new; $changed = $true }
        }
      }
      if ($changed) { Write-Note $f.path $n.lines $n }
    }
    Track-Write $dir @(foreach ($k in $hit) { , @('check', $k, '') })
  } finally { Unlock-Notes }
  "Noted as re-checked: $($hit.Count) of $($give.Count)."
  foreach ($k in $give) { if ($hit -cnotcontains $k) { "Not in the notes in these words: $k" } }
}
function Notes-Moved([string]$dir) {      # was a notes file changed since the record was written? One that was deleted, renamed or replaced by an older copy shows no new date, but its folder does. Dates only: reading every note to find out took 170 ms
  if (-not [IO.File]::Exists($TRACK)) { return $true }
  $when = [IO.File]::GetLastWriteTimeUtc($TRACK); $own = "$($dir.TrimEnd('/'))/CLAUDE.local.md"
  foreach ($p in $HIST, $RULES, $COLD) { if ([IO.File]::GetLastWriteTimeUtc($p) -ge $when) { return $true } }
  if ([IO.File]::Exists($own) -and [IO.File]::GetLastWriteTimeUtc($dir) -ge $when) { return $true }
  foreach ($d in $RULES, $COLD) { if ([IO.Directory]::Exists($d)) { foreach ($p in [IO.Directory]::GetFiles($d, '*.md')) { if ([IO.File]::GetLastWriteTimeUtc($p) -ge $when) { return $true } } } }
  foreach ($p in @($own) + @(foreach ($d in @(Lines "$SI/repos.list")) { if ($d) { "$d/CLAUDE.local.md" } })) { if ([IO.File]::GetLastWriteTimeUtc($p) -ge $when) { return $true } }      # the year 1601 when there is none
  $known = $false
  foreach ($l in @(Lines $TKEYS)) { $name = $l.Split([char]9)[0]; if ($name.Contains('/')) { if (-not [IO.File]::Exists($name) -or [IO.File]::GetLastWriteTimeUtc($name) -ge $when) { return $true }; if ($name -ceq $own) { $known = $true } } }      # a repo's notes that are gone
  # nothing changed: are the telling words from after that, and with those of this repo?
  $script:KEYS_HOLD = [IO.File]::Exists($TLOOK) -and [IO.File]::GetLastWriteTimeUtc($TKEYS) -ge $when -and ($known -or -not [IO.File]::Exists($own))
  return $false
}
function Invoke-TurnEnd {      # the end of a turn, which nobody waits for: what came up is counted before a file can be renamed or edited by hand
  Read-Hook; if ($script:HOOK.Contains('"agent_id"') -or -not [IO.Directory]::Exists($SI)) { return }
  $dir = $(if ($env:CLAUDE_PROJECT_DIR) { $env:CLAUDE_PROJECT_DIR } else { Field 'cwd' }).Replace('\', '/')
  $script:KEYS_HOLD = $false; $moved = Notes-Moved $dir; $had = [IO.File]::Exists($TRACK)
  if (([IO.File]::Exists($TNEW) -or ($moved -and $had)) -and (Lock-Notes)) { try { Track-Write $dir -Tidy } finally { Unlock-Notes } }      # also when no note came up: a line taken out by hand may have held a secret
  if ($KEYS_HOLD) { return }
  $began = [DateTime]::UtcNow; Track-Keys $dir
  if ([IO.File]::Exists($TKEYS) -and [IO.File]::GetLastWriteTimeUtc($TKEYS) -lt $began) { [IO.File]::SetLastWriteTimeUtc($TKEYS, $began) }      # looked at and still right: the next turn need not look again
}
function Start-Track {      # at a session's start: the telling words, and a day with no topic, so that the end of the first turn lets go of notes that are gone
  if (-not [IO.Directory]::Exists($SI)) { return }
  $dir = $(if ($env:CLAUDE_PROJECT_DIR) { $env:CLAUDE_PROJECT_DIR } else { Field 'cwd' }).Replace('\', '/')
  if ([IO.File]::Exists($TNEW) -and (Lock-Notes)) { try { Track-Write $dir } finally { Unlock-Notes } }      # what the last turn did not come to, while the words are still those it was asked with
  Track-Keys $dir; if ([IO.File]::Exists($TRACK)) { [IO.File]::AppendAllText($TNEW, "$TODAY`n") }
}
