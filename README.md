# super-position — your personal AI job scout 🛰️

An AI agent that searches LinkedIn for you, **reads every job description**, scores each role
against *your own* profile, and surfaces only the ones worth your time. It runs on
[Claude Code](https://claude.com/claude-code) and drives a real browser, so it sees the same jobs
you would — but it never gets bored, and it logs everything.

It searches two ways every run:

- **By role** — the keywords you'd type into LinkedIn (e.g. `product manager`, `data analyst`).
- **By company** — a curated list of companies you'd love to work at.

Every job gets a **0–100 fit score** and a one-line reason. Anything at or above your threshold
lands in a tidy shortlist; everything else is still logged so nothing is silently dropped.

> You describe *who you are and what you want* once, in plain English. The scout does the rest.

---

## 🚀 Quick Start (zero → running in ~10 minutes)

Same steps on **Mac** and **Windows** — only the last command differs. Run each line in a terminal
(Mac: *Terminal*; Windows: *PowerShell*).

**1. Install the three tools** (one time):
```
# Node.js: download the LTS installer from https://nodejs.org and run it, then:
npm install -g @anthropic-ai/claude-code    # the AI that runs the scout
npm install -g agent-browser                # the tool that drives the browser
claude                                       # run once and sign in with your Claude account
```

**2. Get this repo:**
```
git clone https://github.com/yossi2505/super-position.git
cd super-position
```

**3. Log in to LinkedIn once** (opens a browser — sign in by hand, then close it):
```
agent-browser --profile ~/.linkedin-scout-profile --headed open "https://www.linkedin.com/login"
```

**4. Make it yours** — open the `job-search/` folder and edit these three files. Each one currently
holds a fictional *example* ("Jordan", a data analyst) so you can see the shape — **replace the
example content with your own:**
| File | What to put there |
|------|-------------------|
| `job-search/criteria.md` | Who you are, what you want, what to avoid, your score threshold. **Most important.** |
| `job-search/role-keywords.md` | The searches to run — the phrases you'd type into LinkedIn. |
| `job-search/companies.md` | Companies you'd love to work at, one per line. |

**5. Run it:**
```
./run-scout.sh          # Mac / Linux
.\run-scout.ps1         # Windows (PowerShell)
```

**6. Read your results:** open **`job-search/results/this-week.md`**. That's it. ✅

**Run it automatically every day (optional):**
- **Mac:** `crontab -e`, then add — `0 9 * * * /full/path/to/super-position/run-scout.sh`
- **Windows:** *Task Scheduler → Create Basic Task → Daily →* start `powershell.exe` with argument
  `-File "C:\full\path\to\super-position\run-scout.ps1"`.

*(Scroll down for the same steps with more detail, and troubleshooting.)*

---

## What you get after a run

All under `job-search/results/` (these stay on your machine — they're never uploaded):

| File | What it is |
|------|------------|
| `this-week.md` | **Start here.** The last 7 days of finds, best first. Your quick briefing. |
| `shortlist.md` | Detailed write-up of every role that cleared your threshold, with reasons. |
| `all-positions.md` | The full catalog of everything ever found, highest score first. |
| `scored-jobs.jsonl` | The raw machine log (one line per job) — the source of truth. |
| `run-history.md` | A health log: how much each run covered and whether it finished. |

---

## Setup (about 10 minutes, one time)

You need three things installed: **Node.js**, **Claude Code**, and the **agent-browser** tool.
The steps are the same on Mac and Windows — only the shell differs.

### 1. Install Node.js
Download the LTS installer from <https://nodejs.org> and run it. Verify in a terminal:
```
node --version
```

### 2. Install Claude Code
Follow <https://docs.claude.com/en/docs/claude-code/overview>. In short:
```
npm install -g @anthropic-ai/claude-code
```
Then run `claude` once and sign in (you'll need a Claude account).

### 3. Get this project
Clone it (or click **Code → Download ZIP** on GitHub and unzip):
```
git clone https://github.com/yossi2505/super-position.git
cd super-position
```

### 4. Install the browser tool
```
npm install -g agent-browser
```

### 5. Log in to LinkedIn once (in the scout's own browser profile)
The scout uses a **dedicated** Chrome profile so it never disturbs your normal browser. Open it
headed and log in by hand — this is saved for all future runs:
```
agent-browser --profile ~/.linkedin-scout-profile --headed open "https://www.linkedin.com/login"
```
Complete the login (and any 2FA) in the window that opens, then close it. Done — you won't need to
repeat this unless the session expires.

> **Windows note:** `~` means your home folder (e.g. `C:\Users\you`). PowerShell understands `~`
> in this command; if you use the old Command Prompt, replace `~` with `%USERPROFILE%`.

---

## Make it yours (the important part)

Edit these three files to describe your search. Each has inline instructions and examples:

- **`job-search/criteria.md`** — who you are, what you want, what to avoid, and your score
  threshold. This is the brain of the whole thing; spend a few minutes here.
- **`job-search/role-keywords.md`** — the searches to run, one per line.
- **`job-search/companies.md`** — companies you'd love to work at, one per line.

You can re-edit these any time; the scout re-reads them every run.

---

## Run it

**Mac / Linux:**
```bash
./run-scout.sh
```

**Windows (PowerShell):**
```powershell
.\run-scout.ps1
```

That's it. The agent will search, read descriptions, score, and write your results. When it
finishes, open **`job-search/results/this-week.md`**.

> Prefer to watch it work? Just run `claude` in this folder and type:
> *"run the linkedin-job-scout skill"* — you'll see every step live and can chat with it.

---

## Running it automatically (optional)

- **Mac:** schedule `run-scout.sh` with a [launchd](https://www.launchd.info/) agent, or add a
  `cron` entry (`crontab -e`).
- **Windows:** open **Task Scheduler → Create Basic Task**, trigger *Daily*, action *Start a
  program*: `powershell.exe` with arguments `-File "C:\path\to\super-position\run-scout.ps1"`.

---

## Troubleshooting

- **It says I'm logged out / shows a login page.** Re-run step 5 (the LinkedIn session expired).
- **`agent-browser: command not found`.** Re-run `npm install -g agent-browser`, and make sure npm's
  global bin folder is on your PATH.
- **`claude: command not found`.** Re-run `npm install -g @anthropic-ai/claude-code`.
- **PowerShell won't run the script.** Run once:
  `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`.
- **LinkedIn throttles / shows "you've viewed too many".** Run less often, or fewer keywords per run.

---

## How it works (under the hood)

The logic lives in a **Claude Code skill** at
[`.claude/skills/linkedin-job-scout/SKILL.md`](.claude/skills/linkedin-job-scout/SKILL.md) — a plain
Markdown file the agent reads and follows. The runner scripts just launch Claude Code headlessly
and point it at that skill. `job-search/build-views.py` turns the raw log into the readable
Markdown views. There's no server, no database, and nothing leaves your machine except the
LinkedIn searches themselves.

## Privacy

Your profile, your searches, and your results all stay local — the results folder is in
`.gitignore` and is never committed. This repository ships only the *tool* and a fictional example
config; fill in your own and it stays on your machine.

---

MIT licensed. Built to run on [Claude Code](https://claude.com/claude-code).
