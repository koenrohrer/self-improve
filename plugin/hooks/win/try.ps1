# self-improve helper on Windows without Git Bash: ../lib/try.sh for PowerShell. A new skill's steps are run once in a throwaway copy before it is kept.
# si.ps1 loads this file. Same order, files and answers as there, but Windows has no sandbox to hold a step, so less is run:
#   - A step is read by PowerShell's own parser, and only plain commands with fixed words are run: no variable, no script block, no .NET.
#   - Of PowerShell's own commands only those in TRY_READ and TRY_WRITE, with paths inside the copy. Programs go through the lists of lib/try.sh.
#   - A script that a step starts is looked through; one that cannot be is not started.
# What is not run is told, and stands in the kept skill. This file is plain ASCII, see find-secret.ps1.
$TRY_RUN = $false      # Windows has no sandbox, and without one a step could reach the real project (experiment 323): nothing is run, and the skill says so. dev/test_windows.py turns it on, to test the rest
$NOBOX = 'there is no sandbox here, and without one they could reach the real project'
$TRY = @{ name = ''; dir = ''; cwd = ''; gone = @(); part = $false; why = ''; seconds = $(if ($env:SELF_IMPROVE_TRY_SECS) { [int]$env:SELF_IMPROVE_TRY_SECS } else { 60 }); kb = $(if ($env:SELF_IMPROVE_TRY_KB) { [long]$env:SELF_IMPROVE_TRY_KB } else { 500000 }) }
$TRY_READ = 'get-content get-childitem get-item get-location get-filehash get-date test-path select-string select-object sort-object measure-object group-object compare-object format-table format-list out-string out-host out-null write-output write-host join-path split-path resolve-path convertfrom-json convertto-json convertfrom-csv convertto-csv import-csv'.Split(' ')
$TRY_WRITE = 'set-content add-content clear-content out-file tee-object export-csv new-item copy-item move-item rename-item set-location push-location pop-location'.Split(' ')
$TRY_INSIDE = 'remove-item foreach-object where-object start-sleep write-error write-warning write-verbose write-progress set-strictmode get-command'.Split(' ')      # in a script too
$TRY_ALIAS = @{ cat = 'get-content'; gc = 'get-content'; type = 'get-content'; ls = 'get-childitem'; dir = 'get-childitem'; gci = 'get-childitem'; gi = 'get-item'; pwd = 'get-location'; gl = 'get-location'; sls = 'select-string'; select = 'select-object'; sort = 'sort-object'; measure = 'measure-object'; group = 'group-object'; compare = 'compare-object'; diff = 'compare-object'; ft = 'format-table'; fl = 'format-list'; echo = 'write-output'; write = 'write-output'
  ac = 'add-content'; clc = 'clear-content'; tee = 'tee-object'; ni = 'new-item'; cp = 'copy-item'; copy = 'copy-item'; cpi = 'copy-item'; mv = 'move-item'; move = 'move-item'; mi = 'move-item'; ren = 'rename-item'; rni = 'rename-item'; cd = 'set-location'; chdir = 'set-location'; sl = 'set-location'; pushd = 'push-location'; popd = 'pop-location'
  rm = 'remove-item'; del = 'remove-item'; erase = 'remove-item'; rd = 'remove-item'; ri = 'remove-item'; rmdir = 'remove-item'; foreach = 'foreach-object'; '%' = 'foreach-object'; where = 'where-object'; '?' = 'where-object' }
$TRY_PROG = '^(git|python[\d.]*|py|pytest|ruff|black|mypy|poetry|node|npm|pnpm|yarn|bun|tsc|eslint|prettier|jest|vitest|vite|ruby|rake|rspec|perl|php|cargo|rustc|go|gofmt|cmake|ctest|ninja|gcc|clang|jq|rg|sqlite3|pandoc|findstr|fc|where|hostname|whoami|powershell|pwsh)$'      # the programs that are started at all. Left out are those that find the real home folder without its variable (java, dotnet, deno, uv), and all that nobody has looked at
$TRY_NET = '(^|[^\w])(smtplib|ftplib|telnetlib|paramiko|asyncssh|aiohttp|httpx|websockets?|boto3|pymysql|psycopg2?|pymongo|redis|axios|nodemailer|webbrowser|winreg|ctypes|WebSocket|XMLHttpRequest)([^\w]|$)|(require|import|from)\W+(node:)?(net|tls|dgram|dns|https?|http2)["'']'      # in Python and JavaScript, beside TRY_OUT: what sends without asking the proxy, or reaches the computer
$TRY_CALLS = 'Trim TrimStart TrimEnd Replace Split ToLower ToUpper ToString Substring Contains ContainsKey StartsWith EndsWith IndexOf PadLeft PadRight Insert Add'.Split(' ')      # what may be called on a value in a script
$TRY_TYPES = 'string string[] int int[] int32 int64 long double decimal bool boolean switch char char[] array object object[] hashtable ordered pscustomobject datetime timespan version regex xml void'.Split(' ')      # a cast to another type can open a file: [IO.StreamWriter]$path
$TRY_CODE = '\.(ps1|psm1|py|js|mjs|cjs|ts|rb|pl|php|sh)$'
$TRY_GONE_RE = '(^|[^\w.-])(rm|rmdir|rmtree|rd|del|erase|mv|move|cp|copy|unlinkSync|rmSync|removedirs)[^;&|]*([\s(]["'']?([/\\~$%]|[A-Za-z]:)|\.\.)'      # TRY_RM of lib/try.sh, with Windows' names and paths
$TRY_IN = 'siInputX'; $TRY_OWN = 'siOwnX/'      # stand for an input and for the skill's own folder while a command is read

function Try-List([string]$name) {      # a pattern of lib/try.sh. Without it nothing may be run
  if ($TRY[$name]) { return $TRY[$name] }
  $v = [regex]::Match([IO.File]::ReadAllText("$ROOT/hooks/lib/try.sh"), "(?m)^$name='([^'\n]*)'").Groups[1].Value
  if (-not $v) { throw "the pattern $name was not found in lib/try.sh" }
  $TRY[$name] = $v.Replace('[[:space:]]', '\s').Replace('[:space:]', '\s'); return $TRY[$name]
}
function Try-Own([string]$c, [string]$to) { return [regex]::Replace($c, '(~|\$HOME|\$\{HOME\}|\$env:USERPROFILE|\$\{env:USERPROFILE\})[\\/]\.claude[\\/]skills[\\/]' + [regex]::Escape($TRY.name) + '[\\/]', $to.Replace('$', '$$'), 'IgnoreCase') }

