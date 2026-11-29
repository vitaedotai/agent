# Maintaining the Vitae agent package

This public repository is the Vitae marketplace listing package for Claude, OpenAI and the other supported clients: the hosted connector, the client manifests, and one skill, `skills/vitae` (the operating skill). Recruiter workflow changes belong in [vitaedotai/skills](https://github.com/vitaedotai/skills), the public source of the ten recruiter skills; nothing here may download or vendor them. Keep product implementation and customer information out of this repository.

- `plugin.json` is the release-version authority. Keep native manifests, marketplace metadata, `server.json`, catalog.json, the `vitae` skill version, and CHANGELOG aligned.
- Use the actual live tool schema. Refresh the public snapshot with `python3 scripts/refresh_tools.py`. Never invent tools or publish authenticated responses.
- Keep every connector pointed at `https://mcp.vitae.ai/mcp`. OAuth is the default; never embed credentials.
- Run `python3 scripts/validate.py` and the regression suite on an authorized verification host. Follow the user's host restrictions.
- A green packaging check is not authenticated client acceptance. Record actual client results in `docs/compatibility.md`; never claim a marketplace listing merely because its manifest exists.
- Use scoped branches and PRs. Do not weaken Vitae's server approval controls through skill wording.

- Keep only `skills/vitae` under `skills/`, with its local resources inside the folder so individual installation remains self-contained. Validate catalog parity and build the portable upload ZIP with `python3 scripts/package.py`.
- Required current-head CI governs merge. Separate reviewers require an explicit user request.

## Claude model routing

- Standard implementation: Claude Sonnet 5.5.
- Big implementation (large or cross-cutting changes) and planning: Claude Opus 5.5 or newer.
- Audits, major or minor: the latest Claude Fable (5.2 today). Fable never implements or edits code.
