# Vitae for Claude

This folder is the Vitae plugin as submitted to the Claude directory. It holds
the hosted connector (`.mcp.json`) and the `vitae` skill, and nothing else.

- Connector: `https://mcp.vitae.ai/mcp`, signed in with Vitae OAuth. No API key
  or other credential is stored or read from your machine.
- Skill: `skills/vitae` operates a Vitae workspace through that connector.
- Changes that need a person (sends, charges, contracts) wait for approval in Vitae.

The folder is generated from the repository root by `scripts/sync_claude.py`.
Edit the root files, not this folder. Recruiter workflow skills are a separate
free install: https://github.com/vitaedotai/skills
