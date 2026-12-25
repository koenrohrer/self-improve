# self-improve helper, one part: git in the copy of a project, for the trial of a new skill, in PowerShell. si.ps1 loads it together with try.ps1.

function Try-Real([string]$t) {      # does T name the real folder of the project? As try_real in lib/try-git.sh
  $t = $t.Replace('\', '/').Replace('//', '/')
  foreach ($p in $TRY.tops) { if ($p.Length -gt 3 -and [regex]::IsMatch($t, '(^|[\s=:,;|&<>(\[{`+]|:/|-[A-Za-z])[/"''`]*(' + [regex]::Escape($p) + '|' + [regex]::Escape(($p -replace '^([A-Za-z]):', '/$1')) + ')($|[^A-Za-z0-9._-])', 'IgnoreCase')) { return $true } }
  return $false
}
function Try-Inside([string]$from, [string]$p, [bool]$look) {      # where P, as a file in FROM names it, is in the copy; '' when it is outside. As try_inside in lib/try-git.sh
  if (-not $p -or $p -match '[<>|"*?\x00-\x1f]') { return '' }
  if ($p -match '^/([A-Za-z])(/|$)') { $p = "$($Matches[1]):/" + $p.Substring([Math]::Min(3, $p.Length)) }      # as Git Bash writes it
  try { $f = [IO.Path]::GetFullPath($(if ([IO.Path]::IsPathRooted($p)) { $p } else { "$from/$p" })).Replace('\', '/').TrimEnd('/') } catch { return '' }
  $copy = "$($TRY.dir)/copy"; $any = [StringComparison]::OrdinalIgnoreCase
  if (-not "$f/".StartsWith("$copy/", $any)) { if ($look) { return '' }; $top = @($TRY.tops | Where-Object { "$f/".StartsWith("$_/", $any) })[0]; if (-not $top) { return '' }; $f = $copy + $f.Substring($top.Length) }
  if ([IO.Directory]::Exists($f) -or [IO.File]::Exists($f)) { return $f }
  return ''
}
function Try-Loose { Try-Ways $false; Try-Ways $true }      # nothing in the copy may lead out of it: first it is mended, then all of it is looked at again. Throws when something still leads out, and then no step may run
function Try-Ways([bool]$look) {      # one round, as try_ways in lib/try-git.sh. The copy was made without links, so one that is there now was made by a step
  $copy = "$($TRY.dir)/copy"; $mark = "$($TRY.dir)/loose"; $out = 'something in the copy would lead back out of it'; $files = @(); $todo = New-Object Collections.Stack; $todo.Push($copy)
  while ($todo.Count) {
    foreach ($i in (New-Object IO.DirectoryInfo($todo.Pop())).GetFileSystemInfos()) {
      if ([int]$i.Attributes -band 0x400) { if ($look) { throw $out }; $i.Delete(); [IO.File]::WriteAllText($mark, '') } elseif ([int]$i.Attributes -band 0x10) { $todo.Push($i.FullName) } elseif ($i.Name -in '.git', 'config', 'config.worktree', 'gitdir', 'commondir') { $files += $i.FullName.Replace('\', '/') }
    }
  }
  foreach ($f in $files) {
    $i = $f.LastIndexOf('/'); $d = $f.Substring(0, $i); $n = $f.Substring($i + 1).ToLowerInvariant(); if (-not [IO.File]::Exists($f) -or ($n -cne '.git' -and -not [IO.File]::Exists("$d/HEAD"))) { continue }
    if (-not $look) { [IO.File]::SetAttributes($f, 'Normal') }      # git hides a .git file, and a hidden one cannot be written
    $t = [IO.File]::ReadAllText($f)
    if ($n -cnotlike 'config*') {
      $p = ($t -split '\r?\n')[0] -replace '^gitdir: ', ''; $to = Try-Inside $d $p $look
      if ($to) { if (-not $look -and [IO.Path]::IsPathRooted($p)) { [IO.File]::WriteAllText($f, $(if ($n -ceq '.git') { "gitdir: $to`n" } else { "$to`n" })) } }
      elseif ($look) { throw $out }
      elseif ($n -ceq '.git') { [IO.File]::Delete($f); [IO.File]::WriteAllText($mark, '') }
      else { if (-not [IO.File]::Exists($mark)) { [IO.File]::WriteAllText($mark, 'worktree') }; if ($d -eq "$copy/.git") { [IO.File]::Delete($f) } else { Try-Drop $d } }
      continue
    }
    if ($t -notmatch '(?i)worktree|include|url' -and -not (Try-Real $t)) { continue }
    foreach ($k in ((Try-Git config --file $f --list --name-only).Split([char]10) | Select-Object -Unique)) {
      if ($k -ceq 'core.worktree') { $to = if ($d -ne "$copy/.git") { Try-Inside $d (Try-Git config --file $f core.worktree) $look }; if ($to) { if (-not $look) { [void](Try-Git config --file $f --replace-all core.worktree $to) }; continue } }
      elseif ($k -cmatch '^remote\..*\.(push)?url$') { if ((Try-Git config --file $f --get-all $k) -ceq 'none:') { continue }; if (-not $look) { [void](Try-Git config --file $f --replace-all $k none:); continue } }
      elseif ($k -cnotmatch '^include(if)?\.' -and -not (Try-Real (Try-Git config --file $f --get-all $k))) { continue }
      if ($look) { throw $out }
      [void](Try-Git config --file $f --unset-all $k); [IO.File]::WriteAllText($mark, '')
    }
    if (-not (Try-Git config --file $f --list --name-only) -and $t.Trim()) {      # git cannot read the file: the least that makes a repository
      if ($look) { throw $out }; [IO.File]::WriteAllText($f, "[core]`n`trepositoryformatversion = 0`n`tbare = false`n"); [IO.File]::WriteAllText($mark, '')
    }
  }
}
function Try-Flat { foreach ($l in (Try-Git -C "$($TRY.dir)/copy" -c core.quotePath=false ls-files -s).Split([char]10)) { if ($l.StartsWith('120000')) { return $true } }; return $false }      # does git track a link? It is a plain file in the copy, or not there
