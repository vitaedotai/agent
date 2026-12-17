# Changelog

## 0.5.4

Narrowed the Claude directory submission (`claude/`) to match the tightened `https://mcp.vitae.ai/mcp/claude` connector surface (8 tools, 15 operations): workspace dashboard, ATS candidate search and read (exact word match only), job and pipeline reads (newest application first, explicit field allowlist), CRM client and contact reads, task reads, job draft creation, task creation (without email reminders), candidate note creation, and `help`. Ask Vitae threads, approvals, prospecting, CRM imports, candidate creation, job updates and pipeline stage moves are not exposed on `/mcp/claude` (they remain on `https://mcp.vitae.ai/mcp`). Updated `claude/README.md`, `.claude-plugin/plugin.json` and `claude-skill/SKILL.template.md` to state exact tool capabilities, that no second AI model runs on `/mcp/claude`, business contact data sources (customer workspaces, public profiles and licensed providers including RevenueBase, Exa, FindyMail and CoreSignal), UK/EU GDPR Art. 6(1)(f) legal basis, and the working removal route at `https://www.vitae.ai/data-removal` and `support@vitae.ai`. Every other client keeps `https://mcp.vitae.ai/mcp` unchanged.

## 0.5.3

Rescan for the Claude directory after a server fix; the plugin content is unchanged. The directory connector `https://mcp.vitae.ai/mcp/claude` listed no scoring or ranking tools, but some of its job reads still returned AI match data. Since Vitae's 0.3.27 release (13 December 2026), `get_job` no longer offers `includeMatches` and refuses it, job applicant and pipeline reads no longer carry match scores or screening verdicts, and applications list newest first instead of best match first. Every other client keeps `https://mcp.vitae.ai/mcp` unchanged.

## 0.5.2

Resubmission for the Claude directory. The directory scan of 0.5.1 (3b5e1fc) passed and both content findings are gone; it is refused only because earlier versions failed, which a new version alone does not clear (it needs an appeal). This version carries the MCP result polish made in Gateway-Ventures/vitae.ai 15161: `export_report` returns a download link into the app instead of the file contents, every tool result is capped at 40,000 characters with a paging note, `list_jobs` pages, and `help` listings name actions only. `skills/vitae/references/tools.json` and `tools.md` are refreshed from that catalog. The `claude/` tool list is unchanged apart from its retrieval date: the directory connector `https://mcp.vitae.ai/mcp/claude` still has no `export_report` and no scoring, ranking, screening, sending or campaign tools. Every other client keeps `https://mcp.vitae.ai/mcp`.

## 0.5.1

The Claude directory refused 0.5.0 with two blocking findings, "Job candidates scored, ranked or screened" and "Cold outreach that is silent on opt-outs". The cause was the single 39-tool catalog (0.5.0): once profiles were gone, the connector the plugin listed again offered candidate matching, semantic candidate search, campaigns, messages and signals. Vitae now serves a connector with a ceiling at `https://mcp.vitae.ai/mcp/claude` (Gateway-Ventures/vitae.ai, `MCP_CLAUDE_DIRECTORY_OPERATION_NAMES`): the same task tools with only the operations the directory accepted before, and no `ask_vitae`. `claude/.mcp.json` and `claude/README.md` point at it, `claude/skills/vitae/references/tools.md` lists only those tools and actions (`DIRECTORY_TOOLS` in `scripts/sync_claude.py`), and `claude/skills/vitae/SKILL.md` is generated from `claude-skill/SKILL.template.md`, written for that list. `claude/README.md` says the connector does not rate, order or screen candidates and does not send messages. Every other client keeps `https://mcp.vitae.ai/mcp` and the whole catalog.

## 0.5.0

Connection setup uses `get_workspace` with action `agent_status`, with `get_work` / `list_tasks` as the visible read, so a workspace without jobs or candidates can connect. First-step suggestions follow the available modules and actions. Area-off answers do not restart sign-in. This carries the connection fix forward using the current task-tool API.

