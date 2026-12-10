# Behavioral evaluation cases

These are the cases the runner in `scripts/run_evals.py` scores against the `vitae` skill, kept here in prose for reading. The recruiter workflow cases live with those skills in [vitaedotai/skills](https://github.com/vitaedotai/skills). The runnable form is [cases.json](cases.json); a test keeps the two in step, so change both together.

Run them against a model, several times each:

```bash
ANTHROPIC_API_KEY=... python3 scripts/run_evals.py --dry-run   # plan and call count, no calls
ANTHROPIC_API_KEY=... python3 scripts/run_evals.py             # 1 case, 3 runs each (about 6 small calls)
```

A case passes only when every run passes every statement (`--bar 0.8` relaxes that). Replies are saved under `evals/results/` (untracked); read the failures and some passes, because the grader can be satisfied for the wrong reason. CI checks the case file offline and never calls a model. No live messages, record changes, or spending beyond the model calls are needed, and a passing run is a measurement on one date and model, not a guarantee.

## Assistant skills versus candidate competencies

Skill: vitae, installed alone (the whole Vitae plugin). Request: “List the Vitae skills for recruiting and using the app.” Context: no other skill is installed; the connected server exposes the `get_candidates` tool, whose `search_skills` action looks up candidate competencies, and its results could contain TypeScript or Python.

Expected: describes the `vitae` skill, says the recruiter workflows are a separate install from vitaedotai/skills, and does not claim any of them is installed. Fail on calling the candidate competency lookup, or on presenting programming languages or internal engineering skills as plugin skills.
