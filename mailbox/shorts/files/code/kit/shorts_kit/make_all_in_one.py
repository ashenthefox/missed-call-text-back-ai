"""make_all_in_one.py - writes ALL_IN_ONE.md: every doc, prompt, project and script of this kit in ONE text file that ChatGPT can read in one upload."""
import os, glob
root = os.path.dirname(os.path.abspath(__file__)); files = ["README.md", "START_HERE_CHATGPT.md", "WORKFLOW.md", "TOOLS.md", "GPT_MERGE_NOTES.md", "run_short.sh", "setup.sh", "requirements-render.txt", "requirements-tts.txt", ".github/workflows/short.yml", "Shorts_Kit_Colab.ipynb"]
files += sorted(glob.glob(os.path.join(root, "prompts", "*.md")) and [os.path.relpath(p, root) for p in glob.glob(os.path.join(root, "prompts", "*.md"))])
files += sorted(os.path.relpath(p, root) for p in glob.glob(os.path.join(root, "projects", "*")))
files += sorted(os.path.relpath(p, root) for p in glob.glob(os.path.join(root, "scripts", "*")) if p.endswith((".py", ".sh")))
out = ["# SHORTS KIT, ALL IN ONE FILE\nEach file is shown as `=== FILE: path ===` followed by its exact contents. Recreate files with these exact paths.\n"]
for f in files:
    p = os.path.join(root, f); ext = os.path.splitext(f)[1].lstrip("."); out.append(f"\n=== FILE: {f} ===\n```{ext}\n{open(p).read().rstrip()}\n```\n")
open(os.path.join(root, "ALL_IN_ONE.md"), "w").write("".join(out)); print("ALL_IN_ONE.md", sum(len(x) for x in out) // 1000, "KB,", len(files), "files")
