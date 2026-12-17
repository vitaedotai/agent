"""Build and check claude/, the clean folder submitted to the Claude directory.

The directory accepts only Markdown, text, JSON, YAML and image files from an
organization that is not Verified. This repository also holds scripts, so the
Claude plugin is submitted from claude/ instead of the repository root. The
folder is generated from the root files so it cannot drift.
"""
import json
from pathlib import Path
import re
import shutil
import sys

from refresh_tools import render

ROOT = Path(__file__).resolve().parents[1]
FOLDER = 'claude'
FILES = {
    '.claude-plugin/plugin.json': '.claude-plugin/plugin.json',
    '.mcp.json': '.mcp.json',
    'LICENSE.txt': 'LICENSE',
}
TREES = ['skills/vitae']
# No image or font ships in claude/: the directory blocks images it cannot check unless they match
# the live version, and a first listing has no live version.
ALLOWED = {'.md', '.txt', '.json', '.yaml', '.yml'}
README = 'claude/README.md'
# The directory connector exposes no Ask Vitae thread tools, so no second AI model runs there;
# the README must state that clearly.
NO_SECOND_AI_WORDS = ['Does not pass requests to another AI model', 'not exposed on this connector']
# The directory refuses tools that return named people's business contacts unless the README or
# listing states where the data comes from, the legal basis and how a listed person opts out.
CONTACT_NOTICE_WORDS = [
    'Business contact data',
    'Where it comes from',
    'Legal basis',
    'How to be removed',
    'vitae.ai/data-removal',
    'support@vitae.ai',
]

# The plain connector (https://mcp.vitae.ai/mcp) lists one catalog of 39 tools (help, ask_vitae,
# resolve_approval and 36 task tools); profiles and toolsets no longer exist. This list is the
# published catalog (apps/docs/public/mcp-default-tools.json in Gateway-Ventures/vitae.ai); keep it in
# step with that file.
# The Claude directory plugin connects to https://mcp.vitae.ai/mcp/claude instead, a connector with a
# ceiling: the same task tools with only the operations of MCP_CLAUDE_DIRECTORY_OPERATION_NAMES
# (packages/interfaces/src/api/agent/agent-mcp-surfaces.ts in Gateway-Ventures/vitae.ai). The
# directory refuses a listing whose tools score, rank or screen job candidates or send cold outreach,
# and the single catalog had put those on the listed connector (0.5.0 was refused for both).
CLAUDE_URL = 'https://mcp.vitae.ai/mcp/claude'
CATALOG_TOOLS = [
    'help', 'resolve_approval', 'ask_vitae', 'get_workspace', 'get_threads', 'manage_threads',
    'get_candidates', 'manage_candidates', 'get_jobs', 'manage_jobs', 'get_interviews',
    'manage_interviews', 'get_crm', 'manage_crm', 'get_prospects', 'manage_prospect_searches',
    'manage_prospect_lists', 'get_outreach', 'manage_campaigns', 'manage_templates',
    'send_messages', 'get_inbox', 'get_marketing', 'manage_marketing', 'get_signals',
    'manage_signals', 'get_work', 'manage_work', 'manage_meetings', 'get_support',
    'manage_support', 'get_employees', 'manage_employees', 'get_placements',
    'manage_placements', 'get_reports', 'manage_reports', 'get_automation', 'manage_automation',
]
# What the /mcp/claude connector lists: tool, read-only hint, purpose, actions.
DIRECTORY_TOOLS = [
    ('help', None, None, []),
    ('get_workspace', True, 'Read the workspace dashboard.', ['get_dashboard']),
    ('get_candidates', True, 'Search the candidates saved in the ATS and read one candidate.', ['search_ats_candidates', 'get_candidate']),
    ('get_jobs', True, "Read jobs and the candidates in a job's pipeline, newest application first.", ['list_jobs', 'get_job', 'list_candidates_in_pipeline']),
    ('manage_jobs', False, 'Create a job draft.', ['create_job_draft']),
    ('get_crm', True, 'Read the CRM: clients and client contacts.', ['list_clients', 'get_client', 'list_crm_contacts', 'get_crm_contact']),
    ('get_work', True, 'Read daily work: tasks.', ['list_tasks', 'get_task']),
    ('manage_work', False, 'Create tasks and candidate notes.', ['create_task', 'create_candidate_note']),
]
SKILL_TEMPLATE = 'claude-skill/SKILL.template.md'
SCORING = re.compile(r'scor|rank|screen|shortlist|reject|best_matches|count_matches', re.I)
REMOVED_DIRECTORY_TOOLS = re.compile(
    r'resolve_approval|ask_vitae|get_threads|manage_threads|manage_candidates|manage_crm|manage_prospect_searches|move_application|update_job|import_crm_contacts|agent_status',
    re.I,
)
CREDENTIAL_READ = re.compile(
    r'os\.environ|process\.env|getenv|\$\{?[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET)|~/\.|\.env\b|"headers"|apiKeyHelper|"env"\s*:',
    re.I,
)
SKILL = 'skills/vitae/SKILL.md'
def catalog_snapshot(root):
    snapshot = json.loads((root / 'skills/vitae/references/tools.json').read_text())
    names = [tool['name'] for tool in snapshot['tools']]
    if names != CATALOG_TOOLS:
        raise ValueError(f"tools.json must list exactly the {len(CATALOG_TOOLS)} catalog tools in order, got {len(names)}")
    snapshot['endpoint'] = CLAUDE_URL
    return snapshot


