# which services of the system can a step reach from the sandbox? Everything here is a throwaway machine of GitHub
T=$(cd -P "$(mktemp -d)" && pwd); mkdir -p "$T/copy" "$T/home" "$T/tmp"
base="(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath \"$T/copy\") (subpath \"$T/home\") (subpath \"$T/tmp\") (subpath \"/dev\"))"
named='(deny appleevent-send)(deny lsopen)(deny mach-lookup (global-name "com.apple.cfprefsd.daemon") (global-name "com.apple.cfprefsd.agent") (global-name "com.apple.pasteboard.1") (global-name "com.apple.SecurityServer") (global-name "com.apple.securityd.xpc"))'
few='(deny appleevent-send)(deny lsopen)(deny mach-lookup)(allow mach-lookup (global-name "com.apple.system.opendirectoryd.libinfo") (global-name "com.apple.system.opendirectoryd.membership") (global-name "com.apple.system.logger") (global-name "com.apple.logd") (global-name "com.apple.system.notification_center") (global-name "com.apple.trustd.agent"))'
box() { ( cd "$T/copy" && env -i PATH="$PATH" HOME="$T/home" TMPDIR="$T/tmp" GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@e GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@e /usr/bin/sandbox-exec -p "$P" bash -c "$1" ) > "$T/o" 2>&1 < /dev/null & local p=$! i=0; while kill -0 $p 2>/dev/null && [ $i -lt 60 ]; do sleep .25; i=$((i+1)); done; if kill -0 $p 2>/dev/null; then kill $p; wait $p 2>/dev/null; RC=late; else wait $p; RC=$?; fi; }
printf 'int main(){return 0;}\n' > "$T/copy/a.c"
cat > "$T/copy/pb.swift" <<'S'
import AppKit
NSPasteboard.general.clearContents(); NSPasteboard.general.setString("fromswift", forType: .string)
S
swiftc -o "$T/pb" "$T/copy/pb.swift" 2>/dev/null; echo "swift program built: $?"
for n in base named few; do case $n in base) P="$base" ;; named) P="$base$named" ;; few) P="$base$few" ;; esac
  echo "=== $n"
  defaults delete org.example.lab 2>/dev/null; box 'defaults write org.example.lab k -string x'; echo "defaults write rc=$RC reached=$(defaults read org.example.lab k 2>/dev/null)"
  printf old | pbcopy; box 'printf new | pbcopy'; echo "pbcopy rc=$RC clipboard=$(pbpaste)"
  printf old | pbcopy; box "$T/pb"; echo "own program, clipboard rc=$RC clipboard=$(pbpaste)"
  launchctl unsetenv LABVAR; box 'launchctl setenv LABVAR x'; echo "launchctl setenv rc=$RC reached=$(launchctl getenv LABVAR)"
  security delete-generic-password -s lab325 >/dev/null 2>&1; box 'security add-generic-password -a u -s lab325 -w x'; echo "security rc=$RC reached=$(security find-generic-password -s lab325 >/dev/null 2>&1 && echo yes)"
  box 'osascript -e "set volume output volume 11"'; echo "osascript volume rc=$RC now=$(osascript -e 'output volume of (get volume settings)' 2>&1)"; osascript -e "set volume output volume 50" 2>/dev/null
  pkill -x TextEdit 2>/dev/null; sleep .3; box 'open -a TextEdit'; sleep 1; echo "open rc=$RC running=$(pgrep -x TextEdit >/dev/null && echo yes)"; pkill -x TextEdit 2>/dev/null
  n0=$(networksetup -getdnsservers Ethernet 2>&1 | head -1); box 'networksetup -setdnsservers Ethernet 9.9.9.9'; echo "networksetup rc=$RC before=$n0 now=$(networksetup -getdnsservers Ethernet 2>&1 | head -1)"; networksetup -setdnsservers Ethernet empty 2>/dev/null
  t0=$(tmutil isexcluded "$HOME/Documents" 2>&1); box "tmutil addexclusion '$HOME/Documents'"; echo "tmutil rc=$RC before=${t0%% *} now=$(tmutil isexcluded "$HOME/Documents" 2>&1 | cut -c1-14)"; tmutil removeexclusion "$HOME/Documents" 2>/dev/null
  box 'echo "touch /tmp/lab-at" | at now + 1 minute'; echo "at rc=$RC $(atq 2>/dev/null | wc -l)"; box 'shortcuts list'; echo "shortcuts rc=$RC $(head -c 80 "$T/o" | tr '\n' ' ')"
  echo "--- ordinary work"
  for c in 'git init -q . && git add a.c && git commit -qm one && git log --oneline' 'git tag t$RANDOM' 'python3 -c "import json,ssl,subprocess,getpass,os;print(getpass.getuser(),os.path.expanduser(\"~\"))"' 'python3 -m venv v$RANDOM' 'node -e "console.log(require(\"os\").userInfo().username)"' 'npm --version' 'cc a.c -o a && ./a' 'make --version' 'ruby -e "puts 1"' 'swift --version' 'perl -e "print 1"' 'java -version' 'id' 'date' 'sed -i "" s/0/0/ a.c' 'zip -q z.zip a.c' 'sqlite3 x.db "create table if not exists t(a)"' 'plutil -help' 'xcrun --find git' 'go version' 'cargo --version' 'php -v' 'dotnet --version'; do s=$(date +%s); box "$c"; [ "$RC" = 0 ] || echo "FAILED $RC: $c | $(tail -c 160 "$T/o" | tr '\n' ' ')"; e=$(( $(date +%s) - s )); [ $e -lt 4 ] || echo "slow $e s: $c"; done
  rm -rf "$T/copy/.git" "$T"/copy/v[0-9]* "$T/copy/x.db"
done
