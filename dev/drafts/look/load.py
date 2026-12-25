import os,subprocess,sys
os.environ.update(LOADS="0 2",SEED="9"); print(os.cpu_count()); subprocess.run([sys.executable,"-I","dev/drafts/guard-limit/probe.py","plugin","plugin"])
