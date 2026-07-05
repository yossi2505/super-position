---
name: linkedin-job-scout
description: "Use when: searching LinkedIn for relevant jobs using a company list and role criteria, scoring/filtering positions by interest, and writing qualified jobs to a review file. Drives LinkedIn through a dedicated, persistent agent-browser Chrome profile (no need to quit the user's normal Chrome)."
allowed-tools: Bash(agent-browser:*), Read, Write, Edit, Glob
---

# LinkedIn Job Scout

Search LinkedIn for jobs worth the user's attention across two vectors, score every
position with judgment, log them all, and surface only the ones that clear the threshold.

You (the agent) do the searching and the scoring. `agent-browser` is only the hands that
drive the browser — the judgment about whether a job is interesting is yours, applied per
the rubric below. Do **not** reduce scoring to keyword substring matching: a "Security
Software Engineer" contains both a wanted word and an excluded word, and only judgment
tells them apart.

## Data files (all paths relative to the project root, `<the repo root, i.e. the folder that contains this .claude directory>`)

| File | Who owns it | Purpose |
|------|-------------|---------|
| `job-search/role-keywords.md` | **User** | The keywords for the role-based vector, one per line. Read it each run. |
| `job-search/companies.md` | **User** | The curated company list for the company-based vector. Read it each run. |
| `job-search/criteria.md` | **User** | The profile, fit classes, personal filters, threshold (evaluation logic). Read it each run. |
| `job-search/results/scored-jobs.jsonl` | This skill (append) | One JSON line per job evaluated — the full debug/monitor log (source of truth). |
| `job-search/results/shortlist.md` | This skill (append) | Detailed review file: a section per job at/above threshold, with reasons. |
| `job-search/results/all-positions.md` | `build-views.py` (regenerated) | Browsable table of **every** position found, highest score first. |
| `job-search/results/this-week.md` | `build-views.py` (regenerated) | Table of positions found in the **last 7 days** — the quick briefing list. |
| `job-search/results/run-history.md` | `build-views.py` (append) | Per-run health log: keywords/companies reviewed vs configured, counts, status. |

## The dedicated browser profile

This skill uses its **own** persistent Chrome profile so it never collides with the user's
everyday Chrome (Chrome locks a profile to one process; sharing the real one would force a quit
on every run). The profile lives at:

```
~/.linkedin-scout-profile
```

It persists the LinkedIn login across runs. The user's normal Chrome can stay open the whole time.

## Preconditions (check before launching the browser)

1. **First-time login (once).** If `~/.linkedin-scout-profile` doesn't exist yet, or LinkedIn shows
   a logged-out page, the user must log in once in this dedicated profile. Launch it headed and
   hand control to the user:
   ```bash
   agent-browser --profile ~/.linkedin-scout-profile --headed open "https://www.linkedin.com/login"
   ```
   Ask the user to complete login (incl. any 2FA) in the window, confirm when done, then continue.
   The login is saved in the profile for all future runs — don't repeat unless it expires.
2. Make sure `job-search/companies.md` and `job-search/criteria.md` exist and have content.
   If `companies.md` is still empty/placeholder, tell the user to fill it first (the
   company-based vector needs it). The role-based vector can still run without it.

## Procedure

### 1. Load context
- Read `job-search/criteria.md` → the profile, fit classes, personal filters, `threshold`.
- Read `job-search/role-keywords.md` → the role-search keywords (ignore blank lines and `#` comments).
- Read `job-search/companies.md` → the company list (ignore blank lines and `#` comments).
- Read the tail of `job-search/results/scored-jobs.jsonl` (if it exists) → collect already-seen
  job URLs so you can skip duplicates this run.

