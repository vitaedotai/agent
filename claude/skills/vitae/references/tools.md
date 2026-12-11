# Public Vitae tools

Retrieved: 2026-12-11T19:19:04.688401+00:00 from Vitae's public MCP schema catalog; this list is what `https://mcp.vitae.ai/mcp/claude` offers.

This is a schema snapshot, not customer data. Live schemas and account permissions take precedence. Every tool except `help` and `resolve_approval` is called with `action` (the operation to run) and `input` (that operation's own input); call `help` on the live connector to inspect one tool or action.

Read-only annotations do not describe every approval rule. Vitae enforces mutation permissions and approval requirements on the server. A pending approval is not a completed write.

| Tool | Read-only hint | Purpose |
| --- | --- | --- |
| `help` | Yes | Get connection and permission guidance, search the tools and actions this connection may use, or inspect one tool or one action and its input, output and approval rules. Most tools take action, the operation to run, and input, that operation’s own input. This metadata operation never executes other tools or grants access. |
| `resolve_approval` | No | Resolve one owned pending approval for an independently exposed operation in the selected profile. Reviewed reversible actions may be approved or declined; sends, provider spending, contracts and other human-only actions require a person in Vitae and are refused here. Refresh interrupted approvals to check their saved outcome. Retry only when recovery.retryAllowed is true; uncertain outcomes require review in Vitae. Returns the resolved approval; it never grants permissions. Runs immediately within this connection’s permissions; inspect the result before retrying. |
| `get_workspace` | Yes | Read the workspace dashboard and the status of the Vitae assistant. |
| `get_threads` | Yes | List Vitae assistant threads, or read one. |
| `manage_threads` | No | Create a Vitae assistant thread. |
| `get_candidates` | Yes | Search the candidates saved in the ATS and read one candidate. |
| `manage_candidates` | No | Create a candidate. |
| `get_jobs` | Yes | Read jobs, job description templates and the pipeline: candidates in a job, summaries and counts. |
| `manage_jobs` | No | Create a job draft, update a job, and move applications between pipeline stages. |
| `get_crm` | Yes | Read the CRM: clients and client contacts. |
| `manage_crm` | No | Import contacts into the CRM. |
| `manage_prospect_searches` | No | Create, preview, estimate and approve a prospect search. |
| `get_work` | Yes | Read daily work: tasks. |
| `manage_work` | No | Create tasks and candidate notes. |
