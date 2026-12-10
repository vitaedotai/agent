# Public Vitae tools

Retrieved: 2026-12-10T08:24:53.793511+00:00 from Vitae's public MCP schema catalog for `https://mcp.vitae.ai/mcp?uiHost=claude`.

This is a schema snapshot, not customer data. Live schemas and account permissions take precedence. Read [tools.json](tools.json) only when you need exact parameters. Use `help` on the live connector to inspect a tool or one of its actions.

Each tool takes `action` and `input`; read `inputSchema` for the actions a tool lists. Read-only annotations do not describe every approval rule. Vitae enforces mutation permissions and approval requirements on the server. A pending approval is not a completed write.

| Tool | Read-only hint | Purpose |
| --- | --- | --- |
| `help` | Yes | Get connection and permission guidance, search the tools and actions this connection may use, or inspect one tool or one action and its input, output and approval rules. Most tools take action, the operation to run, and input, that operation’s own input. This metadata operation never executes other tools or grants access. |
| `resolve_approval` | No | Resolve one owned pending approval for an independently exposed operation in the selected profile. Reviewed reversible actions may be approved or declined; sends, provider spending, contracts and other human-only actions require a person in Vitae and are refused here. Refresh interrupted approvals to check their saved outcome. Retry only when recovery.retryAllowed is true; uncertain outcomes require review in Vitae. Returns the resolved approval; it never grants permissions. Runs immediately within this connection’s permissions; inspect the result before retrying. |
| `get_workspace` | Yes | Read the workspace: the dashboard and the connection status. |
| `get_threads` | Yes | List Vitae assistant threads, or read one. |
| `manage_threads` | No | Create a Vitae assistant thread. |
| `get_candidates` | Yes | Search and read saved candidates: profiles and details. |
| `manage_candidates` | No | Create a candidate. |
| `get_jobs` | Yes | Read jobs and their pipelines: the job list, one job, and the candidates in a job. |
| `manage_jobs` | No | Create a job draft, update a job, and move an application between pipeline stages. |
| `get_crm` | Yes | Read the CRM: clients and their contacts. |
| `manage_crm` | No | Import contacts into the CRM. |
| `manage_prospect_searches` | No | Create, preview, estimate and approve a prospect search. |
| `get_work` | Yes | Read daily work: tasks. |
| `manage_work` | No | Create a task or a candidate note. |
