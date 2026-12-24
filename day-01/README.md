# Day 1: What you built

What I built: ...

What it printed: ...

What I learned: ...

![output](output_day1.png)

> How: open Day 1 in your ByteClass classroom and do its 5 steps, all in the browser. Fill the 3 lines above. Upload your screenshot as output_day1.png (that exact name) so the picture line shows it.

---
<details><summary>Only if you use a laptop with Git (not needed in the browser)</summary>

## Learn
- Releases
- Tests
- Features

## Steps
1. Open your repo folder. Laptop: open Git Bash (Windows) or Terminal (Mac / Linux) and run `cd cbc-internship-vlsi-design-l20` then `git pull`. Colab: in a cell run `!git clone https://github.com/<your-username>/cbc-internship-vlsi-design-l20.git` (first time only), then `%cd cbc-internship-vlsi-design-l20` and `!git pull`; in Colab put `!` before every command below.
2. Not done Day 0 yet? Do it first (open Day 0 above): your repo `cbc-internship-vlsi-design-l20` must be on GitHub before you start.
3. Make the folder: `mkdir -p tools day-01` (it is fine if it is already there).
4. Make the file `tools/demo.py`: in VS Code press File > New File, paste the part of the Script above from the line `# ===== tools/demo.py =====` down to the next `# =====` line, press Ctrl + S (Mac: Cmd + S) and save it as `tools/demo.py`. Colab: start a new cell with the line `%%writefile tools/demo.py`, paste the script under it and run the cell.
5. Make the file `day-01/inventory.py`: in VS Code press File > New File, paste the part of the Script above from the line `# ===== day-01/inventory.py =====` down to the next `# =====` line, press Ctrl + S (Mac: Cmd + S) and save it as `day-01/inventory.py`. Colab: start a new cell with the line `%%writefile day-01/inventory.py`, paste the script under it and run the cell.
6. Run it from the repo folder: `python day-01/inventory.py`. Colab: `!python day-01/inventory.py`.
7. Read what it prints. No red error? Good. Take a screenshot of the output (Windows: Win + Shift + S, Mac: Cmd + Shift + 4) and save it as `output_day1.png`.
8. Make your Level 20 repo from the starter link in ByteClass: it is your app as v3.3 (all Level 19 work in). Open it in Colab or VS Code (nothing to install).
9. Add tools/demo.py from today's task: your demo day and job helper.
10. Read project/MASTER.md: which number surprises you most?
11. Finish `day-01/README.md`: 3 short lines (what you built, what it printed, one thing you learned) plus your answers to the steps above. Save the screenshot in the same folder as `output_day1.png` and add the line `![output](output_day1.png)`.
12. Save it on GitHub: `git add .` then `git commit -m "Day 1: What you built"` then `git push`. (No Git on this computer? On your repo page press Add file > Upload files, drop the files into the right folder and press Commit changes.)
13. Open https://github.com/<your-username>/cbc-internship-vlsi-design-l20/tree/main/day-01 and check your files are there. Copy that address, paste it in the Day 1 box below and press Send. Day 2 opens at once.
14. Stuck? `ModuleNotFoundError` = run `pip install -r requirements.txt`. `python: command not found` = use `python3`. `No such file or directory` / `FileNotFoundError` = you are not in the repo folder: run `cd cbc-internship-vlsi-design-l20` first. Still stuck: ask in the class Q&A with a screenshot.

## Task
Count what you built in 19 levels: releases, tests, routes, tools, workflows.

## Run
```
python day-01/inventory.py
```

Put your work in this folder, push, and send the folder link in ByteClass.

</details>
