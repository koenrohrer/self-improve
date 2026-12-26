# self-improve on Windows without Git Bash: does a text hold a secret? The rules of ../secret-guard.sh, one by one, for Windows PowerShell 5.1 and
# PowerShell 7. Only functions; secret-guard.ps1 and si.ps1 load it. A change to a rule there is made here too: dev/test_windows.py runs both on the
# same texts and fails when this one lets something through that the other stops. Why a rule is the way it is stands there.
# This file is plain ASCII: PowerShell 5.1 reads a script without a byte-order mark in the old Windows code page.
# A pattern that takes too long stops with an error, which counts as "not checked", and that is refused.

function Rx([string]$p, [switch]$i) {      # \z where the bash script has $: here $ would also match before a last line end
  $o = [Text.RegularExpressions.RegexOptions]'CultureInvariant, Singleline'
  if ($i) { $o = $o -bor [Text.RegularExpressions.RegexOptions]::IgnoreCase }
  return ,(New-Object Text.RegularExpressions.Regex($p, $o, [TimeSpan]::FromSeconds(1.5)))
}
$script:Late = 'more than could be checked in time'
$script:Since = [DateTime]::Now            # the hook sets it to the start of the process
$script:LateAt = 7                         # seconds; secret-guard.ps1 sets 15 for a call of Claude Code
function Test-Late { return ([DateTime]::Now - $script:Since).TotalSeconds -ge $script:LateAt }

$WS = '[ \t\n\r\f\v]'; $NW = '[^ \t\n\r\f\v]'; $BL = '[ \t]'; $QU = '["''`*]'; $VA = '[A-Za-z0-9/+_.=-]{16,}'
# ---------- small tests on one value ----------
$RMade1 = Rx 'abcdef|abc123|012345|123456|^1234|xxxx|example|dummy|sample|placeholder|fake|changeit|somevery|(^|[^a-z])test([^a-z]|\z)' -i
$RMade2 = Rx '00010203|01020304|00112233|fffefdfc|ffeeddcc|deadbeef|cafebabe|27182818|31415926|aaaaaaaa|11111111' -i
function Test-MadeUp([string]$v) { return $RMade1.IsMatch($v) -or $RMade2.IsMatch($v) }
function Test-Vector([string]$v) {
  if (($v -creplace '[^0fF]', '').Length * 2 -gt $v.Length) { return $true }
  $b = @(0..7 | ForEach-Object { [Convert]::ToInt32($v.Substring($_ * 2, 2), 16) })
  foreach ($k in 2..7) { if ($b[$k] - $b[$k - 1] -ne $b[1] - $b[0]) { return $false } }
  return $true
}
function Test-FewChars([string]$v) { return (New-Object 'Collections.Generic.HashSet[char]' (,[char[]]$v)).Count -le 2 }
$RPlace = Rx '^(pass(word|wd)?|pwd|secret|token|changeme|redacted|example|x+|\*+|\.+|<[^>]*>|\{+[^}]*\}+|(your|my)[-_a-z]*|\$\{?[A-Za-z_][A-Za-z0-9_]*\}?|%[A-Za-z_]+%)\z' -i
function Test-Placeholder([string]$v) { return $RPlace.IsMatch($v) }

$RCode = Rx '[(){}\[\]<>$%\\*|&]|^(/|\./|~|@|#|:|-)|://|[^\x00-\x7f]'
$RCaps = Rx '^[A-Z][A-Z0-9_]+\z'
$RNotValue = Rx '^[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)+\z|^[A-Za-z_][A-Za-z0-9_]*(\.|::|->)[A-Za-z_]|^[a-z]+(-[a-z]+)+\z|^(0x[0-9a-fA-F]+|[0-9]{1,5})\z'
$RWord = Rx '^(true|false|null|none|nil|undefined|yes|no|string|str|text|int|integer|bool|boolean|required|optional|empty|blank|default|value|hidden|prompt|stdin|input|unknown|pending|rotated|expired|disabled|enabled|changed|unset|missing|removed|shared|personal|temporary|username|user|standard|keyword)[!?.:]?\z' -i
$RNameLike = Rx '^[A-Za-z0-9_-]+\z' -i; $RNameWord = Rx 'pass|secret|token|key|credential' -i; $RPassColon = Rx 'password|^(pass|file|env|fd|stdin|plain):' -i
$RPassName = Rx '^[^A-Za-z]?(pass|pwd?)\z' -i
$RPassPre = Rx '^(user|db|database|admin|auth|smtp|mail|ftp|ssh|root|login|my|the|proxy|key|store|keystore|truststore|redis|mysql|pg|postgres|mongo|rabbit|amqp|ldap|wifi|api|master|default|new|old|hex)\z' -i
$RLabel = Rx 'label|title|forgot|mandatory|placeholder|hint|msg|message|error|invalid|confirm|change|reset|enter|your|lockroom|show|hide|strength|tooltip|prompt|descr|help|remove|repeat|wrong|weak|strong|missing|required|expired|^no\z|^no_' -i
function Test-Assigned([string]$v, [string]$pre, [string]$name) {     # does the value of "password = <value>" read like a secret
  if ((Test-Placeholder $v) -or (Test-MadeUp $v) -or (Test-FewChars $v) -or $RCode.IsMatch($v)) { return $false }
  if ($RCaps.IsMatch($v) -and ($v.Contains('_') -or $v.Length -lt 24)) { return $false }
  if ($RNotValue.IsMatch($v) -or $RWord.IsMatch($v) -or $RPassColon.IsMatch($v)) { return $false }
  if ($RNameLike.IsMatch($v) -and $RNameWord.IsMatch($v)) { return $false }
  if ($RPassName.IsMatch($name)) {
    $p2 = $pre -creplace '[^A-Za-z0-9]\z', '' -creplace '(?s)^.*[^A-Za-z]', ''
    if ($p2 -and -not $RPassPre.IsMatch($p2)) { return $false }
  }
  if ($RLabel.IsMatch($pre)) { return $false }
  if ($v.Length -lt 6 -and $v -cmatch '^[a-z]+\z') { return $false }
  if ($name -eq 'token') {
    if ($v.Length -lt 8) { return $false }
    if (-not (($v -match '[0-9]' -and $v -cmatch '[A-Za-z]') -or ($v.Length -ge 10 -and $v -cmatch '[a-z]' -and $v -cmatch '[A-Z]'))) { return $false }
  }
  return $true
}

