---
name: vitae
description: "Operate Vitae through its hosted MCP connector: read ATS candidates, jobs, pipelines, CRM clients and contacts, and tasks, and create job drafts, personal tasks and candidate notes. Use for work in a Vitae workspace, not generic recruiting copywriting."
license: MIT
metadata:
  version: "0.5.4"
---

# Vitae

Connect to `https://mcp.vitae.ai/mcp/claude` using Streamable HTTP and the client's OAuth flow. Setup guidance is at https://mcp.vitae.ai. Never ask for passwords, cookies, tokens, or verification codes in chat. On an authentication failure, use the client's sign-in flow. An answer that an area is switched off or that a role cannot use an action is not an authentication failure. Do not search local files for credentials or change accounts to bypass a permission failure.

## List Vitae assistant skills

When a user asks which Vitae plugin skills or recruiting workflows are available, answer from this package, not from a tool. This Vitae plugin contains one skill, `vitae`: connect, get oriented, read workspace records, and create job drafts, tasks and candidate notes.

The recruiter workflows are a separate, free skill set at https://github.com/vitaedotai/skills, installed with `bunx skills add vitaedotai/skills`. They are not part of this plugin. Report only the skills actually available in the current client, and do not say the recruiter workflows are installed unless the client lists them. This skill works without them. Repository engineering skills such as `typescript-expert` are for building software and are not Vitae recruiting skills.

## Establish context

1. Inspect the connected server's tool list. This connector lists `help` and task tools that each cover one area of work (`get_workspace`, `get_candidates`, `get_jobs`, `manage_jobs`, `get_crm`, `get_work`, `manage_work`). Call a task tool with `action`, the name of the operation to run, and `input`, that operation's own input object: for example `get_candidates` with `action` set to `get_candidate` and `input` set to `{"candidateId": "..."}`. Tools whose names start with `get_` only read; `manage_jobs` and `manage_work` save job drafts, tasks and candidate notes immediately. An operation name on its own (such as `get_candidate`) is not a tool and the server refuses it, naming the tool to call. A tool lists only the actions the caller may use. The public tool snapshot (`references/tools.md`) is a dated reference, not a guarantee of the caller's permissions or the deployed tool set. Use the live input schema for every call, and call `help` with `action` set to an operation name to see which tool runs it, or with `query` to search for a task.
2. Confirm the intended Vitae workspace from the user's request and authenticated context. If the connector cannot expose the workspace identity, ask the user to verify it in Vitae before reading sensitive records or writing.
3. Check the connection with `get_workspace` with action `get_dashboard` and `input: {}`, or `get_work` with action `list_tasks` and its live input schema. Use area-specific reads only for the person's task, because that area may be switched off. Public tool discovery alone does not prove authenticated access. Do not create a record to test setup.
4. Before suggesting first steps, read the server's connection instructions and the live actions. Offer only available actions, and ask what the person wants to do if the purpose is unclear.

## When an area is switched off

When an action answers that an area is switched off or that the member's role cannot use it, report that answer and offer available work. Pass on the admin settings path if the server provides one. Reconnect only for an authentication or permission-grant challenge. If one sign-in attempt returns the same challenge for an action while `get_workspace` with action `get_dashboard` still succeeds, stop retrying and explain that the area may be unavailable in the workspace.

## Find the right records

Each lookup below applies only when its action is available in the live catalog.

- Existing ATS candidate: call `get_candidates` with action `search_ats_candidates` and the supplied name or query as `input` (every word must match), resolve ambiguity, then call `get_candidates` with action `get_candidate` and the returned ID. Never construct IDs from names.
- Job: call `get_jobs` with action `list_jobs` and optional `search` or `clientId` in `input`, then `get_jobs` with action `get_job` using the selected `jobId`.
- Pipeline: use `get_jobs` with action `list_candidates_in_pipeline` to inspect applicants on a job, ordered newest application first. A candidate ID and an application ID are different identifiers.
- Client and CRM contacts: call `get_crm` with action `list_clients` or `get_client`, and `get_crm` with action `list_crm_contacts` or `get_crm_contact`. Candidate, Contact, and Client contact are separate records; never merge people just because they share a name.
- Tasks and workspace overview: use `get_work` with action `list_tasks` or `get_task`, and `get_workspace` with action `get_dashboard`.

Do not rate, order, compare, filter or recommend job candidates. Present retrieved facts neutrally so the recruiter decides.

## Create drafts, tasks and notes

Read relevant records first. Reuse explicit authorization already given for the same action and scope; do not add a blanket extra confirmation for harmless reads or drafting.

- `manage_jobs` with action `create_job_draft` saves a job in `DRAFT` status immediately and requires job details including subject, description, company information, category, employment type, workplace type, location, and country. Ask for missing required facts rather than invent them to satisfy the schema. Creating a draft does not publish a vacancy; a person reviews and publishes it in Vitae.
- `manage_work` with action `create_task` creates a personal task for the signed-in member immediately, optionally with a due date and links to existing records. It does not send reminders or contact anyone.
- `manage_work` with action `create_candidate_note` saves a shared or private note on an existing candidate immediately.

After a successful creation, read back the resulting record when a read tool exists. On timeouts, inspect state before retrying non-idempotent creation calls. Do not create duplicate records just because a response was lost.

## What stays in Vitae

This connector does not send emails, messages or campaigns, book meetings, publish or delete records, move pipeline stages, import or prospect external contacts, spend credits, issue contracts or invoices, or change access. Draft the deliverable from the supplied context and hand it back to the recruiter, with the precise next step in Vitae.

For recruiting methods such as intake and interview preparation, use the separate recruiter workflows from https://github.com/vitaedotai/skills when the client has them installed; otherwise suggest that install, or draft from the supplied context and this skill. Drafting can work from supplied context without connecting Vitae. Keep candidate information in the authorized task and workspace; do not place it in public examples, repositories, or telemetry.

## Report the outcome

Return the selected records, completed reads or creations, unresolved facts, and the next action. Include only the personal information needed for the user's recruiting task.
