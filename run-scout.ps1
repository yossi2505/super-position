# LinkedIn Job Scout - one-shot runner for Windows (PowerShell).
# Runs Claude Code headless from this repo, executes the linkedin-job-scout skill,
# and writes results into job-search\results\. Read shortlist.md / this-week.md afterward.
#
# Usage (from PowerShell):  .\run-scout.ps1
# If you get an execution-policy error, run once:
#   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
# Prereqs (see README): Claude Code CLI on PATH, `agent-browser` installed, one-time LinkedIn login.

$ErrorActionPreference = "Stop"

# Resolve the repo root as the folder this script lives in (no hardcoded paths).
$Project = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $Project

$ResultsDir = Join-Path $Project "job-search\results"
New-Item -ItemType Directory -Force -Path $ResultsDir | Out-Null
$Log = Join-Path $ResultsDir ("run-{0}.log" -f (Get-Date -Format "yyyy-MM-dd"))

$Prompt = 'Invoke the project skill linkedin-job-scout and follow its SKILL.md exactly. Read job-search/role-keywords.md, job-search/companies.md, and job-search/criteria.md, plus the tail of job-search/results/scored-jobs.jsonl for de-duplication. Drive LinkedIn via the dedicated agent-browser profile (agent-browser --profile ~/.linkedin-scout-profile, passing --profile only on the first open). If the first snapshot shows a logged-out or login page, STOP and write a clear note that the dedicated profile needs a one-time re-login (do not attempt to log in), then end. Run the role vector for every keyword and the company vector for every company, paging through all results and reading each new job description via the guest job-posting endpoint as described in the skill. Score 0-100 per the rubric, append every evaluated job to job-search/results/scored-jobs.jsonl and every job at or above threshold to job-search/results/shortlist.md using the real current date and time, then rebuild the views with job-search/build-views.py. Close the browser and print a summary of jobs evaluated, jobs that cleared the threshold, and whether a re-login is needed.'

"==================== run start $(Get-Date) ====================" | Tee-Object -FilePath $Log -Append
claude -p $Prompt --dangerously-skip-permissions 2>&1 | Tee-Object -FilePath $Log -Append
"==================== run end   $(Get-Date) ====================" | Tee-Object -FilePath $Log -Append

Write-Host ""
Write-Host "Done. See job-search\results\this-week.md (briefing) and shortlist.md (detailed)."