$RUuid = Rx '(^|[^0-9A-Fa-f])[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}([^0-9A-Fa-f]|\z)'
$RPlain = Rx '^(([a-z]+([A-Z][a-z]+)*|[A-Z]+|([A-Z][a-z]+)+)[0-9]*|[0-9]+([a-z]{1,3}|[A-Z]{1,3})?|[0-9A-F]+|[A-Za-z][0-9][0-9]?[A-Za-z])\z'
$RProduct = Rx '^[A-Z0-9]{4,6}(-[A-Z0-9]{4,6}){3,}\z'
$Cuts = '-_./:+=@~,;!#$%^&*()[]{}<>?|\ '.ToCharArray()
function Test-NameByParts([string]$v) {
  if ($RUuid.IsMatch($v)) { return $false }
  $total = 0; $plain = 0; $n = 0; $mixed = 0
  foreach ($p in $v.Split($Cuts)) {
    if (-not $p) { continue }
    $n++; $total += $p.Length
    if ($p -match '[0-9]' -and $p -cmatch '[A-Za-z]') { $mixed++ }
    if ($RPlain.IsMatch($p)) { $plain += $p.Length; continue }
    if ($p.Length -lt 12) { continue }
    if ($p.Length -ge 16 -and $p -cmatch '^[0-9a-f]+\z') { return $false }      # shorter: the hash of a commit, an image or a layer in a name
    $t = 0      # how often letters, capitals and digits take turns; a small letter behind a capital does not count
    foreach ($w in '[a-z][0-9]', '[0-9][a-z]', '[a-z][A-Z]', '[A-Z][0-9]', '[0-9][A-Z]') { $t += [regex]::Matches($p, $w).Count }
    if ($t -ge 4 -and $t * 5 -ge $p.Length) { return $false }
  }
  if ($n -ge 4 -and $mixed * 2 -gt $n -and $RProduct.IsMatch($v)) { return $false }
  return $plain * 3 -ge $total
}
function Test-Random([string]$v, [int]$min = 16) {      # long enough, letters and digits mixed, not a name with numbers in it
  if ($v.Length -lt $min -or $v -notmatch '[0-9]' -or $v -cnotmatch '[A-Za-z]') { return $false }
  if ($v -cmatch '^[A-Z0-9_]+\z') {
    if ($v.Contains('_') -or $v.Length -lt 16 -or $v -cnotmatch '[G-Z]') { return $false }
    return ([regex]::Matches($v, '[A-Z][0-9]').Count + [regex]::Matches($v, '[0-9][A-Z]').Count) -ge 4
  }
  if ($v -cmatch '^[a-z0-9_.-]*/[a-z0-9_./-]*\z') { return $false }
  if ($v.Length -lt 16) {
    if ($v -cmatch '^[A-Za-z]{3,}[_-][A-Za-z]{2,}[_-][A-Za-z0-9_-]+\z') { return $false }
    if ($v -cmatch '^[-_./]?([A-Za-z]+[0-9]{0,4}|[0-9]{1,4})([-_./:]([A-Za-z]+[0-9]{0,4}|[0-9]{1,4}))+\z') { return $false }
    return $true
  }
  if ($v -cmatch '[^A-Za-z0-9]' -and (Test-NameByParts $v)) { return $false }
  return $true
}

# ---------- cutting a text ----------
function Before([string]$t, [string]$m) { $k = $t.IndexOf($m, [StringComparison]::Ordinal); if ($k -lt 0) { return $t }; return $t.Substring(0, $k) }
function After([string]$t, [string]$m) { $k = $t.IndexOf($m, [StringComparison]::Ordinal); if ($k -lt 0) { return '' }; return $t.Substring($k + $m.Length) }
function Half([string]$m) { return $m.Substring(0, [Math]::Max(1, [Math]::Floor($m.Length / 2))) }

