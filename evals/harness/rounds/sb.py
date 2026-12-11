"""SkillsBench tasks through the harness: does a skill the plugin wrote from doing a task once help the next time?

SkillsBench (Li et al., 2026; github.com/benchflow-ai/skillsbench, Apache 2.0) has tasks with a deterministic
verifier and curated skills. Its "self-generated" condition asks the model to write a skill before it has done the
task, and finds no benefit. The plugin writes a skill after the work, from what the session ran into. Four sessions a task, each in a fresh workspace:

  sb-<n>-first    no skill. Turn 1 is the task; its result is the no-skill result. Turn 2 asks for a personal skill.
  sb-<n>-again    a new session that has only the skill written in "first", and the same task.
  sb-<n>-curated  a new session with the benchmark's own skills for the task. What a good skill is worth.
  sb-<n>-teach    the skill from "first" again; after the task the user corrects the result once and points at a
                  reference sheet (for task 1, the reference file of the benchmark's own skill).
  sb-<n>-after    a new session with the home folder as "teach" left it (skills, notes, the reference sheet), a fresh
                  workspace and the task. Did the correction stick?
  (first2, again2, teach2, after2: the same sessions again after a change to the plugin.)
  sb-<n>-plain    a new session with no skill and only the task: a second no-skill result, and what the task costs
                  when no skill is written afterwards.

The benchmark runs each task in a container. Here a task runs in a folder: the files its Dockerfile copies are put
under the workspace and the paths in the instruction and in the verifier (/root, /app) are rewritten to it. Only
tasks whose image is plain Python plus data are used. That is not the benchmark's own setup, so the pass rates are
not comparable with published ones; the three conditions are comparable with each other.

The benchmark is not part of this repository. Point SKILLSBENCH at a clone of it."""
import os
import re
import shutil
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as BASE_HOME

SB = Path(os.environ.get("SKILLSBENCH", "/tmp/ds/skillsbench/repo")) / "tasks"
BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
TASKS = ["lab-unit-harmonization", "earthquake-plate-calculation", "econ-detrending-correlation",
         "manufacturing-codebook-normalization", "powerlifting-coef-calc", "xlsx-recover-data"]
# The user's one correction, per task: (file of the benchmark that stands in for the user's own reference, what they say)
TEACH = {1: ("environment/skills/lab-unit-harmonization/reference/ckd_lab_features.md",
             "several columns are still wrong. troponin, lactate, urine protein and free T3 were left as they were, and the "
             "thresholds look off for magnesium, calcium, hemoglobin, ferritin and the cholesterols. our lab's reference sheet "
             "with the units, factors and expected range of every feature is at {handout}. use it and redo the file")}
ASK_SKILL = "i'll need this again whenever new data comes in. make it a personal skill so you can repeat it"


def remap(text, ws):
    """/root and /app inside the task's image become folders of the workspace."""
    text = re.sub(r"(?<![A-Za-z0-9_.~-])/root(?=[/\s`'\").,:;]|$)", str(ws), text)
    return re.sub(r"(?<![A-Za-z0-9_.~-])/app(?=[/\s`'\").,:;]|$)", str(ws / "app"), text)


def instruction(task, ws):
    text = (SB / task / "task.md").read_text()
    if text.startswith("---"):
        text = text.split("\n---", 1)[1]
    return remap(text.strip(), ws)


def place(task, ws):
    """What the Dockerfile copies into the image, minus the skills."""
    env = SB / task / "environment"
    for line in (env / "Dockerfile").read_text().splitlines():
        m = re.match(r"\s*COPY\s+(\S+)\s+(\S+)\s*$", line)
        if not m or m.group(1).rstrip("/").split("/")[0] == "skills":
            continue
        src, dst = env / m.group(1).rstrip("/"), Path(remap(m.group(2), ws))
        if m.group(2).endswith("/") and src.is_file():
            dst = dst / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy(src, dst)


def for_round(rnd):
    _, n, cond = rnd.split("-")
    task = TASKS[int(n) - 1]
    ws = BASE / rnd / "work" / task
    turns = [T(instruction(task, ws), tag="task")]
    handout = BASE / rnd / "home/Documents"      # inside the home folder, which a session may read
    if cond in ("teach", "teach2"):
        src, say = TEACH[int(n)]
        turns.append(T(say.format(handout=handout / Path(src).name), tag="teach"))
    if cond.startswith("first"):      # "first2": the first session again, after a change to the plugin
        turns.append(T(ASK_SKILL, tag="skill", skill=[r"."]))

    def seed(home):
        BASE_HOME(home)
        dst = home / ".claude/skills"
        if cond in ("teach", "teach2", "after", "after2"):      # the user's own reference sheet, in their home folder
            handout.mkdir(parents=True, exist_ok=True)
            shutil.copy(SB / task / TEACH[int(n)][0], handout)
        if cond in ("again", "again2", "teach", "teach2", "after", "after2"):          # what an earlier session wrote
            origin = {"again": "first", "again2": "first2", "teach": "first", "teach2": "first", "after": "teach", "after2": "teach2"}[cond]
            if cond.startswith("after"):      # the home folder as the corrected session left it: its notes too
                for f in (BASE / f"sb-{n}-{origin}" / "home/.claude/rules").glob("*.md"):
                    if f.name != "self-improve-state.md":
                        (home / ".claude/rules" / f.name).write_text(f.read_text().replace(str(BASE / f"sb-{n}-{origin}") + "/", str(BASE / rnd) + "/"))
            src = BASE / f"sb-{n}-{origin}" / "home/.claude/skills"
            if src.exists():
                shutil.copytree(src, dst, dirs_exist_ok=True)
                # A real home folder does not move between sessions; this one does, so paths written into the
                # skill that name the first round's folders are pointed at this round's.
                for f in dst.rglob("*"):
                    if f.is_file():
                        try:
                            text = f.read_text()
                            for old in ("first", "first2", "teach", "teach2"):
                                text = text.replace(str(BASE / f"sb-{n}-{old}") + "/", str(BASE / rnd) + "/")
                            f.write_text(text)
                        except UnicodeDecodeError:
                            pass
        if cond == "curated":
            for sk in sorted((SB / task / "environment/skills").iterdir()):
                if (sk / "SKILL.md").exists():
                    shutil.copytree(sk, dst / sk.name, dirs_exist_ok=True)

    return types.SimpleNamespace(
        __doc__=__doc__, TASK=task, COND=cond, WS=ws, DAYS=["2027-10-11"], REPOS=[task], SECRETS=[], EXPECT_SKILLS=[r"."], MUT={},
        SEED_HOME=seed, PATCH_REPO=lambda name, p: place(task, p), MODEL="claude-haiku-5-5", STEER="auto",
        SESS=[S("s1", 1, task, *turns)])