### 2. Open LinkedIn through the dedicated profile
```bash
agent-browser --profile ~/.linkedin-scout-profile open "https://www.linkedin.com/jobs/"
agent-browser snapshot -i
```
`agent-browser` runs a persistent daemon, so `--profile` only takes effect on the **first**
`open` of the run — it starts the daemon bound to that profile, and every later command
(`snapshot`, `open`, `click`, `close`, ...) automatically reuses that same session. Passing
`--profile` again just prints a harmless "ignored: daemon already running" warning, so omit it
after the first open. If a prior session is still up, run `agent-browser close` first so the
profile binds cleanly.

If the snapshot shows a logged-out / login page, STOP and run the first-time login step from
**Preconditions** (headed, user logs in), then continue. Don't try to log in yourself.

### 3. Role-based vector (runs regardless of company)
For each keyword in `job-search/role-keywords.md`, search LinkedIn jobs and collect **every**
result card across all pages. Use this URL (URL-encode the keyword):
```bash
# (profile already bound by the step-2 open; no --profile needed here)
# f_TPR=r604800  → last 7 days only (newest postings, skip stale jobs)
# sortBy=DD      → sort by date, newest first
# start=<N>      → pagination offset; LinkedIn returns 25 results per page
agent-browser open "https://www.linkedin.com/jobs/search/?keywords=<ENCODED>&f_TPR=r604800&sortBy=DD&start=0"
agent-browser snapshot -i -u   # -u includes the href on each job link
```

**Recency + sort:** always include `sortBy=DD` (newest first) and an `f_TPR` window. The window
depends on which section of `role-keywords.md` the keyword came from:
- **"Keywords (default window — last 7 days)"** → `f_TPR=r604800` (7 days).
- **"Broad keywords (last 24 hours only …)"** → `f_TPR=r86400` (1 day). These keywords (e.g.
  `product`, `security`) are high-volume and noisy, so the tighter window keeps the signal up.

(Other windows if the user changes them: `r259200` = 3 days, `r2592000` = 30 days.)

**Don't miss jobs to pagination — page through the whole result set:**
1. Read the result count from the snapshot (LinkedIn shows "N results") to know how many to expect.
2. Within a page, the list lazy-loads: `agent-browser scroll down 1000`, re-snapshot, repeat until
   no new cards appear (the page holds up to ~25).
3. Then advance: re-open the same URL with `start=25`, then `start=50`, `start=75`, … incrementing
   by 25, scrolling+snapshotting each page, **until a page returns zero job cards** (or you reach
   the result count from step 1). Do not stop at the first page.
4. Collect title, company, location, and the stable job URL (`/jobs/view/<id>/`) for every card,
   de-duplicating by URL against this run and against `scored-jobs.jsonl`.

Then **read each new job's description** before scoring — skip the description read only for jobs
that are obviously EXCLUDED from the title alone (e.g. "Senior Frontend Engineer"). Fit depends on
the nature of the work, not the title, so don't classify research/product/security/analyst titles
without reading.

**Read the description via the guest job-posting endpoint — NOT the logged-in `/jobs/view/<id>/`
page.** As of 2026 the standalone `/jobs/view/<id>/` page renders a description-less stub (just the
top card + a Premium upsell), and the search detail-pane does not reliably populate under browser
automation. The reliable source is LinkedIn's public guest endpoint, whose full description text
lives in `.show-more-less-html__markup`:
```bash
agent-browser open "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/<id>"
agent-browser wait --fn "document.querySelector('.show-more-less-html__markup') || document.body.innerText.length > 300"
# then read title / company / location / description in one eval:
agent-browser eval '(() => {
  const q = s => (document.querySelector(s)||{}).innerText || "";
  const title = q(".top-card-layout__title") || (document.querySelector("h1")||{}).innerText || "";
  const comp  = q(".topcard__org-name-link") || (document.querySelector("a[href*=\"/company/\"]")||{}).innerText || "";
  const loc   = q(".topcard__flavor--bullet");
  const desc  = q(".show-more-less-html__markup") || q(".description__text");
  return JSON.stringify({title:title.trim(), company:comp.trim(), location:loc.trim(),
                         description:desc.replace(/\s+/g," ").trim().slice(0,1400)});
})()'
```
This endpoint needs no login and returns the full "About the job" text, the employer, and the
location — everything you need to classify and verify the exact company.