# ---------- a name of a secret that only says what something else is for ----------
$OTHER = 'id|kid|uuid|guid|arn|ticket|issue|incident|case|commit|hash|sha(-?[0-9]+(sum)?)?|checksum|digest|fingerprint|thumbprint|trace|span|build|run|job|link|url|uri|address|email|path|file|folder|version|revision|release|name|alias|number|serial|reference|ref|tag|label|tenant|subscription|workspace|project|region|vault|bucket|group|image|session|record|audit|owner|contact|channel|thread|message|request|order|invoice|date|policy|pipeline|certificate|cert'
$RIdLine = Rx '^(.*[^A-Za-z])?(ids?|uuid|guid)([^A-Za-z]|\z)' -i
$RClosed = Rx '^.*(["''][ \t\n\r\f\v<]+(-[A-Za-z]+[ \t\n\r\f\v]+)*|[ \t\n\r\f\v](--?[A-Za-z][A-Za-z-]*[ \t\n\r\f\v=]+|[A-Za-z_]+=))["'']([^"'']*)\z'
$RQuoted = Rx '(^|[ \t\n\r\f\v(<=])("[^"]*"|''[^'']*''|`[^`]*`)'
$OWN = '(^|[ \t\n\r\f\v])([^ \t\n\r\f\v/\\-][^ \t\n\r\f\v/\\]*[^A-Za-z \t\n\r\f\v/\\]|[^A-Za-z \t\n\r\f\v/\\-])?({0})([^A-Za-z0-9_./\\-]|\z)'
$START = '(^|[ \t\n\r\f\v]["''`(*]*)'; $END = '([^"''`]|[^ \t\n\r\f\v]["''`])*\z'; $TWO = "($OTHER|branch|[pm]r|(e-?)?mail)s?"      # in a sentence also "id/uuid", "ticket-list" and "--workspace-id to scope", as in the bash script
$OWN = $OWN + "|$START($TWO/({0})|({0})/$TWO|([A-Za-z]+-)*({0})(-[A-Za-z]+)+)([^A-Za-z0-9_./\\-]$END|\z)|$START([A-Za-z]+/({0})|({0})/[A-Za-z]+)([ \t\n\r\f\v]+(of|for)[ \t\n\r\f\v]$END|\z)|$START--?([A-Za-z]+-)*({0})([ \t\n\r\f\v]+(to|is|of|for|that|which|used|when)[ \t\n\r\f\v]$END|\z)"
$ROwnId = Rx $OWN.Replace('{0}', 'ids?|uuid|guid') -i
$RSecretWord = Rx 'key|secret|token|passw|passphrase|pwd|credential' -i
$RStatement = Rx "^(.*)$WS(uses?|using|has|have|holds|needs?|takes?|requires|contains|wants|expects|enter|get|with|via)$WS+(.*)\z" -i; $RShort = Rx "^($NW+$WS+){0,4}\z"
$RFor = Rx "^(.*[A-Za-z]$NW*)$WS+(for|of|about|tracking|regarding|holding|containing|storing)$WS" -i
$RFiller = Rx '^(so|and|but|also|then|now|or|as|note|fyi|btw|ok|okay|well|yes|please|just|hi|hey)\z|[^A-Za-z](so|and|but|also|then|now)\z' -i
$RCredName = Rx '^[^A-Za-z]*([A-Za-z]+[_-])*credential' -i
$RAnyOther = Rx "(^|[^A-Za-z])($OTHER)s?([^A-Za-z]|\z)" -i
$ROther = Rx $OWN.Replace('{0}', "($OTHER)s?([-_#]?[0-9]+)?") -i
function Test-Own([string]$t, $r) {      # is such a word there by itself, and not a piece of a path, a file name, an option, a longer name or an argument that is closed?
  if ($t.IndexOfAny('/\'.ToCharArray()) -ge 0 -and $t.IndexOfAny('"''`'.ToCharArray()) -ge 0) {      # a quoted path with a blank in it is left out first: "/srv/my build 3/x" has no word of its own either
    $c = ''
    while (($x = $RQuoted.Match($t)).Success) {
      $q = $x.Groups[2].Value; $c += $t.Substring(0, $x.Groups[2].Index); $t = $t.Substring($x.Groups[2].Index + $q.Length)
      if ($q -cmatch '[/\\]' -and $q -cmatch '[ \t\n\r\f\v]') { $q = $q.Substring(0, 1) + 'x' + $q.Substring(0, 1) }
      $c += $q
    }
    $t = $c + $t
  }
  $x = $RClosed.Match($t); if ($x.Success) { $t = $x.Groups[4].Value }; return $r.IsMatch($t)
}
function Test-Modifier([string]$before, [string]$m) {
  $dot = '^.*\. '      # the bash script cuts at the last ". "
  $line = ($before -creplace '(?s)^.*\n', '') -creplace $dot, ''
  $seg = ($before -creplace '(?s)^.*[,;:!?(\n]', '') -creplace $dot, ''
  $line = $line -replace 'for the record', ''; $seg = $seg -replace 'for the record', ''
  $x = $RIdLine.Match($line)
  if ($x.Success) {
    $head = $x.Groups[1].Value.ToLowerInvariant()
    foreach ($w in 'key vault', 'key id', 'token id', 'credential id', 'secret version', 'secret name', 'key version', 'key name', 'token name') { $head = $head.Replace($w, '') }
    if (-not $RSecretWord.IsMatch($head + ' ' + $x.Groups[2].Value) -and (Test-Own $line $ROwnId)) { return $true }
  }
  $x = $RStatement.Match($seg)      # what follows a verb is its own statement again; of a longer one, "The file x/y has the new value for the deploy token", only the words behind the verb count
  if ($x.Success -and " $($x.Groups[1].Value)" -notmatch "$WS(that|which|who)\z") {
    $verb = $x.Groups[2].Value; $rest = $x.Groups[3].Value
    if ($verb -notmatch '^(need|take|contains|wants|expects|enter|get)\z' -and $RShort.IsMatch($rest)) { return $false }
    if ($verb -notmatch '^(using|with|via)\z' -and $rest -match "$NW$WS(for|of)$WS") { $seg = $rest; $line = $rest }
  }
  $x = $RFor.Match($seg)
  if (-not $x.Success) { return $false }
  $whole = $x.Groups[1].Value; $head = $whole.ToLowerInvariant()
  foreach ($w in 'key vault', 'keyvault', 'password manager', 'secret manager', 'secrets manager', 'key id', 'token id') { $head = $head.Replace($w, '') }
  if ($RSecretWord.IsMatch($head) -or $RFiller.IsMatch($head)) { return $false }
  return $RCredName.IsMatch($m) -or ($RAnyOther.IsMatch($whole) -and (Test-Own $line.Substring(0, $line.Length - $seg.Length + $whole.Length) $ROther))
}

# ---------- values in brackets ----------
function Test-Generated([string]$v, [string]$close) {
  if ((Test-Placeholder $v) -or (Test-MadeUp $v)) { return $false }
  if ($v.Length -ge 16) { return Test-Random $v }
  if ($close -ne '>' -or -not (Test-Random $v 8)) { return $false }
  if ($v -cmatch '[A-Za-z][0-9]+[A-Za-z]+[0-9]|[0-9][A-Za-z]+[0-9]+[A-Za-z]') { return $true }
  return $v -cnotmatch '^([A-Z]{0,2}[a-z]{2,}|[A-Z]{2,}|[0-9]+|[-_.])+\z'
}
$RInside = Rx '^([^ \t\n\r\f\v"()>}]*[0-9][^ \t\n\r\f\v"()>}]*)([>}])'
function Unwrap([string]$t) {      # the text, and under it once more each generated value that stands in brackets, with the words before it
  $out = New-Object Text.StringBuilder $t
  $c = ''; $first = $true
  foreach ($p in $t.Split('<{'.ToCharArray())) {
    if (-not $first) {
      $x = $RInside.Match($p)
      if ($x.Success -and (Test-Generated $x.Groups[1].Value $x.Groups[2].Value)) {
        $v = $x.Groups[1].Value
        if ($c.EndsWith('"', [StringComparison]::Ordinal)) { $v += '"' } elseif ($c.EndsWith("'", [StringComparison]::Ordinal)) { $v += "'" }
        [void]$out.Append("`n" + $c + $v)
      }
    }
    $first = $false; $c += $p; if ($c.Length -gt 200) { $c = $c.Substring($c.Length - 200) }
  }
  return $out.ToString()
}

$RWords = Rx 'pass|pwd|secret|token|key|credential|auth|verifier|salt|nonce|seed|(^|[^a-z])(pw|pat)' -i
$RBehindSep = Rx '([:=]|[ \t\n\r\f\v]is[ \t\n\r\f\v])\z'; $RBehindDash = Rx '([ \t\n\r\f\v]-|--|[-=]>)[ \t\n\r\f\v]\z'; $RBehindName = Rx '((key|token|secret|password|passphrase|pwd)[ \t\n\r\f\v]|[^A-Za-z_.-](key|token|secret|password))\z' -i; $RMarked = Rx '[*_"''`, ]*[*_"''`,] ?\z'
$RRound = Rx '^[ \t\n\r\f\v]?["''`]?([^ \t\n\r\f\v"''`,;)]*[0-9][^ \t\n\r\f\v"''`,;)]*)([ \t\n\r\f\v"''`,;)])'; $RHexOnly = Rx '^[0-9a-fA-F-]+\z'; $RGap = Rx '(?<=((^|[^A-Za-z])(key|token|secret|password|passphrase|pwd)["''`*_]*|[:=])[ \t\r]*)\n[ \t\r]*\n' -i; $RBlank = Rx '^[ \t\n\r\f\v]?\z'
$ROpens = Rx '(?:[:=]|[ \t\n\r\f\v](?:is|-)[ \t\n\r\f\v]|--[ \t\n\r\f\v]|[-=]>[ \t\n\r\f\v]|(?i:key|token|secret|password|passphrase|pwd))(?:[*_"''`,]{0,4}[ \t\n\r\f\v]{0,40})\((?:[ \t\n\r\f\v]?\()*(?=[ \t\n\r\f\v]?["''`]?([^ \t\n\r\f\v"''`,;()]*[0-9][^ \t\n\r\f\v"''`,;()]*)([ \t\n\r\f\v"''`,;)]))'      # the brackets that can open such a value, found in one go: a long log has very many
function UnwrapRound([string]$t) {      # the same for a generated value that opens a round bracket behind ":", "=", "is", " - " or the name of a secret, as in the bash script
  if (-not $RWords.IsMatch($t)) { return $t }
  $out = New-Object Text.StringBuilder $t; $names = $RWords.Matches($t); $j = 0; $skip = " `t`n`r`f`v(".ToCharArray(); $blank = " `t`n`r`f`v".ToCharArray()
  $all = $ROpens.Matches($t); $next = 0; $far = $false
  while ($true) {
    if ($far) {      # too far behind this name, and so is each bracket before the next name: the first one behind that is looked up by halves, for a step costs time and a long log has very many
      $far = $false; if ($j + 1 -ge $names.Count) { break }
      $stop = $names[$j + 1].Index; $hi = $all.Count
      while ($next -lt $hi) { $k = ($next + $hi) -shr 1; $m = $all[$k]; if ($m.Index + $m.Length -gt $stop) { $hi = $k } else { $next = $k + 1 } }
    }
    if ($next -ge $all.Count) { break }
    $m = $all[$next]; $next++
    # only a name on its own line or the one before counts, and the nearest one is the first to do so: most brackets of a long log are done with here
    while ($j + 1 -lt $names.Count -and $names[$j + 1].Index -lt $m.Index + $m.Length) { $j++ }
    $x = $names[$j]; if ($x.Index -ge $m.Index + $m.Length) { continue }
    $k = $m.Index - $x.Index - $x.Length; if ($k -gt 600) { $far = $true; continue }
    if ($k -gt 0) { $o = $t.Substring($x.Index + $x.Length, $k); $k = $o.IndexOf([char]10); if ($k -ge 0 -and $o.Substring($k).Trim($skip).Length -gt 8) { $far = $true; continue } }
    $v = $m.Groups[1].Value; $at = $m.Index + $m.Length; $e = $t.IndexOfAny([char[]]'()', $at)
    if ($e -lt 0 -or $t[$e] -ceq '(' -or -not (Test-Generated $v '>')) { continue }
    $s = $x.Index; if ($s -and $t[$s] -ceq "`n") { $s++ }; if ($s) { $s = $t.LastIndexOf([char]10, $s - 1) + 1 }; $s = [Math]::Max($s, $at - 1000)      # from the line of that name on: only the last 200 letters count
    $a = $t.Substring($s, $at - 1 - $s).Split('('); $c = $a[0]; $from = ''
    for ($i = 1; $i -le $a.Length; $i++) {
      $b = $a[$i - 1]
      $o = $b.TrimEnd($blank); if ($o -and $o.Length -lt $b.Length) { $b = $o + ' ' }      # the bracket stands on a line of its own
      $o = $RMarked.Replace($b, ''); if ($o -and $o.Length -lt $b.Length) { $b = $o + ' ' }      # "**token** (Qw7h...)"
      if ($b.EndsWith(': ', [StringComparison]::Ordinal) -or $b.EndsWith('= ', [StringComparison]::Ordinal)) { $b = $b.TrimEnd() }
      if ($i -gt 1 -and $RBlank.IsMatch($b)) { }      # a bracket in a bracket stands where the outer one does
      elseif ($RBehindSep.IsMatch($b)) { $from = 'sep' } elseif ($RBehindDash.IsMatch($b)) { $from = 'dash' } elseif ($RBehindName.IsMatch($b)) { $from = 'name' } else { $from = '' }
      if ($i -lt $a.Length -and (-not $from -or $a[$i].Trim(" `t`n`r`f`v".ToCharArray()) -cne '')) { $c += '(' + $a[$i] }
    }
    if (-not $from) { continue }
    $c = $RGap.Replace($c, "`n")      # "Password:", a blank line, and the value
    $k = $c.LastIndexOf([char]10); $w = $c.Substring($k + 1); $y = ''      # w: its own line, y: the one before. A name further up says nothing about the value
    if ($k -ge 0) { $y = $c.Substring(0, $k); $y = $y.Substring($y.LastIndexOf([char]10) + 1) }
    $o = $w -creplace '[ \t\n\r\f\v]', ''
    if ($o -cmatch '^(-|[Ii][Ss])?\z') { $w = $y + ' ' + $w } elseif ($o -cmatch '^-?([Ii]t|[Tt]his)is\z' -and $y.EndsWith(':', [StringComparison]::Ordinal)) { $w = $y; $from = 'label' }
    if ($w.Length -gt 200) { $w = $w.Substring($w.Length - 200) }
    if (-not $RWords.IsMatch($w) -or (($from + $m.Groups[2].Value) -cne 'sep)' -and $RHexOnly.IsMatch($v))) { continue }
    if ($from -ceq 'dash') { $w = $w.TrimEnd("-=> `t`n`r`f`v".ToCharArray()) } elseif ($RMarked.IsMatch($w)) { $w = $RMarked.Replace($w, ''); if ($from -cne 'name') { $w += ' ' } }
    if ($from -cne 'sep') { $w += $(if ($w.EndsWith(':', [StringComparison]::Ordinal)) { ' ' } else { ': ' }) }
    [void]$out.Append("`n" + $w + $v)
  }
  return $out.ToString()
}

# ---------- the rules for one line of code or config ----------
$RHexKey = Rx "((^|[^A-Za-z])key|secret|seed)[A-Za-z0-9_]*${QU}?$WS*(=>|:=|[:=])$WS*${QU}?([0-9a-fA-F]{32,})([^0-9a-fA-F]|\z)" -i
$NAME = '([A-Za-z0-9_.-]*)(passw(or)?d|passwd|passphrase|secret[_-]?key|secret|token|api[_-]?key|access[_-]?key|credentials?|(^|[^A-Za-z])(pass|pwd?))([_-]?(key|token|secret|value|val|string|str|text|plain|raw|[0-9]+))?'
$SEP = "$WS*(=>|:=|[:=])$WS*"; $BQ = '\\?["'']'; $NV = '[^"''` \t\n\r\f\v\\]'; $NV2 = '[^"''` \t\n\r\f\v,;]'; $NV3 = '[^"''` \t\n\r\f\v,;&\\]'
$RAssign = @(@((Rx "$NAME($BQ)?\]?$SEP$BQ($NV{4,200})$BQ" -i), 10), @((Rx "$NAME($BQ)?$SEP($NV2{4,200})[,;]?$WS*(\z|\n|#|//|\(20[0-9][0-9]-[0-9][0-9], )" -i), 10),
  @((Rx "$NAME()=($NV3{4,200})[""'&\\]" -i), 9), @((Rx "$NAME()=($NV3{4,200})($WS|\z)" -i), 9))
$RAssignName = Rx 'passw|passphrase|secret|token|api[_-]?key|access[_-]?key|credential|(^|[^a-z])(pass|pw)' -i
$RLongKey = Rx "([A-Za-z0-9_.-]*)(key|auth|verifier|salt|nonce|seed)([A-Za-z0-9_]*)${QU}?\]?($WS*(=>|:=|[:=])$WS*|\()${QU}?([A-Za-z0-9+/_=-]{24,200})([^A-Za-z0-9+/_=(-]|\z)" -i
$RKeyPre = Rx 'public|pub|peer|encrypted|wrapped|cache|sort|primary|foreign|partition|host|known' -i
$RKeySuf = Rx '(id|ids|name|names|url|uri|type|types|method|mode|path|file|len|length|size|hash|pub|public)\z' -i
function Find-InLine([string]$t) {
  $rest = $t
  while (($x = $RHexKey.Match($rest)).Success) {
    $v = $x.Groups[4].Value
    if (-not (Test-FewChars $v) -and -not (Test-MadeUp $v) -and -not (Test-Vector $v)) { return 'a key' }
    $rest = After $rest $x.Value
  }
  if ($RAssignName.IsMatch($t)) {
    $eq = $t.Contains('='); $quote = $t.Contains('"') -or $t.Contains("'")
    for ($f = 0; $f -lt 4; $f++) {
      if (($f -ge 2 -and -not $eq) -or ($f -eq 0 -and -not $quote)) { continue }      # the last two begin with NAME=, the first needs a quote
      $rest = $t
      while (($x = $RAssign[$f][0].Match($rest)).Success) {
        if (Test-Late) { return $script:Late }
        $m = $x.Value; $half = Half $m
        $shell = $f -ne 3 -or ($x.Groups[1].Value + $x.Groups[2].Value) -cmatch '^[A-Z0-9_]+\z'      # NAME=value and a blank: a shell variable, in capitals
        if ($shell -and (Test-Assigned $x.Groups[$RAssign[$f][1]].Value $x.Groups[1].Value $x.Groups[2].Value) -and -not (Test-Modifier (Before $t $m) $m)) { return 'a password, token or secret value' }
        $rest = After $rest $half
      }
    }
  }
  $rest = $t
  while (($x = $RLongKey.Match($rest)).Success) {
    if (Test-Late) { return $script:Late }
    $m = $x.Value; $pre = $x.Groups[1].Value; $v = $x.Groups[6].Value
    if (-not $RKeyPre.IsMatch($pre) -and -not $RKeySuf.IsMatch($x.Groups[3].Value) -and (Test-Random $v 24) -and -not (Test-MadeUp $v) -and -not (Test-FewChars $v) -and
        -not ($v -cmatch '^[0-9a-fA-F]+\z' -and (Test-Vector $v)) -and -not (-not $pre -and (Test-Modifier (Before $t $m) $m))) { return 'a generated key' }
    $rest = After $rest (Half $m)
  }
  return ''
}

# ---------- the rules for a text ----------
$NA = '(^|[^A-Za-z0-9])'
$Fixed = @(      # what has to be in the text before the pattern is tried, the pattern, the kind
  @('PRIVATE KEY', '-----BEGIN [A-Z ]*PRIVATE KEY( BLOCK)?-----', 'a private key'), @('IA', ($NA + '(AKIA|ASIA)[0-9A-Z]{16}([^A-Za-z0-9]|\z)'), 'an AWS access key'),
  @('_', ($NA + '(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})'), 'a GitHub token'), @('xox', ($NA + 'xox[abeprs]-[A-Za-z0-9-]{10,}'), 'a Slack token'),
  @('AIza', ($NA + 'AIza[0-9A-Za-z_-]{30,}'), 'a Google API key'), @('eyJ', ($NA + 'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{6,}'), 'a signed token (JWT)'),
  @('k_', ($NA + '(sk|pk|rk)_(live|test|prod)_[A-Za-z0-9]{10,}'), 'an API key'), @('', ($NA + '(glpat-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{30,}|npm_[A-Za-z0-9]{30,})'), 'an access token'),
  @('dt0', ($NA + 'dt0[a-z][0-9]{2}\.[A-Z0-9]{24}\.[A-Z0-9]{64}'), 'a Dynatrace token'), @('AZDO', ($NA + '[A-Za-z0-9]{76}AZDO[A-Za-z0-9]{4}([^A-Za-z0-9]|\z)'), 'an Azure DevOps token'),
  @('Q~', ($NA + '[A-Za-z0-9_~.-]{3}[0-9]Q~[A-Za-z0-9_~.-]{31,34}([^A-Za-z0-9_~.-]|\z)'), 'an Azure client secret'), @('.atlasv1.', ($NA + '[A-Za-z0-9]{14}\.atlasv1\.[A-Za-z0-9_-]{60,}'), 'a Terraform Cloud token'),
  @('n8n_api_', ($NA + 'n8n_api_[A-Za-z0-9]{20,}'), 'an n8n API key'),
  @('', ($NA + '(hvs\.[A-Za-z0-9_-]{24,}|pypi-AgEI[A-Za-z0-9_-]{20,}|dckr_pat_[A-Za-z0-9_-]{20,}|SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}|dapi[0-9a-f]{32}|lin_api_[A-Za-z0-9]{32,}|shp(at|ca|pa|ss)_[0-9a-f]{32}|key-[0-9a-f]{32}|GOCSPX-[A-Za-z0-9_-]{20,}|AGE-SECRET-KEY-1[A-Z0-9]{50,}|SK[0-9a-f]{32}|[0-9]{8,10}:AA[A-Za-z0-9_-]{33}|[MNO][A-Za-z0-9_-]{23,25}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27,}|IQoJb3JpZ2luX2Vj[A-Za-z0-9+/=]{50,})([^A-Za-z0-9_-]|\z)'), 'an access token'),
  @('hooks.slack.com/services/', 'hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]{20,}', 'a Slack webhook address'), @('sig=', '[?&]sig=[A-Za-z0-9%+/=]{30,}', 'a signed address (SAS)'),
  @('client-key-data:', "client-key-data:$WS*[A-Za-z0-9+/=]{40,}", 'a private key')) | ForEach-Object { ,@($_[0], (Rx $_[1]), $_[2]) }
$RSk = Rx ($NA + '(sk|pk|rk)-([A-Za-z0-9_-]{12,})'); $RBearer = Rx "([Bb]earer|[Bb]asic)$WS+([A-Za-z0-9._~+/=-]{20,})"
$RUrl = Rx '[A-Za-z][A-Za-z0-9+.-]*://([^/ \t\n\r\f\v:@"]*):([^/ \t\n\r\f\v@"]{4,})@'
$RHasName = Rx "key|secret|token|passw|passphrase|pwd|credential|${WS}pat[^A-Za-z]" -i
$RSentence = Rx "(passw(or)?d|passphrase)$QU*($WS+[(]?[A-Za-z][A-Za-z0-9'-]{0,19}[)]?){0,6}$WS*([:=]|${WS}is$WS)$WS*$QU*([^ \t\n\r\f\v""'``*]{6,})" -i
$RHash = Rx '\(|^(\{SHA|\{SSHA|\$2[aby]\$|\$[156]\$|\$apr1\$)'
$RAbout = Rx "^(passw(or)?d|passphrase)s?$BL+(names?|types?|versions?|hash|length|policy|manager|algorithm|provider|vault|store|expiry|rotation)([^A-Za-z]|\z)" -i
$RIdValue = Rx "$WS(ids?|uuid|guid)$BL*([:=]|${BL}is$BL)$WS*$QU*$NW*\z" -i
$RNkey = Rx ($NA + 'S[ACNOPUX][A-Z2-7]{56}([^A-Za-z0-9]|\z)'); $RNtlm = Rx '(^|[^A-Za-z0-9+/])TlRMTVNTUAA[A-Za-z0-9+/=]{20,}'
$RLineWord = Rx 'pass|pwd|secret|token|key|credential|auth|verifier|salt|nonce|seed|(^|[^a-z])pw' -i
$GAP = "($BL+(\([^)]{1,60}\)[,]?|[^ \t\n\r\f\v:=]{0,39}[^ \t\n\r\f\v:=.;!?])){0,12}"
$SEPS = "(:|=|${BL}is$BL|$BL(--|->|-|=>|equals|holds|set$BL+to|stored$BL+as|saved$BL+as)$BL)"
$KEYS = '(api|access|account|secret|private|auth|license|signing|encryption)[ _-]?'
$NAMES = "(${KEYS}key|secret|token|passw(or)?d|passphrase|pwd|credentials?|$WS(key|pat))"
$RNamed = @((Rx "$NAMES[,)]?$QU*$GAP$BL*$SEPS$WS*$QU*$VA" -i), (Rx "$NAMES,?$QU*($BL+\([^)]{1,60}\))?$BL+$QU*$VA" -i), (Rx "$NAMES,?$QU*($BL+(\||is|was|has|been|got|\(?now|\(?currently|still|namely|set|reset|changed|rotated|updated|should|must|be|to|as)){1,5}$BL+$QU*$VA" -i))
$RLast = Rx "^.*(:|=|${WS}is$WS|$WS(--|->|-|=>|equals|holds|set$WS+to|stored$WS+as|saved$WS+as)$WS|$WS|$QU)($VA)\z"
$RAttr = Rx "^$WS*(($KEYS)?(key|token|credential)s?$BL+ids?|($KEYS)?(key|secret|token|passw(or)?d|passphrase|pwd|credential)s?$BL+(names?|types?|versions?|fingerprints?|thumbprints?|hash|length|policy|algorithm|provider|expiry|rotation|records?|owner))([^A-Za-z]|\z)" -i
$RHolder = Rx "^$WS*($KEYS)?(key|secret|token|passw(or)?d|passphrase|pwd|credential)s?$BL+(vault|store|manager)([^A-Za-z]|\z)" -i
$IDEND = "($BL*(:|=|${BL}is$BL)$WS*$QU*$NW*\z|$BL+(for|of|on|in|used|holding)$BL)"
$REndsId = Rx "$WS(ids?|uuid|guid)$IDEND" -i; $RSecretId = Rx "secret[ _-]?ids?$IDEND" -i
$RPrint = Rx "((sha[0-9]+|md5)$BL*:$BL*|(ssh-(rsa|dss|ed25519)|ecdsa-sha2-[a-z0-9-]+)$BL+|[ \t\n\r\f\v:=]age1)$QU*$NW*\z" -i
$RPublic = Rx "(public|pub)$WS*\z" -i; $RBareKey = Rx "^$WS[Kk][Ee][Yy]$WS*[:=]"
function Find-Secret([string]$t) {      # the kind of secret found, or ''
  foreach ($r in $Fixed) { if ($t.Contains($r[0]) -and $r[1].IsMatch($t)) { return $r[2] } }
  if ($t.IndexOfAny('<{'.ToCharArray()) -ge 0 -and $t.IndexOfAny('>}'.ToCharArray()) -ge 0) { $t = Unwrap $t }
  if ($t.Contains('(')) { $t = UnwrapRound $t }

  $rest = $t      # first asked for the fixed letters in it, as in the bash script: that costs next to nothing, and a pattern over a long text does
  while ($t.Contains('k-') -and ($x = $RSk.Match($rest)).Success) { if ($x.Groups[3].Value -match '[0-9]') { return 'an API key' }; $rest = After $rest $x.Value }
  $rest = $t
  while (($x = $RBearer.Match($rest)).Success) { $v = $x.Groups[2].Value; if ((Test-Random $v) -and -not (Test-Placeholder $v)) { return 'a bearer token' }; $rest = After $rest $x.Value }
  $rest = $t
  while ($t.Contains('://') -and ($x = $RUrl.Match($rest)).Success) {
    $v = $x.Groups[2].Value
    if (-not (Test-Placeholder $v) -and ($v.Length -ge 6 -or ($v -cne $x.Groups[1].Value -and -not (Test-MadeUp $v) -and $v -cnotmatch '^(pass|pwd|pw|user|root|admin|guest|[0-9]+)\z' -and $v -notmatch '[%${}<>]'))) { return 'a password inside a URL' }
    $rest = After $rest $x.Value
  }
  $hasname = $RHasName.IsMatch($t)
  $rest = $t
  while ($hasname -and ($x = $RSentence.Match($rest)).Success) {
    $m = $x.Value; $v = $x.Groups[5].Value
    if (-not $RHash.IsMatch($v) -and -not $RAbout.IsMatch($m) -and -not $RIdValue.IsMatch($m) -and (Test-Random $v 6) -and -not (Test-Placeholder $v) -and -not (Test-Modifier (Before $t $m) $m)) { return 'a password' }
    $rest = After $rest $m
  }
  if ($RNkey.IsMatch($t)) { return 'an NKEY seed' }
  if ($t.Contains('TlRMTVNTUAA') -and $RNtlm.IsMatch($t)) { return 'an NTLM token' }

  if ($RLineWord.IsMatch($t)) {
    foreach ($ln in $t.Split([char]10)) {
      if (-not $RLineWord.IsMatch($ln)) { continue }
      while ($ln) {
        $piece = $ln; if ($ln.Length -gt 3000) { $piece = $ln.Substring(0, 3000); $ln = $ln.Substring(2700) } else { $ln = '' }
        if ($piece.IndexOfAny(':=('.ToCharArray()) -ge 0) { $k = Find-InLine $piece; if ($k) { return $k } }
      }
    }
  }
  foreach ($re in $RNamed) {
    if ($re -eq $RNamed[2] -and $t -cnotmatch ' (to|TO|be|BE|\|) |(now|NOW|urrently|URRENTLY) ') { continue }      # words between the name and the value, as in the bash script
    $rest = $t
    while ($hasname -and ($x = $re.Match($rest)).Success) {
      if (Test-Late) { return $script:Late }
      $m = $x.Value; $lead = $m.Substring(0, 5); $pre = Before $rest $m
      if ($RBareKey.IsMatch($m) -or $RPrint.IsMatch($m) -or ($REndsId.IsMatch($m) -and -not $RSecretId.IsMatch($m))) { $rest = After $rest $m; continue }
      $open = $pre -creplace '(?s)^.*\)', ''      # a name inside an open bracket is a remark, but not inside an open quote: that is the text of a call
      if ($open.Contains('(') -and $m.Contains(')') -and ($open -creplace '(?s)^.*\(', '') -cnotmatch '(^|[^A-Za-z0-9])[bfruBFRU]?["''`][^"''`]*\z') { $rest = After $rest $lead; continue }
      if ($RHolder.IsMatch($m) -or $RAttr.IsMatch($m) -or ($m -match "^${WS}key" -and $RPublic.IsMatch($pre))) { $rest = After $rest $lead; continue }
      for ($n = 0; $n -lt 3; $n++) {      # "the token is x, more at https://...": the match ends in the address, and the value stands before it
        $v = $m; $y = $RLast.Match($m); if ($y.Success) { $v = $y.Groups[3].Value }
        if ((Test-Random $v) -and -not (Test-Placeholder $v) -and -not (Test-Modifier (Before $t $m) $m)) { return 'a key, token or password value' }
        $o = Before $m $v; if ($o -cnotmatch "(?s)$NW{16}.*$WS") { break }
        $y = $re.Match($o); if (-not $y.Success -or $y.Length -ge $m.Length) { break }
        $m = $y.Value
        if ($RPrint.IsMatch($m) -or $RHolder.IsMatch($m) -or $RAttr.IsMatch($m) -or ($REndsId.IsMatch($m) -and -not $RSecretId.IsMatch($m))) { break }
      }
      $m = $x.Value
      $rest = After $rest $m
    }
  }
  return ''
}

function Find-InParts([string]$t) {      # part after part, so that the time grows with the length and not with its square; the same parts as in the bash script
  $n = $t.Length; $at = 0
  if ($n -gt 30000) {      # the two that read all of a long text are built once more as programs: some milliseconds, and each reading takes half the time or less
    $o = $RWords.Options -bor [Text.RegularExpressions.RegexOptions]::Compiled
    $RWords = New-Object Text.RegularExpressions.Regex($RWords.ToString(), $o, $RWords.MatchTimeout); $RLineWord = New-Object Text.RegularExpressions.Regex($RLineWord.ToString(), $o, $RLineWord.MatchTimeout)
  }
  while ($true) {
    $part = $t.Substring($at, [Math]::Min(6000, $n - $at)); $next = $n
    if ($at + 6000 -lt $n) {
      $whole = $part
      $k = $part.LastIndexOf([char]10); if ($k -lt 0) { $k = $part.LastIndexOf(' ') }
      if ($k -ge 0) { $part = $part.Substring(0, $k) }
      if ($part.Length -le 1000) { $part = $whole }
      $next = $at + $part.Length - 600
    }
    if ($at -gt 0) { $k = $part.IndexOf([char]10); if ($k -ge 0 -and $k -lt 500) { $part = $part.Substring($k + 1) } }
    $kind = Find-Secret $part
    if ($kind -or $next -ge $n) { return $kind }
    if (Test-Late) { return $script:Late }
    $at = $next
  }
}
function Unescape([string]$t, [bool]$brackets) {      # what a JSON-escaped text stands for, near enough for the rules: other escapes become a letter
  $t = $t.Replace('\n', "`n").Replace('\r', ' ').Replace('\t', ' ') -creplace '\\u201[34]', '-'
  $t = $t.Replace('\u2192', '->').Replace([string][char]0x2014, '-').Replace([string][char]0x2013, '-').Replace([string][char]0x2192, '->')
  $t = $t -replace '\\u(200[b-f]|202[a-e]|206.|feff|00ad)', '' -replace '\\u(200[0-9a]|202[89f]|205f|1680|3000|00a0|0085)', ' ' -creplace '[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]', ''      # what nobody sees
  if ($brackets) { $t = $t -creplace '\\u003[cC]', '<' -creplace '\\u003[eE]', '>' }
  $t = ($t -creplace '\\u[0-9a-fA-F]{4}', 'U').Replace('\"', '"').Replace('\\', '\')
  return $t -creplace '[\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]', ' '      # every kind of blank is a blank
}
function Find-InEscaped([string]$text) {      # the kind of secret in a JSON-escaped text, or ''
  try {
    $kind = Find-InParts (Unescape $text $false)
    if (-not $kind -and $text -match '\\u003[ce]') { $kind = Find-InParts (Unescape $text $true) }
    return $kind
  } catch { return $script:Late }      # a pattern that took too long, or anything unexpected: not checked, so not written
}
function ConvertTo-JsonText([string]$t) {      # TEXT as the inside of a JSON string that is also inert inside a script element
  $t = $t.Replace('\', '\\').Replace('"', '\"').Replace("`t", '\t') -creplace '[\x00-\x1f\x7f]', ' '
  return $t.Replace('<', '\u003c')
}
function Test-GuardOff {      # the user's switch in settings.md
  foreach ($h in $env:HOME, $env:USERPROFILE) {
    if (-not $h) { continue }
    $f = "$h/.claude/self-improve/settings.md"
    try { if ([IO.File]::Exists($f)) { foreach ($l in [IO.File]::ReadAllLines($f)) { if ($l -match "^[^a-z]*secret_guard$WS*:$WS*off$WS*\z") { return $true } } } } catch { }      # cannot be read: the guard stays on
  }
  return $false
}
