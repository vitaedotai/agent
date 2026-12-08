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

The folder is generated from the repository root by `scripts/sync_claude.py`.
Edit the root files, not this folder. Recruiter workflow skills are a separate
free install: https://github.com/vitaedotai/skills