### 4. Company-based vector (needs `companies.md`)
For each company on the list, find that company's current openings. Most reliable path:
1. `agent-browser open "https://www.linkedin.com/jobs/search/?keywords=<COMPANY NAME>&sortBy=DD&start=0"`
2. `agent-browser snapshot -i` and use the on-page **Company** filter typeahead to pin results to
   the exact company (search keyword alone returns near-name noise — verify each card's company
   matches before scoring).

Alternatively navigate the company's page → Jobs tab if you can resolve its slug.

**Verify the exact employer.** A keyword search for a short/common company name (e.g. `Spirit`,
`Ocean`, `Bold`, `Echo`, `Opti`) returns mostly unrelated companies — LinkedIn pads with generic
recent jobs. Verify each candidate's employer via the guest endpoint's `company` field (the eval in
step 3); keep only jobs whose employer actually matches the listed company. If none match, that
company simply has no surfaced openings this run — record that, don't invent matches.

**Recency:** unlike the role vector, do **not** apply the 7-day `f_TPR` filter here by default —
the company list is curated, so the user wants to see *all* currently-open roles at these
companies, not just last week's. Still use `sortBy=DD` (newest first) and **page through every
result** with the same `start=0,25,50,…` loop and lazy-scroll as step 3 — don't stop at page one.
Capture the same fields as the role vector and de-duplicate by URL.

### 5. Score every job (the rubric)
Score on **0–100**. Skip a job only if its URL is already in `scored-jobs.jsonl` from a prior run.

**Titles lie — read the description before classifying.** The user's fit isn't a title bucket; it's
the *nature of the work*. Two jobs both titled "Security Researcher" can be opposite fits: one is
customer/product-facing and influences a roadmap (great fit); the other is full-time reverse
engineering (low interest). Open the job and read "About the job" before assigning a class. The full
profile is in `criteria.md` → **"Who I am / what I'm looking for"**; read it each run.

**a. Classify by fit (from the description), per the classes in `criteria.md`:**
- `INTERSECTION` — technical/cyber credibility **combined with** people / customers / products /
  strategy / communication / creativity / cross-functional collaboration / influence. The bullseye.
- `TECH-BUSINESS` — product / strategy / analyst / AI with a technical flavor but lighter cyber, OR
  a cyber role with *some* collaboration but mostly solo technical work.
- `DEEP-TECH` — primarily deep technical research, exploit dev, vulnerability discovery, reverse
  engineering, malware analysis, low-level/detection engineering. Cyber, but **low interest**.
- `EXCLUDED` — pure software development (frontend/backend/fullstack/mobile/SRE/DevOps/platform),
  marketing/growth/content, HR/recruiting/people-ops/talent.

**b. Base score by class:** INTERSECTION = 80, TECH-BUSINESS = 60, DEEP-TECH = 30, EXCLUDED = 10.

