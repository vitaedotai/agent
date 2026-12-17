# Vitae for Claude

This folder is the Vitae plugin submitted to the Claude directory. It holds the hosted connector (`.mcp.json`) and the `vitae` skill, and nothing else.

- Connector: `https://mcp.vitae.ai/mcp/claude`, signed in with Vitae OAuth. No API key or other credential is stored on or read from your machine.
- Skill: `skills/vitae` operates a Vitae workspace through that connector.

## What this connector can and cannot do

**Can do:**

- **Read:** Workspace dashboard (`get_workspace`: `get_dashboard`), saved ATS candidates (`get_candidates`: `search_ats_candidates` with exact word matching, `get_candidate`), jobs and job pipelines ordered newest application first (`get_jobs`: `list_jobs`, `get_job`, `list_candidates_in_pipeline`), CRM clients and client contacts (`get_crm`: `list_clients`, `get_client`, `list_crm_contacts`, `get_crm_contact`), your own tasks (`get_work`: `list_tasks`, `get_task`), and connector guidance (`help`).
- **Create:** Job drafts saved in `DRAFT` status (`manage_jobs`: `create_job_draft`), personal tasks without email reminders (`manage_work`: `create_task`), and shared or private candidate notes (`manage_work`: `create_candidate_note`). Each create action saves immediately without waiting for approval.

**Cannot do:**

- Does not rate, order, compare, filter or recommend job candidates.
- Does not send emails, messages, reminders or outreach campaigns; does not publish or delete jobs or records; does not move applications between pipeline stages; does not import or search external prospects; does not spend credits, charge, or issue contracts or invoices; and does not change workspace access or roles. People in your workspace handle those actions directly in Vitae.
- Does not pass requests to another AI model: Claude reads the returned workspace records and writes every answer directly. Ask Vitae assistant threads are not exposed on this connector.

## Business contact data

`get_crm` (`list_crm_contacts` and `get_crm_contact`) returns named people's business contact details saved in your workspace CRM: work email, phone, job title and company.

- **Where it comes from.** Customer workspaces hold CRM contacts entered or imported by the recruiting agency or employer using Vitae, and contacts sourced in Vitae from public business profiles and licensed business data providers listed on our sub-processors list (https://www.vitae.ai/trust#sub-processors), including RevenueBase, Exa, FindyMail and CoreSignal.
- **Legal basis.** Vitae and its customers rely on legitimate interests (Article 6(1)(f) of the UK and EU GDPR) to hold and use business contact data for recruitment and business-development outreach.
- **How to be removed.** Anyone listed can ask to be removed, opt out of outreach, or exercise their data rights at https://www.vitae.ai/data-removal or by emailing `support@vitae.ai`. Requests are answered within one month. The privacy policy is at https://www.vitae.ai/privacy.

The sync script preserves this README and generates the other files in this folder from the repository root. Recruiter workflow skills are a separate free install: https://github.com/vitaedotai/skills
