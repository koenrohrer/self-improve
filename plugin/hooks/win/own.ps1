# self-improve helper on Windows without Git Bash: ../lib/own.sh for PowerShell. In ask mode, what the user told changes only after their answer; what counts
# as one is explained there. si.ps1 loads this file. Same questions in the same order as there, same words (dev/test_windows.py compares them).
$O_S = '[ \t\n\r\f\v]'; $O_STR = '"((?>[^"\\]+|\\.)*)"'      # a blank, and a string in JSON
function Has([string]$t, [string]$re, [int]$seconds = 3) { return (New-Object Text.RegularExpressions.Regex($re, 'IgnoreCase, CultureInvariant, Singleline', [TimeSpan]::FromSeconds($seconds))).IsMatch($t) }      # \z where the bash script has $. Out of time is an error, and that a refusal
function Own-Line([string]$l) {      # told by the user, and not given to the team since: about such a line the team's word holds
  return (Test-Fact $l) -and $l.Contains(', told by user') -and $l -cnotmatch '\([^()]*, told by user, shared with the team\)\s*\z'
}
function Own-Shown([string]$l) { $f = Fact $l; if (Test-Secret $f) { return '(not repeated: it looks like it holds a secret, or could not be checked)' }; return $f }
function Own-Plain([string]$t) {      # its words, one space around each: a quote may differ in its commas. Only A to Z change to small letters, as in the bash script
  $t = $t.Replace('\n', ' ').Replace('\r', ' ').Replace('\t', ' '); foreach ($c in 65..90) { $t = $t.Replace([char]$c, [char]($c + 32)) }
  $t = [regex]::Replace($t, '[ \t\n\r\f\v!-/:-@\[-`{-~]+', ' ').Trim(' '); if ($t) { return " $t " }; return ' '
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
function Own-Blank([string]$t) { return $t -cmatch '\A(\\[nrtbf]|\\u00[01][0-9a-f]|\[Image #[0-9]+\]|[\x00-/:-@\[-`{-~]|[\u00a0\u2000-\u200f\u2028\u2029\u202f\u2060\u3000\ufeff])*\z' }      # nothing but blanks, signs and "[Image #1]", as it stands in JSON
function Own-Typed([string]$v) {      # with a marked paste in the text, as it stands in JSON: TyOut = what is typed around the pastes, with " . " for each of them, and TyPasted = the pastes, those with only blanks, signs or "[Image #1]" between them as one. A paste without an end goes to the end of the text. False, and TyOut = the text, without a paste
  $script:TyOut = $v; $script:TyPasted = @(); $m = [regex]::Match($v, '<pasted_content[ >]'); if (-not $m.Success) { return $false }; $o = ''; $l = @()
  while ($m.Success) {
    $gap = $v.Substring(0, $m.Index); $o += "$gap . "; $v = $v.Substring($m.Index); $e = '</pasted_content>'
    $m = [regex]::Match($v, '\A<pasted_content id=(\\"[^"\\]*\\")>'); if ($m.Success -and $v.Contains("</pasted_content id=$($m.Groups[1].Value)>")) { $e = "</pasted_content id=$($m.Groups[1].Value)>" }      # its own end: a paste may hold the plain one
    $k = $v.IndexOf($e, [StringComparison]::Ordinal); $k = if ($k -lt 0) { $v.Length } else { $k + $e.Length }; $t = $v.Substring(0, $k); $v = $v.Substring($k)
    if ($l.Count -and (Own-Blank $gap)) { $l[-1] += $gap + $t } else { $l += $t }
    $m = [regex]::Match($v, '<pasted_content[ >]')
  }
  $script:TyOut = $o + $v; $script:TyPasted = $l; return $true
}
function Own-Talk([string]$sid) {      # TkN messages of the user's, TkLast the latest, TkSaid what was replied between the last two; TkQ and TkA the questions and answers when it came from the question dialog, TkAsk what was offered there, TkPick what was picked beside a reply of their own, TkNote the notes they added to their answers, and what they said since when they refused or allowed a tool; TkCut when the row of the latest one is not there whole; TkLast has no words when the latest one, or what came after it, is only a paste or a picture; false without a record, and with TkBad when it cannot be read to its end: then what was read so far is no answer
  $script:TkBad = $true; $script:TkN = 0; $script:TkLast = ''; $script:TkSaid = ''; $script:TkQ = @(); $script:TkA = @(); $script:TkAsk = ''; $script:TkPick = ''; $script:TkNote = ''; $script:TkCut = $false; $said = New-Object Text.StringBuilder; $f = ''
  try { $dirs = @()
  if ([IO.Directory]::Exists("$CONF/projects")) {
    $dirs = [IO.Directory]::GetDirectories("$CONF/projects"); [Array]::Sort($dirs, [StringComparer]::Ordinal)
    foreach ($d in $dirs) { if ([IO.File]::Exists("$d/$sid.jsonl")) { $f = "$d/$sid.jsonl"; break } }
  }
  if (-not $f) { foreach ($d in $dirs) { [void][IO.Directory]::GetFiles($d, "$sid.jsonl") }; $script:TkBad = $false; return $false }      # a folder that cannot be opened is an error here
  $rows = New-Object Collections.Generic.Queue[string]; $s = New-Object IO.FileStream($f, 'Open', 'Read', 'ReadWrite, Delete'); $size = $s.Length; $r = New-Object IO.StreamReader($s, (New-Object Text.UTF8Encoding($false)))      # Claude Code may be writing to it
  try {
    while ($null -ne ($l = $r.ReadLine())) {
      $k = if ($l.Contains('"type":"user"')) { 0 } else { $l.IndexOf('"role":"assistant"', [StringComparison]::Ordinal) }
      if ($k -lt 0 -or ($k -gt 0 -and $l.IndexOf('"type":"text"', $k, [StringComparison]::Ordinal) -lt 0)) { continue }
      if ($l.Contains('"isSidechain":true') -or $l.Contains('"isMeta":true') -or $l.Contains('"isCompactSummary":true') -or $l.Contains('"type":"api-request-blob"')) { continue }      # the last one: newer records keep copies of earlier messages in between
      if ($l.Contains('"tool_use_id"') -and -not $l.Contains('"toolUseResult":{"questions"')) { $l = Own-Said $l; if (-not $l) { continue } }
      $rows.Enqueue($l); if ($rows.Count -gt 300) { [void]$rows.Dequeue() }
    }
    if ($s.Length -lt $size) { return $false }      # it got shorter meanwhile
  } finally { $r.Close() }
  $sent = '\A(' + (Shared 'SENT') + '|' + (Shared 'WRAP') + '|.*' + (Shared 'SENT_END') + '\z)'; $sent = New-Object Text.RegularExpressions.Regex($sent, 'Singleline, CultureInvariant')      # by Claude Code or another session, not by the user
  foreach ($l in $rows) {
    $k = $l.LastIndexOf('"toolUseResult":{"questions"', [StringComparison]::Ordinal); if ($k -ge 0) { $l = $l.Substring($k) }
    $cut = -not $l.EndsWith('}', [StringComparison]::Ordinal); if ($l.Length -gt 6000) { $b = [Text.Encoding]::UTF8.GetBytes($l); if ($b.Length -ge 20000) { $cut = $true }; if ($b.Length -gt 20000) { $l = [Text.Encoding]::UTF8.GetString($b, 0, 20000) } }
    $q = @(); $w = @(); $o = ''; $p = ''; $n = ''; $lone = $false; $l += '"'      # a long one is cut, and closed again
    # said with a no or a yes to a command, a file change or a plan: no message of its own, and like a note it can only stop
    if ($l.StartsWith('"refused"', [StringComparison]::Ordinal)) { $script:TkNote += ' no'; continue }
    if ($l.StartsWith('"allowed"', [StringComparison]::Ordinal)) {
      $e = 0; foreach ($m in [regex]::Matches($l, "`"text`"$O_S*:$O_S*$O_STR", 'Singleline')) { $e = $m.Index + $m.Length; if ($m.Groups[1].Value -cnotmatch '\A<[a-z]+[-_][a-z_-]*>' -and -not $sent.IsMatch($m.Groups[1].Value)) { $script:TkNote += ' ' + $m.Groups[1].Value } }      # not what the app adds ("<system-reminder>...")
      if (-not $l.Substring($e).StartsWith('}]}', [StringComparison]::Ordinal)) { $script:TkNote += ' no' }; continue      # not closed behind the last one: it is cut, and may go on with a no
    }
    if ($l.Contains('"role":"assistant"')) { [void]$said.Append(' ' + [regex]::Match($l, "`"text`"$O_S*:$O_S*$O_STR", 'Singleline').Groups[1].Value); continue }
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
      $m = [regex]::Match($l, "`"content`"$O_S*:$O_S*$O_STR", 'Singleline'); $v = $m.Groups[1].Value; if ($m.Success -and $sent.IsMatch($v)) { continue }; if ($v -cmatch '\A<pasted_content[ >]') { $v = ''; $lone = $true }
      if (-not $m.Success) {      # in parts: what an editor adds ("<ide_opened_file>...") stands in front of the user's words
        $by = $false; $app = $false
        foreach ($m in [regex]::Matches($l, "`"text`"$O_S*:$O_S*$O_STR", 'Singleline')) {
          $a = $m.Groups[1].Value
          if ($a -cmatch '\A<command-') { $v += $a } elseif ($a -cmatch '\A<pasted_content[ >]') { $lone = $true } elseif ($a -cmatch '\A<') { if ($sent.IsMatch($a)) { $app = $true } } elseif ($sent.IsMatch($a)) { $by = $true } elseif ($by) { $n += " $a" } else { $v += $(if ($v) { ' ' }) + $a }      # what follows a part that was sent may belong to it: like a note it can only stop
        }
        if (-not $v) { $script:TkNote += $n }
        if ($by -or $app) { $lone = $false <# a part of it was sent, so the paste or the picture is not the user's either #> } elseif ($l.Contains('"type":"image"')) { $lone = $true }
      }
    }
    if ($v -eq '' -and $cut) { $script:TkCut = $true }      # a message, but its words are behind the cut
    if ($v -eq '' -and $lone) { $script:TkLast = ''; $script:TkQ = @(); $script:TkA = @(); $script:TkAsk = ''; $script:TkPick = '' }      # nothing but a marked paste or a picture: the newest message, and no yes, so what was said before it is over. The next typed one is judged as without it
    if ($v -eq '' -or ($v -cnotmatch '\A<command-' -and $v -cmatch '\A(<|\[Request interrupted|Caveat:|This session is being continued)')) { continue }
    $script:TkN++; $script:TkLast = $v; $script:TkSaid = $said.ToString(); [void]$said.Clear(); $script:TkQ = $q; $script:TkA = $w; $script:TkAsk = $o; $script:TkPick = $p; $script:TkNote = $n; $script:TkCut = $cut
  }
  if ((Own-Typed $script:TkLast) -and (Own-Blank $script:TyOut)) { $script:TkLast = ' '; $script:TkQ = @(); $script:TkA = @() }      # what stands inside a paste is not said by the user: a message, but one without words
  $script:TkBad = $false; return $true
  } catch { return $false }
}
function Own-Names([string]$t, [string]$l, [string]$file, [int]$want = 1) { return (Own-Uses $t $l $file) -ge $want }      # does TEXT use WANT telling words of the line or its topic (all there are, when fewer)?
function Own-Uses([string]$t, [string]$l, [string]$file) {      # how many it uses, 9 for all
  $file = $file.Replace('-', ' '); $kw = @(Told-Words "$(Fact $l) $file"); if (-not $kw.Count) { $kw = @($file) }
  $t = Own-Plain $t; $n = @($kw | Where-Object { $t.IndexOf(" $_", [StringComparison]::OrdinalIgnoreCase) -ge 0 }).Count
  if ($n -eq $kw.Count) { return 9 }; return $n
}
function Own-SaveSaid {      # is the whole message "undo your last save", in one of its four wordings? Plain blanks and letters only. Neither a long message nor one whose row was cut counts: what stands behind the words may be lost
  return -not $script:TkCut -and $script:TkLast.Length -lt 200 -and $script:TkLast -cnotmatch '[^ -~]' -and (Has $script:TkLast '\A *((please|pls|ok|okay|no|actually)[, ]+)*(undo +(your|my|the)|take +back +your) +last +save[ .!]*\z')
}
function Own-SaveLast {      # is the latest change a save, and was the history read to its end? An entry whose first line was cut short is skipped by Read-History, and the save before it would pass for the latest
  $last = ''; foreach ($h_ in $script:HI) { if ($h_.StartsWith('@', [StringComparison]::Ordinal)) { $last = $h_ } }
  $m = [regex]::Match($last, '\A@([0-9]+) [0-9-]+ (add|replace|remove) [0-9]+ 0 .'); return $script:E.Count -gt 0 -and $m.Success -and [int]$m.Groups[1].Value -eq $script:E[-1].id
}
function Own-Kind([string]$m, [string]$id) {      # what does the text ask for? 'that' for "undo that", 'save' for "undo your last save", 'id' for the change ID, 'line' for the line it names, or ''
  $verb = '(remove|delete|drop|correct|update|change|replace|reword|fix|forget|undo|revert)'; $no = '(not|never|cannot|without|if|unless|whether|why|how|what|explain|nobody|stop|avoid|(do|does|did|wo|would|should|could|ca|is|was)n[^a-z ]{0,3}t)'
  $ask = "\A$O_S*((and|but|so|hey|wait)(,|$O_S)+)?(why|when|who|how|what|which|where|did|do|does|have|has|had|was|were|is|are|should|shall)$O_S"
  if ((Has $m "(\A|[^a-z])$no(,|$O_S)([^.;!?]*$O_S)?$verb") -or (Has $m $ask)) { return '' }      # "don't ever delete ...", "why did you delete ...?"
  if ($m.Contains('?') -and -not (Has $m "(can|could|would|will)$O_S+(you|we)$O_S+((please|also|just)$O_S+)*$verb$O_S") -and -not (Has $m "\A$O_S*((please|ok|okay)(,|$O_S)+)*$verb$O_S")) { return '' }
  if (Has $m "\A$O_S*((please|pls|ok|okay|no|actually)(,|$O_S)+)*(undo|revert|forget|take)($O_S+(that|it|this|the${O_S}last$O_S(one|change|thing|note)))?($O_S+back)?[ \t\n\r\f\v.!]*\z") { return 'that' }
  if (Own-SaveSaid) { return 'save' }
  if ($id -and (Has $m "(\A|[^a-z])(undo|revert)$O_S+([a-z]+$O_S+){0,3}$id([^0-9]|\z)")) { return 'id' }
  if ((Has $m "\A$O_S*(Remove${O_S}this${O_S}note${O_S}from|Change${O_S}this${O_S}note${O_S}in)$O_S") -or
      (Has $m "(\A|[^a-z])(remove|delete|drop|correct|update|change|replace|reword|fix)$O_S+(the|that|this|my|your)$O_S+([^ \t\n\r\f\v]+$O_S+){0,3}note([^a-z]|\z)") -or
      (Has $m "(\A|[^a-z])forget$O_S+(that|this|it|about|the|what|my)([^a-z]|\z)")) { return 'line' }
  return ''
}
function Own-Request([string]$l, [string]$file, [bool]$undo = $false, [string]$id = '') {      # does the user's latest message itself ask for the line to be changed, removed or taken back?
  if ($script:TkNote) { return $false }      # with a note beside it, it is judged as an answer
  $m = $script:TkLast; if ($m.Length -gt 2000) { $m = $m.Substring(0, 2000) }
  $kind = Own-Kind $m $id
  if ($kind -and (Own-Typed $m)) { $kind = Own-Kind $script:TyOut $id; if ($kind -cin 'that', 'save') { $kind = '' } }      # what is asked for has to be typed; the line may be named in a paste. "undo that" beside one is no whole message, as before
  if ($kind -ceq 'that') {
    if ($undo -and -not $id) { return $true }
    $at = ''; $last = @()
    foreach ($h_ in (Lines $HIST)) {      # every line of the latest save
      if ($h_.StartsWith('@', [StringComparison]::Ordinal)) { $x = $h_.Split(' ')[0]; if ($x -cne $at) { $last = @() }; $at = $x } elseif ($h_.StartsWith('+', [StringComparison]::Ordinal)) { $last += $h_.Substring(1) }
    }
    if ($last -ccontains $l) { return $true }
    $script:WHY = 'For "undo that" run the undo command. If they mean this line, they have to say so.'; return $false
  }
  if ($kind -ceq 'save') {      # only the undo command, for the latest change, and only while that is a save: the same message never takes back a second one
    if (-not $undo -or $id) { $script:WHY = 'For "undo your last save" run the undo command, without a number.'; return $false }
    return (Own-SaveLast)
  }
  if ($kind -ceq 'id') { return $true }
  if ($kind -ceq 'line') { return Own-Names $m $l $file }
  return $false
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
function Own-Asked([string]$answer, [string]$sid, [string]$l, [string]$file, [bool]$undo = $false, [string]$id = '') {      # has the user agreed to a change of the line? If not, WHY says what is missing
  $aye = '(yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go ahead|do it|do that|please (do|change|replace|remove|delete|update))'; $said = Own-Plain $answer
  $ask = 'End your reply with a Proposed: line that gives the old text and the new one, say what speaks for it, and wait. After their yes run the command again with --answer "<their words>".'
  $script:WHY = "They have not been asked. $ask"
  if ($env:CLAUDE_CODE_SESSION_ID) { $sid = $env:CLAUDE_CODE_SESSION_ID }; $sid = Clean-Id $sid
  if (-not $sid) { $script:WHY = 'Run it again with --session and the id of this session.'; return $false }
  if (-not (Own-Talk $sid)) {
    if ($script:TkBad) { $script:WHY = Shared 'OWN_UNREAD'; return $false }
    if (-not [IO.File]::Exists("$SI/fails/$sid.at")) { $script:WHY = "No session with the id $sid is known here. Run it again with --session and the id of this session."; return $false }
    if (@(Lines "$SI/fails/$sid.asks" | Where-Object { $_ -cin '=', '~' })[-1] -ceq '~') { $script:WHY = "The latest message is not from the user, so it is no answer. $ask"; return $false }
    return $said -cne ' '
  }
  if (Own-Request $l $file $undo $id) { return $true }
  if ($said -ceq ' ' -or $script:TkN -le 1) { return $false }
  $was = $said; $typed = ''; $tie, $no = Own-Tie $l $file; $last = Own-Plain $tie; $no = Own-Plain $no; $all = $no
  if (-not $last.Contains($said)) {      # an emoji or accent may arrive garbled in a Windows terminal: then the rest has to match
    $w = Own-Plain ($said -creplace '[^\x00-\x7f]', ' ')
    if ($w -cne ' ' -and (Own-Plain ($last -creplace '[^\x00-\x7f]', ' ')).Contains($w)) { $said = $last }
  }
  if (-not $last.Contains($said)) { $script:WHY = "--answer has to be words from their latest message. If that message was no answer to this, they have not been asked. $ask"; return $false }
  if (Own-Typed $tie) {      # words that stand only inside a paste are not the user's. A no or a question there still counts, as before
    $typed = Own-Plain $script:TyOut; $bare = { param($t) Own-Plain ($t -creplace '[^\x00-\x7f]', ' ') }; $x = if ($said -ceq $was -or @($was.Split(' ') | Where-Object { $_ -cmatch '[^\x00-\x7f]' -and $typed.Contains(" $_ ") }).Count) { ' ' } else { & $bare $was }      # only when it arrived garbled, as above: else the exact words decide alone, also a yes without Latin letters that is named with words of the paste
    if (-not $typed.Contains($was) -and ($x -ceq ' ' -or -not (& $bare $typed).Contains($x)) -and @($script:TyPasted | Where-Object { $n = Own-Plain $_; $n.Contains($was) -or ($x -cne ' ' -and (& $bare $n).Contains($x)) }).Count) { $script:WHY = "Those words stand only inside a text they pasted, so they are no answer of theirs. $ask"; return $false }
  }
  foreach ($w in 'problem', 'worries', 'objection', 'objections') { if ($no.StartsWith(" no $w", [StringComparison]::Ordinal)) { $no = $no.Substring(4 + $w.Length) } }
  $k = $no.IndexOf(' why not ', [StringComparison]::Ordinal); if ($k -ge 0) { $no = $no.Substring(0, $k) + ' ' + $no.Substring($k + 9) }
  if (Has $no ' (no|nope|nah|not|don t|dont|do not|never|stop|wait|keep|leave|stay|stays|unchanged|cancel|skip|except|but|nein|nicht|kein|keine|lass|bleibt|non|pas) ') {
    $script:WHY = 'Their latest message says no to something, and it cannot be told to what. Ask about this line alone, and wait.'
    if (-not (Has $no '\A (yes|yep|yeah|yup|ok|okay|sure|ja|oui|si|agreed|go ahead) ') -or (Has $no '\A [a-z]+ (no|nope|nah|not|don t|dont|do not|never|stop|wait|keep|leave|cancel|skip|nein|nicht) ')) { return $false }
    if (Has $no ' (no|not|don t|dont|do not|never|keep|leave|except|but|skip) ([a-z]+ )?((it|that|this|them|these|those) |\z)') { return $false }      # no to "it" or "that": to what?
    if (Own-Names $all $l $file) { return $false }
    if ($said -cne $all) { if ($last -ceq $all) { $script:WHY = 'Their latest message also says no to something. Read it again: only if it agrees to this very change, run the command again with the whole message as --answer.' }; return $false }
  }
  if (-not (Has $last "\A $aye ") -and ($script:TkNote.Contains('?') -or ($tie.Contains('?') -and (-not (Has (Own-Plain $tie.Substring($tie.LastIndexOf('?') + 1)) "\A $aye ") -or ($typed -and $script:TyOut.Contains('?') -and -not (Has (Own-Plain $script:TyOut.Substring($script:TyOut.LastIndexOf('?') + 1)) "\A $aye ")))))) {      # a question is no yes, unless one stands beside it
    $script:WHY = 'Their latest message is a question, not an answer. Answer it, ask about this line again, and wait.'; return $false
  }
  if (Own-Names $script:TkSaid $l $file 2) { return $true }
  # or they name it themselves, and say what is to happen: "yes, and change my GATEWAY_URL line too"
  if (-not $tie.Contains('?') -and (Has $(if ($typed) { $typed } else { $last }) ' (yes|yep|ok|okay|sure|ja|oui|si|change|replace|correct|update|remove|delete|drop|fix|forget) ') -and (Own-Names $last $l $file 2)) { return $true }
  $script:WHY = "Your reply before their latest message did not name this line, so that message was no answer about it. $ask"
  return $false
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
  $script:OwnCmd = $c      # for Own-Into: with its line ends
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
function Own-Folder {      # the folder Claude Code uses, as a pattern; one that CLAUDE_CONFIG_DIR names by its last name, behind a link by both
  if (-not $CONF_OLD) { return '\.claude' }
  return '(\.claude|' + (@($CONF, (Real $CONF) | ForEach-Object { ($_ -creplace '\A.*/', '') -creplace '[^A-Za-z0-9]+', '[^A-Za-z0-9]+' } | Select-Object -Unique) -join '|') + ')'
}
function Own-Record([string]$c, [string]$sid) {      # would this command, from Own-Bare, write to, move or remove a file named like the record of session SID, in Claude Code's folder of records? Without a record an answer is taken as given. Reading and copying away are no matter. The usual ways only
  $c = Own-Vars $c; foreach ($v in 'CLAUDE_CODE_SESSION_ID', 'env:CLAUDE_CODE_SESSION_ID') { $c = $c.Replace('$' + $v, $sid).Replace('${' + $v + '}', $sid) }; foreach ($v in 'CLAUDE_CONFIG_DIR', 'env:CLAUDE_CONFIG_DIR') { $c = $c.Replace('$' + $v, $CONF).Replace('${' + $v + '}', $CONF) }
  $k = "$sid[`"']?\.jsonl"; if (-not (Has $c $k)) { return $false }
  $w_ = '(\A|[^A-Za-z0-9_-])'; $d = (Own-Folder) + '["'']?[/\\]+["'']?projects'; $w = "([^;&|#]|[^ \t\n\r\f\v;&|]#)*"; $cp = "$w_(cp|mv|rsync|install|ln|Copy-Item|Move-Item)$O_S$w"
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
function Own-Into {      # after Own-Bare: is a CLAUDE.local.md written over by a > with its path in quotes, as in > 'C:\a b\CLAUDE.local.md'? Own-Shell takes the quotes out and then sees where a path ends only when it has no blank. This walks
  # through the command as PowerShell reads it, so that a > in a text or a comment is none, but one in $( ) or in powershell -Command "..." is. What it cannot follow it leaves. See own_into
  $v = $script:OwnCmd; if (-not (Has $v '>.*CLAUDE\.local\.md')) { return $false }
  $one = "'\u2018-\u201B"; $two = '"\u201C-\u201E'; $in = ''; $i = 0; $go = [regex]"[$one$two``()#>]"; $text = [regex]"[$two``$]"      # in: one letter for each open " (d) and bracket (b)
  $path = New-Object Text.RegularExpressions.Regex("\G>[ \t]*((?:[^\s;&|<>()``$one$two]|``.|[$two](?:[^``$two]|``.)*[$two]|[$one][^$one]*[$one])*)(?=\z|[\s;&|<>})$one$two])", 'Singleline', [TimeSpan]::FromSeconds(3))
  $is = { param($t, $at) ($k = $path.Match($t, $at)).Success -and ($k.Groups[1].Value -creplace "[$one$two]", '') -match '(\A|[/\\])CLAUDE\.local\.md\z' }
  $some = $false; foreach ($w in $v.Split('>') | Select-Object -Skip 1) { if ($w -match 'CLAUDE\.local\.md' -and (& $is ">$w" 0)) { $some = $true; break } }; if (-not $some) { return $false }      # first, as it is quick: is there such a > at all, in a text or not?
  $n = 0
  while ($true) {
    if (++$n % 500 -eq 0 -and (Own-Late)) { return $true }      # out of time: the caller refuses
    $m = $(if ($in.EndsWith('d')) { $text } else { $go }).Match($v, $i); if (-not $m.Success) { return $false }
    $i = $m.Index; $a = $v[$i]; $was = $v.Substring([Math]::Max(0, $i - 200), $i - [Math]::Max(0, $i - 200)); $i++
    if ($a -ceq '`') { $i++ }
    elseif ($a -ceq '$') { if ($i -lt $v.Length -and $v[$i] -ceq '(') { $in += 'b'; $i++ } }
    elseif ($a -ceq '(') { $in += 'b' }
    elseif ($a -ceq ')') { if ($in.EndsWith('b')) { $in = $in.Substring(0, $in.Length - 1) } }
    elseif ($a -ceq '#') { if ($was -match '(\A|[\s;&|(])\z') { $i = $v.IndexOf("`n", $i); if ($i -lt 0) { return $false } } }
    elseif ($a -ceq '>') {
      if ($i -lt $v.Length -and $v[$i] -ceq '>') { $i++ }
      elseif (& $is $v ($i - 1)) { return $true }
    } elseif ($in.EndsWith('d')) { $in = $in.Substring(0, $in.Length - 1) }
    elseif ($was.EndsWith('@') -and ($m = [regex]::Match($v.Substring($i), '\A[ \t]*\r?\n')).Success) {      # its own kind of here-document
      $m = ([regex]"\n$(if ("$a" -match "[$two]") { "[$two]" } else { "[$one]" })@").Match($v, $i + $m.Length - 1); if (-not $m.Success) { return $false }; $i = $m.Index + 3
    } elseif ($was -match '(\A|[^A-Za-z0-9_-])((ba|da|z|k)?sh|powershell|pwsh)(\.exe)?([ \t]+-[A-Za-z]+)*[ \t]+-[A-Za-z]*c(ommand)?[ \t]*\z|(\A|[^A-Za-z0-9_-])(iex|Invoke-Expression)[ \t]*\z') { }      # a shell runs what is in it
    elseif ("$a" -match "[$two]") { $in += 'd' }
    else { $m = ([regex]"[$one]").Match($v, $i); if (-not $m.Success) { return $false }; $i = $m.Index + 1 }
    if ($i -ge $v.Length) { return $false }
  }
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
function Ok-Read([string]$sid) {      # once for Ok-Given
  $o = @{ sid = $sid; old = @(); just = $false; yes = $false; n = 0; talk = $false; bad = $false; said = ''; msg = '' }; $new = @()
  foreach ($l in (Lines "$SI/fails/$sid.asks")) {
    if ($l -ceq '=') { $o.n++; $o.yes = $false; $o.just = $new.Count -gt 0; $o.old += $new; $new = @() } elseif ($l -ceq '~') { $o.n++; $o.yes = $false } elseif ($l -ceq 'yes') { $o.yes = $true } elseif ($l.StartsWith('+', [StringComparison]::Ordinal)) { $new += $l.Substring(1) }
  }
  if (Own-Talk $sid) {
    $k = $script:TkSaid.IndexOf('self-improve is installed.', [StringComparison]::Ordinal)      # the welcome speaks of saving, and proposes nothing
    $o.talk = $true; $m = $script:TkLast; if ($o.yes) { $m = [regex]::Replace($m, '(?s)([.!?;][ \t\n\r\f\v\\]|[Bb]y the way|[Bb]tw).*\z', '') }      # of a marked message only its first sentence
    $o.msg = Own-Plain $m; $o.said = Own-Plain $(if ($k -ge 0) { $script:TkSaid.Substring(0, $k) } else { $script:TkSaid })
  }
  $o.bad = $script:TkBad
  return $o
}
function Ok-Given([string]$fact, $o) {      # may this new fact be written? Otherwise WHY says what is missing
  $script:WHY = 'The user has not agreed to this yet: end your reply with the Proposed line, wait, and run this again with --ok after their yes.'
  if (-not $o.sid) { $script:WHY = 'Run it again with --session and the id of this session.'; return $false }
  foreach ($p in $o.old) { if (Ok-Same $fact (Own-Plain $p)) { return $true } }
  if ($o.bad) { $script:WHY = Shared 'OWN_UNREAD'; return $false }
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
  $into = $null; $sid = Clean-Id (& $at $json 'session_id'); $tool = & $at $json 'tool_name'; $shell = $tool -cin 'Bash', 'PowerShell'; $talk = $null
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
      if ($top -and [IO.File]::Exists("$top/.git") -and [IO.File]::ReadAllText("$top/.git").Replace('\', '/') -match '^gitdir: (.+?)/\.git/worktrees/') { $files += "$($Matches[1])/CLAUDE.local.md" }      # a worktree's repo notes lie in the main folder: Get-RepoFile
    }
  } else {
    $files = @((& $at $json 'file_path').Replace('\\', '/'))
    if ($sid -and (Has $files[0] "$(if (-not $CONF_OLD) { '/\.claude' })/projects/.*/$sid\.jsonl\z")) { return $record }
  }
  foreach ($f in $files) {
    $name = $f.Substring($f.LastIndexOf('/') + 1); if (-not $f -or -not [IO.File]::Exists($f)) { continue }
    $all = @(Lines $f); if ($name -ne 'CLAUDE.local.md' -and -not ($all.Count -and $all[0].Contains($MARK))) { continue }
    if ($shell) {
      if (Own-Late) { return $late }
      $d = if ($f.StartsWith("$RULES/", [StringComparison]::Ordinal)) { if ($CONF_OLD) { 'rules' } else { '.claude/rules' } } elseif ($f.StartsWith("$COLD/", [StringComparison]::Ordinal)) { 'self-improve/notes' } else { '' }
      if (-not ((Own-Shell $cmd $name $d) -or (-not $d -and $(if ($null -eq $into) { $into = Own-Into }; $into)))) { continue }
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
      if ($talk -and (Own-Request $l ($name -creplace '\.md\z', ''))) { continue }
      return "not written. Ask mode is on, and the user told you this line of $name, which would be changed or lost: `"$(Own-Shown $l)`". It changes only after their answer. If they have not been asked, end your reply with a Proposed: line that gives the old text and the new one, and wait. If they have agreed, use the note command of the capture-knowledge skill with --replace or --remove, --ok and --answer `"<their words>`". Other lines of the file can still be edited."
    }
  }
  return ''
}
