param([string]$what)
$in = (New-Object IO.StreamReader([Console]::OpenStandardInput(), (New-Object Text.UTF8Encoding($false)))).ReadToEnd()
$me = Get-CimInstance Win32_Process -Filter "ProcessId=$PID"
$pol = (Get-ExecutionPolicy -List | ForEach-Object { "$($_.Scope)=$($_.ExecutionPolicy)" }) -join ' '
$e = (Get-ChildItem env: | Where-Object { $_.Name -match 'PLUGIN|COPILOT_|HOOK' -and $_.Name -notmatch 'TOKEN' } | ForEach-Object { "$($_.Name)=$($_.Value)" }) -join ' ; '
$row = "@@ $what | PS $($PSVersionTable.PSVersion) | policy $(Get-ExecutionPolicy) [$pol] | lang $($ExecutionContext.SessionState.LanguageMode) | cwd $($PWD.Path)`n   line: $($me.CommandLine)`n   env: $e`n   stdin: $in`n"
[IO.File]::AppendAllText("$env:USERPROFILE/look.log", $row, (New-Object Text.UTF8Encoding($false)))
$out = switch ($what) {
  'start' { '{"additionalContext":"MARKER_START_\u00fc"}' }
  'pre' { if ($in -match 'DENYME') { '{"permissionDecision":"deny","permissionDecisionReason":"MARKER_DENY"}' } }
  'pre2' { if ($in -match 'BOTHFORMS') { '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"MARKER_NESTED"}}' } }
  'claude-start' { 'plain text MARKER_PLAIN' }
  'claude-pre' { if ($in -match 'BOTHFORMS') { '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"MARKER_NESTED"}}' } }
}
if ($out) { $out }
exit 0
