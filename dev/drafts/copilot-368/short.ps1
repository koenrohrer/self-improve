# Experiment 368, a look: does Windows give .claude a short name, and which call in this PowerShell makes it long again? Nothing is judged.
$PSVersionTable.PSVersion.ToString()
$t = "$env:TEMP\s368 $PID"; [void][IO.Directory]::CreateDirectory("$t\.claude\rules"); [IO.File]::WriteAllText("$t\.claude\rules\a.md", 'x'); [IO.File]::WriteAllText("$t\CLAUDE.local.md", 'x')
$fso = New-Object -ComObject Scripting.FileSystemObject
"short name of the folder: $($fso.GetFolder("$t\.claude").ShortName), of the file: $($fso.GetFile("$t\CLAUDE.local.md").ShortName)"
$s = "$t\$($fso.GetFolder("$t\.claude").ShortName)"
"there under it: $([IO.File]::Exists("$s\rules\a.md"))"
$ways = [ordered]@{
  'GetFullPath, a file that is not there' = { [IO.Path]::GetFullPath("$s\rules\new.md") }
  'GetFullPath, the folder' = { [IO.Path]::GetFullPath($s) }
  'Get-Item' = { (Get-Item -LiteralPath $s -Force).FullName }
  'Resolve-Path' = { (Resolve-Path -LiteralPath $s).ProviderPath }
  'GetDirectories with the name' = { [IO.Directory]::GetDirectories($t, [IO.Path]::GetFileName($s)) -join '|' }
  'Shell.Application' = { (New-Object -ComObject Shell.Application).NameSpace($t).ParseName([IO.Path]::GetFileName($s)).Path }
  'FileSystemObject' = { $fso.GetFolder($s).Path }
  'WScript.Shell' = { $l = (New-Object -ComObject WScript.Shell).CreateShortcut("$t\x.lnk"); $l.TargetPath = $s; $l.TargetPath }
}
foreach ($k in $ways.Keys) { $w = [Diagnostics.Stopwatch]::StartNew(); $r = try { & $ways[$k] } catch { "error: $($_.Exception.Message)" }; "$k [$($w.ElapsedMilliseconds) ms]: $r" }
