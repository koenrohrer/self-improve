# Does a Process object in Windows PowerShell keep the number of a program that it ended? The program is started by WMI, so nobody else holds it.
Add-Type 'using System; using System.Runtime.InteropServices; public class K { [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr OpenProcess(uint a, bool b, uint c); [DllImport("kernel32.dll")] public static extern bool CloseHandle(IntPtr h); }'
"PowerShell $($PSVersionTable.PSVersion)"
foreach ($way in 'as in the change', 'with .Handle first') {
  $still = 0; $again = 0; $gap = @(); $keep = @(); $ids = @{}
  for ($n = 0; $n -lt 40; $n++) {
    $id = ([wmiclass]'Win32_Process').Create('ping -n 1000 127.0.0.1').ProcessId; Start-Sleep -Milliseconds 100
    $now = [Diagnostics.Process]::GetProcessById($id); if ($way -like 'with*') { $null = $now.Handle }
    $null = $now.StartTime; $now.Kill(); [void]$now.WaitForExit(2000); $t = [datetime]::Now; $keep += $now; $ids[[string]$id] = 1
    if ($way -like 'with*') { $gap += ($t - $now.ExitTime).TotalMilliseconds }
    Start-Sleep -Milliseconds 300; $h = [K]::OpenProcess(0x1000, $false, $id); if ($h -ne [IntPtr]::Zero) { $still++; [void][K]::CloseHandle($h) }
  }
  for ($n = 0; $n -lt 1500; $n++) { $q = [Diagnostics.Process]::Start((New-Object Diagnostics.ProcessStartInfo('cmd.exe', '/c exit') -Property @{ UseShellExecute = $false; CreateNoWindow = $true })); if ($ids[[string]$q.Id]) { $again++ }; $q.WaitForExit(); $q.Dispose() }
  "${way}: the number was still held for $still of 40 ended programs; $again of 1500 new programs got one of these numbers"
  if ($gap) { $g = $gap | Sort-Object; "  from the real end to 'Ended': middle $([math]::Round($g[20],2)) ms, highest $([math]::Round($g[-1],2)) ms" }
}
