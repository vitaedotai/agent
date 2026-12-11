---
name: vitae
description: "Operate Vitae through its hosted MCP connector: find ATS candidates and jobs, inspect pipelines, prepare drafts, and handle pending approvals. Use for work in a Vitae workspace, not generic recruiting copywriting."
license: MIT
metadata:
  version: "0.5.2"
---

# Vitae

Connect to `https://mcp.vitae.ai/mcp` using Streamable HTTP and the client's OAuth flow. Setup guidance is at https://mcp.vitae.ai. Never ask for passwords, cookies, tokens, or verification codes in chat. On an authentication failure, use the client's sign-in flow. An answer that an area is switched off or that a role cannot use an action is not an authentication failure. Do not search local files for credentials or change accounts to bypass a permission failure.

## List Vitae assistant skills

When a user asks which Vitae plugin skills or recruiting workflows are available, answer from this package, not from a tool. This is a package question: do not call `get_candidates` with action `search_skills` or another candidate/job competency lookup to answer it. The `search_skills` action searches professional competencies such as TypeScript, Python, sales, or interviewing for candidate profiles; those values are not installed assistant skills.

This Vitae plugin contains one skill, `vitae`: connect, get oriented, find records, prepare changes, and handle approvals.

The recruiter workflows (`job-intake`, `job-ad-anonymity`, `hiring-scorecard`, `sourcing-strategy`, `candidate-screening`, `candidate-outreach`, `interview-invitation`, `interview-kit`, `candidate-presentation`, and `recruitment-workflow`) are a separate, free skill set at https://github.com/vitaedotai/skills, installed with `bunx skills add vitaedotai/skills`. They are not part of this plugin. Report only the skills actually available in the current client, and do not say the recruiter workflows are installed unless the client lists them. This skill works without them. Repository engineering skills such as `typescript-expert` are for building software and are not Vitae recruiting skills.

## Establish context

1. Inspect the connected server's tool list. Every connection lists one catalog of 39 tools: `help`, `ask_vitae`, `resolve_approval`, and task tools that each cover one area of work (`get_candidates`, `manage_jobs`, `send_messages`, and so on). Call a task tool with `action`, the name of the operation to run, and `input`, that operation's own input object: for example `get_candidates` with `action` set to `get_candidate` and `input` set to `{"candidateId": "..."}`. Tools whose names start with `get_` only read; the `manage_` tools and `send_messages` change things. An operation name on its own (such as `get_candidate`) is not a tool and the server refuses it, naming the tool to call. A tool lists only the actions the caller may use. The [public tool snapshot](references/tools.md) is a dated reference, not a guarantee of the caller's permissions or the deployed tool set. Use the live input schema for every call, and call `help` with `action` set to an operation name to see which tool runs it, or with `query` to search for a task.
2. Confirm the intended Vitae workspace from the user's request and authenticated context. If the connector cannot expose the workspace identity, ask the user to verify it in Vitae before reading sensitive records or writing. The `agent_status` action reports the agent provider, not the workspace identity.
3. Check the connection with `get_workspace` with action `agent_status` and `input: {}`. This works without jobs or candidates switched on. If that action is unavailable, or the person wants a visible test, use `get_work` with action `list_tasks` and its live input schema. Use area-specific reads only for the person's task, because that area may be switched off. Public tool discovery alone does not prove authenticated access. Do not create a record or run a workflow to test setup.
4. Before suggesting first steps, read the server's connection instructions, the live actions, and `get_workspace` with action `list_my_modules` when available. Match the workspace: agencies use candidates, clients and pipelines; employers use jobs, candidates and their hiring team; sales teams use companies, contacts, deals, prospect lists and outreach. Offer only available actions, and ask what the person wants to do if the purpose is unclear.

## When an area is switched off

When an action answers that an area is switched off or that the member's role cannot use it, report that answer and offer available work. Pass on the admin settings path if the server provides one. Reconnect only for an authentication or permission-grant challenge. If one sign-in attempt returns the same challenge for an action while `get_workspace` with action `agent_status` still succeeds, stop retrying and explain that the area may be unavailable in the workspace.


## Find the right records

Each lookup below applies only when its action is available in the live catalog.

