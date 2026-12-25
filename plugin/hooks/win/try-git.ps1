# self-improve helper, one part: git in the copy of a project, for the trial of a new skill, in PowerShell. si.ps1 loads it together with try.ps1.

function Try-Real([string]$t) { $t = $t.Replace('\', '/').Replace('//', '/'); return [bool]@($TRY.tops | Where-Object { $_.Length -gt 3 -and ($t.IndexOf($_, [StringComparison]::OrdinalIgnoreCase) -ge 0 -or $t.IndexOf(($_ -replace '^([A-Za-z]):', '/$1'), [StringComparison]::OrdinalIgnoreCase) -ge 0) }).Count }      # does T name the real folder of the project?
function Try-Inside([string]$from, [string]$p) {      # where P, as a file in FROM names it, is in the copy; '' when it is outside. As try_inside in lib/try-git.sh
  if (-not $p -or $p -match '[<>|"*?\x00-\x1f]') { return '' }
  if ($p -match '^/([A-Za-z])(/|$)') { $p = "$($Matches[1]):/" + $p.Substring([Math]::Min(3, $p.Length)) }      # as Git Bash writes it
  try { $f = [IO.Path]::GetFullPath($(if ([IO.Path]::IsPathRooted($p)) { $p } else { "$from/$p" })).Replace('\', '/').TrimEnd('/') } catch { return '' }
  $copy = "$($TRY.dir)/copy"; $any = [StringComparison]::OrdinalIgnoreCase
  if (-not "$f/".StartsWith("$copy/", $any)) { $top = @($TRY.tops | Where-Object { "$f/".StartsWith("$_/", $any) })[0]; if (-not $top) { return '' }; $f = $copy + $f.Substring($top.Length) }
  if ([IO.Directory]::Exists($f) -or [IO.File]::Exists($f)) { return $f }
  return ''
}
function Try-Loose {      # no git folder of the copy may lead out of it. As try_loose in lib/try-git.sh
  $copy = "$($TRY.dir)/copy"; $mark = "$($TRY.dir)/loose"
  foreach ($n in '.git', 'config', 'config.worktree', 'gitdir', 'commondir') {
    foreach ($f in [IO.Directory]::GetFiles($copy, $n, 'AllDirectories')) {
      $f = $f.Replace('\', '/'); $d = $f.Substring(0, $f.LastIndexOf('/')); if (-not [IO.File]::Exists($f) -or $f.Substring($d.Length + 1) -ne $n) { continue }
      if ($n -cnotlike 'config*') { [IO.File]::SetAttributes($f, 'Normal') }      # git hides a .git file, and a hidden one cannot be written
      if ($n -ceq '.git') {
        $p = ([IO.File]::ReadAllText($f) -split '\r?\n')[0] -replace '^gitdir: ', ''; $to = Try-Inside $d $p
        if (-not $to) { [IO.File]::Delete($f); [IO.File]::WriteAllText($mark, '') } elseif ([IO.Path]::IsPathRooted($p)) { [IO.File]::WriteAllText($f, "gitdir: $to`n") }
        continue
      }
      if (-not [IO.File]::Exists("$d/HEAD")) { continue }
      if ($n -cin 'gitdir', 'commondir') {
        $p = ([IO.File]::ReadAllText($f) -split '\r?\n')[0]; $to = Try-Inside $d $p
        if (-not $to) { if (-not [IO.File]::Exists($mark)) { [IO.File]::WriteAllText($mark, 'worktree') }; if ($d -eq "$copy/.git") { [IO.File]::Delete($f) } else { Try-Drop $d } } elseif ([IO.Path]::IsPathRooted($p)) { [IO.File]::WriteAllText($f, "$to`n") }
        continue
      }
      $t = [IO.File]::ReadAllText($f); if ($t -notmatch '(?i)worktree|include' -and -not (Try-Real $t)) { continue }
      foreach ($k in ((Try-Git config --file $f --list --name-only).Split([char]10) | Select-Object -Unique)) {
        if ($k -ceq 'core.worktree') { if ($d -ne "$copy/.git") { $to = Try-Inside $d (Try-Git config --file $f core.worktree); if ($to) { [void](Try-Git config --file $f --replace-all core.worktree $to); continue } } } elseif ($k -cnotmatch '^include(if)?\.' -and ($k -cmatch '^remote\.' -or -not (Try-Real (Try-Git config --file $f --get-all $k)))) { continue }
        [void](Try-Git config --file $f --unset-all $k); [IO.File]::WriteAllText($mark, '')
      }
      $k = Try-Git config --file $f --list --name-only      # git cannot read the file, or something would not go: the least that makes a repository
      if (-not $k -or $k -cmatch '(?m)^include') { [IO.File]::WriteAllText($f, "[core]`n`trepositoryformatversion = 0`n`tbare = false`n"); [IO.File]::WriteAllText($mark, '') }
    }
  }
}
