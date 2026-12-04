# Public Vitae tools

Retrieved: 2026-09-24T11:50:26.355571+00:00 from unauthenticated `tools/list` at `https://mcp.vitae.ai/mcp`.

This is a schema snapshot, not customer data. Live schemas and account permissions take precedence. Read [tools.json](tools.json) only when you need exact parameters. Descriptions can mention tools that are not exposed; check actual availability.

Read-only annotations do not describe every approval rule. Vitae enforces mutation permissions and approval requirements on the server. A pending approval is not a completed write.

| Tool | Read-only hint | Purpose |
| --- | --- | --- |
| `agent_status` | Yes | Check the configured Ask Vitae agent provider and model. |
| `resolve_approval` | No | Approve or decline a pending Ask Vitae agent approval. Returns the resolved approval object. |
| `list_threads` | Yes | List recent Ask Vitae conversation threads for the authenticated user. |
| `get_thread` | Yes | Get an agent conversation thread with its message history. |
| `create_thread` | No | Create a new non-destructive Ask Vitae conversation thread for the authenticated user. |
| `list_jobs` | Yes | List jobs in Vitae with optional query filters. |
| `get_job` | Yes | Get a single job by ID. Optionally include applications or matches. |
| `create_job_draft` | No | Create a new job draft in Vitae. Returns the draft job object. The job stays in DRAFT status until published. |
| `update_job` | No | Patch fields on an existing Vitae job. |
| `search_ats_candidates` | Yes | Search the candidates already saved in this account's Vitae ATS, by name, email, or skill. This is the DEFAULT candidate search: use it whenever the user asks about their own candidates, and FIRST whenever they name a candidate but you do not have their ID, then pass the returned id to get_candidate or get_candidate_resume. This searches existing records only; to source new people from outside the ATS use start_sourcing_search or search_sourcing_pool. |
| `get_candidate` | Yes | Get a single candidate by ID. |
| `create_candidate` | No | Create a new candidate in Vitae. |
| `list_candidates_in_pipeline` | Yes | List candidates in a job pipeline across stages. |
| `move_application` | No | Move a candidate application to a different pipeline stage on a job. |
| `list_clients` | Yes | List clients in Vitae with optional query filters. |
| `get_client` | Yes | Get a single client by ID with full detail. |
| `get_dashboard` | Yes | Get recruiting dashboard counters: pipeline stats, activity totals, key metrics. |