The Vitae connector now lists one catalog of 39 tools on every connection (`help`, `ask_vitae`, `resolve_approval` and 36 task tools) instead of one tool per operation, and profiles and toolsets are gone: a `?profile=` or `?toolsets=` on the connector URL is ignored. A task tool covers one area and is called with `action` (the operation name) and `input` (that operation's own input): the old `get_candidate {candidateId}` is now `get_candidates {action: "get_candidate", input: {candidateId}}`. Tools starting `get_` only read; `manage_*` and `send_messages` change things. Calling an old operation name as a tool is refused with the tool and action to call, and `help` with `action` set to an operation says which tool runs it.

`skills/vitae/SKILL.md` now tells the assistant to call task tools with `action` and `input`, and no longer mentions the default or full profile or `?toolsets=`. `skills/vitae/references/tools.json` and `tools.md` are refreshed from Vitae's published 39-tool catalog with `scripts/refresh_tools.py`. `scripts/sync_claude.py` lists the 39 real tools (`CATALOG_TOOLS`) instead of operation names, no longer filters a directory profile, and generates `claude/` from the same catalog. `claude/.mcp.json` and `claude/README.md` now use `https://mcp.vitae.ai/mcp?uiHost=claude` (the `directory` profile no longer exists; `uiHost=claude` is still read). `claude/` ships `tools.md` but no longer ships the per-action input schema file `tools.json`, because those schemas name candidate scoring, ranking and screening actions that the Claude directory refuses in submitted text; `ask_vitae` is now part of the connection and the `claude/` README notice names it. The OpenAI review test cases in `plugin.json` and the evaluation case in `evals/` name the task tools. Validation and regression tests check the 39-tool list and that no profile wording returns.

## 0.4.3

The Claude directory accepted the 0.4.2 contact-data notice (that finding is fixed) but refused it for a new blocking finding: "Images or fonts that can't be checked": remove the images and fonts the plugin doesn't need, or keep them as they are in the live version. The first listing has no live version, so `claude/` no longer ships `.claude-plugin/icon.png`; `scripts/sync_claude.py` no longer copies it and refuses any image in `claude/`. The listing icon the directory shows today is the publisher picture, read when the submission was created. The root icon and `assets/` are unchanged for other clients.

## 0.4.2

The Claude directory refused v0.4.1 (9cebbf1) for a policy finding: "Business contacts without sources, basis and opt-out". The directory profile now includes the CRM contact and Prospect tools, which return named people's business contact details, so the listing must state where the data comes from, the legal basis, and how a listed person opts out. `claude/README.md` now has a "Business contact data" section stating all three, and the plugin description points to it. `scripts/sync_claude.py` fails if the section or any of the three statements is removed. The four unrecognized `plugin.json` fields the directory reported are a warning, not a blocker, and are unchanged.

## 0.4.1

Refreshed `skills/vitae/references/tools.json` and `tools.md` from Vitae's live default MCP tool catalog (31 default tools; 29 directory tools in `claude/`), replacing the stale `2026-09-24` snapshot that silently dropped 13 directory tools. Updated `scripts/refresh_tools.py` to read Vitae's public schema catalog (`https://docs.vitae.ai/mcp-default-tools.json`) since unauthenticated `tools/list` now exposes onboarding `help` only. Updated `scripts/sync_claude.py` to fail if any `DIRECTORY_TOOLS` entry is missing, remove `search_candidates_semantic` (semantic ranking) from `DIRECTORY_TOOLS`, stamp `?profile=directory&uiHost=claude` on `claude/` tool references and README, and prune optional scoring/screening fields from the static `claude/` copy of `update_job`. Updated `skills/vitae/SKILL.md` to drop retired `list_applicants` and stale `2026-09-24` sourcing notes in favor of live default-profile tools.

The Claude directory refused v0.4.0 (dbb2ce0) for a policy finding: "Another model writes the answer: not stated". The Ask Vitae thread tools (`create_thread`, `get_thread`, `list_threads`) are answered by Vitae's own assistant, not by Claude. `claude/README.md` now says so and names who runs it (Vitae.ai, on third-party AI model providers), and `scripts/sync_claude.py` fails if the notice is removed. The Claude plugin description (the listing's short description, which the directory reads from `.claude-plugin/plugin.json` and cannot be edited in the directory UI) now carries the same notice.