def directory_tools_md(snapshot):
    """tools.md for the directory connector: only its tools and actions, never the plain catalog's."""
    by_name = {tool['name']: tool for tool in snapshot['tools']}
    rows = [
        '# Public Vitae tools',
        '',
        f"Retrieved: {snapshot['retrievedAt']} from Vitae's public MCP schema catalog; this list is what `{CLAUDE_URL}` offers.",
        '',
        "This is a schema snapshot, not customer data. Live schemas and account permissions take precedence. Every tool except `help` is called with `action` (the operation to run) and `input` (that operation's own input); call `help` on the live connector to inspect one tool or action.",
        '',
        'Vitae enforces read and write permissions on the server. On this connector, `manage_jobs` (`create_job_draft`) and `manage_work` (`create_task`, `create_candidate_note`) save immediately without waiting for approval; sending, publishing, deleting, paying and access changes stay in Vitae.',
        '',
        '| Tool | Read-only hint | Purpose |',
        '| --- | --- | --- |',
    ]
    for name, read_only, purpose, actions in DIRECTORY_TOOLS:
        tool = by_name.get(name)
        if tool is None:
            raise ValueError(f'tools.json has no tool {name}')
        listed = tool['inputSchema'].get('properties', {}).get('action', {}).get('enum', [])
        missing = [action for action in actions if listed and action not in listed]
        if missing:
            raise ValueError(f'tools.json lists no action {missing[0]} on {name}')
        if purpose is None:
            purpose = tool.get('description', '')
            read_only = bool(tool.get('annotations', {}).get('readOnlyHint'))
        purpose = purpose.replace('|', '\\|').replace('\n', ' ')
        rows.append(f"| `{name}` | {'Yes' if read_only else 'No'} | {purpose} |")
    return '\n'.join(rows) + '\n'


def expected(root=ROOT):
    """Map of claude/ relative path to the exact bytes the folder must hold."""
    mapping = {dest: (root / source).read_bytes() for dest, source in FILES.items()}
    mapping['.mcp.json'] = (json.dumps(
        {'mcpServers': {'vitae': {'type': 'http', 'url': CLAUDE_URL}}}, indent=2) + '\n').encode()
    for tree in TREES:
        for source in sorted((root / tree).rglob('*')):
            if source.is_file():
                mapping[str(source.relative_to(root))] = source.read_bytes()
    snapshot = catalog_snapshot(root)
    mapping.pop('skills/vitae/references/tools.json')
    mapping['skills/vitae/references/tools.md'] = directory_tools_md(snapshot).encode()
    # The directory copy of the skill is written for the connector's own list, not edited from the root one.
    mapping[SKILL] = (root / SKILL_TEMPLATE).read_bytes()
    return mapping


def check(root=ROOT):
    errors = []
    folder = root / FOLDER
    mapping = expected(root)
    for rel, data in mapping.items():
        target = folder / rel
        if not target.is_file() or target.read_bytes() != data:
            errors.append(f'{FOLDER}/{rel}: out of date, run python3 scripts/sync_claude.py')
    present = {str(p.relative_to(folder)) for p in folder.rglob('*') if p.is_file()}
    for rel in sorted(present - set(mapping) - {'README.md'}):
        errors.append(f'{FOLDER}/{rel}: not generated from the repository')
    if 'README.md' not in present:
        errors.append(f'{README}: missing')
    else:
        readme = ' '.join((folder / 'README.md').read_text().split())
        if not all(word in readme for word in NO_SECOND_AI_WORDS):
            errors.append(f'{README}: must state that no second AI model runs on this connector')
        if not all(word in readme for word in CONTACT_NOTICE_WORDS):
            errors.append(f'{README}: must state the source, legal basis and working removal route (vitae.ai/data-removal and support@vitae.ai) for business contact data; the Claude directory refuses contact tools without them')
    for rel in sorted(present):
        path = folder / rel
        if path.suffix.lower() not in ALLOWED:
            errors.append(f'{FOLDER}/{rel}: file type the Claude directory refuses from unverified organizations')
        elif path.suffix.lower() != '.png':
            content = path.read_text()
            if SCORING.search(content):
                errors.append(f'{FOLDER}/{rel}: mentions candidate scoring, ranking or screening, which the Claude directory refuses')
            if rel != 'README.md' and REMOVED_DIRECTORY_TOOLS.search(content):
                errors.append(f'{FOLDER}/{rel}: mentions a tool or action not exposed on the directory connector')
        if path.suffix.lower() in {'.json', '.yaml', '.yml'} and CREDENTIAL_READ.search(path.read_text()):
            errors.append(f'{FOLDER}/{rel}: reads a credential from the environment or a static header; the Claude directory refuses it (OAuth only, or a userConfig option with sensitive: true)')
    return errors


def sync(root=ROOT):
    folder = root / FOLDER
    for child in folder.iterdir() if folder.exists() else []:
        if child.name != 'README.md':
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    for rel, data in expected(root).items():
        target = folder / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


if __name__ == '__main__':
    sync()
    errors = check()
    print('\n'.join(errors) if errors else f'{FOLDER}/ is in sync')
    sys.exit(bool(errors))
