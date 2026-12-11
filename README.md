<p align="center"><a href="https://vitae.ai"><img src="assets/logo.png" width="96" height="96" alt="Vitae.ai" /></a></p>

# Vitae for AI assistants

Find candidates, inspect jobs and pipelines, and prepare recruiting work from your assistant.

This repository is the **Vitae** marketplace listing package: the hosted MCP connector, the client manifests, and one skill, `vitae`, for app usage and onboarding. The recruiter workflows (intake, sourcing, screening, outreach, interviews, presentations) are a separate free skill set at [vitaedotai/skills](https://github.com/vitaedotai/skills); this package works without them and does not download them.

## Connect

```text
https://mcp.vitae.ai/mcp
```

Use Streamable HTTP and complete Vitae OAuth in your client. A Vitae account and access to the intended workspace are required. Public discovery works without signing in; accessing recruiting records does not.

## Install

### Claude Code

```text
/plugin marketplace add vitaedotai/agent
/plugin install vitae@vitae
```

Open `/mcp`, select Vitae, and finish OAuth. MCP-only alternative:

```bash
claude mcp add --transport http vitae --scope user https://mcp.vitae.ai/mcp
```

### Codex

```bash
codex plugin marketplace add vitaedotai/agent
```

In a supported Codex client, refresh the plugin sources and install Vitae. Registering the source alone does not install the package. MCP-only alternative:

```bash
codex mcp add vitae --url https://mcp.vitae.ai/mcp
codex mcp login vitae
```

### Cursor

Add the remote server in Cursor's MCP settings:

```json
{"mcpServers":{"vitae":{"url":"https://mcp.vitae.ai/mcp"}}}
```

This connects tools only. Install the `vitae` skill with the Skills CLI below, or install the native plugin. This repository also includes a native Cursor plugin manifest; it does not imply a public Cursor marketplace listing.

### Grok

For Grok chat, add a custom connector with the MCP URL and authenticate. Grok Build packaging is in `.grok-plugin/`, with the `vitae` skill and the hosted connector. Chat connectors and Build plugins are separate installation surfaces. No public Grok marketplace listing is claimed.

### Gemini CLI

```bash
gemini extensions install https://github.com/vitaedotai/agent
```

Complete OAuth when prompted. The extension loads `GEMINI.md`, which routes Vitae tasks to the `vitae` skill.

### Individual skills

```bash
bunx skills add vitaedotai/agent --skill vitae
```

For the recruiter workflows, install the separate set:

```bash
bunx skills add vitaedotai/skills
```

The Skills CLI installs instructions only. Recruiting drafts can use supplied context without an account. Configure the connector and complete OAuth when you need connected Vitae actions.

## Included skills

| Skill | Use it to |
| --- | --- |
| [vitae](skills/vitae/SKILL.md) | Operate Vitae through its hosted MCP connector: find ATS candidates and jobs, inspect pipelines, prepare drafts, and handle pending approvals. Use for work in a Vitae workspace, not generic recruiting copywriting. |

This package contains only the skill above. The recruiter workflows are documented and installed from [vitaedotai/skills](https://github.com/vitaedotai/skills). The MCP action `search_skills` (of `get_candidates`) looks up candidate/job competencies such as TypeScript; it does not list plugin skills. Internal repository engineering skills are separate from this package.

## Try it

Start with something every workspace can use:

- “Check my Vitae connection and tell me what my workspace can do.”
- “List my tasks in Vitae.”

For sales and business development:

- “Show my CRM contacts at Northwind in Vitae.”
- “Draft a prospect search in Vitae for heads of finance at UK logistics companies.”

When jobs and candidates are switched on:

- “Show my open jobs in Vitae.”
- “Find this candidate in my existing ATS and summarize the evidence relevant to this job.”
- “Show the candidates in the pipeline for my first open job.”
- “Draft a new job in Vitae: Senior Backend Engineer, remote, full time.”

Inspect the live tool catalog before taking an action. Every connection lists the same 39 tools: `help`, `ask_vitae`, `resolve_approval`, and task tools such as `get_candidates` or `manage_jobs` that you call with `action` (the operation to run) and `input`. Tools starting `get_` only read. Which actions a tool offers depends on the deployed server, the areas switched on in the workspace, and the caller's permissions. Use a verified tool for a connected action only within the user's authorization; otherwise return a precise handoff for the recruiter to complete in Vitae. Business-data changes can return a pending approval instead of executing.

## Verification and privacy

Check the authenticated connection with `get_workspace` with action `agent_status` and `input: {}`. For a visible test, use `get_work` with action `list_tasks`. An area-specific read can fail because that area is switched off; it is not a connection check. Tool listing alone is insufficient. See [compatibility and acceptance](docs/compatibility.md), [data handling](docs/privacy.md), and [the operating skill](skills/vitae/SKILL.md).

No local daemon, hooks, or telemetry are installed by this package. Tool arguments go to Vitae's hosted MCP service and its API. Your AI client also handles the conversation according to its own settings.

## Build a directory upload

Run `python3 scripts/package.py` to build `build/vitae-0.5.1.zip`. It contains the portable manifest, MCP configuration, the `vitae` skill, public reference files, and static assets. It does not include or download the recruiter workflows. A built package is not directory approval; publisher verification and client acceptance are separate checks.

[Vitae.ai](https://vitae.ai) · [MCP setup](https://mcp.vitae.ai) · [Documentation](https://docs.vitae.ai/reference/mcp) · [Contributing](CONTRIBUTING.md)

[LinkedIn](https://www.linkedin.com/company/vitae-ai) · [X](https://x.com/vitaeai) · [Open Vitae](https://app.vitae.ai)
