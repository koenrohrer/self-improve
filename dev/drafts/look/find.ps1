# The whole check before and after: the same answer? find.ps1 <plugin> <seed> <texts> <file for the answers>. Made-up values, put together here
param([string]$plugin, [int]$seed, [int]$n, [string]$out)
. "$plugin/hooks/win/find-secret.ps1"; $script:LateAt = 60
$r = New-Object Random $seed; $AN = 'abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'; $UP = 'ABCDEFGHJKLMNPQRSTUVWXYZ234567'; $HX = '0123456789abcdef'
function Some([string]$from, [int]$k) { $v = ''; for (; $k -gt 0; $k--) { $v += $from[$r.Next($from.Length)] }; return $v }
$bits = 'token', 'password', 'the key', 'API_KEY=', 'api_key = ', 'commit: ', ' is ', ' - ', ': ', ' = ', '=', ':=', '=>', '(', ')', "`n", "`n", ' ', '"', "'", '`', ',', ';', '&', '\', '<', '>', '{', '}', '$', 'path ', 'secret: ', 'auth ', 'pwd (', 'ticket ', 'id ', 'for the ', 'some ordinary words here ', '#', '//', '"password": "', "token='", 'k-', 'IA', 'Bearer ', 'https://user:', '@host/', '-----BEGIN '
$make = { 'AK' + 'IA' + (Some $UP 16) }, { 'AS' + 'IA' + (Some $UP 16) }, { 's' + 'k-' + (Some $AN 20) }, { 'p' + 'k-' + (Some $AN 14) }, { 'TlRMT' + 'VNTUAA' + (Some $AN 24) }, { 'gh' + 'p_' + (Some $AN 32) }, { 'S' + 'A' + (Some $UP 56) }
$sb = New-Object Text.StringBuilder; $hit = 0; $big = 0
for ($i = 0; $i -lt $n; $i++) {
  $s = New-Object Text.StringBuilder; $len = $r.Next(2, 26); if ($i % 100 -eq 99) { $len = 9000; $big++ }; $safe = $i % 200 -eq 199
  for ($k = 0; $k -lt $len; $k++) {
    $d = $r.Next(100)
    if ($safe) { [void]$s.Append($(if ($k % 20 -eq 0) { "token cache: warm, " } else { "commit: ($(Some $AN 12))`n" })) }
    elseif ($d -lt 12) { [void]$s.Append((Some $AN ($r.Next(4, 30)))) } elseif ($d -lt 15) { [void]$s.Append((Some $HX 32)) } elseif ($d -lt 17 -and $len -lt 9000) { [void]$s.Append((& $make[$r.Next($make.Count)])) }
    else { [void]$s.Append($bits[$r.Next($bits.Count)]) }
  }
  $script:Since = [DateTime]::Now; $a = try { [string](Find-InParts $s.ToString()) } catch { 'stopped' }; if ($a) { $hit++ }; [void]$sb.Append("$i $a`n")
}
[IO.File]::WriteAllText($out, $sb.ToString()); "$($PSVersionTable.PSVersion) seed $seed`: $n texts, $big of them long, a secret in $hit"
