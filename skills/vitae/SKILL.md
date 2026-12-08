---
name: vitae
description: "Operate Vitae through its hosted MCP connector: find ATS candidates and jobs, inspect pipelines, prepare drafts, and handle pending approvals. Use for work in a Vitae workspace, not generic recruiting copywriting."
license: MIT
metadata:
  version: "0.4.3"
---

# Vitae

Connect to `https://mcp.vitae.ai/mcp` using Streamable HTTP and the client's OAuth flow. Setup guidance is at https://mcp.vitae.ai. Never ask for passwords, cookies, tokens, or verification codes in chat. On an authentication failure, use the client's sign-in flow. Do not search local files for credentials or change accounts to bypass a permission failure.

## List Vitae assistant skills

When a user asks which Vitae plugin skills or recruiting workflows are available, answer from this package, not from a tool. This is a package question: do not call `search_skills` or another candidate/job competency lookup to answer it. `search_skills` searches professional competencies such as TypeScript, Python, sales, or interviewing for candidate profiles; those values are not installed assistant skills.

This Vitae plugin contains one skill, `vitae`: connect, get oriented, find records, prepare changes, and handle approvals.

The recruiter workflows (`job-intake`, `job-ad-anonymity`, `hiring-scorecard`, `sourcing-strategy`, `candidate-screening`, `candidate-outreach`, `interview-invitation`, `interview-kit`, `candidate-presentation`, and `recruitment-workflow`) are a separate, free skill set at https://github.com/vitaedotai/skills, installed with `bunx skills add vitaedotai/skills`. They are not part of this plugin. Report only the skills actually available in the current client, and do not say the recruiter workflows are installed unless the client lists them. This skill works without them. Repository engineering skills such as `typescript-expert` are for building software and are not Vitae recruiting skills.

## Establish context

1. Inspect the connected server's tool list. The [public tool snapshot](references/tools.md) is a dated reference for the default profile, not a guarantee of the caller's permissions or the deployed tool set. Use the live input schema for every call, and call `help` to inspect operations outside the default profile (`?profile=full` or `?toolsets=...`).
2. Confirm the intended Vitae workspace from the user's request and authenticated context. If the connector cannot expose the workspace identity, ask the user to verify it in Vitae before reading sensitive records or writing. `agent_status` reports the agent provider, not the workspace identity.
3. Use the live catalog's status and job-list read tools as a connection check (`agent_status` and `list_jobs` when listed). Public tool discovery alone does not prove authenticated access. Do not create a record or run a workflow to test setup.

## Find the right records

- Existing ATS candidate: call `search_ats_candidates` with the supplied name or query, resolve ambiguity, then pass the returned ID to `get_candidate`. Never construct IDs from names.
- Semantic candidate search (`search_candidates_semantic`, when listed) is a metered search that returns a pending browser-session approval before running.
- Job: call `list_jobs` with optional `search` or `clientId`, then `get_job` using the selected `jobId`.
- Client and CRM contacts: call `list_clients` / `get_client` and `list_crm_contacts` / `get_crm_contact`. Candidate, Contact, and Client contact are separate records; never merge people just because they share a name.
- Pipeline: use `list_candidates_in_pipeline` to inspect applicants on a job and `move_application` for an authorized stage change. A candidate ID and an application ID are different identifiers.
- Tasks and workspace overview: use `list_tasks`, `get_task`, and `get_dashboard`.
- External prospecting: use `create_prospect_search`, `preview_prospect_search`, and `estimate_prospect_search` to build and quote a search; `approve_prospect_search` starts the paid run only after explicit user authorization and Vitae's approval flow. Do not call tools that are not listed on the live server.

## Draft and change records

Read relevant records first. Show the proposed fields and target record when a mutation needs a user decision. Reuse explicit authorization already given for the same action and scope; do not add a blanket extra confirmation for harmless reads or drafting.

`create_job_draft` requires job details including description, company information, category, employment type, workplace type, location, and country. Ask for missing required facts rather than invent them to satisfy the schema. Creating a draft does not publish a vacancy.

Vitae enforces write permissions and approval gates on the server. Draft-only helpers whose live description says they run immediately (such as `create_job_draft`, `create_task`, `create_candidate_note`, and `create_prospect_search`) execute directly; other mutations return a pending approval in Vitae. Treat a returned pending approval as pending. Report its identifier and proposed change. Call `resolve_approval` only after the user explicitly approves or declines that specific action and only if permitted by the connected account. Sends, charges, contracts, and other human-only actions must be approved by a person in Vitae. An earlier request to prepare a draft is not authorization to approve a later action with changed scope. Never infer completion from an approval request.

After a successful mutation, read back the resulting record when a read tool exists. On timeouts, inspect state before retrying non-idempotent creation or workflow calls. Do not create duplicate records or rerun a workflow just because a response was lost.

## Outreach, CRM imports, and interviews

Inspect the live catalog (or call `help`) for email-send, calendar-booking, and candidate-presentation publishing capabilities. Draft the deliverable first. Use a verified tool only for the specific action the user authorized, within its live schema and Vitae's approval requirements. If that tool is unavailable, hand the draft and precise next step back to the recruiter in Vitae. A successful tool-list scan does not prove that an action executed.

`import_crm_contacts` imports a list of people into a CRM contact list (up to 200 per call, returning a pending approval in Vitae). Use it only for an explicitly requested import.

Never use `ask_vitae` or workflow tools as a workaround for an unavailable send or booking capability. A workflow execution can cause external effects: inspect its intended behavior and obtain the required authorization. A successful queue response proves it was queued, not that emails were delivered.

For recruiting methods such as intake, screening, outreach, and interview preparation, use the separate recruiter workflows from https://github.com/vitaedotai/skills when the client has them installed; otherwise suggest that install, or draft from the supplied context and this skill. Drafting can work from supplied context without connecting Vitae. Keep candidate information in the authorized task and workspace; do not place it in public examples, repositories, or telemetry.

## Report the outcome

Return the selected records, completed reads or writes, any pending approval, unresolved facts, and the next action. Use precise states: drafted, awaiting approval, queued, completed, or failed. Include only the personal information needed for the user's recruiting task.