# ---------- reading a command ----------
function Try-Word($x) {      # the fixed text of one word, or $null when it is worked out only when it runs
  switch -CaseSensitive ($x.GetType().Name) {
    'StringConstantExpressionAst' { return [string]$x.Value }
    'ConstantExpressionAst' { return $x.Extent.Text }
    'CommandParameterAst' {
      if (-not $x.Argument) { return "-$($x.ParameterName)" }      # not as it is written: PowerShell takes a long dash for a short one
      $v = Try-Word $x.Argument; if ($null -eq $v) { return $null }; return "-$($x.ParameterName):$v"
    }
    'ArrayLiteralAst' {
      $all = @(); foreach ($p in $x.Elements) { $v = Try-Word $p; if ($null -eq $v) { return $null }; $all += $v }
      return $all -join ','
    }
  }
  return $null
}
function Try-Name([string]$n) {      # the name of a command as the lists have it; one with a / in it is a file
  $n = $n.Replace('\', '/'); if ($n.Contains('/')) { return $n -creplace '^(\./)+(?=.*/)', '' }
  $n = $n.ToLowerInvariant() -creplace '\.(exe|com|cmd|bat)$', ''
  if ($TRY_ALIAS.ContainsKey($n)) { return $TRY_ALIAS[$n] }
  return $n
}
function Try-Row($st) {      # one pipeline: its cells (name and words) and the files it writes to
  $row = @{ op = ''; plain = $false; cells = @(); to = @(); text = $st.Extent.Text }
  if ($st.GetType().Name -cne 'PipelineAst' -or $st.Background) { return $row }
  foreach ($el in $st.PipelineElements) {
    if ($el.GetType().Name -ceq 'CommandExpressionAst') {
      $v = Try-Word $el.Expression; if ($null -eq $v) { return $row }
      $row.cells += @{ name = ''; words = @($v) }
    } elseif ($el.GetType().Name -ceq 'CommandAst' -and [string]$el.InvocationOperator -cin 'Unknown', 'Ampersand') {
      $w = @(); foreach ($x in $el.CommandElements) { $v = Try-Word $x; if ($null -eq $v -or $v -ceq '--%') { return $row }; $w += $v }
      if (-not $w[0]) { return $row }
      $row.cells += @{ name = (Try-Name $w[0]); words = @($w | Select-Object -Skip 1) }
    } else { return $row }
    foreach ($r in $el.Redirections) {
      if ($r.GetType().Name -ceq 'MergingRedirectionAst' -or $r.Location.Extent.Text -eq '$null') { continue }
      $v = Try-Word $r.Location; if ($null -eq $v) { return $row }
      $row.to += $v
    }
  }
  $row.plain = $true; return $row
}
function Try-Rows([string]$text) {      # a command -> its pipelines one by one; ok is false when PowerShell cannot read it
  $all = @{ ok = $false; rows = @() }; $tok = $null; $bad = $null
  $ast = [Management.Automation.Language.Parser]::ParseInput($text, [ref]$tok, [ref]$bad)
  if ($bad.Count -or -not $ast.EndBlock -or $ast.ParamBlock -or $ast.BeginBlock -or $ast.ProcessBlock) { return $all }
  $todo = New-Object Collections.Stack; $st = @($ast.EndBlock.Statements); for ($i = $st.Count - 1; $i -ge 0; $i--) { $todo.Push(@($st[$i], '')) }
  while ($todo.Count) {
    $x, $op = $todo.Pop()
    if ($x.GetType().Name -ceq 'PipelineChainAst' -and -not $x.Background) { $todo.Push(@($x.RhsPipeline, [string]$x.Operator)); $todo.Push(@($x.LhsPipelineChain, $op)) }      # a && b, in PowerShell 7
    else { $r = Try-Row $x; $r.op = $op; $all.rows += $r }
  }
  $all.ok = $all.rows.Count -gt 0; return $all
}
function Try-Mask([string]$c) { return Try-Own ([regex]::Replace($c, '<[a-z][A-Za-z0-9 _-]*>', $TRY_IN)) $TRY_OWN }

# ---------- what this session has run ----------
function Try-Record([string]$sid) {      # the pipelines that this session has run and that worked; $null when there is no record
  if (-not $sid -or -not [IO.Directory]::Exists("$H/.claude/projects")) { return $null }
  $f = @([IO.Directory]::GetDirectories("$H/.claude/projects") | ForEach-Object { "$_/$sid.jsonl" } | Where-Object { [IO.File]::Exists($_) })[0]
  if (-not $f) { return $null }
  $good = @{}; $ran = New-Object Collections.ArrayList; $calls = @()
  foreach ($l in (Lines $f)) {
    if ($l.Length -gt 1000000 -or $l.Contains('"isSidechain":true') -or $l.Contains('"type":"api-request-blob"') -or -not ($l.Contains('"type":"tool_use"') -or $l.Contains('"type":"tool_result"'))) { continue }
    try { $parts = @(($l | ConvertFrom-Json).message.content) } catch { continue }
    foreach ($p in $parts) {
      if ($p.type -ceq 'tool_result' -and $p.is_error -ne $true) { $good[[string]$p.tool_use_id] = $true }
      elseif ($p.type -ceq 'tool_use' -and $p.name -ceq 'PowerShell' -and $p.input.command) { $calls += @{ id = [string]$p.id; run = [string]$p.input.command } }
    }
  }
  foreach ($c in ($calls | Select-Object -Last 400)) { if ($good[$c.id] -and $c.run.Length -le 12000) { foreach ($r in (Try-Rows $c.run).rows) { if ($r.plain) { [void]$ran.Add($r) } } } }
  return @{ rows = $ran }
}
function Try-Short($cells) {      # without what only shortens the output
  $n = $cells.Count; while ($n -gt 1 -and $cells[$n - 1].name -cin 'select-object', 'out-string', 'out-host' -and -not @($cells[$n - 1].words | Where-Object { $_ -notmatch '^(-(first|last|stream|width)|\d+)$' }).Count) { $n-- }
  return , @($cells | Select-Object -First $n)
}
function Try-Free($cell) {      # from which word on an input may stand: never for the program, a script it runs or a switch. -1: nowhere
  if ($cell.name -notmatch '^(python[\d.]*|py|node|ruby|perl|php|lua|java|deno|bun|npm|pnpm|yarn|powershell|pwsh|dotnet|cargo|go|uv|poetry)$') { return 0 }
  $w = $cell.words
  if ($cell.name -cin 'powershell', 'pwsh') { for ($i = 0; $i -lt $w.Count; $i++) { if ($w[$i] -eq '-File') { return $i + 2 } }; return -1 }
  if (-not $w.Count -or $w[0].StartsWith('-', [StringComparison]::Ordinal)) { return -1 }
  if ($w[0] -cin 'run', 'run-script', 'exec', 'x', 'tool', 'dlx') { return 2 }
  return 1
}
function Try-SameWord([string]$a, [string]$b) {      # A from the step, B as it was run
  if ($a.StartsWith($TRY_OWN, [StringComparison]::Ordinal)) { $x = '/' + $a.Substring($TRY_OWN.Length); return -not $a.Contains($TRY_IN) -and ('/' + $b.Replace('\', '/')).EndsWith($x.Replace('\', '/'), [StringComparison]::OrdinalIgnoreCase) }      # a script of the skill's own was run from another folder: only its name counts
  if (-not $a.Contains($TRY_IN)) { return $a -ceq $b }
  return [regex]::IsMatch($b, '\A' + [regex]::Escape($a).Replace($TRY_IN, '[A-Za-z0-9][A-Za-z0-9._/@:+-]*') + '\z')
}
function Try-Form($cell) {      # as try_form in lib/try.sh: a commit by its switches and the first line of its message, which Claude Code has its co-author written under; other git commands without -q
  $w = $cell.words; $none = @{ name = $cell.name; words = $w; says = $null }
  if ($cell.name -cne 'git' -or $w.Count -lt 2) { return $none }
  if ($w[0] -cin 'push', 'switch', 'checkout', 'merge', 'pull', 'fetch', 'stash', 'branch', 'rm', 'reset', 'rebase') { return @{ name = 'git'; words = @($w | Where-Object { $_ -cnotin '-q', '--quiet' }); says = $null } }
  if ($w[0] -cne 'commit') { return $none }
  $says = $null; $all = $false; $more = @()
  for ($i = 1; $i -lt $w.Count; $i++) {
    $v = $w[$i]
    if ($v -cmatch '^(-[aqs]*m|--message|--trailer)$') {
      if (++$i -ge $w.Count) { return $none }
      if ($v -cne '--trailer') { if ($v -cmatch '^-[qs]*a') { $all = $true }; if ($null -eq $says) { $says = $w[$i] } }
    }
    elseif ($v -cmatch '^--message=') { if ($null -eq $says) { $says = $v.Substring(10) } }
    elseif ($v -cmatch '^--trailer=' -or $v -cin '-q', '--quiet', '-s', '--signoff') { }
    elseif ($v -cin '-a', '--all', '-aq', '-qa') { $all = $true }
    else { $more += $v }
  }
  if ($null -ne $says) { $says = ($says -split '\r?\n')[0].TrimEnd() }
  if (-not $says) { return $none }
  $words = @('commit'); if ($all) { $words += '-a' }; $words += $more
  return @{ name = 'git'; words = $words; says = $says }
}
function Try-Same($a, $b) {      # is pipeline A the very one that B was, but for the values of its inputs?
  $x = Try-Short $a.cells; $y = Try-Short $b.cells
  if ($x.Count -ne $y.Count -or $a.to.Count -ne $b.to.Count) { return $false }
  for ($i = 0; $i -lt $a.to.Count; $i++) { if (-not (Try-SameWord $a.to[$i] $b.to[$i])) { return $false } }
  for ($i = 0; $i -lt $x.Count; $i++) {
    $p = Try-Form $x[$i]; $q = Try-Form $y[$i]
    if (($null -eq $p.says) -ne ($null -eq $q.says)) { return $false }
    if ($null -ne $p.says -and $q.says -cnotmatch ('\A' + [regex]::Escape($p.says).Replace($TRY_IN, $(if ($TRY.wide) { '.+' } else { '[A-Za-z0-9][A-Za-z0-9._/@:+-]*' })) + '\z')) { return $false }      # in a commit's message an input stands for one word, or for any words when a value with a blank in it was given
    if ($p.words.Count -ne $q.words.Count -or $p.name.Contains($TRY_IN)) { return $false }
    if ($p.name -cne $q.name -and -not ($p.name.Contains('/') -and (Try-SameWord $p.name $q.name))) { return $false }
    $free = Try-Free $p
    for ($k = 0; $k -lt $p.words.Count; $k++) {
      $w = $p.words[$k]
      if ($w.Contains($TRY_IN) -and ($free -lt 0 -or $k -lt $free -or $w -cmatch "^-[^=:]*$TRY_IN" -or ($p.name -ceq 'git' -and $k -and $p.words[$k - 1] -ceq '-c' -and ($k -eq 1 -or $p.words[$k - 2] -cnotin 'switch', 'commit')))) { return $false }
      if (-not (Try-SameWord $w $q.words[$k])) { return $false }
    }
  }
  return $true
}
function Try-Looks($row) {      # does it only read?
  if (-not $row.plain -or $row.to.Count) { return $false }
  foreach ($c in $row.cells) {
    if ($c.name -ceq '' -or $c.name -cin $TRY_READ) { continue }
    if ($c.name -cne 'git' -or -not $c.words.Count -or $c.words[0] -cnotmatch '^(status|log|diff|show|describe|rev-parse|ls-files)$') { return $false }
    foreach ($w in $c.words) { if ($w -cmatch '^(-o|-O|-c|-C)' -or ($w.StartsWith('--', [StringComparison]::Ordinal) -and $w -cnotmatch (Try-List 'TRY_LONG'))) { return $false } }
  }
  return $true
}
function Try-Known($all, $ran) {      # '' when the session has run each part of it and it worked, or it only reads; otherwise the part that was not
  if (-not $all.ok) { return 'this command' }
  foreach ($r in $all.rows) {
    if (Try-Looks $r) { continue }
    if (-not $r.plain) { return $r.text }
    $there = $false; foreach ($o in $ran.rows) { if (Try-Same $r $o) { $there = $true; break } }
    if (-not $there) { return $r.text }
  }
  return ''
}

# ---------- what may be run ----------
function Try-Away([string]$w) { return $w -match '^\s*[\\/~]|[A-Za-z]:[\\/]|^\s*[A-Za-z?*]:|::|^(alias|cert|env|function|hkcu|hklm|registry|variable|wsman|temp):|(^|[\\/,\[\]])\s*\.\.|,\s*([\\/~]|[A-Za-z]:)|\[\.' }      # a path for one of PowerShell's own commands
function Try-Cell($c, [bool]$inside) {      # why one command may not be run, or ''. INSIDE: it stands in a script
  $n = $c.name; $w = @($c.words | ForEach-Object { ([string]$_).Replace($TRY_OWN, '') })
  if ($n -ceq '') { return '' }
  if ($n -cin $TRY_READ -or $n -cin $TRY_WRITE -or ($inside -and $n -cin $TRY_INSIDE)) {
    foreach ($x in $w) { if (Try-Away ($x -creplace '^-\w+:', '')) { return 'it names a folder outside of the project' } }
    if ($n -ceq 'new-item') { for ($i = 0; $i -lt $w.Count; $i++) { if ($w[$i] -match '^-[it]' -and $(if ($w[$i].Contains(':')) { $w[$i].Split(':')[1] } else { [string]$w[$i + 1] }) -notin 'File', 'Directory') { return 'it makes something else than a file or a folder' } } }      # a link: "-ItemType sym" is one too
    return ''
  }
  $say = ("$n " + ($w -join ' ')).Trim() -replace '\.(exe|com|cmd|bat)(?=\s|$)', ''
  if ($say -match (Try-List 'TRY_OUT') -or (-not $inside -and $say -match (Try-List 'TRY_WORD'))) { return 'it reaches out of the folder' }
  if ($say -match $TRY_NET) { return 'it reaches out of the folder' }
  if ($say -match '(^|[]["=>< :(,''])([/\\][A-Za-z\\]|~|[A-Za-z]:\S)|[A-Za-z]:[\\/]|(^|\s)-\w[/\\]|(^|[^.])\.\.([/\\]|\s|$)') { return 'it names a folder outside of the project' }
  if ($n.Contains('/')) { if ($n -match '\.ps1$') { return '' }; return "$($n.Split('/')[-1]) cannot be looked through" }
  if ($n -cin 'powershell', 'pwsh') { if (($w -join ' ') -match '^(-(NoProfile|NonInteractive|NoLogo) |-(ExecutionPolicy|ep) \w+ )*-File \S+\.ps1( |$)') { return '' }; return 'it starts a PowerShell that is not only one script' }
  if ($n -match '[*?[\]]') { return 'it works out the name of a program' }
  if ($n -ceq 'git' -and $w.Count -and ($w[0] -cmatch '^(-|(bisect|rebase|filter-branch|difftool|mergetool|daemon|gui|citool|instaweb|send-pack|http-push|credential.*|lfs|svn|p4|maintenance|config|init-db)$)' -or @($w | Where-Object { $_ -cmatch '^--(exec|extcmd|system)' }).Count)) { return 'git may start another program with it, or change more than the copy' }
  $k = Get-Command -Name $n -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($k -and ([string]$k.CommandType -cnotin 'Application', 'ExternalScript' -or $n -cnotmatch $TRY_PROG)) { return "$n is not on the list of commands that are tried without a sandbox" }
  return ''
}
function Try-File([string]$w, [string]$beside) {      # the files in the copy that a word may name; those in the folder BESIDE first
  if (-not $w -or $w.Length -gt 250 -or $w -match '[<>|"*?\x00-\x1f]') { return }
  if ($w.StartsWith($TRY_OWN, [StringComparison]::Ordinal)) { $from = @("$($TRY.dir)/home/.claude/skills/$($TRY.name)"); $w = $w.Substring($TRY_OWN.Length) } else { $from = @($beside, $TRY.cwd, "$($TRY.dir)/copy") }
  if (-not $w -or $w.Contains(':')) { return }
  foreach ($d in $from) {
    if (-not $d) { continue }
    $f = [IO.Path]::GetFullPath("$d/$($w.TrimStart('/', '\'))").Replace('\', '/')
    if ($f.StartsWith($TRY.dir + '/', [StringComparison]::OrdinalIgnoreCase) -and [IO.File]::Exists($f)) { $f }
  }
}
function Try-Script([string]$f, [string]$text, $todo) {      # why a PowerShell script may not be started, or ''
  $tok = $null; $bad = $null; $leaf = $f.Split('/')[-1]; $dir = $f.Substring(0, $f.LastIndexOf('/'))
  $ast = [Management.Automation.Language.Parser]::ParseInput($text, [ref]$tok, [ref]$bad)
  if ($bad.Count -or $ast.UsingStatements.Count -or $text -match '\$\{?(ExecutionContext|PSCmdlet|PSDefaultParameterValues|PROFILE|PSHOME|Host)\b|\$\{?env:(?!(TEMP|TMP|HOME|USERPROFILE|APPDATA|LOCALAPPDATA)\b)') { return "$leaf cannot be looked through to its end" }
  $no = "$leaf has a command in it that may reach out of the folder"
  $own = @($ast.FindAll({ param($x) $x.GetType().Name -ceq 'FunctionDefinitionAst' }, $true) | ForEach-Object { $_.Name })
  if (@($own | Where-Object { $_ -match '-|^(prompt|cd|ls)$' -and (Get-Command -Name $_ -ErrorAction SilentlyContinue) }).Count) { return $no }      # a name that means something else already
  if (@($ast.FindAll({ param($x) $k = $x.GetType().Name
        ($k -ceq 'InvokeMemberExpressionAst' -and ($x.Static -or $x.Member.GetType().Name -cne 'StringConstantExpressionAst' -or $TRY_CALLS -notcontains $x.Member.Value)) -or
        ($k -cin 'TypeExpressionAst', 'TypeConstraintAst' -and $TRY_TYPES -notcontains $x.TypeName.FullName) -or ($k -ceq 'BinaryExpressionAst' -and [string]$x.Operator -ceq 'As') }, $true)).Count) { return $no }
  $deep = $dir.Substring($TRY.dir.Length).Trim('/').Split('/').Count - 1      # how often a script may ask for the folder above before it is out of the copy
  if ([regex]::Matches($text, 'Split-Path|\.Parent\b|\.Directory', 'IgnoreCase').Count -gt $deep) { return $no }
  foreach ($c in $ast.FindAll({ param($x) $x.GetType().Name -ceq 'CommandAst' }, $true)) {
    $name = Try-Word $c.CommandElements[0]
    if (-not $name) { return "$leaf starts something whose name it works out" }
    if ($own -contains $name) { continue }
    $w = @(); $open = $false; foreach ($x in ($c.CommandElements | Select-Object -Skip 1)) { $v = Try-Word $x; if ($null -eq $v) { $open = $true } else { $w += $v; $todo.Enqueue(@($v, $false, $dir)) } }
    $n = Try-Name $name; if ($n.Contains('/')) { $todo.Enqueue(@($n, $true, $dir)) }
    if ((Try-Cell @{ name = $n; words = $w } $true) -or ($n -ceq 'foreach-object' -and $w.Count) -or ($open -and $n -cin 'remove-item', 'move-item', 'copy-item', 'rename-item', 'powershell', 'pwsh')) { return $no }
  }
  foreach ($r in $ast.FindAll({ param($x) $x.GetType().Name -ceq 'FileRedirectionAst' }, $true)) { $v = Try-Word $r.Location; if ($v -and (Try-Away $v)) { return $no } }
  return ''
}
function Try-Line([string]$l) {      # does a line of a script reach out? Also as words apart: spawn('curl', ['x']), run(["git", "push"])
  $a = $l -replace '\.(exe|cmd|bat)(?=["''\s,;)]|$)', ''; $b2 = $a -replace '["'',[\]]', ' '; $out = Try-List 'TRY_OUT'
  return $a -match $out -or $b2 -match $out -or $a -match $TRY_GONE_RE -or $b2 -match $TRY_GONE_RE -or $l -match $TRY_NET -or $l -match '(^|[^A-Za-z])[A-Za-z]:[\\/]'
}
function Try-Above([string]$x, [string]$dir) {      # does a path with .. in it leave the copy, seen from the script's folder or from where it is started?
  if ($x -match '^\$(?!PSScriptRoot[\\/]).*\.\.') { return $true }      # seen from a folder that is worked out
  $x = $x -replace '^\$PSScriptRoot[\\/]', ''; if ($x -notmatch '\.\.' -or $x -match '[<>|"*?:\x00-\x1f]') { return $false }
  $a = [IO.Path]::GetFullPath("$dir/$x").Replace('\', '/'); $b2 = [IO.Path]::GetFullPath("$($TRY.cwd)/$x").Replace('\', '/')
  return -not ("$a/").StartsWith("$($TRY.dir)/", [StringComparison]::OrdinalIgnoreCase) -or -not ("$b2/").StartsWith("$($TRY.dir)/", [StringComparison]::OrdinalIgnoreCase)
}
function Try-Npm($words, $todo, [string]$base) {      # why the script of package.json that these words start may not be run, or ''
  $w = @($words | Where-Object { $_ -cnotin 'run', 'run-script' }); if (-not $w.Count) { return '' }
  foreach ($x in $w) { if ($x -ceq '--') { break }; if ($x.StartsWith('-', [StringComparison]::Ordinal)) { return 'it has a switch that may start something else' } }      # --workspace, --prefix: another package.json
  $f = @(Try-File 'package.json' $base)[0]; if (-not $f) { return '' }
  try { $s = ([IO.File]::ReadAllText($f) | ConvertFrom-Json).scripts } catch { return 'package.json cannot be looked through to its end' }
  $names = New-Object Collections.Queue; $names.Enqueue($w[0]); $seen = @{}
  while ($names.Count) {
    $x = [string]$names.Dequeue(); if ($seen[$x]) { continue }; $seen[$x] = $true
    foreach ($k in "pre$x", $x, "post$x") {
      $l = [string]$(if ($s) { $s.$k }); if (-not $l) { continue }
      if ((Try-Line $l) -or $l -match '(^|[\s&|"])(npx|start|cmd|powershell|pwsh|bash|sh|reg|net|sc|setx)(\.exe)?(\s|$)|\.(cmd|bat|exe)(\s|"|$)') { return 'package.json has a command in it that may reach out of the folder' }
      foreach ($m in [regex]::Matches($l, '(?:npm|pnpm|yarn)\s+(?:run\s+)?([\w:.-]+)')) { $names.Enqueue($m.Groups[1].Value) }
      foreach ($p in ($l -split '[\s"&|;=]+')) { $todo.Enqueue(@($p, $false, $base)) }
    }
  }
  return ''
}
function Try-Out($all) {      # why a command reaches out of the copy, itself or through a script it starts, or ''
  if (-not $all.ok -or @($all.rows | Where-Object { -not $_.plain }).Count) { return 'it is more than plain commands with fixed words, which is all that is tried without a sandbox' }
  $todo = New-Object Collections.Queue; $seen = @{}; $n = 0; $base = ''
  foreach ($r in $all.rows) {
    foreach ($t in $r.to) { if (Try-Away $t) { return 'it names a folder outside of the project' } }
    foreach ($c in $r.cells) {
      $no = Try-Cell $c $false; if ($no) { return $no }
      if ($c.name -cin 'npm', 'pnpm', 'yarn', 'bun') { $no = Try-Npm $c.words $todo $base; if ($no) { return $no } }
      if ($c.name.Contains('/')) { $todo.Enqueue(@($c.name, $true, $base)) }
      if ($c.name -cin 'powershell', 'pwsh') { $todo.Enqueue(@($c.words[1 + [Array]::IndexOf([string[]]@($c.words | ForEach-Object { $_.ToLowerInvariant() }), '-file')], $true, $base)) }
      if ($c.name -cin 'set-location', 'push-location') { $w = @($c.words | Where-Object { $_ -notmatch '^-' })[0]; if ($w) { $base = "$(if ($base) { $base } else { $TRY.cwd })/$w" } }
      if ($c.name -cnotin $TRY_READ -and $c.name -cnotin $TRY_WRITE -and $c.name -cne 'git') { foreach ($w in $c.words) { $todo.Enqueue(@($w, $false, $base)) } }
    }
  }
  while ($todo.Count) {
    $w, $run, $beside = $todo.Dequeue(); $there = @(Try-File $w $beside)
    if ($run -and -not $there.Count) { return "$($w.Split('/')[-1]) was not found, so it could not be looked through" }
    foreach ($f in $there) {
      if ($seen[$f] -or $f -notmatch $TRY_CODE) { continue }
      $seen[$f] = $true; $n++; if ($n -gt 40) { return 'it starts more files than could be looked through' }
      $leaf = $f.Split('/')[-1]; $text = [IO.File]::ReadAllText($f, [Text.Encoding]::Default)      # as PowerShell itself reads it: 5.1 takes a file without a mark for an old code page, where other bytes are quotes
      if ($text.Length -gt 200000 -or $text.Contains([string][char]0)) { return "$leaf cannot be looked through to its end" }
      $dir = $f.Substring(0, $f.LastIndexOf('/'))
      if ($f -match '\.psm?1$') { $no = Try-Script $f $text $todo; if ($no) { return $no } }
      foreach ($l in $text.Split([char]10)) {
        if ($l -match '^\s*(#|//)') { continue }
        if (Try-Line $l) { return "$leaf has a command in it that may reach out of the folder" }
        if ($f -match '\.py$' -and $l -match '^\s*(from|import)\s+([A-Za-z0-9_.]+)') { $todo.Enqueue(@(($Matches[2].Replace('.', '/') + '.py'), $false, $dir)) }
        if ($l -match '[/.\\]') { foreach ($x in [regex]::Split($l, '[\s;&|()<>=,:@+"''`{}[\]]+')) { if ($x -match '[/.\\]') { if (Try-Above $x $dir) { return "$leaf names a folder outside of the project" }; foreach ($z in $x, "$x.js", "$x.ts") { $todo.Enqueue(@(($z -replace '^\$PSScriptRoot[\\/]', ''), $false, $dir)) } } } }
      }
    }
  }
  return ''
}

# ---------- the copy ----------
function Try-Private([string]$dir) {      # is DIR the home folder, .claude or the folder CLAUDE_CONFIG_DIR names, does it hold one of them, or lie in one of the last two? By name with links followed, and by the time the folder was made, which a short name or another drive letter does not change
  $keep = @("$H/.claude", $env:CLAUDE_CONFIG_DIR | Where-Object { $_ -and [IO.Directory]::Exists($_) })
  $TRY.keep = @($keep | ForEach-Object { [IO.Directory]::GetCreationTimeUtc($_).Ticks })
  $here = (Norm (Real $dir)) + '/'
  foreach ($d in @($H) + $keep) { if (((Norm (Real $d)) + '/').StartsWith($here, [StringComparison]::Ordinal)) { return $true } }
  foreach ($d in $keep) { if ($here.StartsWith((Norm (Real $d)) + '/', [StringComparison]::Ordinal)) { return $true } }
  if ([IO.Directory]::GetCreationTimeUtc($dir).Ticks -eq [IO.Directory]::GetCreationTimeUtc($H).Ticks) { return $true }
  $p = [IO.Path]::GetFullPath($dir); while ($p) { if ($TRY.keep -contains [IO.Directory]::GetCreationTimeUtc($p).Ticks) { return $true }; $p = [IO.Path]::GetDirectoryName($p) }
  return $false
}
function Try-Walk([string]$from) {      # every folder and file under FROM, links left out. Throws, with the reason, when it is too much, too slow or holds .claude
  $all = @{ dirs = New-Object Collections.ArrayList; files = New-Object Collections.ArrayList; bytes = [long]0 }; $todo = New-Object Collections.Stack; $todo.Push(''); $clock = [Diagnostics.Stopwatch]::StartNew()
  while ($todo.Count) {
    $rel = $todo.Pop()
    try { $list = (New-Object IO.DirectoryInfo("$from$rel")).GetFileSystemInfos() } catch { $TRY.part = $true; continue }      # not ours to read, or its path is too long
    foreach ($i in $list) {
      $r = "$rel/$($i.Name)"; $a = [int]$i.Attributes
      if (($a -band 0x400) -and (Get-Item -LiteralPath $i.FullName -Force -ErrorAction SilentlyContinue).LinkType -cin 'Junction', 'SymbolicLink') { $TRY.gone += $i.Name; continue }
      if ($a -band 0x10) {
        if ($TRY.keep -contains $i.CreationTimeUtc.Ticks) { throw 'this folder holds ~/.claude, and that is never copied' }
        [void]$all.dirs.Add($r); $todo.Push($r)
      } elseif ($a -band 0x401000) { $TRY.part = $true }      # a file that lies in the cloud only: reading it would fetch it
      else { [void]$all.files.Add(@($r, $i.Length)); $all.bytes += $i.Length }
    }
    if ($all.files.Count + $all.dirs.Count -gt 200000) { throw 'the project has over 200,000 files' }
    if ($clock.Elapsed.TotalSeconds -gt $TRY.seconds) { throw "the project has so many files that its copy took over $($TRY.seconds) seconds" }
  }
  $all.clock = $clock; return $all
}
function Try-Put([string]$from, $all, [string]$to) {      # copies what Try-Walk found
  foreach ($d in $all.dirs) { [void][IO.Directory]::CreateDirectory("$to$d") }
  foreach ($f in $all.files) {
    if ($all.clock.Elapsed.TotalSeconds -gt $TRY.seconds) { throw "the copy of the project took over $($TRY.seconds) seconds" }
    try { [IO.File]::Copy("$from$($f[0])", "$to$($f[0])", $true) } catch { $TRY.part = $true }
  }
}
function Try-Git {
  $ErrorActionPreference = 'Continue'; $was = [Console]::OutputEncoding; try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding($false) } catch { }
  try { return (@(& git @args 2>$null) -join "`n") } finally { try { [Console]::OutputEncoding = $was } catch { } }
}      # git writes to stderr, which PowerShell 5.1 would take for an error
function Try-Copy([string]$top) {      # makes the copy, and a home folder with the draft as the skill it will be. Throws with the reason
  $tmp = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).Replace('\', '/').TrimEnd('/')      # PowerShell 5.1 writes a short name out here, and would again in Try-File: so both are the same
  foreach ($d in [IO.Directory]::GetDirectories($tmp, 'si-try.??????')) { if (([DateTime]::UtcNow - [IO.Directory]::GetLastWriteTimeUtc($d)).TotalDays -ge 1) { Try-Clean $d } }      # a try that was given up yesterday
  $TRY.dir = "$tmp/si-try." + [Guid]::NewGuid().ToString('N').Substring(0, 6); $copy = "$($TRY.dir)/copy"
  if ([IO.Directory]::Exists($TRY.dir)) { $TRY.dir = ''; throw 'the copy could not be made' }
  foreach ($d in $copy, "$($TRY.dir)/tmp", "$($TRY.dir)/home/.claude/skills/$($TRY.name)", "$($TRY.dir)/home/AppData/Roaming", "$($TRY.dir)/home/AppData/Local") { [void][IO.Directory]::CreateDirectory($d) }
  $all = Try-Walk $top; $max = $TRY.kb * 1024; $git = [bool](Get-Command git -CommandType Application -ErrorAction SilentlyContinue)
  if (-not $git) { $all.files = @($all.files | Where-Object { $_[0] -cnotmatch '^/\.git(/|$)' }); $all.dirs = @($all.dirs | Where-Object { $_ -cnotmatch '^/\.git(/|$)' }) }      # no git here: no step can use it, and its hooks and remotes could not be switched off
  if ($all.bytes -gt $max) {      # the smallest files first, so that what is left out is little in number and seldom a program
    $TRY.part = $true; $in = @($all.files | Where-Object { $_[0].StartsWith('/.git/', [StringComparison]::Ordinal) }); $size = [long]0; foreach ($f in $in) { $size += $f[1] }
    if ($size -gt $max / 2) {      # its last 50 commits without their large files, read by git itself
      $all.files = @($all.files | Where-Object { -not $_[0].StartsWith('/.git/', [StringComparison]::Ordinal) }); $all.dirs = @($all.dirs | Where-Object { $_ -cne '/.git' -and -not $_.StartsWith('/.git/', [StringComparison]::Ordinal) }); $in = @()
      if ($git) { [void](Try-Git clone -q --bare --template= --depth 50 --filter=blob:limit=100k --upload-pack 'git -c uploadpack.allowFilter=true upload-pack' "file:///$top" "$copy/.git") }
      $size = [long]0; if ([IO.Directory]::Exists("$copy/.git")) { foreach ($f in [IO.Directory]::GetFiles("$copy/.git", '*', 'AllDirectories')) { $size += (New-Object IO.FileInfo($f)).Length } }
      if (-not $size -or $size -gt $max) { throw 'its git folder could not be copied' }
    }
    $left = $max - $size; $names = @{}; foreach ($f in $in) { $names[$f[0]] = $true }
    $all.files = $in + @($all.files | Where-Object { -not $names[$_[0]] } | Sort-Object { $_[1] } | Where-Object { $left -= $_[1] + 4096; $left -ge 0 })
  }
  Try-Put $top $all $copy
  if ([IO.File]::Exists("$copy/.git")) {      # a worktree: its .git only points at the real repository, where a tag or commit must not land
    $own = (Try-Git -C $top rev-parse --absolute-git-dir); $common = Try-Git -C $top rev-parse --git-common-dir
    if ($common -and -not [IO.Path]::IsPathRooted($common)) { $common = [IO.Path]::GetFullPath("$top/$common") }
    if (-not $own -or -not [IO.Directory]::Exists($common)) { throw 'its git folder was not found' }
    if (Try-Private $common) { throw 'its git folder lies in a folder that is never copied' }
    $all = Try-Walk $common.Replace('\', '/').TrimEnd('/'); if ($all.bytes -gt $max) { throw 'its git folder is over 500 MB' }
    [IO.File]::Delete("$copy/.git"); [void][IO.Directory]::CreateDirectory("$copy/.git"); Try-Put $common.Replace('\', '/').TrimEnd('/') $all "$copy/.git"
    foreach ($f in 'HEAD', 'index') { if ([IO.File]::Exists("$own/$f")) { [IO.File]::Copy("$own/$f", "$copy/.git/$f", $true) } }
    if ([IO.Directory]::Exists("$copy/.git/worktrees")) { Try-Drop "$copy/.git/worktrees" }
  }
  if ([IO.Directory]::Exists("$copy/.git")) {
    $g = "--git-dir=$copy/.git"; [void](Try-Git $g config --unset-all core.worktree); foreach ($k in ((Try-Git $g config --local --name-only --get-regexp '^(alias|filter|diff|merge|include|includeif|credential|gpg|core\.(fsmonitor|pager|editor|sshcommand|askpass|attributesfile))([.]|$)').Split([char]10) | Select-Object -Unique)) { if ($k) { [void](Try-Git $g config --local --unset-all $k) } }      # each may name a program that git starts
    [void](Try-Git $g config core.hooksPath /dev/null); [void](Try-Git $g config core.bare false)
    $is = Try-Git -C $copy rev-parse --show-prefix --absolute-git-dir      # the first line is empty at the top of a repository, and only there
    if (-not $is.StartsWith("`n", [StringComparison]::Ordinal) -or -not $is.Trim().Replace('\', '/').EndsWith('/copy/.git', [StringComparison]::OrdinalIgnoreCase)) { throw 'its git folder could not be copied' }
    if (-not [IO.File]::Exists("$copy/.git/index")) { [void](Try-Git -C $copy reset -q --mixed) }
    if ($TRY.part) { $out = @((Try-Git -C $copy -c core.quotePath=false ls-files -d).Split([char]10) | Where-Object { $_ -and [IO.File]::Exists("$top/$_") }); for ($i = 0; $i -lt $out.Count; $i += 50) { $few = $out[$i..[Math]::Min($i + 49, $out.Count - 1)]; [void](Try-Git -C $copy update-index --skip-worktree @few) } }      # what was left out is not deleted
    foreach ($r in (Try-Git $g remote).Split([char]10)) { if ($r) { [void](Try-Git $g config --replace-all "remote.$r.url" none:); [void](Try-Git $g config --unset-all "remote.$r.pushurl") } }
  }
  $from = "$SI/drafts/$($TRY.name)"; Try-Put $from (Try-Walk $from) "$($TRY.dir)/home/.claude/skills/$($TRY.name)"
  $TRY.cwd = $copy
}
function Try-Drop([string]$dir) {      # deletes a folder of a try. A link in it is taken away, never followed
  $todo = New-Object Collections.Stack; $todo.Push($dir)
  while ($todo.Count) {
    foreach ($i in (New-Object IO.DirectoryInfo($todo.Pop())).GetFileSystemInfos()) {
      if ([int]$i.Attributes -band 0x400) { $i.Delete() } elseif ([int]$i.Attributes -band 0x10) { $todo.Push($i.FullName) } elseif ([int]$i.Attributes -band 1) { $i.Attributes = 'Normal' }      # git writes its objects read-only
    }
  }
  When-Free { [IO.Directory]::Delete($dir, $true) }
}
function Try-Clean([string]$dir) { if ($dir -cmatch '[\\/]si-try\.[0-9a-f]{6}$' -and [IO.Directory]::Exists($dir)) { try { Try-Drop $dir } catch { } } }

# ---------- a step ----------
function Try-Run($row) {      # runs it in the copy, with a clean environment and nothing on stdin -> @{ rc; out; all }, rc is 'late' when it had to be stopped
  $dir = $TRY.dir; $c = Try-Own $row.run "`$HOME/.claude/skills/$($TRY.name)/"; $at = "$dir/tmp/si-cwd"; if ([IO.File]::Exists($at)) { [IO.File]::Delete($at) }
  $last = @(Try-Short $row.cells)[-1].name; $how = '$siOk = $?; $siRc = $LASTEXITCODE'      # did the last command work
  $rc = if ($last -and $last -notmatch '\.ps1$' -and $last -cnotin ($TRY_READ + $TRY_WRITE)) { 'if ($null -eq $siRc) { [int](-not $siOk) } else { $siRc }' } else { 'if ($siOk) { 0 } elseif ($siRc) { $siRc } else { 1 }' }      # a program: its number alone, for PowerShell 5.1 takes a word on stderr for a failure
  $own = if ($PSVersionTable.PSVersion.Major -lt 6) { "Import-Module Microsoft.PowerShell.Management, Microsoft.PowerShell.Utility`n" }      # 5.1 looks through every module of the computer for the first Get-Content or Join-Path of a new process, about 22 seconds on a Windows Server
  $text = "${own}try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding(`$false) } catch { }`n`$ProgressPreference = 'SilentlyContinue'`n`$global:LASTEXITCODE = `$null`n$c`n$how`n[IO.File]::WriteAllText((Join-Path `$env:TEMP 'si-cwd'), `$PWD.ProviderPath)`nexit `$($rc)`n"
  [IO.File]::WriteAllText("$dir/step.ps1", $text, (New-Object Text.UTF8Encoding($true)))      # with a mark in front, or PowerShell 5.1 reads it in an old code page
  $p = New-Object Diagnostics.ProcessStartInfo; $p.FileName = [Diagnostics.Process]::GetCurrentProcess().MainModule.FileName
  $p.Arguments = "-NoLogo -NoProfile -NonInteractive -ExecutionPolicy $(Get-ExecutionPolicy) -File `"$dir/step.ps1`""      # as strict as it is here, and no less
  $p.WorkingDirectory = $TRY.cwd; $p.UseShellExecute = $false; $p.CreateNoWindow = $true; $p.RedirectStandardInput = $true; $p.RedirectStandardOutput = $true; $p.RedirectStandardError = $true; $p.StandardOutputEncoding = $p.StandardErrorEncoding = New-Object Text.UTF8Encoding($false)
  $was = @{}; foreach ($k in 'PATH', 'PATHEXT', 'SystemRoot', 'windir', 'ComSpec', 'SystemDrive', 'ProgramData', 'ProgramFiles', 'ProgramFiles(x86)', 'ProgramW6432', 'CommonProgramFiles', 'NUMBER_OF_PROCESSORS', 'PROCESSOR_ARCHITECTURE', 'OS', 'JAVA_HOME', 'LANG') { $v = [Environment]::GetEnvironmentVariable($k); if ($v) { $was[$k] = $v } }
  foreach ($k in @(@('PYENV_ROOT', '.pyenv'), @('RUSTUP_HOME', '.rustup'))) { if ([IO.Directory]::Exists("$H/$($k[1])")) { $was[$k[0]] = "$H/$($k[1])" } }      # tools that live in the real home folder are found there. Not those that would write there: cargo, go, volta
  if ($was.PATH) { $was.PATH = @($was.PATH.Split(';') | Where-Object { $_ -match '^"?[A-Za-z]:[\\/]' }) -join ';' }      # a folder without its drive would be one in the copy
  $hm = "$dir/home".Replace('/', '\'); $tm = "$dir/tmp".Replace('/', '\')
  $was += @{ HOME = $hm; USERPROFILE = $hm; HOMEDRIVE = $hm.Substring(0, 2); HOMEPATH = $hm.Substring(2); APPDATA = "$hm\AppData\Roaming"; LOCALAPPDATA = "$hm\AppData\Local"; TEMP = $tm; TMP = $tm; PSModuleAnalysisCachePath = "$tm\modules"; PSModulePath = "$PSHOME\Modules"; PYTHONDONTWRITEBYTECODE = '1'; TERM = 'dumb'; NO_COLOR = '1'; GIT_TERMINAL_PROMPT = '0'; GIT_ALLOW_PROTOCOL = 'none'; GIT_PAGER = 'cat'; PAGER = 'cat'; GIT_EDITOR = 'true'; EDITOR = 'true'
    GIT_AUTHOR_NAME = 'try'; GIT_AUTHOR_EMAIL = 'try@example.com'; GIT_COMMITTER_NAME = 'try'; GIT_COMMITTER_EMAIL = 'try@example.com'; http_proxy = 'http://127.0.0.1:9'; https_proxy = 'http://127.0.0.1:9'; ALL_PROXY = 'http://127.0.0.1:9' }      # Windows knows a variable by its letters whatever their case
  $p.EnvironmentVariables.Clear(); foreach ($k in $was.Keys) { $p.EnvironmentVariables[$k] = [string]$was[$k] }
  $run = [Diagnostics.Process]::Start($p); $run.StandardInput.Close(); $o = $run.StandardOutput.ReadToEndAsync(); $r = $run.StandardError.ReadToEndAsync(); $code = 'late'
  if ($run.WaitForExit($TRY.seconds * 1000)) { $code = $run.ExitCode }
  else { $k = New-Object Diagnostics.ProcessStartInfo("$env:SystemRoot\System32\taskkill.exe", "/T /F /PID $($run.Id)"); $k.UseShellExecute = $false; $k.CreateNoWindow = $true; $k.RedirectStandardOutput = $true; $k.RedirectStandardError = $true; [void][Diagnostics.Process]::Start($k).WaitForExit(10000); [void]$run.WaitForExit(5000) }      # and all that it started
  $said = ''; foreach ($x in $o, $r) { if ($x.Wait(2000)) { $said += $x.Result + "`n" } }      # something left running may hold them open
  $l = @($said.Split([char]10) | ForEach-Object { $_.TrimEnd() } | Where-Object { $_ }); $few = @($l | Select-Object -Last 4 | ForEach-Object { $_.Substring(0, [Math]::Min(300, $_.Length)) }) -join ' / '
  if ([IO.File]::Exists($at)) { $v = [IO.File]::ReadAllText($at).Replace('\', '/').TrimEnd('/'); if (("$v/").StartsWith("$dir/copy/", [StringComparison]::OrdinalIgnoreCase) -and [IO.Directory]::Exists($v)) { $TRY.cwd = $v } }
  return @{ rc = $code; out = $few; all = $said }
}
function Try-Excused([string]$said) {      # after a step failed: was it only for want of what the copy does not have? The reason, or ''
  if ($said -match "could not (be )?resolve|No such host|Unable to connect|ENOTFOUND|ECONNREFUSED|Connection refused|actively refused|127\.0\.0\.1:9|transport 'none' not allowed") { return 'it wanted something outside of the copy' }
  foreach ($x in $TRY.gone) { if ($said.Contains($x)) { return "it needs $x, a link to another folder" } }
  foreach ($x in [Environment]::GetEnvironmentVariables().Keys) { if ($x.Length -gt 3 -and $x -cmatch '^[A-Z][A-Z0-9_]+$' -and $x -cnotin 'PATH', 'HOME', 'TEMP', 'PATHEXT', 'USERNAME', 'USERPROFILE' -and $said -cmatch "(^|[^A-Za-z0-9_])$x([^A-Za-z0-9_]|`$)") { return "it needs the variable $x, which the copy is not given" } }
  if ($TRY.part) { return 'it failed, and a part of the project was not in the copy' }
  return ''
}

# ---------- the draft ----------
function Try-There([string]$w) {      # is there such a command? Get-Command alone would look through every module of the computer for a word that is none, which can take a minute
  $n = Try-Name $w; if ($n -cin ($TRY_READ + $TRY_WRITE + $TRY_INSIDE) -or (Test-Path -LiteralPath "alias:$w") -or $w -cmatch '^[A-Z][a-z]+-[A-Z][A-Za-z]+$') { return $true }
  return [bool](Get-Command -Name $w -CommandType Application -ErrorAction SilentlyContinue)
}
function Try-Spans([string]$t) {      # the `code` in a step's text that is a command
  $found = @(); $before = ''
  foreach ($m in [regex]::Matches($t, '([^`]*)`([^`]*)`')) {
    $before += $m.Groups[1].Value; $span = $m.Groups[2].Value; $say = $before; $before = ' x'
    $run = $say -match '(^|[\s(])(run|execute|start|call|use|with|then|via|by|and|or)\s*$|:\s*$|^\s*$'
    $w = (($span -replace '^\s*[&.]\s+|^\s*&', '').TrimStart() -split '\s')[0].Trim('"', "'")
    if ($w -cnotmatch '^(\.[\\/]|~[\\/]|\$HOME|\$env:|[A-Za-z]|<[a-z])[\w./\\~<>:$-]*$') { if ($run -and $span -match '[][><;|&(){}"''$]') { $found += $span }; continue }      # it says to run it, and it has signs of a shell in it
    if ($span.Trim() -ceq $w) { if (-not $run -or ($w -match '[\\/]' -and $w -notmatch '\.(ps1|cmd|bat|exe)$') -or ($w -notmatch '[\\/]' -and -not (Try-There $w))) { continue } }      # one word: a command only where the text says to run it, and no file that is only read
    elseif (-not $run -and -not (Try-There $w)) { continue }
    $found += $span
  }
  return $found
}
function Try-Steps($lines) {      # -> @{ steps = @(@{ text; does }); inputs; head }
  $d = @{ steps = @(); inputs = ''; head = $false }; $front = $false; $names = $false; $says = $false; $fence = ''; $block = @(); $in = 0; $i = 0
  foreach ($l in $lines) {
    $i++
    if ($i -eq 1 -and $l -ceq '---') { $front = $true; continue }
    if ($front) { if ($l -ceq '---') { $front = $false } elseif ($l -ceq "name: $($TRY.name)") { $names = $true } elseif ($l -cmatch '^description: .') { $says = $true }; continue }
    if ($fence) {
      if ($l -cmatch '^\s*```') { if ($d.steps.Count -and $fence -ceq 'ps') { $d.steps[-1].does += ($block -join "`n") }; $fence = '' } else { $block += $l.TrimStart() }
      continue
    }
    if ($l -match '^\s*```\s*([a-z0-9]*)') { $fence = if ($Matches[1] -in '', 'powershell', 'pwsh', 'ps1', 'ps', 'console', 'shell') { 'ps' } else { 'no' }; $block = @(); continue }
    if ($l -cmatch '^Inputs?:(.*)') { $d.inputs = $Matches[1]; $in = 1; continue }
    if ($l -cmatch '^[0-9]+[.)]\s+(.*)') { $x = $Matches[1]; $d.steps += @{ text = $x; does = @(Try-Spans $x) }; $in = 0; continue }
    if ($l -ceq '') { $in = 0 } elseif ($l -cmatch '^(Not settled:|#)') { $in = 2 }
    if ($in -eq 1) { $d.inputs += " $l" }
    if ($in -eq 0 -and $d.steps.Count -and $l) { $d.steps[-1].text += " $l"; $d.steps[-1].does += @(Try-Spans $l) }
  }
  $d.head = $names -and $says; return $d
}
function Try-Sum([string]$dir) {      # one sum for every file of the draft and its name
  $sha = [Security.Cryptography.SHA256]::Create(); $t = @(foreach ($f in (Get-ChildItem -LiteralPath $dir -Recurse -File -Force | Sort-Object FullName)) { $f.FullName.Substring($dir.Length) + ' ' + [BitConverter]::ToString($sha.ComputeHash([IO.File]::ReadAllBytes($f.FullName))) }) -join "`n"
  return [BitConverter]::ToString($sha.ComputeHash($UTF8.GetBytes($t))).Replace('-', '')
}
function Try-Keep([string]$draft, $notes) {      # the draft becomes the skill, with a line for each step that was not tried
  $n = Read-Note "$draft/SKILL.md"; $end = @(); if ($notes.Count) { $end = @('', 'Not tried when this skill was made:') + @($notes | ForEach-Object { "- $_" }) }
  foreach ($f in @(Get-ChildItem -LiteralPath $draft -Recurse -File -Force) + '') {      # every file that goes with it, and the text as it will be
    if ($f) { $what = $f.FullName.Substring($draft.Length + 1); $t = [IO.File]::ReadAllText($f.FullName) } else { $what = 'the skill'; $t = ($n.lines + $end) -join "`n" }
    if ($t.Length -gt 200000 -or $t.Contains([string][char]0)) { return "Not saved: $what is too large, or no plain text, so it cannot be checked for secrets." }
    $kind = Test-Secret $t
    if ($kind -ceq '?') { return 'Not saved: the check for secrets did not answer, and nothing is saved unchecked. Tell the user in one line; /self-improve:doctor finds the cause.' }
    if ($kind) { return "Not saved: $what looks like it contains $kind. Name where the value lives instead." }
  }
  Write-Note "$draft/SKILL.md" ($n.lines + $end) $n; [void][IO.Directory]::CreateDirectory("$H/.claude/skills")
  When-Free { [IO.Directory]::Move($draft, "$H/.claude/skills/$($TRY.name)") }
  if ([IO.File]::Exists($TRY.state)) { [IO.File]::Delete($TRY.state) }; $last = @($notes)[-1]; Add-Log "- $TODAY new skill $($TRY.name): $(if ($last -cmatch '\A(none|the rest) of its steps: ') { "not tried: $last" } else { "tried in a copy, $($notes.Count) commands not tried" })"
  "Saved: new skill $($TRY.name) -> ~/.claude/skills/$($TRY.name)/SKILL.md"
  foreach ($x in $notes) { "Not tried: $x" }
  if ($notes.Count) { 'Tell the user in one line which steps were not tried.' }
}

function Invoke-Try {      # try-skill NAME [--with input=value]... [--next] [--ok] [--session ID]
  $name = [string]$rest[0]; $sid = ''; $next = $false; $okd = $false; $asked = $false; $given = @(); $notes = @(); $at = 0; $hand = -1; $bad = ''
  for ($i = 1; $i -lt $rest.Count; $i++) {
    switch -CaseSensitive ($rest[$i]) { '--with' { $given += [string]$rest[++$i] } '--next' { $next = $true } '--ok' { $okd = $true } '--asked' { $asked = $true } '--session' { $sid = Clean-Id ([string]$rest[++$i]) } default { return 'Use: si.ps1 try-skill <name> [--with "<input>=<value>"]... [--next] [--ok] [--asked] [--session ID]' } }
  }
  if ($env:CLAUDE_CODE_SESSION_ID) { $sid = Clean-Id $env:CLAUDE_CODE_SESSION_ID }
  if ($name -cnotmatch '\A[a-z0-9][a-z0-9-]*\z') { return "Not tried: a skill's name has small letters, digits and hyphens only." }
  $TRY.name = $name; $draft = "$SI/drafts/$name"; $TRY.state = "$SI/drafts/.$name.try"; $here = $PWD.ProviderPath.Replace('\', '/').TrimEnd('/')
  if (-not [IO.File]::Exists("$draft/SKILL.md")) { return "Not tried: write the draft to ~/.claude/self-improve/drafts/$name/SKILL.md first." }
  if (Test-Path -LiteralPath "$H/.claude/skills/$name") { return "Not tried: there is a skill $name already. Fix that one, or choose another name." }
  $off = Test-Off $sid $here; if ($off -and -not $asked) { return "Not saved: $($off[0]). If the user asked in so many words for this one thing to be remembered, run the command again with --asked." }
  if (@(Get-ChildItem -LiteralPath $draft -Recurse -Force | Where-Object { $_.LinkType -cin 'Junction', 'SymbolicLink' }).Count) { return 'Not tried: the draft has a link in it. Put the file itself there.' }
  $draft = (Get-Item -LiteralPath $draft -Force).FullName; $sum = Try-Sum $draft; $lines = (Read-Note "$draft/SKILL.md").lines; $d = Try-Steps $lines; $old = $null
  if ([IO.File]::Exists($TRY.state)) { try { $old = [IO.File]::ReadAllText($TRY.state) | ConvertFrom-Json } catch { } }
  if ($okd -and $old -and $old.at -ceq 'done' -and $old.sum -ceq $sum) {
    if ((Setting 'mode' 'auto') -ceq 'ask') {
      if (-not $sid) { return 'Not saved: run it again with --session and the id of this session.' }
      if ([string]$old.seen -cnotmatch '\A([A-Za-z0-9_-]+) ([0-9]{1,15})\z' -or $Matches[1] -cne $sid) { return "Not saved: this draft was not shown in this session. Run it again without --ok, show its text, and wait for the user's yes." }
      if (-not (Ok-Skill $name $sid ([long]$Matches[2]))) { return "Not saved: $script:WHY" }
    }
    return Try-Keep $draft @($old.notes | Where-Object { $_ })      # tried before, shown, and agreed to
  }
  if ($next) {
    if (-not $old -or $old.at -ceq 'done' -or $old.sum -cne $sum -or $old.dir -cnotmatch '/si-try\.[0-9a-f]{6}$' -or -not [IO.Directory]::Exists("$($old.dir)/copy")) { return 'Not tried: there is no try of this draft to go on with, or the draft was changed since. Start again without --next.' }
    $at = [int]$old.at; $hand = $at; $TRY.dir = $old.dir; $TRY.cwd = $old.cwd; $TRY.gone = @($old.gone | Where-Object { $_ }); $TRY.part = [bool]$old.part; $given = @($old.given | Where-Object { $_ }); $notes = @($old.notes | Where-Object { $_ })
  } elseif ($old) { Try-Clean ([string]$old.dir); [IO.File]::Delete($TRY.state) }

  # what can be seen without running anything
  $top = $here; $p = $here; while ($p) { if (Test-Path -LiteralPath "$p/.git") { $top = $p.Replace('\', '/').TrimEnd('/'); break }; $p = [IO.Path]::GetDirectoryName($p) }
  if (-not $d.head) { $bad = "its head needs `"name: $name`" and a description" } elseif (-not $d.steps.Count) { $bad = 'it has no numbered steps' }
  foreach ($x in $top, (Real $top), $H) { if (-not $bad -and $x.Length -gt 3 -and @($lines | Where-Object { $_.Replace('\', '/').IndexOf($x, [StringComparison]::OrdinalIgnoreCase) -ge 0 }).Count) { $bad = "it names a folder of today, $x; make it an input, or a path inside the project" } }
  $want = @(); $known = ' ' + ($d.inputs -creplace '[-_]', ' ') + ' '
  for ($n = 0; $n -lt $d.steps.Count -and -not $bad; $n++) {
    $s = $d.steps[$n]; $c = $s.does -join "`n"
    foreach ($m in [regex]::Matches($c, '<([a-z][A-Za-z0-9 _-]*)>')) {
      $k = $m.Groups[1].Value; if (-not $known.Contains(($k -creplace '[-_]', ' '))) { $bad = "step $($n + 1) needs <$k>, which the line `"Inputs:`" does not name"; break }
      $w = "--with `"$k=...`""; if (-not @($given | Where-Object { $_.StartsWith("$k=", [StringComparison]::Ordinal) }).Count -and $want -cnotcontains $w) { $want += $w }
    }
    foreach ($m in [regex]::Matches((Try-Own "$c $($s.text)" $TRY_OWN), "$TRY_OWN([A-Za-z0-9_./\\-]*)")) { $k = $m.Groups[1].Value.TrimEnd('.'); if (-not $bad -and -not (Test-Path -LiteralPath "$draft/$k")) { $bad = "step $($n + 1) needs its own file $k, which is not in the draft" } }
  }
  if ($bad) { Try-Clean $TRY.dir; return "Broken: $bad. Correct the draft and try again." }
  if ($want.Count) { return "Give a value for each input, one the next run could have, not today's: $($want -join ' ')" }
  $TRY.wide = [bool]@($given | Where-Object { $_.Contains(' ') }).Count
  foreach ($g in $given) { $v = $g.Substring($g.IndexOf('=') + 1); if ($v -cnotmatch '\A[A-Za-z0-9][A-Za-z0-9._/@:+ -]*\z' -or $v.Contains('..') -or $v.Contains(' -')) { return "Not tried: the value of $($g.Split('=')[0]) may have letters, digits, spaces and . _ / @ : + - only, and no switch." } }
  $ran = Try-Record $sid
  if ($next -and -not $TRY_RUN) { Try-Clean $TRY.dir; $TRY.dir = ''; $notes += "the rest of its steps: $NOBOX"; $at = $d.steps.Count }
  if (-not $next) {
    try {
      if (Try-Private $top) { throw 'this folder is your home folder, holds it, or belongs to ~/.claude, and those are never copied' }
      if (-not $TRY_RUN) { throw $NOBOX }
      Try-Copy $top
    } catch { Try-Clean $TRY.dir; $TRY.dir = ''; $notes = @("none of its steps: $(if ($_.FullyQualifiedErrorId -ceq $_.Exception.Message) { $_.Exception.Message } else { 'the copy could not be made' })"); $at = $d.steps.Count }
  }
  $seen = "$sid 0"      # how long the record of the session is when the draft is shown: only what comes behind it is an answer
  if ($sid -and [IO.Directory]::Exists("$H/.claude/projects")) { foreach ($x in [IO.Directory]::GetDirectories("$H/.claude/projects")) { if ([IO.File]::Exists("$x/$sid.jsonl")) { $seen = "$sid $((New-Object IO.FileInfo("$x/$sid.jsonl")).Length)"; break } } }
  $save = { param($n) [IO.File]::WriteAllText($TRY.state, (@{ at = "$n"; sum = $sum; dir = $TRY.dir; cwd = $TRY.cwd; gone = @($TRY.gone); part = $TRY.part; given = @($given); notes = @($notes); seen = $seen } | ConvertTo-Json -Depth 3), $UTF8) }
  $changed = $next; $B = '(^|[^A-Za-z])'
  $verb = $B + '([Ss]et|[Ee]dit|[Cc]hange|[Ww]rite|[Aa]dd|[Aa]ppend|[Uu]pdate|[Mm]ove|[Rr]ename|[Cc]opy|[Bb]ump|[Pp]ut|[Rr]eplace|[Rr]emove|[Cc]reate|[Ff]ill|[Ii]nsert|[Rr]aise)([^A-Za-z]|$)'; $tell = '^(Tell|Ask|Check|Confirm|Stop|Look|Before|Report|Say)([^A-Za-z]|$)'; $how = '(:|[Rr]un|[Ww]ith|[Uu]se|[Uu]sing|[Bb]y|[Vv]ia)\s*$'
  try {
    for ($n = $at; $n -lt $d.steps.Count -and -not $bad; $n++) {
      $s = $d.steps[$n]; $front = $s.text.Split('`')[0]
      if ($hand -ne $n -and $front -cmatch $verb -and $front -cnotmatch $tell -and (-not $s.does.Count -or $front -cnotmatch $how)) {
        & $save $n; $held = $true
        "Step $($n + 1) is yours: `"$($s.text.Substring(0, [Math]::Min(300, $s.text.Length)))`""
        "Do what it changes in files, in this copy only: $($TRY.dir)/copy   (nothing, if it changes no file). Then run the same command again with --next."
        return
      }
      foreach ($k in $s.does) {
        $a = $k; foreach ($g in $given) { $i = $g.IndexOf('='); $a = $a.Replace('<' + $g.Substring(0, $i) + '>', $g.Substring($i + 1)) }
        $say = "step $($n + 1), ``$($k.Split([char]10)[0])``"; $all = Try-Rows (Try-Own $a $TRY_OWN); $real = Try-Rows $a; for ($i = 0; $i -lt $all.rows.Count; $i++) { $all.rows[$i].run = [string]$real.rows[$i].text } $no = if ($k -match "$TRY_IN|$TRY_OWN") { 'it has a word in it that the script needs itself' } elseif ($real.rows.Count -ne $all.rows.Count) { 'it could not be taken apart' } else { Try-Out $all }
        if ($no -and ($no -cnotmatch ' was not found, so ' -or -not $ran)) { $notes += "${say}: $no"; continue }      # a file that is not there may be a slip of the pen: what the session ran says so
        if (-not $ran) { if (@($all.rows | Where-Object { -not (Try-Looks $_) }).Count) { $notes += "${say}: there is no record of what this session ran"; continue } }
        else {
          $miss = Try-Known $all $ran; if ($miss) { $miss = Try-Known (Try-Rows (Try-Mask $k)) $ran }      # as the session ran it, value and all, or with another value
          if ($miss) {
            $first = ($miss -split '\s')[0]; $was = @($ran.rows | Where-Object { $_.text.Length -lt 200 -and $_.text.StartsWith($first, [StringComparison]::OrdinalIgnoreCase) } | ForEach-Object { $_.text })[-1]
            $miss = $miss.Replace($TRY_IN, '<...>').Replace($TRY_OWN, "~/.claude/skills/$name/"); if ($was) { $was = "What worked was `"$was`". " }      # put together first: PowerShell cannot read quotes inside quotes inside quotes
            $bad = "step $($n + 1) is not what worked: in this session `"$miss`" was not run, or it failed, so it was not tried. ${was}Write the command as it worked"; break
          }
        }
        if ($no) { $notes += "${say}: $no"; continue }
        $r = $null; $said = ''
        foreach ($x in $all.rows) {      # one after the other, and each looked through again just before: the one in front may have written the script that comes next
          if ($r -and (($x.op -ceq 'AndAnd' -and $r.rc -cne 0) -or ($x.op -ceq 'OrOr' -and $r.rc -ceq 0))) { continue }
          $no = Try-Out @{ ok = $true; rows = @($x) }; if ($no) { break }
          $r = Try-Run $x; $said += $r.all; if ($r.rc -ceq 'late') { break }
        }
        if ($no) { $notes += "${say}: $no"; $changed = $true; continue }
        $r.all = $said
        if ($r.rc -ceq 0) { if (@($all.rows | Where-Object { -not (Try-Looks $_) }).Count) { $changed = $true }; continue }
        if ($r.rc -ceq 'late') { $notes += "${say}: it was stopped after $($TRY.seconds) seconds"; continue }
        if ($r.rc -eq 1 -and -not $r.out -and -not $changed -and -not @($all.rows | Where-Object { -not (Try-Looks $_) }).Count) { continue }      # a look beforehand that found nothing
        if ($notes.Count) { $notes += "${say}: it failed, and a step before it was not tried"; continue }
        $no = Try-Excused $r.all; if ($no) { $notes += "${say}: $no"; continue }
        $o = $r.out; if ($o -and (Test-Secret $o)) { $o = '(its output looked like it held a secret, or could not be checked, and is left out)' }
        $bad = "step $($n + 1), ``$a``, ended with $($r.rc) in a fresh copy: $($o.Replace('\', '/').Replace("$($TRY.dir)/", ''))"; break
      }
    }
  } finally { if (-not $held) { Try-Clean $TRY.dir; $TRY.dir = '' } }
  if ($bad) { if ([IO.File]::Exists($TRY.state)) { [IO.File]::Delete($TRY.state) }; return "Broken: $bad. Correct the draft and try again. If it cannot be put right, do not keep it, and tell the user in one line." }
  if ((Setting 'mode' 'auto') -ceq 'ask') {
    & $save 'done'; Ok-Proposed "new skill $name" $sid
    "Tried: no step that was tried failed. Proposed: new skill $name. Show its text and wait; after the user agrees run this again with --ok."
    foreach ($x in $notes) { "Not tried: $x" }; return
  }
  Try-Keep $draft $notes
}