**c. Company modifier:**
- **On the list** → the user wants to *see any role that isn't clearly EXCLUDED*, and decide for
  themselves — even a DEEP-TECH role. Apply an on-list floor so non-excluded roles surface:
  - INTERSECTION → ~92
  - TECH-BUSINESS → ~78
  - DEEP-TECH → ~70 (just surfaces; flag in the reason that it's deep-technical / lower interest)
  - EXCLUDED **with** a real intersection angle (e.g. a "dev" role that's actually product-facing) →
    re-classify INTERSECTION/TECH-BUSINESS and score accordingly
  - EXCLUDED pure (clear dev / marketing / HR) → ~30 (logged, does NOT surface)
- **Not on the list** → no company bonus, *and require a clear fit*: keep base scores
  (INTERSECTION 80 / TECH-BUSINESS 60 / DEEP-TECH 30 / EXCLUDED 10). Don't push a TECH-BUSINESS role
  over threshold without an explicit intersection signal (product/customer/strategy/communication)
  in the description. Off-list DEEP-TECH stays ~30 and does not surface.

**d. Personal-fit modifiers** from `criteria.md` (location, remote, seniority, anything else the
user lists): each may adjust the score by roughly −10..+10. Apply gently. In particular, nudge a
score **up** when the description explicitly calls for communication, stakeholder work, customer
contact, or product influence, and **down** when it stresses long-term low-level individual work.

**e. Clamp to 0–100.** Record a one-sentence `reason` explaining the score.

### 6. Write results
For **every** evaluated job (including excluded/low-score ones — the user wants the full picture
for monitoring), append one line to `job-search/results/scored-jobs.jsonl`:
```json
{"ts":"<ISO8601>","vector":"role|company","query":"<query or company>","title":"...","company":"...","on_list":true,"location":"...","url":"...","fit_class":"INTERSECTION|TECH-BUSINESS|DEEP-TECH|EXCLUDED","score":82,"above_threshold":true,"reason":"..."}
```
For jobs whose score **≥ threshold**, also append a section to `job-search/results/shortlist.md`
(create with a header if missing):
```markdown
## <Title> — <Company>  ·  score <NN>
- **Vector:** role-based · query "cybersecurity"   (or company-based)
- **Location:** <location>   ·   **On company list:** yes/no
- **Link:** <url>
- **Why:** <one-line reason>
- **Found:** <YYYY-MM-DD>
```
Use the real current timestamp (`date '+%Y-%m-%dT%H:%M:%S'` for `ts`, `date +%F` for the date).

**Track coverage as you go** so step 7 can report it honestly: how many keywords you actually
searched (vs the number configured in `role-keywords.md`), how many companies you searched (vs the
number in `companies.md`), and the total positions you reviewed this run. If a step fails (login
expired, a search errored, you stopped early), remember that — the run status is `partial` or
`failed`, not `completed`.

### 7. Close, rebuild views, and write the health log
```bash
agent-browser close
```
Then regenerate the readable views and append the run-history entry in one call — pass the real
coverage numbers you tracked:
```bash
python3 job-search/build-views.py --status completed \
  --keywords-searched <N> --keywords-total <total in role-keywords.md> \
  --companies-searched <N> --companies-total <total in companies.md> \
  --reviewed <positions reviewed this run> \
  --notes "<anything notable, e.g. login ok, throttled, keyword X returned 0>"
```
This rebuilds `all-positions.md` + `this-week.md` from the log and appends one entry to
`run-history.md`. Use `--status partial` if you didn't cover everything, or `--status failed` if
the run broke (e.g. logged out) — say so in `--notes` so the user can see what happened.

Finally, tell the user: how many positions were reviewed, how many cleared the threshold, and point
them at `this-week.md` (quick briefing), `all-positions.md` (full catalog), `shortlist.md` (detailed
crossers), and `run-history.md` (was the run healthy / complete).

## Tuning
- **Threshold**, **role categories**, **exclusions**, **role queries**, and **personal filters**
  all live in `job-search/criteria.md` — the user edits that, not this file.
- Default threshold is 70: off-list, INTERSECTION roles clear it and DEEP-TECH/EXCLUDED don't;
  on-list, anything not clearly EXCLUDED surfaces (DEEP-TECH lands right at the line, flagged).

## Troubleshooting
- Login page instead of jobs → the dedicated-profile login expired; re-run the first-time login
  step (headed) so the user logs in again. The normal Chrome does NOT need to be quit.
- `Failed to connect` → run `agent-browser doctor`; a stale daemon is the usual cause.
- LinkedIn throttling / "you've viewed too many" → slow down, add `agent-browser wait 1500`
  between card opens, or run fewer queries per session.
- Stale `@eN` refs → re-snapshot after every navigation or click (refs reset each snapshot).
