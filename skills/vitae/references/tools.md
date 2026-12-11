# Public Vitae tools

Retrieved: 2026-12-11T19:19:04.688401+00:00 from Vitae's public MCP schema catalog for `https://mcp.vitae.ai/mcp`.

This is a schema snapshot, not customer data. Live schemas and account permissions take precedence. Read [tools.json](tools.json) only when you need exact parameters. Every tool except `help`, `ask_vitae` and `resolve_approval` is called with `action` (the operation to run) and `input` (that operation's own input); call `help` on the live connector to inspect one tool or action.

Read-only annotations do not describe every approval rule. Vitae enforces mutation permissions and approval requirements on the server. A pending approval is not a completed write.

| Tool | Read-only hint | Purpose |
| --- | --- | --- |
| `help` | Yes | Get connection and permission guidance, search the tools and actions this connection may use, or inspect one tool or one action and its input, output and approval rules. Most tools take action, the operation to run, and input, that operation’s own input. This metadata operation never executes other tools or grants access. |
| `resolve_approval` | No | Resolve one owned pending approval for an independently exposed operation in the selected profile. Reviewed reversible actions may be approved or declined; sends, provider spending, contracts and other human-only actions require a person in Vitae and are refused here. Refresh interrupted approvals to check their saved outcome. Retry only when recovery.retryAllowed is true; uncertain outcomes require review in Vitae. Returns the resolved approval; it never grants permissions. Runs immediately within this connection’s permissions; inspect the result before retrying. |
| `ask_vitae` | No | Delegate one recruiting question to Ask Vitae using only the operations exposed by this connection. Returns a pending approval with the question and estimated AI credits before any paid model call. A person must approve it in Vitae. The final charge is metered; tool-using answers can cost more than the estimate. Keep requestId unchanged when retrying the same question; use a new requestId for a new question. The answer and its actual billed credits are saved on the approval. Business changes still need their own approval. This tool cannot browse the web or execute unlisted operations. Returns a pending approval; inspect its reviewed action and cost before resolving it. Human-only effects must be approved in Vitae. |
| `get_workspace` | Yes | Read the workspace itself: the dashboard, diary, team, modules, credits, notifications, a record timeline, stalled jobs, and the operations this connection can run. |
| `get_threads` | Yes | List Vitae assistant threads, archived ones included, or read one. |
| `manage_threads` | No | Create, pin or archive a Vitae assistant thread. |
| `get_candidates` | Yes | Search and read candidates: profiles, resumes, pools, tags, duplicates, imports, reference checks and documents. |
| `manage_candidates` | No | Create, update, tag, pool, merge, import or delete candidates, request reference checks, and run the metered candidate searches (by meaning, or a LinkedIn profile lookup). |
| `get_jobs` | Yes | Read jobs, job description templates and the pipeline: candidates in a job, the board, best matches, summaries and counts. |
| `manage_jobs` | No | Create, update or delete jobs, manage job description templates, add candidates to a job, and move applications between pipeline stages. |
| `get_interviews` | Yes | Read interviews: scheduled interviews, a candidate’s interviews, responses, interviewers, free slots, question sets and invite previews. |
| `manage_interviews` | No | Invite a candidate to interview, schedule in bulk, reschedule or cancel, submit a response, or update a question set. |
| `get_crm` | Yes | Read the CRM: clients, companies, contacts, contact lists, deals, supplier agencies, the inbox, and email lookup estimates and history. |
| `manage_crm` | No | Create and update clients, companies, contacts, contact lists and deals, import contacts, handle inbox items, set agency job releases, and find or reveal contact emails and phones. |
| `get_prospects` | Yes | Read prospecting: searches and their results, prospect lists, research, filter suggestions, estimates, list builds and LinkedIn imports. |
| `manage_prospect_searches` | No | Create, update, preview, estimate, approve or delete a prospect search, research companies and people, enrich prospects, and import people or LinkedIn audiences. |
| `manage_prospect_lists` | No | Create, update, build or delete a prospect list, add or remove prospects, unlock rows, find emails and phones for a list, and push prospects to the CRM or the ATS. |
| `get_outreach` | Yes | Read outreach: campaigns and their analytics, activity and audience, sequences, enrollments, mailboxes, templates, scheduled messages, replies and suppressions. |
| `manage_campaigns` | No | Create and set up outreach campaigns and sequences, start, pause or resume them, enroll or stop people, manage mailboxes, replies and suppressions. |
| `manage_templates` | No | Create, update, delete or generate message and text templates. |
| `send_messages` | No | Send one message: an email, LinkedIn message or invite to a candidate or CRM contact, an SMS or WhatsApp message, a reply in your email or LinkedIn chat, or a reference request. |
| `get_inbox` | Yes | Read your conversations: your email, your LinkedIn chats, and SMS and WhatsApp conversations. |
| `get_marketing` | Yes | Read marketing: posts and their metrics, channels, ideas, insights, and the marketing agent brief and queue. |
| `manage_marketing` | No | Draft, create, adapt, approve, schedule or remove marketing posts, generate visuals, manage channels and ideas, and run the marketing agent. |
| `get_signals` | Yes | Read business development signals: the feed, signals, firms, watches, job postings, decision makers, spend and the monitoring profile. |
| `manage_signals` | No | Run a signal scan, update or dismiss signals and leads, reveal decision makers or employers, manage firms and watches, and start signal outreach. |
| `get_work` | Yes | Read daily work: tasks, candidate and contact notes, note comments, calendar accounts and call recordings. |
| `manage_work` | No | Create, update or delete tasks, candidate and contact notes and note comments, and manage notifications. |
| `manage_meetings` | No | Create, reschedule or cancel a calendar meeting, set your booking link, record a call, and handle call recordings and call notes. |
| `get_support` | Yes | Read customer support: conversations, settings, saved answers, careers chat settings and the overview. |
| `manage_support` | No | Reply to, assign, close or reopen support conversations, handle drafts, and manage support teams, answers and settings. |
| `get_employees` | Yes | Read employees: records, activity, tasks, checklists, documents and the options an employee record takes. |
| `manage_employees` | No | Create, update, archive or restore employees, change their status, and manage their checklists and documents. |
| `get_placements` | Yes | Read placements, offers, fees and their previews. |
| `manage_placements` | No | Create and update placements, offers and fees. |
| `get_reports` | Yes | Read recruiting reports, KPIs, missions, saved views and query results. |
| `manage_reports` | No | Save a view, or create, update or archive a mission. |
| `get_automation` | Yes | Read the careers site and its themes, a preview of its jobs, workflows and adaptive dashboard blocks. |
| `manage_automation` | No | Create, edit, import or publish the careers site and its articles, run or draft workflows, and create skills and question sets. |
