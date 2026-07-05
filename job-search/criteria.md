# Search criteria

These are the conditions and requirements the scout evaluates jobs against. **Edit this file to
describe yourself** — the scout re-reads it every run. (The fixed scoring *procedure* lives in the
skill at `.claude/skills/linkedin-job-scout/SKILL.md` and you usually don't need to touch it.)

## Who I am / what I'm looking for (read this first — it drives everything)

> ✏️ **Replace everything in this section with your own profile.** Write it in the first person,
> as if briefing a recruiter who knows you well. The scout uses this to judge *fit*, so be honest
> about what you want and what you want to avoid. The example below is just to show the shape —
> delete it and write your own.

Do **not** judge a role by its title alone. My interests sit *between* traditional categories, and
I'm open to opportunities with unexpected titles. What matters is the **nature of the work**: the
problems being solved and the **combination of skills** used. Read the job description before
deciding.

_Example profile (replace me):_ I have a background in **[your field]**. The parts of my work I
enjoy most are **[the kinds of problems / activities you like]**. I'm looking for roles that
combine **[strength A]** with **[strength B]**. I am generally **less interested** in roles whose
primary focus is **[what you want to avoid]**.

## Threshold
Only jobs scoring **>= this** go into `results/shortlist.md`. Everything still gets logged.

threshold: 70

## Fit classes (the scout assigns one per job, from the description)

> ✏️ Rename/redefine these buckets to match your own priorities. The scout maps every job into one
> of them, so the names and definitions here directly shape what surfaces.

- **INTERSECTION — best fit (want most).** The bullseye: the specific combination of skills and
  work you most want. _Describe it._
- **TECH-BUSINESS-LEAN — okay.** Adjacent roles that are a partial match. _Describe them._
- **DEEP-TECH — low interest.** Roles that are in your field but focus on the parts you'd rather
  avoid. Surfaces only if at a listed company (and flagged).
- **EXCLUDED — filter out.** Clear non-matches (list the categories you never want to see).

> On-list flexibility: if a company is in `companies.md`, the scout shows you **any** role that
> isn't clearly EXCLUDED — even DEEP-TECH — so you can decide for yourself. Off-list, it requires a
> clear INTERSECTION (or strong TECH-BUSINESS) fit.

## Search inputs (kept in their own files so each vector is easy to maintain)
- **Role-based vector** → the keywords you provide live in `role-keywords.md` (one per line).
- **Company-based vector** → the companies you provide live in `companies.md` (one per line).

## Personal filters (gentle +/- on the score)
Adjust or delete. Leave a line blank/remove it if you don't care about that dimension.

- location: [your city / country, or "Remote"]
- remote: [must-have / nice to have / don't care]
- seniority: [e.g. mid to senior; avoid pure entry-level/intern]
- freshness: posted within the last 7 days (the skill uses f_TPR=r604800; widen if too few results)
