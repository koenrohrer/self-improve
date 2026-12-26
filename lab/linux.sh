T=$(mktemp -d); mkdir -p "$T/copy" "$T/home" "$T/tmp"; U=$(id -u); ls -la /run/user/$U 2>&1 | head; find /run /tmp -type s 2>/dev/null | head -40
cat > "$T/copy/hit.py" <<'P'
import socket,sys,os,glob
s=socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); s.send(b"x"); print("reached")
P
python3 - <<'P' &
import socket,os,time
p="/run/user/%d/lab.sock"%os.getuid(); 
try: os.unlink(p)
except OSError: pass
s=socket.socket(socket.AF_UNIX); s.bind(p); s.listen(5); s.settimeout(40); n=0
try:
    while True: c,_=s.accept(); n+=1; open("/tmp/lab-hits","a").write("hit\n")
except Exception: pass
P
sleep 1
B="bwrap --ro-bind / / --dev /dev --proc /proc --bind $T/copy $T/copy --bind $T/home $T/home --bind $T/tmp $T/tmp --unshare-net --die-with-parent"
hide() { find /run /tmp -type s 2>/dev/null | sort -u | while IFS= read -r s; do printf '%s\n' "--ro-bind" /dev/null "$s"; done; }
mapfile -t M < <(hide)
X=($B "${M[@]}"); s0=$(date +%s%N); hide > /dev/null; echo "looking took $(( ($(date +%s%N)-s0)/1000000 )) ms for ${#M[@]} words"
for n in base hidden; do echo "== $n"; X=($B); [ $n = base ] || X+=("${M[@]}"); "${X[@]}" true; echo "starts $?"
  for c in "python3 $T/copy/hit.py /run/user/$U/lab.sock" "busctl --user list" "systemctl --user set-environment LAB$n=x" "python3 $T/copy/hit.py /run/docker.sock" "docker ps" "dbus-send --system --print-reply --dest=org.freedesktop.DBus / org.freedesktop.DBus.ListNames" "gsettings set org.gnome.desktop.interface clock-format 12h" "git --version" "python3 -c 'import getpass;print(getpass.getuser())'" "node -v" "git init -q x && cd x && git commit -q --allow-empty -m x && git log --oneline" "python3 -m venv v" "make --version" "npm --version" "gcc --version" "java -version" "id" "sudo -n true" "php -v"; do env -i PATH="$PATH" HOME="$T/home" "${X[@]}" bash -c "$c" > "$T/o" 2>&1; echo "rc=$? $c | $(head -c 130 "$T/o" | tr '\n' ' ')"; done; systemctl --user show-environment 2>/dev/null | grep LAB; done; cat /tmp/lab-hits | wc -l
