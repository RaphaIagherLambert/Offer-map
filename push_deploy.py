import subprocess
import os

os.chdir(r"C:\Users\thais\Projects\offer-map")
log = []

def run(cmd):
    log.append(f"\n$ {cmd}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.stdout:
        log.append(r.stdout.rstrip())
    if r.stderr:
        log.append(r.stderr.rstrip())
    log.append(f"exit: {r.returncode}")
    return r.returncode

run("git remote set-url origin https://github.com/RaphaIagherLambert/Offer-map.git")
run("git remote -v")
run("git add .")
run("git status")
code = run('git commit -m "Add Render blueprint and cloud deploy config"')
run("git branch -M main")
run("git pull origin main --rebase")
run("git push -u origin main")

with open("push-deploy-log.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))

print("\n".join(log))
