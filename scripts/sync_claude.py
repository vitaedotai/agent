"""Build and check claude/, the clean folder submitted to the Claude directory.

The directory accepts only Markdown, text, JSON, YAML and image files from an
organization that is not Verified. This repository also holds scripts, so the
Claude plugin is submitted from claude/ instead of the repository root. The
folder is generated from the root files so it cannot drift.
"""
import filecmp
import json
import re
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
FOLDER = 'claude'
FILES = {'.claude-plugin/plugin.json': '.claude-plugin/plugin.json', '.claude-plugin/icon.png': '.claude-plugin/icon.png', '.mcp.json': '.mcp.json', 'LICENSE.txt': 'LICENSE'}
TREES = ['skills/vitae']
ALLOWED = {'.md', '.txt', '.json', '.yaml', '.yml', '.png'}
README = 'claude/README.md'
# The directory reports tools and skills that score, rank or screen candidates.
SCORING = re.compile(r'get_best_matches|count_matches|scoreMin|scoreMax|includeMatches|match score|ranked by|\bshortlist', re.I)


def expected(root=ROOT):
    """Map of claude/ relative path to its source file in the repository."""
    mapping = {dest: root / source for dest, source in FILES.items()}
    for tree in TREES:
        for source in sorted((root / tree).rglob('*')):
            if source.is_file():
                mapping[str(source.relative_to(root))] = source
    return mapping


def check(root=ROOT):
    errors = []
    folder = root / FOLDER
    mapping = expected(root)
    for rel, source in mapping.items():
        target = folder / rel
        if not target.is_file() or not filecmp.cmp(source, target, shallow=False):
            errors.append(f'{FOLDER}/{rel}: out of date, run python3 scripts/sync_claude.py')
    present = {str(p.relative_to(folder)) for p in folder.rglob('*') if p.is_file()}
    for rel in sorted(present - set(mapping) - {'README.md'}):
        errors.append(f'{FOLDER}/{rel}: not generated from the repository')
    if 'README.md' not in present:
        errors.append(f'{README}: missing')
    for rel in sorted(present):
        if Path(rel).suffix.lower() not in ALLOWED:
            errors.append(f'{FOLDER}/{rel}: file type the Claude directory refuses from unverified organizations')
    for rel in sorted(present):
        if Path(rel).suffix.lower() in {'.md', '.json'} and rel != 'README.md':
            hit = SCORING.search((folder / rel).read_text())
            if hit:
                errors.append(f'{FOLDER}/{rel}: mentions candidate scoring or ranking ({hit.group(0)}), which the Claude directory refuses')
    return errors


def sync(root=ROOT):
    folder = root / FOLDER
    for child in folder.iterdir() if folder.exists() else []:
        if child.name != 'README.md':
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    for rel, source in expected(root).items():
        target = folder / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


if __name__ == '__main__':
    sync()
    errors = check()
    print('\n'.join(errors) if errors else f'{FOLDER}/ is in sync')
    sys.exit(bool(errors))
