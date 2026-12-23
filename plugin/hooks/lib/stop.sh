# self-improve helper, one part: how a program that takes too long is ended on Windows. si.sh loads it for the commands that wait for one.

# Git Bash hands a signal for a Windows program on to every program with that parent id, also to one whose own parent ended long ago and whose number was given out again.
# Measured on GitHub's Windows: stopping a git fetch ended other people's programs and services of Windows itself. So no signal is sent there.
# A child counts only when it began after its parent, and one of the job's numbers only when that program had begun before the numbers were read.
STOP_PS='$all = @(Get-CimInstance Win32_Process); if (-not $all) { exit 1 }
$job = $env:SI_STOP -split [char]32; $read = ([datetime]"1970-01-01").AddTicks(10 * [long]$job[0])
function End-Tree($p) {
  Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue | Where-Object { $_.StartTime -le $p.CreationDate.AddMilliseconds(1) } | Stop-Process -Force -ErrorAction SilentlyContinue
  foreach ($c in $all) { if ($c.ParentProcessId -eq $p.ProcessId -and $c.ProcessId -ne $p.ProcessId -and $c.CreationDate -ge $p.CreationDate) { End-Tree $c } }
}
foreach ($p in $all) { if (($job | Select-Object -Skip 1) -contains [string]$p.ProcessId -and $p.CreationDate.ToUniversalTime() -le $read) { End-Tree $p } }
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
  # with few variables set PowerShell looked for its own modules for 23 seconds, so it is told where they are
  SI_STOP="$ids" PSModulePath="${SYSTEMROOT:-C:\\Windows}\\System32\\WindowsPowerShell\\v1.0\\Modules" powershell.exe -NoProfile -NonInteractive -Command "$STOP_PS" < /dev/null > /dev/null 2>&1 ||
    for id in $all; do read -r win < "/proc/$id/winpid" && MSYS_NO_PATHCONV=1 taskkill /F /PID "$win" > /dev/null; done 2>/dev/null      # no PowerShell here: the numbers are read anew
  return 0
}