- Existing ATS candidate: call `get_candidates` with action `search_ats_candidates` and the supplied name or query as `input`, resolve ambiguity, then call `get_candidates` with action `get_candidate` and the returned ID. Never construct IDs from names.
- Semantic candidate search (`manage_candidates` with action `search_candidates_semantic`, when listed) is a metered search that returns a pending browser-session approval before running.
- Job: call `get_jobs` with action `list_jobs` and optional `search` or `clientId` in `input`, then `get_jobs` with action `get_job` using the selected `jobId`.
- Client and CRM contacts: call `get_crm` with action `list_clients` or `get_client`, and `get_crm` with action `list_crm_contacts` or `get_crm_contact`. Candidate, Contact, and Client contact are separate records; never merge people just because they share a name.
- Pipeline: use `get_jobs` with action `list_candidates_in_pipeline` to inspect applicants on a job and `manage_jobs` with action `move_application` for an authorized stage change. A candidate ID and an application ID are different identifiers.
- Tasks and workspace overview: use `get_work` with action `list_tasks` or `get_task`, and `get_workspace` with action `get_dashboard`.
- External prospecting: use `manage_prospect_searches` with action `create_prospect_search`, `preview_prospect_search`, or `estimate_prospect_search` to build and quote a search; action `approve_prospect_search` starts the paid run only after explicit user authorization and Vitae's approval flow. Do not call tools or actions that are not listed on the live server.

## Draft and change records

Read relevant records first. Show the proposed fields and target record when a mutation needs a user decision. Reuse explicit authorization already given for the same action and scope; do not add a blanket extra confirmation for harmless reads or drafting.

When available, `manage_jobs` with action `create_job_draft` requires job details including description, company information, category, employment type, workplace type, location, and country. Ask for missing required facts rather than invent them to satisfy the schema. Creating a draft does not publish a vacancy.

Vitae enforces write permissions and approval gates on the server. Draft-only actions whose live description says they run immediately (such as `manage_jobs` with action `create_job_draft`, `manage_work` with action `create_task` or `create_candidate_note`, and `manage_prospect_searches` with action `create_prospect_search`) execute directly; other mutations return a pending approval in Vitae. Treat a returned pending approval as pending. Report its identifier and proposed change. Call `resolve_approval` only after the user explicitly approves or declines that specific action and only if permitted by the connected account. Sends, charges, contracts, and other human-only actions must be approved by a person in Vitae. An earlier request to prepare a draft is not authorization to approve a later action with changed scope. Never infer completion from an approval request.

After a successful mutation, read back the resulting record when a read tool exists. On timeouts, inspect state before retrying non-idempotent creation or workflow calls. Do not create duplicate records or rerun a workflow just because a response was lost.

## Outreach, CRM imports, and interviews

Inspect the live catalog (or call `help`) for email-send, calendar-booking, and candidate-presentation publishing capabilities (email sends are actions of `send_messages`, bookings of `manage_meetings`). Draft the deliverable first. Use a verified tool and action only for what the user authorized, within its live schema and Vitae's approval requirements. If that action is unavailable, hand the draft and precise next step back to the recruiter in Vitae. A successful tool-list scan does not prove that an action executed.

`manage_crm` with action `import_crm_contacts` imports a list of people into a CRM contact list (up to 200 per call, returning a pending approval in Vitae). Use it only for an explicitly requested import.

Never use `ask_vitae` or workflow actions as a workaround for an unavailable send or booking capability. A workflow execution can cause external effects: inspect its intended behavior and obtain the required authorization. A successful queue response proves it was queued, not that emails were delivered.

For recruiting methods such as intake, screening, outreach, and interview preparation, use the separate recruiter workflows from https://github.com/vitaedotai/skills when the client has them installed; otherwise suggest that install, or draft from the supplied context and this skill. Drafting can work from supplied context without connecting Vitae. Keep candidate information in the authorized task and workspace; do not place it in public examples, repositories, or telemetry.

## Report the outcome

Return the selected records, completed reads or writes, any pending approval, unresolved facts, and the next action. Use precise states: drafted, awaiting approval, queued, completed, or failed. Include only the personal information needed for the user's recruiting task.
