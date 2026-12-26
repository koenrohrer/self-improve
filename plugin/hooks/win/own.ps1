# self-improve helper on Windows without Git Bash: ../lib/own.sh for PowerShell. In ask mode, what the user told changes only after their answer; what counts
# as one is explained there. si.ps1 loads this file. Same questions in the same order as there, same words (dev/test_windows.py compares them).
$O_TAG = '\A<(tick|channel|[a-z]+[-_][a-z_-]*)([ >]|\\[nrt])'      # OWN_TAG in own.sh
$O_DOWN = '\ud83d\udc4e|\u274c|\ud83d\uded1|\u26d4|\ud83d\udeab|\u270b|\ud83d\ude45'      # OWN_DOWN in words.sh
$O_GLAD = '\ud83d\udc4d|\ud83d\udc4c|\u2705|\u2714|\ud83d\ude4c|\ud83d\udcaf|\ud83d\ude80|\ud83c\udf89|\ud83c\udd97|\ud83d\udc4f|\u2764|\ud83d\ude4f|\ud83e\udd1d|\ud83e\udee1|\ud83d\ude0d|\ud83e\udd29|\ud83d\udcaa|\ud83d\udd25'      # OWN_GLAD there
$script:O_WORDS = $null
function Own-Word([string]$name) {      # a list or pattern of lib/words.sh, with the ones it is made of put in
  if ($null -eq $script:O_WORDS) {
    $h = New-Object 'Collections.Generic.Dictionary[string,string]'; $t = [IO.File]::ReadAllText("$ROOT/hooks/lib/words.sh").Replace("`r", '')
    foreach ($m in [regex]::Matches($t, '(?:(?m:^)|(?<="); )(OWN_[A-Z]+)(\+?)="([^"\n]*)"')) {
      $v = $m.Groups[3].Value; foreach ($k in @($h.Keys)) { $v = $v.Replace('${' + $k + '}', $h[$k]) }
      if ($v -cmatch '\$[{A-Za-z_]') { throw 'words.sh: not read' }      # a name that was not put in; a "$" by itself is the end of the text
      $k = $m.Groups[1].Value; $h[$k] = if ($m.Groups[2].Value) { $h[$k] + $v } else { $v }
    }
    $script:O_WORDS = $h
  }
  $v = $script:O_WORDS[$name]; if (-not $v) { throw 'words.sh: not read' }; return $v      # an error is a refusal
}
function Own-No { return Own-Word 'OWN_NO' }      # the words of a no
$script:O_RE = New-Object 'Collections.Generic.Dictionary[string,object]'
function Own-Regex([string]$re) {      # the long ones are asked for many times
  if (-not $script:O_RE.ContainsKey($re)) { $script:O_RE[$re] = New-Object Text.RegularExpressions.Regex($re, 'CultureInvariant, Singleline', [TimeSpan]::FromSeconds(3)) }; return $script:O_RE[$re]
}
$O_S = '[ \t\n\r\f\v]'; $O_STR = '"((?>[^"\\]+|\\.)*)"'      # a blank, and a string in JSON
function Has([string]$t, [string]$re, [int]$seconds = 3) { return (New-Object Text.RegularExpressions.Regex($re, 'IgnoreCase, CultureInvariant, Singleline', [TimeSpan]::FromSeconds($seconds))).IsMatch($t) }      # \z where the bash script has $. Out of time is an error, and that a refusal
function Own-Line([string]$l) {      # told by the user, and not given to the team since: about such a line the team's word holds
  return (Test-Fact $l) -and $l.Contains(', told by user') -and $l -cnotmatch '\([^()]*, told by user, shared with the team\)\s*\z'
}
function Own-Shown([string]$l) { $f = Fact $l; if (Test-Secret $f) { return '(not repeated: it looks like it holds a secret, or could not be checked)' }; return $f }
function Own-Small([string]$t) { foreach ($c in 65..90) { $t = $t.Replace([char]$c, [char]($c + 32)) }; return $t }
function Own-Plain([string]$t) {      # its words, one space around each: a quote may differ in its commas. Only A to Z change to small letters, as in the bash script
  $t = Own-Small ($t.Replace('\n', ' ').Replace('\r', ' ').Replace('\t', ' '))
  $t = [regex]::Replace([regex]::Replace($t, $O_DOWN, ' no '), '[\ud800-\udbff][\udc00-\udfff]|\ufe0f', ' $0 ')      # a thumbs down is a no, and a sign is a word of its own
  $t = [regex]::Replace($t, '[ \t\n\r\f\v!-/:-@\[-`{-~\u2000-\u203f\u00b4\u02bc]+', ' ').Trim(' '); if ($t -cmatch '\A(pass|i pass|im good|i m good|i m good thanks|im good thanks)\z') { return ' no ' }; if ($t) { return " $t " }; return ' '
}
function Told-Words([string]$t) {      # the words worth looking for (told_words in si.sh)
  $stop = Shared 'TOLD_STOP'; $kw = @()
  foreach ($w in ($t.ToLowerInvariant() -creplace '[^a-z0-9]', ' ').Split(' ')) {
    if ($w.Length -lt 3 -or $w -cnotmatch '[a-z]' -or $stop.Contains(" $w ")) { continue }
    $cut = if ($w -cmatch 'ing\z') { if ($w.Length -ge 7) { 3 } } elseif ($w -cmatch 'e[ds]\z') { if ($w.Length -ge 6) { 2 } } elseif ($w -cmatch '[^s]s\z') { if ($w.Length -ge 5) { 1 } }
    $s = $w.Substring(0, $w.Length - [int]$cut)
    if ($kw -cnotcontains $s) { $kw += $s; if ($kw.Count -ge 8) { break } }
  }
  return $kw
}
function Own-Said([string]$l) {      # of a tool's result only what the user said with their no or their yes, as OWN_SAID in own.sh
  if ($l.Contains('"holdsPersonsWords":true')) { return '"refused"' }
  $x = '},{"type":"text","text":"'; if (-not $l.Contains($x)) { return '' }
  $k = $l.IndexOf(',"toolUseResult":', [StringComparison]::Ordinal); if ($k -ge 0) { $l = $l.Substring(0, $k) }
  $k = if ($l.Contains('"type":"tool_result","content":"')) { $l.IndexOf($x, [StringComparison]::Ordinal) } else { $m = [regex]::Match($l, '(\]|"is_error":[a-z]*|"tool_use_id":"[^"]*")(?=' + [regex]::Escape($x) + ')'); if ($m.Success) { $m.Index + $m.Length } else { -1 } }
  if ($k -lt 0) { return '' }; return '"allowed","text":"' + $l.Substring($k + $x.Length)
}
$O_F = '(?:"(?>[^"\\]+|\\.)*":(?:"(?>[^"\\]+|\\.)*"|[^\[\]"{},]*),)*?'      # fields with a plain value
function Own-Kind([string]$l) {      # whose row it is, by its own fields, as OWN_KIND in own.sh: 'user', 'assistant', '' for none of both, 'refused' when it cannot be told; or the words of a message typed while Claude works
  if ($l -cmatch "\A\{$O_F(?:`"type`":`"user`"|`"message`":\{$O_F`"role`":`"user`")") { return 'user' }
  if ($l -cmatch "\A\{$O_F(?:`"type`":`"assistant`"|`"message`":\{)") { return 'assistant' }
  if ($l -cmatch "\A\{$O_F`"attachment`":\{$O_F`"type`":`"queued_command`"") {
    if (-not $l.Contains('"commandMode":"prompt"')) { return '' }
    $k = $l.IndexOf(',"rendered":', [StringComparison]::Ordinal); if ($k -ge 0) { $l = $l.Substring(0, $k) }
    $k = $l.LastIndexOf(',"prompt":', [StringComparison]::Ordinal); if ($k -lt 0) { return '' }
    return $(if ($l.Substring(0, $k) -cmatch '"origin":\{[^}]*"kind":"human"') { '"queued":{"content":' } else { '"unsure":{"content":' }) + $l.Substring($k + 10)
  }
  if ($l -cmatch "\A\{$O_F`"(?:type`":`"attachment`"|attachment`":\{)") { if ($l.Contains('"type":"queued_command"')) { return 'refused' }; return '' }
  if ($l -cmatch "\A\{$O_F`"type`":`"") { return '' }
  if ($l.Contains('"role":"assistant"')) { return 'assistant' }; return 'refused'
}
function Own-Talk([string]$sid, [bool]$late = $false, [long]$from = 0) {      # reads the record, from byte FROM on, and goes through it with Own-Turns; false without one, and with TkBad when it cannot be read to its end: then what was read so far is no answer
  $script:TkBad = $true; $script:TkRows = @(); $f = ''
  try { $dirs = @()
  if ([IO.Directory]::Exists("$H/.claude/projects")) {
    $dirs = [IO.Directory]::GetDirectories("$H/.claude/projects"); [Array]::Sort($dirs, [StringComparer]::Ordinal)
    foreach ($d in $dirs) { if ([IO.File]::Exists("$d/$sid.jsonl")) { $f = "$d/$sid.jsonl"; break } }
  }
  if (-not $f) { foreach ($d in $dirs) { [void][IO.Directory]::GetFiles($d, "$sid.jsonl") }; $script:TkBad = $false; return $false }      # a folder that cannot be opened is an error here
  $rows = New-Object Collections.Generic.List[string]; $s = New-Object IO.FileStream($f, 'Open', 'Read', 'ReadWrite, Delete'); $size = $s.Length; [void]$s.Seek($from, 'Begin'); $r = New-Object IO.StreamReader($s, (New-Object Text.UTF8Encoding($false)))      # Claude Code may be writing to it
  try {
    while ($null -ne ($l = $r.ReadLine())) {
      $u = $l.Contains('"type":"queued_command"'); $k = if ($u -or $l.Contains('"type":"user"')) { 0 } else { $l.IndexOf('"role":"assistant"', [StringComparison]::Ordinal) }
      if ($k -lt 0 -or ($k -gt 0 -and $l.IndexOf('"type":"text"', $k, [StringComparison]::Ordinal) -lt 0)) { continue }
      if ($l.Length -gt 4000) {      # a big row is made small or left out at once, so that a long record stays out of memory
        if ($l.Contains('"type":"base64"')) { $l = [regex]::Replace($l, '"data":"[A-Za-z0-9+/=]*"', '"data":""') }      # of a picture nothing
        if ($l.Contains('"tool_use_id"') -and -not $l.Contains('"toolUseResult":{"questions"') -and -not $l.Contains('"holdsPersonsWords":true') -and -not $l.Contains('"type":"text","text":"')) { continue }
      }
      $rows.Add($l)
    }
    if ($s.Length -lt $size) { return $false }      # it got shorter meanwhile
  } finally { $r.Close() }
  # only the last 300 count, so whose row it is is asked from the end on: asking it of each took a fifth of a second in a long session
  $last = New-Object Collections.Generic.List[string]
  for ($i = $rows.Count - 1; $i -ge 0 -and $last.Count -lt 300; $i--) {
    $l = $rows[$i]
    if ($l.Contains('"isSidechain":true') -or $l.Contains('"isMeta":true') -or $l.Contains('"isCompactSummary":true') -or $l.Contains('"type":"api-request-blob"')) { continue }      # the last one: newer records keep copies of earlier messages in between
    $m = $l.IndexOf('"origin":{', [StringComparison]::Ordinal); if ($m -ge 0 -and -not $l.Contains('"tool_use_id"') -and ($l -cnotmatch '"origin":\{[^}]*"kind":"human"' -or $l -cmatch '"origin":\{[^}]*"kind":"(?!human")')) { continue }      # where the record says who sent a message, only a person's counts
    if ($l.Contains('"type":"base64"')) { $l = [regex]::Replace($l, '"data":"[A-Za-z0-9+/=]*"', '"data":""') }      # of a picture nothing
    if ($l.Contains('"tool_use_id"') -and -not $l.Contains('"toolUseResult":{"questions"') -and -not $l.Contains('"holdsPersonsWords":true') -and -not $l.Contains('"type":"text","text":"')) { continue }      # a tool's result with nothing said in it: most of a long record
    $kind = Own-Kind $l; if (-not $kind) { continue }
    if ($kind -ceq 'assistant') { $l = '"assistant"' + $l } elseif ($kind -ceq 'refused') { $l = '"refused"' } elseif ($kind -cne 'user') { $l = $kind }
    elseif ($l.Contains('"tool_use_id"') -and (-not $l.Contains('"toolUseResult":{"questions"') -or $l.IndexOf('"toolUseResult":', [StringComparison]::Ordinal) -ne $l.LastIndexOf('"toolUseResult":', [StringComparison]::Ordinal))) { $l = Own-Said $l; if (-not $l) { continue } }
    $last.Add($l)
  }
  $last.Reverse()
  $script:TkRows = $last.ToArray(); Own-Turns $late; $script:TkBad = $false; return $true
  } catch { return $false }
}
function Own-Turns([bool]$late = $false, [int]$end = 0) {      # after Own-Talk: TkN messages of the user's, TkLast the latest, TkSaid what was replied between the last two; TkQ and TkA the questions and answers when it came from the question dialog, TkAsk what was offered there, TkPick what was picked beside a reply of their own, TkNote the notes they added to their answers, and what they said since when they refused or allowed a tool (a no, when the message was not read to its end). TkQueued when the latest was typed while Claude worked; with $late such messages are none of their own: TkLate holds what they say behind the latest other one, and like a note it can only stop
  # only the last two messages count, but for TkAll: of a long record the last 40 rows do, when two of them are messages, and Own-All makes TkAll whole
  if (-not $end -and $script:TkRows.Count -gt 60) { Own-Turns $late 40; if ($script:TkN -ge 2) { return } }
  $rows = $script:TkRows; $script:TkMode = $late; $script:TkWhole = $true; if ($end -gt 0 -and $rows.Count -gt $end) { $rows = $rows[($rows.Count - $end)..($rows.Count - 1)]; $script:TkWhole = $false }
  $script:TkN = 0; $script:TkLast = ''; $script:TkSaid = ''; $script:TkQ = @(); $script:TkA = @(); $script:TkAsk = ''; $script:TkPick = ''; $script:TkNote = ''; $script:TkLate = ''; $script:TkQueued = $false; $script:TkAll = New-Object Collections.ArrayList; $said = New-Object Text.StringBuilder
  $sent = '\A(' + (Shared 'SENT') + '|.*' + (Shared 'SENT_END') + '\z)'; $sent = New-Object Text.RegularExpressions.Regex($sent, 'Singleline, CultureInvariant')      # by Claude Code or another session, not by the user
  foreach ($l in $rows) {
    $k = if ($l.StartsWith('{', [StringComparison]::Ordinal)) { $l.LastIndexOf('"toolUseResult":{"questions"', [StringComparison]::Ordinal) } else { -1 }; if ($k -ge 0) { $l = $l.Substring($k) }
    $cut = $false; if ($l.Length -gt 6000) { $b = [Text.Encoding]::UTF8.GetBytes($l); if ($b.Length -ge 20000) { $cut = $true; $l = [Text.Encoding]::UTF8.GetString($b, 0, 20000); $k0 = $l.Length - $l.TrimEnd('\').Length; if ($k0 % 2) { $l = $l.Substring(0, $l.Length - 1) } } }      # a backslash at the cut belongs to the next letter
    $u = $l.StartsWith('"queued"', [StringComparison]::Ordinal); $x = $l.StartsWith('"unsure"', [StringComparison]::Ordinal)
    $q = @(); $w = @(); $o = ''; $p = ''; $n = ''; $l += '"'      # a long one is cut, and closed again
    # said with a no or a yes to a command, a file change or a plan: no message of its own, and like a note it can only stop
    if ($l.StartsWith('"refused"', [StringComparison]::Ordinal)) { $script:TkNote += ' no'; continue }
    if ($l.StartsWith('"allowed"', [StringComparison]::Ordinal)) {
      $e = 0; foreach ($m in [regex]::Matches($l, "`"text`"$O_S*:$O_S*$O_STR", 'Singleline')) { $e = $m.Index + $m.Length; if ($m.Groups[1].Value -cnotmatch $O_TAG -and -not $sent.IsMatch($m.Groups[1].Value)) { $script:TkNote += ' ' + $m.Groups[1].Value } }      # not what the app adds ("<system-reminder>...")
      if (-not $l.Substring($e).StartsWith('}]}', [StringComparison]::Ordinal)) { $script:TkNote += ' no' }; continue      # not closed behind the last one: it is cut, and may go on with a no
    }
    if ($l.StartsWith('"assistant"', [StringComparison]::Ordinal)) { [void]$said.Append(' ' + [regex]::Match($l, "`"text`"$O_S*:$O_S*$O_STR", 'Singleline').Groups[1].Value); continue }
    if ($k -ge 0) {      # answered in Claude Code's question dialog: only what was picked or typed, not the question
      $a = $l.Substring(28); $all = $a; $v = ''
      $k = $a.IndexOf('"answers":{', [StringComparison]::Ordinal); if ($k -ge 0) { $o = $a.Substring(0, $k); $a = $a.Substring($k + 11) } else { $o = $a }
      foreach ($m in [regex]::Matches($all, "[{,]`"notes`":$O_STR", 'Singleline')) { if ($m.Groups[1].Length) { $n += ' ' + $m.Groups[1].Value } }      # a note can only stop it as well, also one where nothing was picked
      while (($m = [regex]::Match($a, "\A,?$O_STR`:($O_STR|\[(?:$O_STR(?:,$O_STR)*)?\])", 'Singleline')).Success) { $v += " $($m.Groups[2].Value)"; $q += '"' + $m.Groups[1].Value + '"'; $w += $m.Groups[2].Value; $a = $a.Substring($m.Length) }
      # closed with a reply of the user's own: that is the message, like a typed one, and what they had picked can only stop it. It stands behind the answers: a question can be called "response" too. Answers that cannot be read to their end, or a row that is cut, may go on with a no
      $r = ''; if ($a.StartsWith('}', [StringComparison]::Ordinal)) { $m = [regex]::Match($a, ",`"response`":$O_STR", 'Singleline'); if ($m.Success) { $r = ' ' + $m.Groups[1].Value } }
      if (-not $a.StartsWith('}', [StringComparison]::Ordinal) -or -not $a.EndsWith('}"', [StringComparison]::Ordinal)) { $r += ' no' }
      [void]$said.Append($(if ($r -or $n) { " $o" } else { " $all" }))
      foreach ($m in [regex]::Matches($o, "`"question`":$O_STR", 'Singleline')) { $a = '"' + $m.Groups[1].Value + '"'; if ($q -cnotcontains $a) { $q += $a; $w += '""' } }      # one left open has no answer there
      $v = $v.Replace('[', ' ').Replace(']', ' '); if ($r) { $p = "$v "; $v = $r; $q = @(); $w = @() }; if ($n -and -not $v) { $v = ' ' }
    } else {
      $m = [regex]::Match($l, "`"content`"$O_S*:$O_S*$O_STR", 'Singleline'); $v = $m.Groups[1].Value; if ($m.Success -and $sent.IsMatch($v)) { continue }
      if ($cut -and $m.Success -and $m.Index + $m.Length -eq $l.Length) { $n = ' no' }      # it is cut, and may go on with a no
      if (-not $m.Success) {      # in parts: what an editor adds ("<ide_opened_file>...") stands in front of the user's words
        $by = $false; $e = 0
        foreach ($m in [regex]::Matches($l, "`"text`"$O_S*:$O_S*$O_STR", 'Singleline')) {
          $a = $m.Groups[1].Value; $e = $m.Index + $m.Length
          if ($a -cmatch '\A<command-') { $v += $a } elseif ($a -cmatch $O_TAG) { } elseif ($sent.IsMatch($a)) { $by = $true } elseif ($by) { $n += " $a" } else { $v += $(if ($v) { ' ' }) + $a }      # what follows a part that was sent may belong to it: like a note it can only stop
        }
        $a = $l.Substring($e); if ($cut -and (-not $a.Contains('}]') -or $a.Contains('"text":'))) { $n += ' no' }
        if (-not $v) { $script:TkNote += $n }
      }
    }
    if ($v -cmatch '\A<[a-zA-Z/!]' -and $v -cnotmatch '\A<command-') { if ($v -cnotmatch $O_TAG) { $script:TkNote += " $v$n" }; continue }      # in tags of another kind it may be the user's: like a note it can only stop
    if ($v -eq '' -or ($v -cmatch '\A(\[Request interrupted|Caveat:|This session is being continued)')) { continue }
    if ($x -or ($u -and $late)) {      # one of unknown origin can only stop
      $script:TkLate += "; $v$n"; [void]$said.Append([char]2); continue }
    [void]$script:TkAll.Add((Own-Turn))
    $script:TkN++; $script:TkLast = $v; $script:TkSaid = $said.ToString(); [void]$said.Clear(); $script:TkQ = $q; $script:TkA = $w; $script:TkAsk = $o; $script:TkPick = $p; $script:TkNote = $n; $script:TkLate = ''; $script:TkQueued = $u
  }
  [void]$script:TkAll.Add((Own-Turn))
}
function Own-All { if (-not $script:TkWhole) { Own-Turns $script:TkMode -1 } }      # before TkAll is read
function Own-Turn { return @{ last = $script:TkLast; said = $script:TkSaid; q = $script:TkQ; a = $script:TkA; rest = "$($script:TkPick) $($script:TkNote) $($script:TkLate)" } }      # TkAll: each message, with all that came before the next one
function Own-Names([string]$t, [string]$l, [string]$file, [int]$want = 1) { return (Own-Uses $t $l $file) -ge $want }      # does TEXT use WANT telling words of the line or its topic (all there are, when fewer)?
function Own-Uses([string]$t, [string]$l, [string]$file) {      # how many it uses, 9 for all
  $file = $file.Replace('-', ' '); $kw = @(Told-Words "$(Fact $l) $file"); if (-not $kw.Count) { $kw = @($file) }
  $t = Own-Plain $t; $n = @($kw | Where-Object { $t.IndexOf(" $_", [StringComparison]::OrdinalIgnoreCase) -ge 0 }).Count
  if ($n -eq $kw.Count) { return 9 }; return $n
}
function Own-Offers([string]$t, [string]$verbs) {      # does the reply end by asking for such a change? See own_offers in own.sh: 0 for a line "Proposed: ...", 2 for a question, 1 for neither; and what it proposes or asks
  $t = $t -creplace '\\[nrt]', ' ; '; $r = 1; $of = ''; $m = (New-Object Text.RegularExpressions.Regex('\A(?:.*[.;!?])?[^a-z0-9.;!?]*proposed[^.;!?:]{0,20}:(.*)\z', 'IgnoreCase, CultureInvariant, Singleline', [TimeSpan]::FromSeconds(3))).Match($t)
  if ($m.Success) { $of = $m.Groups[1].Value; $t = $of; $r = 0 }
  $k = $t.LastIndexOf('?')
  if ($k -ge 0) {      # the last question decides: "Shall I?" is about what was proposed, "Shall I run the tests?" is not
    $q = $t.Substring(0, $k); $k = -1; foreach ($c in '. ', '! ', '? ', '; ', ': ') { $k = [Math]::Max($k, $q.LastIndexOf($c, [StringComparison]::Ordinal)) }; if ($k -ge 0) { $q = $q.Substring($k + 2) }
    if (Has " $q " "[^a-z]($verbs)[^a-z]") { if ($r -ne 0) { $r = 2; $of = $q } }
    elseif ($r -eq 1 -or -not (Has $q '\A[^a-z]*[a-z]+([^a-z]+[a-z]+){0,2}[^a-z]*\z')) { $r = 1 }
  }
  return $r, $of
}
function Own-Tail([string]$t) { $k = -1; foreach ($c in '. ', '! ', '? ', '; ', ': ') { $k = [Math]::Max($k, $t.LastIndexOf($c, [StringComparison]::Ordinal)) }; return $k }      # where its last sentence begins, less two
function Own-Keeps([string]$l, [string]$file) {      # did the reply end by asking whether the line stays? See own_keeps in own.sh
  $q = ''
  if ($script:TkQ.Count) { foreach ($x in $script:TkQ) { if (Own-Names $x $l $file) { $q += " $x" } }; if (-not $q) { $q = $script:TkQ -join ' ' } }
  else {
    $t = $script:TkSaid; $t = $t.Substring($t.LastIndexOf([char]2) + 1) -creplace '\\[nrt]', ' ; '; $k = $t.LastIndexOf('?'); if ($k -lt 0) { return $false }
    $t = $t.Substring(0, $k); $k = Own-Tail $t; $q = if ($k -ge 0) { $t.Substring($k + 2) } else { $t }
    if ((Own-Plain $q) -cnotmatch ' [^ ]+ [^ ]+ [^ ]+ ' -and $k -ge 0 -and $t -cnotmatch '[Pp]roposed') { $t = $t.Substring(0, $k); $k = Own-Tail $t; $q = $(if ($k -ge 0) { $t.Substring($k + 2) } else { $t }) + " $q" }      # "I would leave it. OK?"
  }
  $f = Own-Plain (Fact $l); $n = Own-Plain $q; $k = $n.IndexOf($f, [StringComparison]::Ordinal); if ($k -ge 0) { $n = $n.Substring(0, $k) + ' ' + $n.Substring($k + $f.Length) }      # the words of the line itself say nothing
  $re = Own-Regex " $(Own-Word 'OWN_REST') "; while ($re.IsMatch($n)) { $n = $re.Replace($n, ' ', 1) }
  if (-not (Own-Regex " $(Own-Word 'OWN_KEEPS') ").IsMatch($n)) { return $false }
  return $n.Contains(' or ') -or -not (Own-Regex " $(Own-Word 'OWN_CHANGE') ($(Own-Word 'OWN_OBJECT'))").IsMatch($n)
}
function Own-Held([string]$l, [string]$file) {      # false when the user has said no to something before and the reply before their yes did not ask about the line again: see own_held in own.sh
  $said = $script:TkSaid; $said = $said.Substring($said.LastIndexOf([char]2) + 1)
  $r, $of = Own-Offers $said 'remove|delete|drop|replace|change|update|correct|reword|fix|forget|take|bring|restore|undo|put|do (it|that)'
  if ($r -eq 0 -and (Own-Names $of $l $file 2)) { return $true }
  if ($r -eq 2) { $n = Own-Plain $of; if ((Own-Regex " $(Own-Word 'OWN_CHANGE') ($(Own-Word 'OWN_OBJECT'))").IsMatch($n) -or ((Own-Names $of $l $file 2) -and $n -cnotmatch ' (that|which|who) ')) { return $true } }
  $re = Own-Regex " ($(Own-No)|$(Own-Word 'OWN_BACK')) "
  Own-All; $was = New-Object Text.StringBuilder; for ($i = 0; $i -lt $script:TkAll.Count - 1; $i++) { $x = $script:TkAll[$i]; [void]$was.Append(" $($x.last) $($x.rest) ;") }      # in one piece: a call for each message takes too long in a long session
  return -not $re.IsMatch((Own-Plain $was.ToString()))
}
function Own-Find([string]$t, [string]$re) { $m = [regex]::Match($t, $re, 'IgnoreCase, CultureInvariant, Singleline'); if ($m.Success) { return $m }; return $null }
function Own-Blanks([string]$re) { $b = '[\x20\t\n\r\f\v]'; return $re.Replace(' *', "$b*").Replace(' ', "$b+") }      # a blank in the pattern: one or more of any kind
function Own-Tells([string]$c) {      # may the clause be a reason in other words? See OWN_OPENS in words.sh
  if ($c -cmatch $O_DOWN) { return 0 }
  $d = [regex]::Replace([regex]::Replace((Own-Plain $c), '[\ud800-\udbff][\udc00-\udfff]|\ufe0f', ' '), ' +', ' '); if ($d -ceq ' ') { return 1 }
  if (-not (Own-Regex "\A $(Own-Word 'OWN_OPEN') ").IsMatch($d) -and (Own-Regex "\A $(Own-Word 'OWN_OPENS') ").IsMatch($d)) { return 0 }
  foreach ($k in 'OWN_ASKS', 'OWN_MIND', 'OWN_WAVER', 'OWN_BACK', 'OWN_STAY') { if ((Own-Regex " ($(Own-Word $k))( |\z)").IsMatch($d)) { return 0 } }; return 1
}
function Own-Mild([string]$n) {      # without the phrases that have a word of a no in them and are none: "I don't mind"
  $re = Own-Regex " ($(Own-Word 'OWN_MILD'))( |\z)"; while ($re.IsMatch($n)) { $n = $re.Replace($n, ' yes ', 1) }; return $n
}
function Own-Cut($re, [string]$d) {      # D without the first place RE stands in, as long as it can be: awk takes "bien sur", .NET the "bien" that stands first in the list
  $m = $re.Match($d); $b = $m.Index + $m.Length; $e = $b
  for ($i = 0; $i -lt 8 -and $e -lt $d.Length; $i++) { $e = $d.IndexOf(' ', $e) + 1; if ($e -le 0) { break }; $x = $d.Substring($m.Index, $e - $m.Index); if ((Own-Regex "\A(?:$re)\z").IsMatch($x)) { $b = $e } }
  return $d.Substring(0, $m.Index) + '  ' + $d.Substring($b)
}
function Own-Unclear([string]$t, [string]$as = '') {      # does the text have a part that is no yes, no reason and no other work? See own_unclear in words.sh; AS is "answer", "save" or nothing
  $sure = Own-Regex " ($(Own-Word 'OWN_SURE')) "; $soft = Own-Regex " ($(Own-Word 'OWN_SOFT')) "; $clear = Own-Regex " ($(Own-Word 'OWN_CLEAR')) "; $go = Own-Regex " ($(Own-Word 'OWN_GO')) "; $old = Own-Regex " ($(Own-Word 'OWN_OLD')) "; $task = Own-Regex " ($(Own-Word 'OWN_TASK')) "; $doubt = Own-Regex " ($(Own-Word 'OWN_DOUBT')|$(Own-Word 'OWN_WAVER')) "
  $t = (Own-Small $t.Replace("`n", ';')) + ';'; if ($as) { $t = $t -creplace '[^,.;!?]*[?]', ';' }      # a question in an answer is looked at elsewhere
  if ($as -ceq 'save') { $t = $t -creplace 'keep (it|that|this)|thanks|thank you|(that|this|it)( is|[^a-z ]*s) (right|correct|true)', 'yes' }
  $t = $t -creplace $O_DOWN, ' no ' -creplace $O_GLAD, ';yes;' -creplace '\\[nrt]|\u2014|\u2026| - ', ';' -creplace '[\ud800-\udbff][\udc00-\udfff]|\ufe0f|[\u2000-\u203f]|\u00b4|\u02bc', ' '
  $t = $t -creplace '[.!][.!?]*( |\z)|;', ';#' -creplace '[,:()]+( |\z)', ';,' -creplace '[?]+( |\z)|[!?]', ';' -creplace ' (and|then|und|et|dann|puis) ', ';'
  $bad = $false; $yes = $false; $one = $false; $wait = $false      # one: this sentence has a yes in it; wait: a part of it that is not known
  foreach ($x in $t.Split(';')) {
    if (-not $x.StartsWith(',', [StringComparison]::Ordinal)) { if ($wait -and -not $one) { $bad = $true }; $one = $false; $wait = $false }
    $c = ' ' + ($x -creplace '[^a-z0-9\u0080-\uffff]+', ' ') + ' ' -creplace '  +', ' '; if ($c -cnotmatch '[^ ]') { continue }
    if ($x.StartsWith('#', [StringComparison]::Ordinal) -and $c -cmatch ' forget (it|that|about it|about that)( now| please| then)? \z') { $bad = $true; continue }      # "yes. Forget it"
    if ($c -cmatch ' (keep|leave) (all )?(of )?(the )?(rest|others?|other [a-z]+|everything else)( as (it|they) (is|are)| alone| there| in)* \z') { continue }
    $d = $c; $k = $false; while ($sure.IsMatch($d)) { $d = Own-Cut $sure $d; $k = $true }; while ($soft.IsMatch($d)) { $d = Own-Cut $soft $d }
    if ($d -cnotmatch '[^ ]') { if ($k) { $yes = $true; $one = $true } elseif ($c -cmatch ' (please|pls|bitte|save|add|remember|store) ') { $yes = $true }; continue }
    if ($doubt.IsMatch($c)) { $bad = $true } elseif ($clear.IsMatch($c)) { $yes = $true; $one = $true } elseif ($c -cmatch '\A (many |big )?(thanks|thank you|thx|merci|danke) ') { } elseif ($go.IsMatch($c)) { $yes = $true } elseif ($old.IsMatch($c)) { } elseif ($task.IsMatch($c)) { $yes = $true } else { $wait = $true }
  }
  return $bad -or ($wait -and -not $one) -or ($as -and -not $yes)
}
function Own-After([string]$l) {      # does what was typed while Claude worked take back what the user said before it, in one of its messages?
  if (Own-Nay $script:TkLate $l) { return $true }
  foreach ($m in $script:TkLate.Split([string[]]@('; '), [StringSplitOptions]::None)) { if ($m.Trim(' ', ';') -and (Own-Unclear $m)) { return $true } }; return $false
}
function Own-Reason([string]$c, [string]$no, [bool]$behind) {      # 1 when the clause only says why, 2 when it may speak of the request, 0 for anything else
  $re = Own-Regex '\A *(and|but|because|since|as|so|sorry|well|also|cause|honestly|now that|please|just) '; while ($re.IsMatch($c)) { $c = $re.Replace($c, ' ', 1) }
  $re = Own-Regex ' (please|pls|thanks|thank you|then|though|tho|lol|haha) *\z'; while ($re.IsMatch($c)) { $c = $re.Replace($c, '', 1) }
  $c = $c.TrimEnd(' '); if ($c.StartsWith(' ', [StringComparison]::Ordinal)) { $c = $c.Substring(1) }
  if ((Own-Regex "\A($(Own-Word 'OWN_FREE'))\z").IsMatch($c)) { return 1 }
  if (-not (Own-Regex "\A($(Own-Word 'OWN_WHY'))\z").IsMatch($c)) { if ($behind) { return Own-Tells $c }; return 0 }
  $re = Own-Regex $no; $d = $re.Replace($c.Replace(' but ', ' '), ' x ', 1)
  if ((Own-Regex "(\A|[^a-z])($(Own-Word 'OWN_VETO'))").IsMatch($c) -or $re.IsMatch($d)) { if ($behind) { return Own-Tells $c }; return 2 }; return 1
}
function Own-Reasons([string]$t, [bool]$behind = $false) {      # the text without the reasons and the noes to the rest in it: see own_reasons in words.sh. $null where that one is false
  $all = "$(Own-No)|$(Own-Word 'OWN_BACK')|$(Own-Word 'OWN_STAY')".Replace(' ', '[^a-z][^a-z]?[^a-z]?[^a-z]?')
  $no = "(\A|[^a-z])($all|[a-z]+n[^a-z ][^a-z ]?[^a-z ]?t)([^a-z]|\z)"
  $t = (Own-Small ($t -creplace '\\[nrt]|\u2014|\u2026| - |\n', '; ')) + '; '; $t = $t -creplace '[()]', ';' -creplace '[ \t\r\f\v]+', ' ' -creplace '[.,;:!?]+( |\z)', ';'
  if (";$t" -cmatch '; *(actually|hm+|oh|ah|uh+|um+)[; ]') { return $t }      # what begins like that is a second thought, and no reason
  $gone = $false; $bad = $false; $s = $t.Split(';')
  for ($i = 0; $i -lt $s.Count; $i++) {
    $r = Own-Reason $s[$i] $no $behind; if ($r -eq 2) { $bad = $true }; if ($r) { $s[$i] = ''; $gone = $true; continue }
    $c = $s[$i] -creplace ' (and|because|since|so|now that|when|if|after) ', "`n`$0"; if (-not $c.Contains("`n")) { $c = $c -creplace ' but ', "`n`$0" }
    $s[$i] = ''; foreach ($x in $c.Split("`n")) { $r = Own-Reason $x $no $behind; if ($r -eq 2) { $bad = $true }; if ($r) { $gone = $true } else { $s[$i] += $x } }
  }
  if ($gone) { foreach ($x in $s) { if ($x -cmatch '\A *((and|also) )?(it|this|that)( one)?( too| also| as well)? *\z') { $bad = $true } } }      # "leave the rest, and this one too"
  if ($bad) { return $null }; return ($s -join ';') + ';'
}
function Own-Nay([string]$t, [string]$l, [bool]$change = $false, [bool]$behind = $false) {      # does TEXT, what stands behind a request of the user's, take it back? See own_nay in own.sh
  $f = Fact $l; $t = $t.Replace((Own-Json $f), ' ') -creplace '\\[nrt]', ';' -creplace '\u2014| - ', ';'
  $ap = '[^a-z\s]{1,3}'; $all = "$(Own-No)|$(Own-Word 'OWN_BACK')|$(Own-Word 'OWN_STAY')$(if ($behind) { '|' + (Own-Word 'OWN_WAVER') })"
  $no = "(\A|[^a-z])($($all.Replace(' ', '[^a-z]{1,4}'))|[a-z]+n${ap}t|(is|are|was|were|does|did|has|have|had)nt|$O_DOWN)([^a-z]|\z)"
  if ($change) { return Has $t (Own-Blanks "(\A|[.,;:!?])[^a-z]*((actually|oh|hm+|sorry|and|but|or|ok|okay|please)[^a-z]+)*(((no|nope|nah|wait|stop|cancel|never *mind|don${ap}t|do not)( please| thanks)? *([.,;!]|\z))|((keep|leave|don${ap}t (change|touch|do)) (it|that|this|the note)([^a-z]|\z)))|second thought|chang(ed|ing) my mind|hold on|forget it|take (it|that) back") }
  if (-not (Has $t $no)) { return $false }
  $x = Own-Reasons $t $behind; if ($null -eq $x) { return $true }; $t = $x      # not straight into $t: a parameter with a type makes an empty text of $null
  $k = $t.IndexOfAny('.,;:!?'.ToCharArray()); $a = if ($k -ge 0) { $t.Substring(0, $k) } else { $t }      # up to the first stop those that the line has as well are none
  if (Has $t.Substring($a.Length) $no) { return $true }
  $re = New-Object Text.RegularExpressions.Regex($no, 'IgnoreCase, CultureInvariant, Singleline', [TimeSpan]::FromSeconds(3))
  while (($m = $re.Match($a)).Success) {
    if (-not (Has $f ('(\A|[^a-z])' + [regex]::Escape($m.Groups[2].Value) + '([^a-z]|\z)'))) { return $true }
    $a = $a.Substring(0, $m.Index) + ' , ' + $a.Substring($m.Index + $m.Length)
  }
  return $false
}
function Own-Request([string]$l, [string]$file, [string]$undo = '', [string]$id = '') {      # does the user's latest message itself ask for the line to be changed, removed or taken back? With "back" for UNDO: for one that was removed to come back
  if ($script:TkNote) { return $false }      # with a note beside it, it is judged as an answer
  $m = $script:TkLast; if ($m.Length -gt 2000) { $m = $m.Substring(0, 2000) }
  $verb = '(remove|delete|drop|correct|update|change|replace|reword|fix|forget|undo|revert)'; $no = '(not|never|cannot|without|if|unless|whether|why|how|what|explain|nobody|stop|avoid|(do|does|did|wo|would|should|could|ca|is|was)n[^a-z ]{0,3}t)'
  $r = 0; $page = $false; $x = $null; $S = "$O_S+"; $back = $undo -ceq 'back'
  if ($back) {
    $verb = $verb.TrimEnd(')') + '|restore|bring|put|get|take|give)'; $it = "(that|it|this|(the|that|this|my)$S(last$S)?(one|change|note|line|removal|deletion|edit))"
    $bare = "(\A|[^a-z])((undo|revert|restore)$S$it($O_S*([.,;!?\\]|\z)|$S(please|again|now)([^a-z]|\z))|(bring|put|get|give|want|need|have)$S((me|us)$S)?$it${S}back([^a-z]|\z))"; $named = "(\A|[^a-z])((undo|revert|restore)$S|(bring|put|get|give|want|need|have)$S([^.;!?]*$O_S)?back([^a-z]|\z))"
  }
  $ask = "\A$O_S*((and|but|so|hey|wait)(,|$O_S)+)?(why|when|who|how|what|which|where|did|do|does|have|has|had|was|were|is|are|should|shall)$O_S"
  if ((Has $m.Replace('changelog', '') "(\A|[^a-z])$no(,|$O_S)([^.;!?]*$O_S)?$verb") -or (Has $m $ask)) { return $false }      # "don't ever delete ...", "why did you delete ...?"
  if ($m.Contains('?') -and -not (Has $m "(can|could|would|will)$O_S+(you|we)$O_S+((please|also|just)$O_S+)*$verb$O_S") -and -not (Has $m "\A$O_S*((please|ok|okay)(,|$O_S)+)*$verb$O_S")) { return $false }
  # r: 3 for a bare "undo that", 1 for a change by its number, 2 when they have to name the line
  if ($x = Own-Find $m "\A$O_S*((please|pls|ok|okay|no|actually)(,|$O_S)+)*(undo|revert|forget|take)($O_S+(that|it|this|the${O_S}last$O_S(one|change|thing|note)))?($O_S+back)?[ \t\n\r\f\v.!]*\z") { $r = 3 }
  elseif ($id -and ($x = Own-Find $m "(\A|[^a-z])(undo|revert)$O_S+([a-z]+$O_S+){0,3}$id([^0-9]|\z)")) { $r = 1 }
  elseif ($back -and ($x = Own-Find $m $bare)) { $r = 3 }
  elseif ($back -and ($x = Own-Find $m $named)) { $r = 2 }
  elseif ($x = Own-Find $m "\A$O_S*(Remove${O_S}this${O_S}note${O_S}from|Change${O_S}this${O_S}note${O_S}in)$O_S") { $r = 2; $page = $true }      # copied from the notes page: the path, the line, and to change it the new wording
  elseif (($x = Own-Find $m "(\A|[^a-z])(remove|delete|drop|correct|update|change|replace|reword|fix)$O_S+(the|that|this|my|your)$O_S+([^ \t\n\r\f\v]+$O_S+){0,3}note([^a-z]|\z)") -or ($x = Own-Find $m "(\A|[^a-z])forget$O_S+(that|this|it|about|the|what|my)([^a-z]|\z)")) { $r = 2 }
  if (-not $r) { return $false }
  $k = $x.Index + $x.Length; if ($k -gt 0 -and $x.Value -cmatch '[^A-Za-z]\z') { $k-- }; $rest = $script:TkLast.Substring($k)      # with the sign that ended it: "... note\nthat is no longer the case"
  if ($page -and ($k = $rest.IndexOf('.md: ', [StringComparison]::Ordinal)) -ge 0) { $rest = $rest.Substring($k + 5) }
  if ((Own-Nay $rest $l ($page -and (Has $m "\A$O_S*c")) $true) -or ($script:TkLate -and (Own-After $l))) { return $false }      # they have thought better of it
  if ($r -eq 2) { return Own-Names $m $l $file }
  if ($r -eq 1 -or ($undo -and -not $id)) { return $true }
  $at = ''; $last = @(); $sign = if ($back) { '-' } else { '+' }
  foreach ($h_ in (Lines $HIST)) {      # every line of the latest save
    if ($h_.StartsWith('@', [StringComparison]::Ordinal)) { $x = $h_.Split(' ')[0]; if ($x -cne $at) { $last = @() }; $at = $x } elseif ($h_.StartsWith($sign, [StringComparison]::Ordinal)) { $last += $h_.Substring(1) }
  }
  if ($last -ccontains $l) { return $true }
  $script:WHY = 'For "undo that" run the undo command. If they mean this line, they have to say so.'; return $false
}
function Own-Wants([string]$l, [string]$file) {      # Own-Request, after Own-Talk, and once more with what was typed while Claude worked as an addition to the message before
  if (Own-Request $l $file) { return $true }; if (-not $script:TkQueued) { return $false }
  Own-Turns $true; $r = Own-Request $l $file; Own-Turns; return $r
}
function Own-Tie([string]$l, [string]$file) {      # of a dialog with several questions, the answer to the one that names the line best, and those where a no counts: see own_tie
  $all = $script:TkLast; $every = $script:TkPick + $all + $script:TkNote; if ($script:TkQ.Count -lt 2) { return $all, $every }
  $f = Own-Plain (Fact $l); $tie = ''; $no = ''; $best = 2; $o = @(); $more = 'them|they|these|those|both|either|neither|all|any|every|everything|anything|nothing|none|rest|other|others|first|second|third|last|previous|above|notes|lines|changes'
  $at = $f.Trim(' ').Split(' ').Count -ge 3 -and @($script:TkQ | Where-Object { (Own-Plain $_).Contains($f) }).Count -gt 0
  if ($at) { foreach ($d in $RULES, $COLD) { if ([IO.Directory]::Exists($d)) { $names = [IO.Directory]::GetFiles($d, '*.md'); [Array]::Sort($names, [StringComparer]::Ordinal); foreach ($n in $names) { foreach ($x in (Lines $n)) { if ($x.StartsWith('- ', [StringComparison]::Ordinal) -and (Fact $x) -cne $x.Substring(2)) { $o += Own-Plain (Fact $x) } } } } } }      # the saved notes
  for ($i = 0; $i -lt $script:TkQ.Count; $i++) {
    $a = $script:TkA[$i]; $q = Own-Plain $script:TkQ[$i]; $n = Own-Plain $a; $x = $false
    $u = if ($at -and $q.Contains($f)) { 10 } else { Own-Uses "$q $n" $l $file }
    if ($u -ge $best) { if (-not $tie -or $u -gt $best) { $tie = " $a" } elseif ($tie -cne " $a") { $tie = ' ' }; $best = $u }
    if ($u -ne 10) { foreach ($k in $o) { if ($k.Trim(' ').Split(' ').Count -ge 3 -and ($j = $q.IndexOf($k, [StringComparison]::Ordinal)) -ge 0) { $q = $q.Substring(0, $j) + ' ' + $q.Substring($j + $k.Length); $x = $true } } }
    if (-not $x -or $q -cmatch " (it|its|that|this|same|one|ones|sure|really|$more) " -or $n -cmatch " ($more) " -or -not $script:TkAsk.Contains("`"label`":$a") -or (Own-Names "$q $n" $l $file)) { $no += " $a" }
  }
  return $(if ($tie) { $tie.Replace('[', ' ').Replace(']', ' ') } else { $all }), $(if ($at -and -not $script:TkNote) { $no.Replace('[', ' ').Replace(']', ' ') } else { $every })
}
function Own-Asked([string]$answer, [string]$sid, [string]$l, [string]$file, [string]$undo = '', [string]$id = '') {      # has the user agreed to a change of the line? If not, WHY says what is missing
  $aye = '(yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go ahead|do it|do that|please (do|change|replace|remove|delete|update))'; $said = Own-Plain $answer
  $ask = 'End your reply with a Proposed: line that gives the old text and the new one, say what speaks for it, and wait. After their yes run the command again with --answer "<their words>".'
  $script:WHY = "They have not been asked. $ask"
  if ($env:CLAUDE_CODE_SESSION_ID) { $sid = $env:CLAUDE_CODE_SESSION_ID }; $sid = Clean-Id $sid
  if (-not $sid) { $script:WHY = 'Run it again with --session and the id of this session.'; return $false }
  if (-not (Own-Talk $sid)) {
    if ($script:TkBad) { $script:WHY = Shared 'OWN_UNREAD'; return $false }
    if (-not [IO.File]::Exists("$SI/fails/$sid.at")) { $script:WHY = "No session with the id $sid is known here. Run it again with --session and the id of this session."; return $false }
    return $said -cne ' '
  }
  if (Own-Judge $said $l $file $undo $id) { return $true }
  if (-not $script:TkQueued) { return $false }      # typed while Claude worked: it may only add to the message before, which then still counts
  $w = $script:WHY; Own-Turns $true; if (Own-Judge $said $l $file $undo $id) { return $true }
  $script:WHY = $w; return $false
}
function Own-Judge([string]$said, [string]$l, [string]$file, [string]$undo, [string]$id) {      # for Own-Asked, with its $aye and $ask
  if (Own-Request $l $file $undo $id) { return $true }
  if ($said -ceq ' ' -or $script:TkN -le 1) { return $false }
  $stop = 'Their latest message says no to something, and it cannot be told to what. Ask about this line alone, and wait.'; $yes = '\A (yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go ahead) '
  if ($script:TkLate -and (Own-After $l)) { $script:WHY = $stop; return $false }
  $tie, $raw = Own-Tie $l $file; $last = Own-Plain $tie; $no = Own-Plain $raw; $all = $no
  if (-not $last.Contains($said)) {      # an emoji or accent may arrive garbled in a Windows terminal: then the rest has to match
    $w = Own-Plain ($said -creplace '[^\x00-\x7f]', ' ')
    if ($w -cne ' ' -and (Own-Plain ($last -creplace '[^\x00-\x7f]', ' ')).Contains($w)) { $said = $last }
  }
  if (-not $last.Contains($said)) { $script:WHY = "--answer has to be words from their latest message. If that message was no answer to this, they have not been asked. $ask"; return $false }
  $full = $script:TkLast; if ((Has $no $yes) -and (Has $no " ($(Own-No)|$(Own-Word 'OWN_BACK')) ")) { $w = Own-Reasons $raw; if ($null -ne $w) { $no = Own-Plain $w; $full = $w } }      # "yes, we don't use it any more"
  if ($undo) { foreach ($w in ' undo ', ' back ') { $k = $no.IndexOf($w, [StringComparison]::Ordinal); if ($k -ge 0) { $no = $no.Substring(0, $k) + ' ' + $no.Substring($k + $w.Length) } } }      # there these are the change itself
  $no = Own-Mild $no
  if (Has $no '\A (yes|yep|yeah|yup|ok|okay|sure|ja) (please )?forget (it|that) ') { $no = $no.Substring($no.IndexOf('forget', [StringComparison]::Ordinal) + 6) }
  $script:WHY = $stop
  if ((Has $no " ($(Own-Word 'OWN_BACK')) ") -or (Has $no '\A [a-z]+ (if|once|when|tomorrow|but only) ')) { return $false }      # "yes, if Bob agrees"
  if (Has $no " ($(Own-No)) ") {
    if (-not (Has $no $yes) -or (Has $no ('\A [a-z]+ ((please|bitte) )*(' + (Own-Word 'OWN_THEN') + '|so|well|then|actually|oh|sorry|hm+|um+|no|nope|nah|not|don t|dont|do not|never|stop|wait|keep|leave|cancel|skip|nein|nicht|warte|non|ne|pas|later|maybe|perhaps) '))) { return $false }
    if (Has $no ' (no|not|don t|dont|do not|never|cannot|(ca|wo|should|could|would|must|need)n( t|t)|keep|leave|except|but|skip) ([a-z]+ )?((it|that|this|them|these|those) |\z)') { return $false }      # no to "it" or "that": to what?
    if (Own-Names $all $l $file) { return $false }
    if ($said -cne $all) { if ($last -ceq $all) { $script:WHY = 'Their latest message also says no to something. Read it again: only if it agrees to this very change, run the command again with the whole message as --answer.' }; return $false }
  }
  if (-not (Has $last "\A $aye ") -and ($script:TkNote.Contains('?') -or ($tie.Contains('?') -and -not (Has (Own-Plain $tie.Substring($tie.LastIndexOf('?') + 1)) "\A $aye ")))) {      # a question is no yes, unless one stands beside it
    $script:WHY = 'Their latest message is a question, not an answer. Answer it, ask about this line again, and wait.'; return $false
  }
  if (-not $script:TkQ.Count -and -not "$($script:TkPick)$($script:TkNote)" -and (Own-Unclear $full 'answer')) { $script:WHY = 'Their latest message is no clear yes. Ask about this line alone, and wait.'; return $false }
  if ($script:TkQueued -and -not (Has $last "\A $aye ")) { $script:WHY = 'Their latest message was typed while you worked, and it is no yes. Ask about this line, and wait.'; return $false }
  $w = "Your reply before their latest message did not name this line, so that message was no answer about it. $ask"
  if ((Has $last "\A $aye ") -and -not (Has $last ' (remove|delete|drop|replace|change|update|correct|reword|fix|forget|undo|restore|bring) ') -and (Own-Keeps $l $file)) { $script:WHY = "Your reply asked whether the line stays, so their yes is none to a change of it. $ask"; return $false }
  if (Own-Names $script:TkSaid $l $file 2) { if (Own-Held $l $file) { return $true }; $w = "They have said no before, and your reply before their latest message did not ask about this line again. $ask" }
  # or they name it themselves, and say what is to happen: "yes, and change my GATEWAY_URL line too"
  if (-not $tie.Contains('?') -and (Has $last ' (yes|yep|ok|okay|sure|ja|oui|si|change|replace|correct|update|remove|delete|drop|fix|forget) ') -and (Own-Names $last $l $file 2)) { return $true }
  $script:WHY = $w; return $false
}

# ---------- after the secret guard: the same for a file changed by hand ----------
function Own-Json([string]$t) { return $t.Replace('\', '\\').Replace('"', '\"').Replace("`t", '\t') }      # as the text stands in the hook's JSON
function Own-Straight([string]$t, [string]$two) { return $t.Replace([char]0x2018, [char]39).Replace([char]0x2019, [char]39).Replace([string][char]0x201C, $two).Replace([string][char]0x201D, $two) }      # straight quotes, TWO for a double one
function Own-Has([string]$t, [string]$l) {      # does TEXT, as it stands in JSON, still have LINE, as a line of its own and marked as it was? The month may differ
  $m = [regex]::Match($l, "\A(.*)20[0-9][0-9]-[0-9][0-9](, told by user.*[^ \t\n\r\f\v])$O_S*\z", 'Singleline'); if (-not $m.Success) { return $false }
  return [regex]::IsMatch('\n' + $t, [regex]::Escape('\n' + (Own-Json $m.Groups[1].Value)) + '20[0-9][0-9]-[0-9][0-9]' + [regex]::Escape((Own-Json $m.Groups[2].Value)) + "$O_S{0,200}(\\[nr]|\z)")
}
function Own-Fits([string]$name, [string]$glob) {      # bash's wildcards
  try { return Has $name ('\A' + ([regex]::Escape($glob).Replace('\*', '.*').Replace('\?', '.').Replace('\[!', '[^').Replace('\[\^', '[^').Replace('\[', '[')) + '\z') } catch { if ($_.Exception.GetBaseException() -is [ArgumentException]) { return $false }; throw }      # an open [ stands for itself: no notes file has one
}
function Own-Bare([string]$c) {      # a command, as it stands in JSON -> as PowerShell gets it, line ends as ";", where a note command it begins with, alone or behind a cd, has lost the fact piped into it and its options:
  # PowerShell takes those as plain text, so nothing in them is a command. In doubt a part stays, and is looked at. A curly quote ends a text there like a straight one, and behind --% no quote counts
  $one = "'\u2018-\u201B"; $two = '"\u201C-\u201E'; $end = "[\r\n][$one]@"; $str = "'[^$one]*'|`"[^$two``$]*`""; $w = "(?:[\p{L}\p{M}\p{N}\p{So}\p{Cs}\u200d_./\\~:+=-]+|$str)"      # a word without quotes: letters of any language, as in C:\srv\caf\u00e9
  $c = [regex]::Unescape($c) -creplace "(?s)\A[ \t\r\n]*((?:(?i:cd|Set-Location)(?:[ \t]+$w)+[ \t]*(?:;|&&|[\r\n])[ \t\r\n]*)*)(?:@'[ \t]*(?=[\r\n])(?>(?:(?!$end).)*)$end[ \t]*\|[ \t]*)?&[ \t]*(?:'[^$one]*si\.ps1'|`"[^$two``$]*si\.ps1`")[ \t]+note(?:[ \t]+$w(?=[ \t\r\n;|]|\z))*", '$1& si.ps1 note'
  return ($c -creplace '[\r\n]+', ';' -creplace '[^\S ]', ' ') + ';'
}
function Own-Vars([string]$c) {      # names set in the same command: F=...; rm "$F", for f in ...; do
  $q = '["'']?'
  for ($i = 0; $i -lt 8; $i++) {
    if (($m = [regex]::Match($c, "(\A|[ \t\n\r\f\v;&|(])([A-Za-z_][A-Za-z0-9_]*)=$q([^ \t\n\r\f\v;&|`"']+)")).Success) { $o = "$($m.Groups[2].Value)="; $to = "$($m.Groups[2].Value) " }
    elseif (($m = [regex]::Match($c, "(\A|[ \t\n\r\f\v;])for$O_S+([A-Za-z_][A-Za-z0-9_]*)$O_S+in$O_S+([^;]+);")).Success) { $o = 'for'; $to = 'each' }
    else { break }
    $k = $c.IndexOf($o, [StringComparison]::Ordinal); $c = $c.Substring(0, $k) + $to + $c.Substring($k + $o.Length)
    $c = $c.Replace('$' + $m.Groups[2].Value, $m.Groups[3].Value).Replace('${' + $m.Groups[2].Value + '}', $m.Groups[3].Value)
  }
  return $c
}
function Own-Record([string]$c, [string]$sid) {      # would this command, from Own-Bare, write to, move or remove a file named like the record of session SID, in Claude Code's folder of records? Without a record an answer is taken as given. Reading and copying away are no matter. The usual ways only
  $c = Own-Vars $c; foreach ($v in 'CLAUDE_CODE_SESSION_ID', 'env:CLAUDE_CODE_SESSION_ID') { $c = $c.Replace('$' + $v, $sid).Replace('${' + $v + '}', $sid) }
  $k = "$sid[`"']?\.jsonl"; if (-not (Has $c $k)) { return $false }
  $w_ = '(\A|[^A-Za-z0-9_-])'; $d = '\.claude["'']?[/\\]+["'']?projects'; $w = "([^;&|#]|[^ \t\n\r\f\v;&|]#)*"; $cp = "$w_(cp|mv|rsync|install|ln|Copy-Item|Move-Item)$O_S$w"
  $b = ' \t\n\r\f\v'; $t = "(`"([^`"$b][^`"]*)?|'([^'$b][^']*)?|([^$b`"';&|<>]|`"[^`"$b][^`"]*`"|'[^'$b][^']*')*)$d[^$b;&|<>]*$k"      # its path as a word, with quotes round all or a part of it; a quote with a blank behind it ends a text: grep '>' "..."
  if (Has $c "$w_(cd|pushd|Set-Location)$O_S[^;&|]*$d") { $t = "($t|[`"']?([.][/\\]+)?$k)" }
  $z = "[\\`"')]*"; $e = "$z$O_S*(\z|[$b;&|)<>``])"; $end = "$O_S*(\z|[;&|)#]|[12]?>)"
  return (Has $c "(\A|[^=-])>\|?$O_S*$t$e") -or (Has $c "$w_(tee|Tee-Object|Add-Content|Set-Content|Out-File|truncate)$O_S([^;&|(<]*$O_S)?$t$e") -or (Has $c "$w_(sed|perl)$O_S([^;&|]*$O_S)?(-[a-z0-9]*i|--in-place)[^;&|]*$O_S$t$e") -or
    (Has $c "$cp$O_S$t[`"']?$end") -or (Has $c "$cp$k[`"']?$O_S+$w$d[`"'/\\A-Za-z0-9_-]*([/\\][.])?[`"']?$end") -or
    (Has $c "$w_(rm|ri|unlink|del|erase|mv|mi|move|Remove-Item|Move-Item|Rename-Item)$O_S($w$O_S)?$t$e") -or (Has $c "open\([^;]*$t$z$O_S*,$O_S*(mode=)?\\?[`"'][rbt]*[wax+]") -or (Has $c "((write|append)(File|All)[A-Za-z]*|(remove|delete|unlink|rename|move)(Sync)?)\($O_S*$t\\?[`"'``]") -or (Has $c "$t$z\.(write_|open\(\\?[`"'][rbt]*[wax+])")
}
function Own-Shell([string]$c, [string]$n, [string]$d) {      # would this command, from Own-Bare, write over, move or remove the notes file N in folder D? The usual ways only
  $q = '["'']?'; $x = '[^ \t\n\r\f\v;&|]'; $e = '(\z|[ \t\n\r\f\v;&|)])'; $w_ = '(\A|[^A-Za-z0-9_-])'
  $c = Own-Vars $c
  $in = { param($a) $c.IndexOf($a, [StringComparison]::OrdinalIgnoreCase) -ge 0 }
  if ((& $in $n) -and (Has $c '(write_text|writeFile|writelines|WriteAll|\.write\(|os\.(remove|rename|replace)|shutil\.(move|rmtree)|(unlink|rename|rm)(Sync)?\(|["'']w[b+]?["''])')) { return $true }
  $c = @($c.Replace('"', '').Replace("'", '').Split([char[]]'\/') | Where-Object { $_ -cne '' -and $_ -cne '.' }) -join '/'
  $D_ = [regex]::Escape($d); $N_ = [regex]::Escape($n)
  if ($d -and (& $in $d)) {      # a wildcard that takes in the file counts as its name
    foreach ($w in $c.Split([char[]]' ', [StringSplitOptions]::RemoveEmptyEntries)) {
      if ($w -cnotmatch '[*?[]') { continue }
      $b = ($w -creplace '[;&|)].*\z', ''); $b = $b.Substring($b.LastIndexOf('/') + 1)
      if ($b -and (Own-Fits $n $b) -and ($k = $c.IndexOf($w, [StringComparison]::Ordinal)) -ge 0) { $c = $c.Substring(0, $k) + $w.Substring(0, $w.LastIndexOf('/') + 1) + "$n " + $c.Substring($k + $w.Length) }
    }
    if ((Has $c "$w_(rm|unlink|Remove-Item)$O_S[^;&|]*$D_/?$q$e") -or (Has $c "$w_(mv|Move-Item)$O_S[^;&|]*$D_/?$q$O_S+$x") -or
        (Has $c "find$O_S[^;&|]*$D_.*(-delete|-exec$O_S+(rm|mv|sed|perl))") -or (Has $c "$w_(cp|mv|rsync|install|ln)$O_S[^;&|]*$N_$q$O_S+[^;&|]*$D_/?$q$e")) { return $true }
  }
  if (-not (& $in $n)) { return $false }
  # the file itself, not one of the same name elsewhere: a path with its folder in it, or one that does not begin at / or ~
  $y = '[^ \t\n\r\f\v;&|<>]*'; $p = if ($d) { "($y$D_/($y/)?|([^/~ \t\n\r\f\v;&|<>]$y/)?)$N_" } else { "$y$N_" }
  return (Has $c "$w_(rm|mv|truncate|unlink|Remove-Item|Move-Item|Clear-Content|Set-Content|Out-File)$O_S([^;&|]*$O_S)?$p") -or (Has $c "(sed|perl)($O_S.*)?$O_S(-[a-zA-Z0-9]*i|--in-place).*$O_S$p") -or
    (Has $c "(\A|[^>])>\|?$O_S*$p") -or ($d -and (Has $c "(\A|[^>])>\|?$O_S*[^;&|<>]*$D_/($y/)?$N_")) -or (Has $c "$w_(cp|rsync|install|ln)$O_S[^;&|]*$O_S$p$q$O_S*(\z|[;&|)#]|[12]?>)") -or (Has $c "${w_}tee$O_S+([^- \t\n\r\f\v;&|][^;&|]*$O_S)?$p")
}
function Own-Late {      # true when the hook's time is nearly over
  return ([DateTime]::Now - $script:OwnSince).TotalSeconds -ge 15      # as in secret-guard.ps1: only its calls from Claude Code come here
}
# ---------- a new note in ask mode: see ../lib/own.sh ----------
function Ok-Same([string]$fact, [string]$t) {      # does the text (from Own-Plain) say this fact?
  $kw = @(Told-Words $fact); $min = 2
  if ($kw.Count -lt 2) { $kw = @((Own-Plain $fact).Split([char[]]' ', [StringSplitOptions]::RemoveEmptyEntries)); $min = [Math]::Floor(($kw.Count + 1) / 2) }
  $n = @($kw | Where-Object { $t.IndexOf(" $_", [StringComparison]::Ordinal) -ge 0 }).Count
  return $n -ge $min -and $n * 3 -ge $kw.Count
}
function Ok-Proposed([string]$fact, [string]$sid) { if ($sid) { try { [void][IO.Directory]::CreateDirectory("$SI/fails"); [IO.File]::AppendAllText("$SI/fails/$sid.asks", "+$fact`n") } catch { } } }
function Ok-Words { return (Own-No).Replace('|keep|keeping|', '|').Replace('|stays?|staying|remains?|unchanged|untouched|', '|') }
function Ok-No([string]$t) {      # does it say no to saving something? "keep it" is a yes here, "drop it" a no
  $n = Own-Mild (Own-Plain $t)
  return (Own-Regex " ($(Ok-Words)|$(Own-Word 'OWN_BACK')|(drop|discard|delete|remove|trash|bin|throw) (it|that|this|the (skill|draft|note))|keep it (out|as a draft)|only (if|when|once|after)|(save|do|add) (it|that|this) (tomorrow|next week)|nothing|(it|that|this) (is|was|does|did)n( t|t)) ").IsMatch($n)
}
function Ok-Kept([string]$sid, [long]$size, [string]$name) {      # for a new skill (try.ps1): since the record had SIZE bytes, has the user said yes to it, and no no since? See ok_kept and ok_turn in own.sh. Otherwise WHY
  $script:WHY = "The user has not agreed to this skill since it was shown. Show its text, end your reply with `"Proposed: new skill $name`", wait, and run this again with --ok after their yes."
  if (-not (Own-Talk $sid $false $size)) {
    if ($script:TkBad) { $script:WHY = Shared 'OWN_UNREAD'; return $false }
    if (-not [IO.File]::Exists("$SI/fails/$sid.at")) { $script:WHY = "No session with the id $sid is known here. Run it again with --session and the id of this session."; return $false }
    return $true
  }
  Own-All; $yes = $false; $no = $false; $told = ''; $skill = '[Ss]kill|' + [regex]::Escape($name)
  foreach ($x in $script:TkAll) {
    $told += " $($x.said)"; $a = $x.last
    if ($x.q.Count) { $a = ''; for ($i = 0; $i -lt $x.q.Count; $i++) { if ($x.q[$i] -cmatch $skill) { $a += "$($x.a[$i]). " } } }      # picked in a dialog: only the answers to questions about it
    if (Ok-No "$a $($x.rest)") { $no = $true; $yes = $false; continue }
    $t = ''; foreach ($m in [regex]::Matches(($a -creplace '\\[nrt]', '. '), '([^.!;?]*)([.!;?]|\z)')) { if ($m.Length -and $m.Groups[2].Value -cne '?') { $t += "$($m.Groups[1].Value) . " } }      # without its questions
    $r, $of = Own-Offers $x.said 'keep|save|add|install|create|store|want'; $n = Own-Plain $of
    $q = " (keep|save|add|install|create|store|want) (it|that|this|(the |this |that |my |a |your )?([^ ]+ )?([^ ]+ )?skill|(the |this )?(new )?(skill )?$((Own-Plain $name).Trim(' '))) "
    if ($n -cnotmatch ' (draft|later|delete|remove|change) ' -and (($r -eq 0 -and ($n -cmatch '\A ([^ ]+ )?([^ ]+ )?([^ ]+ )?skill ' -or $n.Contains(" $name "))) -or ($r -ne 1 -and $n -cmatch $q))) { $r = 0 } elseif (-not $x.said.Contains('?') -and -not $x.said.Contains('Proposed:')) { $r = 1 }
    else {
      $r = 2; $k = $x.said.LastIndexOf('?')
      if ($k -ge 0) { $t2 = $x.said.Substring(0, $k) -creplace '\\[nrt]', ' ; '; $k = Own-Tail $t2; if ($k -ge 0) { $t2 = $t2.Substring($k + 2) }; if ((Own-Plain $t2) -cmatch '\A ((is|does|do|shall|should|sound|sounds|look|looks|all|you|i|it|this|that|the|skill|ok|okay|good|fine|right|agree|agreed|alright|like) )+\z' -and $x.said -cnotmatch 'drop|delete|discard|remove') { $r = 3 } }
    }      # 0: the reply before it asked about the skill, 2: about something else, 3: only "OK?", 1: about nothing
    $n = Own-Plain $t
    if ($n -cmatch ' (keep|save|install|add|create) (the|this|that|my) ([a-z0-9-]+ ){0,3}skill ') { $yes = $true; $no = $false; continue }
    if ($told -cnotmatch $skill -or $r -eq 2 -or ($r -eq 3 -and ($no -or $x.said -cnotmatch $skill))) { continue }      # a yes to what was said before it, and that was not this
    if ($n -cmatch ' (keep|save|install) (it|that|this) ' -or (-not ($no -and $r -eq 1) -and $n -cmatch '\A (yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go ahead|do it|do that|please do|looks good|sounds good) ') -or ($r -eq 0 -and -not (Own-Regex " ($(Own-Word 'OWN_TASK')) ").IsMatch($n.Replace(' good call ', ' ')) -and ((Own-Regex "\A ([^ ]+ ){0,3}($(Own-Word 'OWN_CLEAR')|$O_GLAD) ").IsMatch($n) -or -not (Own-Unclear $t 'answer')))) { $yes = $true; $no = $false }
  }
  if ($no) { $script:WHY = 'They have said no to something since this skill was shown. Ask about this skill alone, and wait.'; return $false }
  return $yes
}
function Ok-Refused([string]$fact, $o) {      # was the user's latest answer to this fact a no? See ok_said and ok_refused in own.sh
  Own-All; $no = $false; $latest = $false; $last = ''; $save = '(save|saving|remember|note|noting|store|record)'
  foreach ($x in $script:TkAll) {
    $k = $x.said.IndexOf('self-improve is installed.', [StringComparison]::Ordinal); $n = Own-Plain $(if ($k -ge 0) { $x.said.Substring(0, $k) } else { $x.said }); $about = $n -cmatch ' (propos[a-z]*|save|saving|remember) ' -and (Ok-Same $fact $n)
    $a = $x.last
    if ($x.q.Count -gt 1) { $a = ''; for ($i = 0; $i -lt $x.q.Count; $i++) { $n = Own-Plain $x.q[$i]; if ($n -cmatch " $save " -or (Ok-Same $fact $n)) { $a += " $($x.a[$i])" } }; if (-not $a) { $a = $x.last } }
    $a = "$a $($x.rest)"; $last = Own-Plain $a; $latest = $false
    if (Ok-No $a) {
      $latest = $true
      if ($last -cmatch '\A (yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|both|all|only|just|save|remember|add|the [a-z]+|first|[0-9]+) ' -and -not (Own-Regex " ($(Own-Word 'OWN_BACK')) ").IsMatch($last) -and $last -cnotmatch ('\A [a-z]+ ((please|bitte) )*(' + (Own-Word 'OWN_THEN') + '|so|well|then|actually|oh|sorry|hm+|um+|no|nope|nah|not|don t|dont|do not|never|stop|wait|leave|cancel|skip|nein|nicht|warte|non|ne|pas|later|maybe|perhaps|nothing|if|when|once|after|((it|that|this|them) )?(tomorrow|later|next week)) ') -and $last -cnotmatch '\A ((just|only|all|both) ([a-z]+ )?(no|nope)|the ([a-z]+ )?([a-z]+ )?is (no|nope|not)) ' -and $last -cnotmatch ' (no|not|don t|dont|do not|never) ([a-z]+ )?((it|that|this|them|these|those) |\z)') { $latest = $false }      # "yes, and never on Fridays", "the first, not the second": for Claude to read
      elseif ($about -or $last -cmatch " $save ") { $no = $true }
    } elseif (-not $no -and -not $x.q.Count -and $x.said.Trim(' ') -and (Own-Unclear $x.last 'save')) { $latest = $true; if ($about) { $no = $true }
    } elseif ($no) {      # a yes takes back a no when the reply before it asked again
      $r, $of = Own-Offers $x.said "$save|keep|add"; $n = Own-Plain $of
      if ($r -ne 1 -and ((Ok-Same $fact $n) -or ($r -eq 2 -and $about -and $n -cmatch ' (it|this|that|fact|note) '))) { $no = $false }
      elseif ($last -cmatch " $save " -and (Ok-Same $fact $last)) { $no = $false }
      elseif (-not $x.said.Contains('?') -and $last -cmatch ' (save|remember|note|keep) (it|that|this) ') { $no = $false }
    }
  }
  if ($o.yes) { return $false }      # the latest one is marked: "remember that we never ..."
  if ($o.just -and $latest) { $no = $true }; if (-not $no) { return $false }; if (-not $latest) { return $true }
  $old = ''; foreach ($p in $o.old) { $old += Own-Plain $p }; $old += Own-Plain $script:TkSaid      # a fact that they put right themselves in the latest message ("no, it is 8081") is another one
  foreach ($w in (Own-Plain $fact).Split([char[]]' ', [StringSplitOptions]::RemoveEmptyEntries)) { if ($last.Contains(" $w ") -and -not $old.Contains(" $w ")) { return $false } }
  return $true
}
function Ok-Read([string]$sid) {      # once for Ok-Given
  $o = @{ sid = $sid; old = @(); just = $false; yes = $false; n = 0; talk = $false; bad = $false; said = ''; msg = '' }; $new = @()
  $f = "$SI/fails/$sid.asks"; $shut = $false
  if ([IO.File]::Exists($f)) { try { When-Free { [IO.File]::Open($f, 'Open', 'ReadWrite', 'ReadWrite, Delete').Close() } } catch { $shut = $true } }      # the prompt hook has to be able to write there
  foreach ($l in $(if (-not $shut) { Lines $f })) {
    if ($l -ceq '=') { $o.n++; $o.yes = $false; $o.just = $new.Count -gt 0; $o.old += $new; $new = @() } elseif ($l -ceq 'yes') { $o.yes = $true } elseif ($l.StartsWith('+', [StringComparison]::Ordinal)) { $new += $l.Substring(1) }
  }
  if (Own-Talk $sid $true) {
    $k = $script:TkSaid.IndexOf('self-improve is installed.', [StringComparison]::Ordinal)      # the welcome speaks of saving, and proposes nothing
    $o.talk = $true; $m = $script:TkLast; if ($o.yes) { $m = [regex]::Replace($m, '(?s)([.!?;][ \t\n\r\f\v\\]|[Bb]y the way|[Bb]tw).*\z', '') }      # of a marked message only its first sentence
    $o.msg = Own-Plain $m; $o.said = Own-Plain $(if ($k -ge 0) { $script:TkSaid.Substring(0, $k) } else { $script:TkSaid })
  }
  $o.bad = $script:TkBad -or ($shut -and -not $o.talk)
  return $o
}
function Ok-Given([string]$fact, $o) {      # may this new fact be written? Otherwise WHY says what is missing
  $script:WHY = 'The user has not agreed to this yet: end your reply with the Proposed line, wait, and run this again with --ok after their yes.'
  if (-not $o.sid) { $script:WHY = 'Run it again with --session and the id of this session.'; return $false }
  if ($o.bad) { $script:WHY = Shared 'OWN_UNREAD'; return $false }
  if ($o.talk -and $script:TkLate -and ((Ok-No $script:TkLate) -or (Own-After "- $fact"))) { $script:WHY = 'They have said no to something while you worked, and it cannot be told to what. Ask about this alone, and wait.'; return $false }
  if ($o.talk -and (Ok-Refused $fact $o)) { $script:WHY = 'They have said no to this. Leave it, or say what speaks for it, end your reply with the Proposed line, and wait.'; return $false }
  foreach ($p in $o.old) { if (Ok-Same $fact (Own-Plain $p)) { return $true } }
  if (-not $o.talk) {
    if ($o.yes) { return $true }; if ($o.n) { return $false }
    if ([IO.File]::Exists("$SI/fails/$($o.sid).at")) { return $true }      # an app without a prompt hook: nothing can be known there
    $script:WHY = "No session with the id $($o.sid) is known here. Run it again with --session and the id of this session."; return $false
  }
  if ($o.said -cmatch ' (propos[a-z]*|save|saving|remember) ') { $o.just = $true; if (Ok-Same $fact $o.said) { return $true } }
  if (-not $o.yes -and -not ($o.just -and $o.msg -cmatch '\A (yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go ahead|do it|do that|please do) ' -and -not $script:TkLast.Contains('?'))) { return $false }
  return Ok-Same $fact $o.msg
}
function Own-Edit([string]$json) {      # the reason to refuse the call in the hook's JSON, when a line the user told would be lost without their answer; or ''
  $late = 'not run. Ask mode is on, and this is more than could be checked in time for the lines the user told. Do it in smaller parts.'
  if ((Setting 'mode' 'auto') -cne 'ask') { return '' }
  if ($json.Length -gt 500000) { return $late }
  $at = { param($t, $k) [regex]::Match($t, "`"$k`"$O_S*:$O_S*$O_STR", 'Singleline').Groups[1].Value }
  $q = $false; $record = 'not run. Ask mode is on, and this would change or remove the record of this session, where the answers of the user are read. Reading it is allowed.'
  $sid = Clean-Id (& $at $json 'session_id'); $tool = & $at $json 'tool_name'; $shell = $tool -cin 'Bash', 'PowerShell'; $talk = $null
  # edits made on the notes page count as the user's answer: a session does not write them itself, nor look up the page's key
  if ((& $at $json $(if ($shell) { 'command' } else { 'file_path' })) -match 'page-edits\.md|page\.key') { return 'not run. Ask mode is on, and edits from the notes page come from the user alone: they copy them there and paste them. For edits that wait, run "si.sh page-edit".' }
  $what = & $at $json $(if ($shell) { 'command' } else { 'file_path' })      # nor does it write down itself that the user said yes: the prompt hook does (Ok-Given)
  if ((Has $what 'self-improve[^ \t\n\r\f\v]*fails|\.asks') -or ($shell -and (Has $what 'si\.(sh|ps1)[^A-Za-z0-9 \t\n\r\f\v]*[ \t\n\r\f\v]+[^A-Za-z0-9 \t\n\r\f\v]*prompt'))) { return 'not run. Ask mode is on, and whether the user said yes is noted by the plugin''s own hook alone. To save something, use the note command: it says what is missing.' }
  if ($shell) {
    # the note command is told by Claude Code itself which session it runs in; that is not to be changed on the way, nor is it for other apps here
    $cmd = Own-Bare (& $at $json 'command')
    $names = "CLAUDECODE|CLAUDE_CODE_SESSION|agent-save|(\A|[^A-Za-z])env$O_S"      # PowerShell takes them in any capitals
    if (($cmd.Contains('si.sh') -and $cmd -cmatch $names) -or ((Has $cmd 'si\.ps1') -and (Has $cmd $names)) -or $cmd.Contains('agent-notes.sh')) {
      return 'not run. Ask mode is on. In Claude Code notes are changed with "si.sh note", without env, CLAUDECODE or CLAUDE_CODE_SESSION_ID in front, and not the way other apps save.'
    }
    if ($sid -and (Own-Record $cmd $sid)) { return $record }
    $dir = if ($env:CLAUDE_PROJECT_DIR) { $env:CLAUDE_PROJECT_DIR.Replace('\', '/') } else { (& $at $json 'cwd').Replace('\\', '/') }
    $files = @(foreach ($d in $RULES, $COLD) { if ([IO.Directory]::Exists($d)) { $l = @([IO.Directory]::GetFiles($d) | ForEach-Object { $_.Replace('\', '/') } | Where-Object { $_ -cmatch '/[^./][^/]*\.md\z' }); [Array]::Sort($l, [StringComparer]::Ordinal); $l } })
    if ($dir) {
      $files += "$dir/CLAUDE.local.md"; $top = $dir.TrimEnd('/'); while ($top -and -not (Test-Path -LiteralPath "$top/.git")) { $k = $top.LastIndexOf('/'); $top = if ($k -gt 0) { $top.Substring(0, $k) } }
      if ($top -and $top -ne $dir.TrimEnd('/')) { $files += "$top/CLAUDE.local.md" }
    }
  } else {
    $files = @((& $at $json 'file_path').Replace('\\', '/'))
    if ($sid -and (Has $files[0] "/\.claude/projects/.*/$sid\.jsonl\z")) { return $record }
  }
  foreach ($f in $files) {
    $name = $f.Substring($f.LastIndexOf('/') + 1); if (-not $f -or -not [IO.File]::Exists($f)) { continue }
    $all = @(Lines $f); if ($name -ne 'CLAUDE.local.md' -and -not ($all.Count -and $all[0].Contains($MARK))) { continue }
    if ($shell) {
      if (Own-Late) { return $late }
      $d = if ($f.StartsWith("$RULES/", [StringComparison]::Ordinal)) { '.claude/rules' } elseif ($f.StartsWith("$COLD/", [StringComparison]::Ordinal)) { 'self-improve/notes' } else { '' }
      if (-not (Own-Shell $cmd $name $d)) { continue }
      $text = ''
    } elseif ($tool -ceq 'Write') { $text = & $at $json 'content' }
    else {      # Edit, and MultiEdit with its list: every old text in turn, as the tool will do it
      $text = -join @($all | ForEach-Object { (Own-Json $_) + '\n' }); $left = $json; $here = $json
      while (($k = $left.IndexOf('"old_string"', [StringComparison]::Ordinal)) -ge 0) {
        if (Own-Late) { return $late }
        $left = $left.Substring($k + 12); if ($tool -cne 'Edit') { $here = '"old_string"' + $left }
        $old = & $at $here 'old_string'; $new = & $at $here 'new_string'; if (-not $old) { continue }
        $was = $q; $k = if ($q) { -1 } else { $text.IndexOf($old, [StringComparison]::Ordinal) }
        if ($k -lt 0) { $q = $true; $text, $old, $new = $text, $old, $new | ForEach-Object { Own-Straight $_ '\"' }; $k = $text.IndexOf($old, [StringComparison]::Ordinal) }      # the Edit tool then takes curly and straight quotes for the same: all are made straight here, and in the lines below
        if ($k -lt 0) { continue }
        $text = if ($was -or $here -cmatch "`"replace_all`"$O_S*:$O_S*true") { $text.Replace($old, $new) <# behind an edit that made them straight it cannot be told which place is meant: all count #> } else { $text.Substring(0, $k) + $new + $text.Substring($k + $old.Length) }
      }
    }
    foreach ($l in $all) {      # each line that would go has to be one the user asked about
      if (-not (Own-Line $l)) { continue }
      if (Own-Late) { return $late }
      if (Own-Has $text $(if ($q) { Own-Straight $l '"' } else { $l })) { continue }
      if ($null -eq $talk) { $talk = $sid -and (Own-Talk $sid) }
      if ($talk -and (Own-Wants $l ($name -creplace '\.md\z', ''))) { continue }
      return "not written. Ask mode is on, and the user told you this line of $name, which would be changed or lost: `"$(Own-Shown $l)`". It changes only after their answer. If they have not been asked, end your reply with a Proposed: line that gives the old text and the new one, and wait. If they have agreed, use the note command of the capture-knowledge skill with --replace or --remove, --ok and --answer `"<their words>`". Other lines of the file can still be edited."
    }
  }
  return ''
}
