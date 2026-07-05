# Search criteria

These are the conditions the scout evaluates jobs against. The scout re-reads this file every run.
(The fixed scoring *procedure* lives in the skill at `.claude/skills/linkedin-job-scout/SKILL.md` —
you usually don't need to touch it.)

> 🟡 **Everything below is a filled-in EXAMPLE** for a fictional person ("Jordan", a data analyst
> moving toward product-analytics roles). It's here so you can see exactly what good input looks
> like. **Replace it with your own profile before your first real run.**

## Who I am / what I'm looking for (read this first — it drives everything)

Do **not** judge a role by its title alone. My interests sit *between* traditional categories, so
what matters is the **nature of the work** — the problems being solved and the combination of
skills used. Read the description before deciding.

I've spent 4 years as a **data analyst**, mostly in SQL, dashboards, and A/B test analysis. What I
enjoy most is where **data work meets product and people** — turning messy data into a clear story,
helping product managers decide what to build, and presenting findings to non-technical
stakeholders. I want to keep growing toward **product analytics and analytics-leaning product
roles**, where I own a question end-to-end and influence a decision.

**I am looking for roles that combine analytical depth with product impact and communication** —
product analyst, data analyst embedded in a product team, or an analytics-focused product manager.

**I am generally LESS interested** in roles that are purely heads-down engineering — data
engineering / pipeline building, ML research, or backend development — where I'd rarely talk to a
stakeholder or touch a product decision.

## Threshold
Only jobs scoring **>= this** go into `results/shortlist.md`. Everything still gets logged.

threshold: 70

## Fit classes (the scout assigns one per job, from the description)

- **INTERSECTION — best fit (want most).** Analytical work combined with product influence,
  stakeholder communication, or decision-making. Examples: product analyst, growth analyst,
  analytics-focused product manager, data analyst embedded in a product team, BI lead who presents
  to leadership.
- **TECH-BUSINESS-LEAN — okay.** Analyst / BI / product roles that are a partial match — heavier on
  reporting or lighter on product influence, but still not pure engineering.
- **DEEP-TECH — low interest.** Primarily heads-down engineering: data engineering, ML research,
  backend/pipeline work. Surfaces only if at a listed company (and flagged).
- **EXCLUDED — filter out.** Pure software development (frontend/backend/fullstack/mobile/DevOps),
  sales, marketing/content, HR/recruiting.

> On-list flexibility: if a company is in `companies.md`, the scout shows me **any** role that
> isn't clearly EXCLUDED — even DEEP-TECH — so I can decide for myself. Off-list, it requires a
> clear INTERSECTION (or strong TECH-BUSINESS) fit.

## Search inputs (kept in their own files so each vector is easy to maintain)
- **Role-based vector** → the keywords I provide live in `role-keywords.md` (one per line).
- **Company-based vector** → the companies I provide live in `companies.md` (one per line).

## Personal filters (gentle +/- on the score)
Adjust or delete. Remove a line if you don't care about that dimension.

- location: Berlin, Germany (or Remote)
- remote: nice to have
- seniority: mid to senior; avoid pure entry-level/intern
- freshness: posted within the last 7 days (the skill uses f_TPR=r604800; widen if too few results)
