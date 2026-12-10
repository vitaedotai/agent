# Vitae for Claude

This folder is the Vitae plugin as submitted to the Claude directory. It holds
the hosted connector (`.mcp.json`) and the `vitae` skill, and nothing else.

- Connector: `https://mcp.vitae.ai/mcp?profile=directory&uiHost=claude`, signed in with Vitae OAuth. No API key
  or other credential is stored or read from your machine.
- Skill: `skills/vitae` operates a Vitae workspace through that connector.
- Changes that need a person (sends, charges, contracts) wait for approval in Vitae.

## Another AI model writes some answers

Most tools return records from your Vitae workspace and Claude writes the answer.
The Ask Vitae thread tools (`create_thread`, `get_thread`, `list_threads`) are
different: a thread is answered by the Vitae assistant, an AI assistant run by
Vitae.ai, not by Claude. Vitae.ai runs it on AI models from third-party
providers, which the Vitae privacy policy (https://vitae.ai/privacy) lists as
sub-processors. Claude only starts the thread and reads the reply.

## Business contact data

The Prospect and CRM tools (`get_crm`, `manage_crm` and `manage_prospect_searches`, for
example the `list_crm_contacts`, `get_crm_contact` and `import_crm_contacts` actions) return named people's business contact details:
work email, phone, job title and company.

- **Where it comes from.** Prospect data comes from a licensed third-party B2B data
  provider (Explorium) and public business profiles. CRM contacts are entered or imported
  by the customer using Vitae.
- **Legal basis.** Vitae and its customers rely on legitimate interests (Article 6(1)(f)
  of the UK and EU GDPR) to hold and use business contact data for recruitment and
  business-development outreach.
- **How to be removed.** Anyone listed can ask to be removed, or exercise their data
  rights, through the request form in the Vitae Trust Centre:
  https://vitae.ai/trust#documents. The privacy policy is at https://vitae.ai/privacy.

The folder is generated from the repository root by `scripts/sync_claude.py`.
Edit the root files, not this folder. Recruiter workflow skills are a separate
free install: https://github.com/vitaedotai/skills
