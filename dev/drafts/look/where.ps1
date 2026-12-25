# Where does the time go in a long log? where.ps1 <plugin r> <plugin v> <seed>
param([string]$r, [string]$v, [int]$seed)
$rnd = New-Object Random $seed; $AN = 'abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'; $sb = New-Object Text.StringBuilder; $n = 0
while ($sb.Length -lt 130000) { $x = ''; for ($c = 0; $c -lt 12; $c++) { $x += $AN[$rnd.Next($AN.Length)] }; [void]$sb.Append($(if ($n % 20 -eq 19) { 'token cache: warm, ' } else { '' }) + "commit: ($x)`n"); $n++ }
$text = $sb.ToString(); $w = [Diagnostics.Stopwatch]
$json = $text.Replace("`n", '\n')
foreach ($round in 1..2) { foreach ($p in $r, $v) {
  $s = $w::StartNew(); . "$p/hooks/win/find-secret.ps1"; $load = $s.Elapsed.TotalMilliseconds
  $script:LateAt = 60; $script:Since = [DateTime]::Now
  $s = $w::StartNew(); $u = Unescape $json $false; $une = $s.Elapsed.TotalMilliseconds
  $s = $w::StartNew(); $k = Find-InParts $u; $all = $s.Elapsed.TotalMilliseconds
  $unwrap = 0; $grow = 0; $find = 0
  if (${function:UnwrapRound}) {
    for ($at = 0; $at -lt $u.Length; $at += 5400) { $part = $u.Substring($at, [Math]::Min(6000, $u.Length - $at)); $s = $w::StartNew(); $o = UnwrapRound $part; $unwrap += $s.Elapsed.TotalMilliseconds; $grow += $o.Length - $part.Length }
    $keep = ${function:UnwrapRound}; function UnwrapRound([string]$t) { return $t }; $s = $w::StartNew(); $k = Find-InParts $u; $find = $s.Elapsed.TotalMilliseconds; Set-Item function:UnwrapRound $keep
  }
  "{0} {1} round {2}: load {3:n0} ms, unescape {4:n0}, find in parts {5:n0}, of it unwrap {6:n0} ({7} letters more), find without unwrap {8:n0}" -f $PSVersionTable.PSVersion, (Split-Path (Split-Path $p) -Leaf), $round, $load, $une, $all, $unwrap, $grow, $find
  Remove-Item function:UnwrapRound -ErrorAction SilentlyContinue
} }
# each pattern of v by itself
. "$v/hooks/win/find-secret.ps1"
foreach ($q in 'ROwnId', 'ROther', 'RAnyOther', 'RClosed', 'ROpens', 'RWords', 'RVerb', 'RUuid', 'RSentence') { $pat = (Get-Variable $q -ValueOnly); $s = $w::StartNew(); $x = New-Object Text.RegularExpressions.Regex($pat.ToString(), $pat.Options, [TimeSpan]::FromSeconds(1.5)); $a = $s.Elapsed.TotalMilliseconds; "  build $q`: {0:n2} ms" -f $a }
$part = $u.Substring(0, 6000); foreach ($q in 'ROpens', 'RWords') { $re = Get-Variable $q -ValueOnly; $s = $w::StartNew(); $c = $re.Matches($part).Count; "  $q over one part: {0:n2} ms, $c" -f $s.Elapsed.TotalMilliseconds }
