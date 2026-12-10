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
# The directory refuses a product that passes the request to another AI model unless the README or
# listing says so and names who runs it (Ask Vitae threads are answered by Vitae's own assistant).
AI_NOTICE_WORDS = ['Another AI model writes', 'run by Vitae.ai', 'third-party providers']
# The directory refuses tools that return named people's business contacts unless the README or
# listing states where the data comes from, the legal basis and how a listed person opts out.
CONTACT_NOTICE_WORDS = ['Business contact data', 'Where it comes from', 'Legal basis', 'How to be removed']

# Every connection lists one catalog of 39 tools (help, ask_vitae, resolve_approval and 36 task
# tools); profiles and toolsets no longer exist. This list is the published catalog
# (apps/docs/public/mcp-default-tools.json in Gateway-Ventures/vitae.ai); keep it in step with that file.
# uiHost=claude is still read: it binds the card domain for Claude.
CLAUDE_URL = 'https://mcp.vitae.ai/mcp?uiHost=claude'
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
SCORING = re.compile(r'scor|rank|screen|shortlist|reject|best_matches|count_matches', re.I)
CREDENTIAL_READ = re.compile(
    r'os\.environ|process\.env|getenv|\$\{?[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET)|~/\.|\.env\b|"headers"|apiKeyHelper|"env"\s*:',
    re.I,
)
SKILL = 'skills/vitae/SKILL.md'
# The static Claude copy carries the tool list (tools.md) but not the per-action input schemas
# (tools.json): those name candidate scoring, ranking and screening actions, which the Claude
# directory refuses in submitted text. The live connector and its `help` tool still govern calls.
SKILL_EDITS = [
    ('Connect to `https://mcp.vitae.ai/mcp`', f'Connect to `{CLAUDE_URL}`'),
    ('(`job-intake`, `job-ad-anonymity`, `hiring-scorecard`, `sourcing-strategy`, `candidate-screening`, `candidate-outreach`, `interview-invitation`, `interview-kit`, `candidate-presentation`, and `recruitment-workflow`)', ''),
    ('such as intake, screening, outreach, and interview preparation', 'such as intake, outreach, and interview preparation'),
]


def catalog_snapshot(root):
    snapshot = json.loads((root / 'skills/vitae/references/tools.json').read_text())
    names = [tool['name'] for tool in snapshot['tools']]
    if names != CATALOG_TOOLS:
        raise ValueError(f"tools.json must list exactly the {len(CATALOG_TOOLS)} catalog tools in order, got {len(names)}")
    snapshot['endpoint'] = CLAUDE_URL
    return snapshot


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
    mapping['skills/vitae/references/tools.md'] = render(snapshot, with_schemas=False).encode()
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
