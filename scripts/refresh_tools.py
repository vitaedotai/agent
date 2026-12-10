"""Refresh public schemas only. No credentials and no tools/call requests."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.request import Request, urlopen

ENDPOINT = 'https://mcp.vitae.ai/mcp'
PUBLIC_CATALOG_URL = 'https://docs.vitae.ai/mcp-default-tools.json'
ROOT = Path(__file__).resolve().parents[1]


def discover(source=PUBLIC_CATALOG_URL):
    if source.startswith(('http://', 'https://')):
        request = Request(source, headers={'Accept': 'application/json'})
        with urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode())
    else:
        data = json.loads(Path(source).read_text())
    tools = data.get('tools')
    if not isinstance(tools, list) or not tools:
        raise ValueError('Empty public tool catalog; no snapshot written')
    names = [t.get('name') for t in tools]
    if any(not isinstance(n, str) or not n for n in names) or len(set(names)) != len(names):
        raise ValueError('Invalid or duplicate public tools; no snapshot written')
    return tools


def render(snapshot, with_schemas=True):
    endpoint = snapshot.get('endpoint', ENDPOINT)
    rows = [
        '# Public Vitae tools',
        '',
        f"Retrieved: {snapshot['retrievedAt']} from Vitae's public MCP schema catalog for `{endpoint}`.",
        '',
        'This is a schema snapshot, not customer data. Live schemas and account permissions take precedence. '
        + ('Read [tools.json](tools.json) only when you need exact parameters. ' if with_schemas else '')
        + "Every tool except `help`, `ask_vitae` and `resolve_approval` is called with `action` (the operation to run) and `input` (that operation's own input); call `help` on the live connector to inspect one tool or action.",
        '',
        'Read-only annotations do not describe every approval rule. Vitae enforces mutation permissions and approval requirements on the server. A pending approval is not a completed write.',
        '',
        '| Tool | Read-only hint | Purpose |',
        '| --- | --- | --- |',
    ]
    for tool in snapshot['tools']:
        description = tool.get('description', '').replace('|', '\\|').replace('\n', ' ')
        rows.append(
            f"| `{tool['name']}` | {'Yes' if tool.get('annotations', {}).get('readOnlyHint') else 'No'} | {description} |"
        )
    return '\n'.join(rows) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Refresh the public Vitae MCP tool snapshot.')
    parser.add_argument(
        '--from',
        dest='source',
        default=PUBLIC_CATALOG_URL,
        help='Public catalog JSON URL or local file path (default: %(default)s)',
    )
    args = parser.parse_args()
    snapshot = {
        'endpoint': ENDPOINT,
        'retrievedAt': datetime.now(timezone.utc).isoformat(),
        'tools': discover(args.source),
    }
    target = ROOT / 'skills/vitae/references'
    target.mkdir(parents=True, exist_ok=True)
    (target / 'tools.json').write_text(json.dumps(snapshot, indent=2) + '\n')
    (target / 'tools.md').write_text(render(snapshot))
    print(f"Refreshed {len(snapshot['tools'])} public tool schemas")
