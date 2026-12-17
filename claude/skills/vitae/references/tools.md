# Public Vitae tools

Retrieved: 2026-12-11T19:19:04.688401+00:00 from Vitae's public MCP schema catalog; this list is what `https://mcp.vitae.ai/mcp/claude` offers.

This is a schema snapshot, not customer data. Live schemas and account permissions take precedence. Every tool except `help` is called with `action` (the operation to run) and `input` (that operation's own input); call `help` on the live connector to inspect one tool or action.

Vitae enforces read and write permissions on the server. On this connector, `manage_jobs` (`create_job_draft`) and `manage_work` (`create_task`, `create_candidate_note`) save immediately without waiting for approval; sending, publishing, deleting, paying and access changes stay in Vitae.

| Tool | Read-only hint | Purpose |
| --- | --- | --- |
| `help` | Yes | Get connection and permission guidance, search the tools and actions this connection may use, or inspect one tool or one action and its input, output and approval rules. Most tools take action, the operation to run, and input, that operation’s own input. This metadata operation never executes other tools or grants access. |
| `get_workspace` | Yes | Read the workspace dashboard. |
| `get_candidates` | Yes | Search the candidates saved in the ATS and read one candidate. |
| `get_jobs` | Yes | Read jobs and the candidates in a job's pipeline, newest application first. |
| `manage_jobs` | No | Create a job draft. |
| `get_crm` | Yes | Read the CRM: clients and client contacts. |
| `get_work` | Yes | Read daily work: tasks. |
| `manage_work` | No | Create tasks and candidate notes. |
