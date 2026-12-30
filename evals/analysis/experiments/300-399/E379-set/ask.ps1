param($plugin, [int]$times = 0)      # as ask.sh, for win/find-secret.ps1
. "$plugin/hooks/win/find-secret.ps1"
$ms = New-Object IO.MemoryStream; [Console]::OpenStandardInput().CopyTo($ms); $all = [Text.Encoding]::UTF8.GetString($ms.ToArray()).Split([char]0); $all = $all[0..($all.Count - 2)]
if ($times) { for ($n = 0; $n -lt $times; $n++) { foreach ($t in $all) { $script:Since = [DateTime]::Now; [void](Find-InParts $t) } }; return }
foreach ($t in $all) {
  $j = @($t.Split([char]10) | ForEach-Object { ConvertTo-JsonText $_ }) -join '\n'      # the plugin's own way, as jtext in ask.sh: it writes "<" as \u003c, and the guard then looks twice
  $script:Since = [DateTime]::Now; $k = Find-InEscaped $j 'Write'
  if ($k) { $k } else { '-' }
}
