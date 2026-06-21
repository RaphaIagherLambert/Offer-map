import subprocess
import os

os.chdir(r"C:\Users\thais\Projects\offer-map")

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return r.stdout + r.stderr

print("=== Files in last commit ===")
print(run("git ls-tree -r --name-only HEAD"))

print("\n=== render.yaml in commit? ===")
files = run("git ls-tree -r --name-only HEAD")
print("YES" if "render.yaml" in files else "NO - NOT COMMITTED")

print("\n=== git status ===")
print(run("git status -sb"))

print("\n=== fetch + compare ===")
print(run("git fetch origin 2>&1"))
print(run("git log --oneline HEAD...origin/main 2>&1"))

print("\n=== conflict folders ===")
for p in [".git/rebase-merge", ".git/MERGE_HEAD", ".git/CHERRY_PICK_HEAD"]:
    print(f"{p}: {'EXISTS' if os.path.exists(p) else 'no'}")

with open("git-diagnostic.txt", "w", encoding="utf-8") as f:
    f.write(run("git ls-tree -r --name-only HEAD"))
print("\nWrote git-diagnostic.txt")
