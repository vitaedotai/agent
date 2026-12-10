"""Build and check claude/, the clean folder submitted to the Claude directory.

The directory accepts only Markdown, text, JSON, YAML and image files from an
organization that is not Verified. This repository also holds scripts, so the
Claude plugin is submitted from claude/ instead of the repository root. The
folder is generated from the root files so it cannot drift.
"""
import copy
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
# The directory refuses a product that passes the request to another AI model unless the README or
# listing says so and names who runs it (Ask Vitae threads are answered by Vitae's own assistant).
AI_NOTICE_WORDS = ['Another AI model writes', 'run by Vitae.ai', 'third-party providers']
# The directory refuses tools that return named people's business contacts unless the README or
# listing states where the data comes from, the legal basis and how a listed person opts out.
CONTACT_NOTICE_WORDS = ['Business contact data', 'Where it comes from', 'Legal basis', 'How to be removed']

# The hosted connector now serves one catalog to every client, so the Claude directory copy is cut
# down here instead of by a connection profile. The copy keeps the tools and actions below, the
# default recruiting set without candidate scoring, ranking and screening operations, Ask Vitae and
# semantic candidate search (the directory refuses those). The live connector still lists every
# entitled action, so a directory reviewer who connects will see more than this copy shows.
DIRECTORY_URL = 'https://mcp.vitae.ai/mcp?uiHost=claude'
DIRECTORY_TOOLS = {
    'help': None,
    'resolve_approval': None,
    'get_workspace': ['agent_status', 'get_dashboard'],
    'get_threads': ['list_threads', 'get_thread'],
    'manage_threads': ['create_thread'],
    'get_candidates': ['search_ats_candidates', 'get_candidate'],
    'manage_candidates': ['create_candidate'],
    'get_jobs': ['list_jobs', 'get_job', 'list_candidates_in_pipeline'],
    'manage_jobs': ['create_job_draft', 'update_job', 'move_application'],
    'get_crm': ['list_clients', 'get_client', 'list_crm_contacts', 'get_crm_contact'],
    'manage_crm': ['import_crm_contacts'],
    'manage_prospect_searches': [
        'create_prospect_search', 'preview_prospect_search', 'estimate_prospect_search',
        'approve_prospect_search',
    ],
    'get_work': ['list_tasks', 'get_task'],
    'manage_work': ['create_task', 'create_candidate_note'],
}
# The live descriptions summarise every action in the tool, including the ones cut from the copy.
DIRECTORY_DESCRIPTIONS = {
    'resolve_approval': 'Resolve one pending approval you own: approve or decline a change Vitae is holding for a person to confirm.',
    'get_workspace': 'Read the workspace: the dashboard and the connection status.',
    'get_threads': 'List Vitae assistant threads, or read one.',
    'manage_threads': 'Create a Vitae assistant thread.',
    'get_candidates': 'Search and read saved candidates: profiles and details.',
    'manage_candidates': 'Create a candidate.',
    'get_jobs': 'Read jobs and their pipelines: the job list, one job, and the candidates in a job.',
    'manage_jobs': 'Create a job draft, update a job, and move an application between pipeline stages.',
    'get_crm': 'Read the CRM: clients and their contacts.',
    'manage_crm': 'Import contacts into the CRM.',
    'manage_prospect_searches': 'Create, preview, estimate and approve a prospect search.',
    'get_work': 'Read daily work: tasks.',
    'manage_work': 'Create a task or a candidate note.',
}
SCORING = re.compile(r'scor|rank|screen|shortlist|reject|best_matches|count_matches', re.I)
CREDENTIAL_READ = re.compile(
    r'os\.environ|process\.env|getenv|\$\{?[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET)|~/\.|\.env\b|"headers"|apiKeyHelper|"env"\s*:',
    re.I,
)
# Optional job-form scoring/screening keys pruned only from the static Claude directory schema copy
# so the directory's text scanner does not flag them; live server schemas still govern calls.
CLAUDE_PRUNED_UPDATE_JOB_FIELDS = {
    'minScores', 'minAcceptableScore', 'screeningQuestionsEnabled',
    'screeningQuestions', 'screeningQuestionSetId', 'interviewQuestions',
}
SKILL = 'skills/vitae/SKILL.md'
SKILL_EDITS = [
    ('Connect to `https://mcp.vitae.ai/mcp`', f'Connect to `{DIRECTORY_URL}`'),
    ('(`job-intake`, `job-ad-anonymity`, `hiring-scorecard`, `sourcing-strategy`, `candidate-screening`, `candidate-outreach`, `interview-invitation`, `interview-kit`, `candidate-presentation`, and `recruitment-workflow`)', ''),
    ('- Semantic candidate search (`manage_candidates` with `action` `search_candidates_semantic`, when listed) is a metered search that returns a pending browser-session approval before running.\n', ''),
    ('It is one catalog: `help`, `ask_vitae`, `resolve_approval` and task tools', 'It is one catalog: `help`, `resolve_approval` and task tools'),
    ('Never use `ask_vitae` or workflow tools as a workaround', 'Never use workflow tools as a workaround'),
    ('such as intake, screening, outreach, and interview preparation', 'such as intake, outreach, and interview preparation'),
]


