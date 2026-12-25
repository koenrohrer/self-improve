# UnwrapRound before and after: the same text comes out? unwrap.ps1 <old plugin> <new plugin> <seed> <texts>
param([string]$old, [string]$new, [int]$seed, [int]$n)
. "$old/hooks/win/find-secret.ps1"; $fa = ${function:UnwrapRound}.ToString()
. "$new/hooks/win/find-secret.ps1"; $fb = ${function:UnwrapRound}.ToString(); if ($fa -ceq $fb) { 'the two are the same script'; exit 1 }
Set-Item function:OldOne ([scriptblock]::Create($fa)); Set-Item function:NewOne ([scriptblock]::Create($fb))
$r = New-Object Random $seed; $AN = 'abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'
$bits = 'token', 'password', 'the key', 'commit: ', 'is ', ' - ', ': ', '= ', '(', '((', ')', ') ', "`n", "`n", "`n  ", ' ', 'build 12 ', 'path', 'secret: ', 'warm, ', '"', "'", ',', 'auth ', 'x', 'pwd (', 'some ordinary words here '
$diff = 0; $grew = 0; $long = 0
for ($i = 0; $i -lt $n; $i++) {
  $s = New-Object Text.StringBuilder; $len = $r.Next(3, 160); $dense = $r.Next(1, 8)
  for ($k = 0; $k -lt $len; $k++) {
    if ($r.Next($dense) -eq 0) { $v = ''; for ($c = $r.Next(6, 20); $c -gt 0; $c--) { $v += $AN[$r.Next($AN.Length)] }; [void]$s.Append($(if ($r.Next(3)) { "commit: ($v)`n" } else { $v })) }
    else { [void]$s.Append($bits[$r.Next($bits.Count)]) }
  }
  $t = $s.ToString(); $x = OldOne $t; $y = NewOne $t
  if ($x -cne $y) { $diff++ }; if ($x.Length -gt $t.Length) { $grew++ }; if ($t.Length -gt 1200) { $long++ }
}
"$($PSVersionTable.PSVersion) seed $seed`: $n texts, $long over 1200 letters, a value unwrapped in $grew, different: $diff"
exit [int]($diff -gt 0)
