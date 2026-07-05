#!/usr/bin/env bash
# LinkedIn Job Scout — one-shot runner for macOS / Linux.
# Runs Claude Code headless from this repo, executes the linkedin-job-scout skill,
# and writes results into job-search/results/. Read shortlist.md / this-week.md afterward.
#
# Usage:  ./run-scout.sh
# Prereqs (see README): Claude Code CLI on PATH, `agent-browser` installed, one-time LinkedIn login.

set -euo pipefail

# Resolve the repo root as the folder this script lives in (no hardcoded paths).
PROJECT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT"

mkdir -p "$PROJECT/job-search/results"
LOG="$PROJECT/job-search/results/run-$(date +%F).log"

PROMPT='Invoke the project skill linkedin-job-scout and follow its SKILL.md exactly. Read job-search/role-keywords.md, job-search/companies.md, and job-search/criteria.md, plus the tail of job-search/results/scored-jobs.jsonl for de-duplication. Drive LinkedIn via the dedicated agent-browser profile (agent-browser --profile ~/.linkedin-scout-profile, passing --profile only on the first open). If the first snapshot shows a logged-out or login page, STOP and write a clear note that the dedicated profile needs a one-time re-login (do not attempt to log in), then end. Run the role vector for every keyword and the company vector for every company, paging through all results and reading each new job description via the guest job-posting endpoint as described in the skill. Score 0-100 per the rubric, append every evaluated job to job-search/results/scored-jobs.jsonl and every job at or above threshold to job-search/results/shortlist.md using the real current date and time, then rebuild the views with job-search/build-views.py. Close the browser and print a summary of jobs evaluated, jobs that cleared the threshold, and whether a re-login is needed.'

echo "==================== run start $(date) ====================" | tee -a "$LOG"
claude -p "$PROMPT" --dangerously-skip-permissions 2>&1 | tee -a "$LOG"
echo "==================== run end   $(date) ====================" | tee -a "$LOG"

echo
echo "Done. See job-search/results/this-week.md (briefing) and shortlist.md (detailed)."