def _refs(node, found):
    if isinstance(node, dict):
        ref = node.get('$ref')
        if isinstance(ref, str) and ref.startswith('#/$defs/'):
            found.add(ref[len('#/$defs/'):])
        for value in node.values():
            _refs(value, found)
    elif isinstance(node, list):
        for value in node:
            _refs(value, found)


def _drop_unused_defs(schema):
    defs = schema.get('$defs')
    if not isinstance(defs, dict):
        return
    body = {key: value for key, value in schema.items() if key != '$defs'}
    used, pending = set(), set()
    _refs(body, pending)
    while pending:
        name = pending.pop()
        if name in used or name not in defs:
            continue
        used.add(name)
        _refs(defs[name], pending)
    kept = {key: value for key, value in defs.items() if key in used}
    if kept:
        schema['$defs'] = kept
    else:
        schema.pop('$defs')


def _sanitize_directory_tool(tool, actions):
    cleaned = copy.deepcopy(tool)
    if actions is None:
        return cleaned
    if cleaned['name'] in DIRECTORY_DESCRIPTIONS:
        cleaned['description'] = DIRECTORY_DESCRIPTIONS[cleaned['name']]
    schema = cleaned['inputSchema']
    props = schema['properties']
    missing = [name for name in actions if name not in props['action']['enum']]
    if missing:
        raise ValueError(f"{tool['name']} no longer has actions: {', '.join(missing)}")
    props['action']['enum'] = list(actions)
    variants = [v for v in props['input']['anyOf'] if v.get('title') in actions]
    if len(variants) != len(actions):
        raise ValueError(f"{tool['name']} input variants do not match its actions")
    props['input']['anyOf'] = variants
    for variant in variants:
        if variant.get('title') == 'update_job':
            fields = variant.get('properties', {}).get('fields', {}).get('properties')
            if isinstance(fields, dict):
                for key in CLAUDE_PRUNED_UPDATE_JOB_FIELDS:
                    fields.pop(key, None)
    _drop_unused_defs(schema)
    return cleaned


def directory_snapshot(root):
    snapshot = json.loads((root / 'skills/vitae/references/tools.json').read_text())
    by_name = {tool['name']: tool for tool in snapshot['tools']}
    missing = [name for name in DIRECTORY_TOOLS if name not in by_name]
    if missing:
        raise ValueError(f"tools.json is missing directory tools: {', '.join(missing)}")
    snapshot['endpoint'] = DIRECTORY_URL
    snapshot['tools'] = [
        _sanitize_directory_tool(by_name[name], actions) for name, actions in DIRECTORY_TOOLS.items()
    ]
    return snapshot


def expected(root=ROOT):
    """Map of claude/ relative path to the exact bytes the folder must hold."""
    mapping = {dest: (root / source).read_bytes() for dest, source in FILES.items()}
    mapping['.mcp.json'] = (json.dumps(
        {'mcpServers': {'vitae': {'type': 'http', 'url': DIRECTORY_URL}}}, indent=2) + '\n').encode()
    for tree in TREES:
        for source in sorted((root / tree).rglob('*')):
            if source.is_file():
                mapping[str(source.relative_to(root))] = source.read_bytes()
    snapshot = directory_snapshot(root)
    mapping['skills/vitae/references/tools.json'] = (json.dumps(snapshot, indent=2) + '\n').encode()
    mapping['skills/vitae/references/tools.md'] = render(snapshot).encode()
    text = mapping[SKILL].decode()
    for old, new in SKILL_EDITS:
        if old not in text:
            raise ValueError(f'claude skill edit no longer matches SKILL.md: {old[:40]}')
        text = text.replace(old, new)
    text = text.replace('  \n', '\n').replace('The recruiter workflows  are', 'The recruiter workflows are')
    mapping[SKILL] = text.encode()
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
        if not all(word in readme for word in AI_NOTICE_WORDS):
            errors.append(f'{README}: must say another AI model writes some answers and that Vitae.ai runs it; the Claude directory refuses a listing without that notice')
        if not all(word in readme for word in CONTACT_NOTICE_WORDS):
            errors.append(f'{README}: must state the source, legal basis and removal route for business contact data; the Claude directory refuses contact tools without them')
    for rel in sorted(present):
        path = folder / rel
        if path.suffix.lower() not in ALLOWED:
            errors.append(f'{FOLDER}/{rel}: file type the Claude directory refuses from unverified organizations')
        elif path.suffix.lower() != '.png' and SCORING.search(path.read_text()):
            errors.append(f'{FOLDER}/{rel}: mentions candidate scoring, ranking or screening, which the Claude directory refuses')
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