The Claude directory refused a resubmission for a secret read from the user's machine, restricted files and an unreadable part. All three come from submitting the repository root (`scripts/run_evals.py` reads `ANTHROPIC_API_KEY`; the root holds `.py` files, `AGENTS.md` and `scripts/requirements.txt`). Submit the `claude/` folder, not the root. `claude plugin validate claude` passes with no findings. `scripts/sync_claude.py` now also fails if a JSON or YAML file in `claude/` reads a credential from the environment or sets a static header, so a key can never ship there; the connector stays OAuth only.

The Claude directory refused the listing because its skill files described candidate scoring and ranking tools (`get_best_matches`, `count_matches`, score filters). The `claude/` folder now connects to the connector's `directory` profile (`?profile=directory&uiHost=claude`), which already leaves those tools out, and its skill and tool snapshot cover only that profile. `scripts/sync_claude.py` generates this and `scripts/validate.py` fails if scoring, ranking or screening wording returns to `claude/`. The root package and the other clients are unchanged.

The Claude directory submission now comes from the `claude/` folder instead of the repository root. The directory refuses scripts, `AGENTS.md` and package-manager files from organizations that are not Verified, and it flagged `scripts/run_evals.py` for reading `ANTHROPIC_API_KEY`. `claude/` holds only the connector (`.mcp.json`), `.claude-plugin/plugin.json`, the `vitae` skill, a README and the licence, all generated by `scripts/sync_claude.py` and checked by `scripts/validate.py`. The connector still uses OAuth and stores no credential. Nothing else changed for other clients.

The Vitae mark is now a square: `assets/logo.svg` is the source, `assets/logo.png` and `.claude-plugin/icon.png` are 512 px renders, and white on a black square replaces the old black circle. The Claude directory reads the icon from `.claude-plugin/icon.png`, which `scripts/sync_claude.py` copies into `claude/`.

## 0.4.0

This repository is now the marketplace listing package only: the hosted connector, the client manifests, and the `vitae` operating skill. The ten recruiter workflows (job-intake, job-ad-anonymity, hiring-scorecard, sourcing-strategy, candidate-screening, candidate-outreach, interview-invitation, interview-kit, candidate-presentation, recruitment-workflow) moved to https://github.com/vitaedotai/skills, installed with `bunx skills add vitaedotai/skills`; this package neither bundles nor downloads them. The `vitae` skill says they are a separate install and works without them. The catalog, the Grok skill list, the manifest descriptions and OpenAI default prompts, the validator, the evaluation cases and the docs now cover only the `vitae` skill. The recruiter authoring guide moved to vitaedotai/skills.

## 0.3.0

Added the `job-ad-anonymity` skill: before a job advert is published or sent to job boards, check the public advert fields for client names, client staff, contact details and internal notes, and suggest anonymised wording. It requires the public advert title and description rather than internal job fields, and states that adverts already live must be replaced on each board. Updated the bundle from ten to eleven skills, the catalog, the Grok skill list, the routing table, and the validation checks.

## 0.2.4

The OpenAI manifest now carries the review test cases (five positive, three negative) so the upload ZIP supplies them to the portal. Reviewer credentials stay in the portal and are never stored in this repository. `tools_triggered` is a comma-separated string, as the portal requires.

## 0.2.3

The OpenAI upload ZIP now declares OAuth for the hosted connector (`extensions["com.openai"].auth`, client metadata document mode) so the portal can authenticate instead of reporting authentication unavailable. The portable `mcp.json` is unchanged.

## 0.2.2

Clarified how to list the ten bundled assistant skills. Candidate/job competencies returned by `search_skills` and internal engineering skills are separate catalogs, and must not be presented as Vitae plugin workflows.

## 0.2.1

Added the OpenAI support URL, selected Business & Operations for recruiting workflows, clarified the listed capabilities, and designated the bundled Vitae operating skill for onboarding.

## 0.2.0

Unified the hosted connector, app operating skill and nine recruiting workflows in one Vitae plugin. This repository now owns all ten skills. Added catalog completeness checks, individual-install reference checks, and a reproducible portable OpenAI ZIP. Updated live-capability guidance for invitations and removed the need to install a second recruiting plugin. Directory publication and connected client acceptance remain separate.

## 0.1.0

First installable release. See README for available capabilities and validation boundaries.
