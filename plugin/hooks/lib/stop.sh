# self-improve helper, one part: how a program that takes too long is ended on Windows. si.sh loads it for the commands that wait for one.

# Git Bash hands a signal for a Windows program on to every program with that parent id, also to one whose own parent ended long ago and whose number was given out again.
# Measured on GitHub's Windows: stopping a git fetch ended other people's programs and services of Windows itself. So no signal is sent there.
# A child counts only when it began after its parent, and one of the job's numbers only when that program had begun before the numbers were read.
# A program that is ended while it starts another one leaves a half-started one behind, which Git Bash's own numbers do not show. It waits five minutes for its parent, and so does everybody who waits
# for that one. So the list is read again, for programs whose parent was ended here and which began before that. The parent's number cannot be given out again
# meanwhile: Windows keeps it for as long as "Handle" is open, and that one is asked for first; StartTime and Kill alone open one of their own and close it again. Without it, or when the program does not
# end in two seconds, nothing is looked for below it.
# .NET only: a command from one of PowerShell's modules took 23 seconds when few variables were set.
STOP_PS='$job = $env:SI_STOP -split [char]32; $read = ([datetime]"1970-01-01").AddTicks(10 * [long]$job[0])
$dead = @{}
function Get-All { foreach ($p in ([wmisearcher]"SELECT ProcessId, ParentProcessId, CreationDate FROM Win32_Process").Get()) {
  if ($p.CreationDate) { @{ Id = $p.ProcessId; Up = $p.ParentProcessId; Began = [Management.ManagementDateTimeConverter]::ToDateTime($p.CreationDate) } }
} }
$all = @(Get-All)
if (-not $all) { exit 1 }
function End-Tree($p) {
  try {
    $now = [Diagnostics.Process]::GetProcessById($p.Id); $held = $false; try { $held = $null -ne $now.Handle } catch { }
    if ($now.StartTime -le $p.Began.AddMilliseconds(1)) { try { $now.Kill() } catch { }; if ($held -and $now.WaitForExit(2000)) { $dead[[string]$p.Id] = @{ Began = $p.Began; Ended = $now.ExitTime; Held = $now } } }
  } catch { }
  foreach ($c in $all) { if ($c.Up -eq $p.Id -and $c.Id -ne $p.Id -and $c.Began -ge $p.Began) { End-Tree $c } }
}
foreach ($p in $all) { if ($job[1..$job.Count] -contains [string]$p.Id -and $p.Began.ToUniversalTime() -le $read) { End-Tree $p } }
for ($i = 0; $i -lt 5; $i++) {
  try { $late = @(foreach ($c in Get-All) { $up = $dead[[string]$c.Up]; if ($up -and -not $dead[[string]$c.Id] -and $c.Began -ge $up.Began -and $c.Began -le $up.Ended) { $c } }) } catch { break }
  if (-not $late) { break }
  foreach ($c in $late) { End-Tree $c }
}
exit 0'
win_stop() {  # win_stop PID: ends that background job and all it started; false when this is not Windows, and then nothing was done
  case "${OSTYPE:-}" in msys*|cygwin*) ;; *) return 1 ;; esac
  local d id up group win all=" $1 " n="" ids="${EPOCHREALTIME/[.,]/}"
  while [ "$n" != "$all" ]; do                             # Git Bash's own numbers: the job, its group, and what they started
    n="$all"
    for d in /proc/[0-9]*; do
      id="${d#/proc/}"; [[ $all != *" $id "* ]] && read -r up < "$d/ppid" && read -r group < "$d/pgid" && [[ $group = "$1" || $all == *" $up "* ]] && all+="$id "
    done 2>/dev/null
  done
  for id in $all; do read -r win < "/proc/$id/winpid" && ids+=" $win"; done 2>/dev/null
  SI_STOP="$ids" powershell.exe -NoProfile -NonInteractive -Command "$STOP_PS" < /dev/null > /dev/null 2>&1 ||
    for id in $all; do read -r win < "/proc/$id/winpid" && MSYS_NO_PATHCONV=1 taskkill /F /PID "$win" > /dev/null; done 2>/dev/null      # no PowerShell here: the numbers are read anew
  return 0
}
