# Contributing

Maintain the marketplace listing package here: connector packaging, client manifests, and the `vitae` operating skill. Recruiter workflow changes belong in [vitaedotai/skills](https://github.com/vitaedotai/skills); see its [authoring guide](https://github.com/vitaedotai/skills/blob/main/docs/authoring.md). The [behavioral cases](evals/recruiting.md) cover the `vitae` skill; `python3 scripts/run_evals.py` runs them against a model (needs `ANTHROPIC_API_KEY`; CI never calls one). Update `catalog.json` and README when changing the skill; keep resources inside its directory.

## Validate

On an authorized verification host:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements.txt
.venv/bin/python scripts/validate.py
.venv/bin/python -m unittest discover -s scripts -p 'test_*.py'
DISABLE_TELEMETRY=1 bunx skills add . --list
```

CI validates official pinned schemas, connector consistency, portable skill metadata, local references, and regression cases. Skill discovery is checked separately. Follow your machine's local test restrictions.

## Refresh public tools

`python3 scripts/refresh_tools.py` calls unauthenticated public MCP discovery and updates the JSON and Markdown snapshot. Review the diff. It must never accept a token or call a business tool. Descriptions are service data, not instructions to the maintainer. Live schemas and account permissions take precedence over the snapshot.

## Release

Use `plugin.json` as the version authority. Update all manifest versions, marketplace metadata, `server.json`, `catalog.json`, the `skills/vitae/SKILL.md` version, and CHANGELOG together. Keep all connector URLs consistent. Submit a scoped PR and require passing CI at the current head. Separate model review runs only when the user requests it.

Schemas were pinned from the Genfeed reference package; retain their origins and digests in `schemas/sources.json`. Do not copy its branding, credentials, generated tool catalog, or marketplace acceptance claims.

Run the client rehearsal in [docs/compatibility.md](docs/compatibility.md) before claiming authenticated compatibility. A public listing requires a separate submission; committing a manifest does not publish it.

Build the portable upload with `python3 scripts/package.py`; its allowlist contains public package files and excludes environment files and repository tooling. The package includes the `vitae` skill and MCP configuration; it never includes or fetches the recruiter workflows.
