# Each pattern over a long log, as it is and compiled. compiled.ps1 <plugin v> <seed>
param([string]$v, [int]$seed)
$rnd = New-Object Random $seed; $AN = 'abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'; $sb = New-Object Text.StringBuilder; $n = 0
while ($sb.Length -lt 130000) { $x = ''; for ($c = 0; $c -lt 12; $c++) { $x += $AN[$rnd.Next($AN.Length)] }; [void]$sb.Append($(if ($n % 20 -eq 19) { 'token cache: warm, ' } else { '' }) + "commit: ($x)`n"); $n++ }
$u = $sb.ToString(); . "$v/hooks/win/find-secret.ps1"; $W = [Diagnostics.Stopwatch]
$parts = @(); for ($at = 0; $at -lt $u.Length; $at += 5400) { $parts += $u.Substring($at, [Math]::Min(6000, $u.Length - $at)) }
$open = @($parts | ForEach-Object { UnwrapRound $_ })
$todo = @(@('RWords', $RWords, $parts), @('ROpens', $ROpens, $parts), @('RSk', $RSk, $open), @('RBearer', $RBearer, $open), @('RHasName', $RHasName, $open), @('RSentence', $RSentence, $open), @('RNkey', $RNkey, $open), @('RNtlm', $RNtlm, $open), @('RLineWord', $RLineWord, $open), @('RNamed0', $RNamed[0], $open), @('RNamed1', $RNamed[1], $open), @('RUnwrap', $RInside, $open))
$i = 0; foreach ($f in $Fixed) { $todo += ,@("Fixed$i $($f[0])", $f[1], $open); $i++ }
$lines = @($open | ForEach-Object { $_.Split([char]10) } | Where-Object { $RLineWord.IsMatch($_) }); "lines with a word: $($lines.Count)"
$todo += ,@('RHexKey lines', $RHexKey, $lines); $todo += ,@('RLongKey lines', $RLongKey, $lines); foreach ($k in 0..3) { $todo += ,@("RAssign$k lines", $RAssign[$k][0], $lines) }
$sumA = 0; $sumB = 0; $sumC = 0
foreach ($q in $todo) {
  $re = $q[1]; $s = $W::StartNew(); foreach ($p in $q[2]) { [void]$re.Matches($p).Count }; $a = $s.Elapsed.TotalMilliseconds
  $s = $W::StartNew(); $co = New-Object Text.RegularExpressions.Regex($re.ToString(), ($re.Options -bor [Text.RegularExpressions.RegexOptions]::Compiled), [TimeSpan]::FromSeconds(1.5)); [void]$co.IsMatch('x'); $b = $s.Elapsed.TotalMilliseconds
  $s = $W::StartNew(); foreach ($p in $q[2]) { [void]$co.Matches($p).Count }; $c = $s.Elapsed.TotalMilliseconds; $sumA += $a; $sumB += $b; $sumC += $c
  "{0,-22} as it is {1,7:n1}  build compiled {2,6:n1}  compiled {3,6:n1}" -f $q[0], $a, $b, $c
}
"{0} all: {1:n0}, {2:n0}, {3:n0}" -f $PSVersionTable.PSVersion, $sumA, $sumB, $sumC
$s = $W::StartNew(); foreach ($l in ($open | ForEach-Object { $_.Split([char]10) })) { [void]$RLineWord.IsMatch($l) }; "line by line RLineWord {0:n0}" -f $s.Elapsed.TotalMilliseconds
$s = $W::StartNew(); foreach ($l in $lines) { if ($l.IndexOfAny(':=('.ToCharArray()) -ge 0) { [void](Find-InLine $l) } }; "Find-InLine on all of them {0:n0}" -f $s.Elapsed.TotalMilliseconds
$s = $W::StartNew(); foreach ($p in $parts) { [void](UnwrapRound $p) }; "UnwrapRound {0:n0}" -f $s.Elapsed.TotalMilliseconds
$s = $W::StartNew(); foreach ($p in 1..300) { [void](Test-Generated 'x7KpQ2mRt9Lb' '>') }; "300 times Test-Generated {0:n0}" -f $s.Elapsed.TotalMilliseconds
