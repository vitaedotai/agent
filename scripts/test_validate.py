import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
from validate import validate, ROOT
from package import package
from sync_claude import DIRECTORY_TOOLS, DIRECTORY_URL

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)/'package'
        shutil.copytree(ROOT,self.root,ignore=shutil.ignore_patterns('.git','.venv','node_modules','.worktrees','.tmp','__pycache__','build'))
    def tearDown(self):
        self.temp.cleanup()
    def test_valid_package(self):
        self.assertEqual(validate(self.root),[])
    def test_broken_reference(self):
        (self.root/'README.md').write_text('[missing](does-not-exist.md)')
        self.assertTrue(any('broken' in error for error in validate(self.root)))

    def test_connector_drift(self):
        path=self.root/'.mcp.json'
        data=json.loads(path.read_text())
        data['mcpServers']['vitae']['url']='https://example.com/mcp'
        path.write_text(json.dumps(data))
        self.assertTrue(any('connector drift' in error for error in validate(self.root)))
    def test_native_manifest_version_drift(self):
        path=self.root/'.grok-plugin/plugin.json'
        data=json.loads(path.read_text()); data['version']='9.9.9'
        path.write_text(json.dumps(data))
        self.assertTrue(any('version drift' in error for error in validate(self.root)))
    def test_schema_tampering(self):
        path=self.root/'schemas/agent-plugin.schema.json'
        path.write_text(path.read_text()+' ')
        self.assertTrue(any('digest' in error for error in validate(self.root)))

    def test_claude_folder_drift(self):
        path=self.root/'claude/.mcp.json'
        path.write_text(path.read_text()+' ')
        self.assertTrue(any('out of date' in error for error in validate(self.root)))

    def test_claude_folder_ships_no_image(self):
        path=self.root/'claude/.claude-plugin/icon.png'
        path.write_bytes(b'\x89PNG')
        self.assertTrue(any('icon.png' in error for error in validate(self.root)))

    def test_claude_folder_copy_has_no_scoring_actions(self):
        folder=self.root/'claude'
        url=json.loads((folder/'.mcp.json').read_text())['mcpServers']['vitae']['url']
        self.assertEqual(url,DIRECTORY_URL)
        snapshot=json.loads((folder/'skills/vitae/references/tools.json').read_text())
        self.assertEqual(snapshot['endpoint'],DIRECTORY_URL)
        tools={t['name']:t for t in snapshot['tools']}
        self.assertEqual(list(tools),list(DIRECTORY_TOOLS))
        self.assertNotIn('ask_vitae',tools)
        for name,actions in DIRECTORY_TOOLS.items():
            if actions is None:
                continue
            props=tools[name]['inputSchema']['properties']
            self.assertEqual(props['action']['enum'],actions)
            self.assertEqual([v['title'] for v in props['input']['anyOf']],actions)
        text=json.dumps(snapshot)
        for word in ('get_best_matches','count_matches','search_candidates_semantic','minAcceptableScore','screeningQuestions'):
            self.assertNotIn(word,text)
        skill=(folder/'skills/vitae/SKILL.md').read_text()
        self.assertNotIn('ask_vitae',skill)
        self.assertNotIn('get_best_matches',skill)
        self.assertNotIn('search_candidates_semantic',skill)

    def test_claude_sync_fails_if_directory_tool_missing_from_snapshot(self):
        path=self.root/'skills/vitae/references/tools.json'
        data=json.loads(path.read_text())
        data['tools']=[t for t in data['tools'] if t['name']!='manage_work']
        path.write_text(json.dumps(data))
        self.assertTrue(any('missing directory tools' in error for error in validate(self.root)))

    def test_claude_folder_refuses_scoring_wording(self):
        path=self.root/'claude/README.md'
        path.write_text(path.read_text()+'\nRanks candidates by score.\n')
        self.assertTrue(any('scoring, ranking or screening' in error for error in validate(self.root)))

    def test_claude_folder_needs_ai_model_notice(self):
        path=self.root/'claude/README.md'
        path.write_text(path.read_text().replace('Another AI model writes','Some answers'))
        self.assertTrue(any('another AI model' in error for error in validate(self.root)))

    def test_claude_folder_refuses_scripts(self):
        (self.root/'claude/helper.py').write_text('print(1)')
        errors=validate(self.root)
        self.assertTrue(any('not generated' in error for error in errors))
        self.assertTrue(any('refuses' in error for error in errors))

    def test_missing_vitae_skill(self):
        (self.root/'skills/vitae/SKILL.md').unlink()
        self.assertTrue(any('catalog' in error for error in validate(self.root)))

    def test_unexpected_extra_skill(self):
        extra=self.root/'skills/candidate-outreach'
        extra.mkdir()
        shutil.copy(self.root/'skills/vitae/SKILL.md',extra/'SKILL.md')
        self.assertTrue(any('catalog' in error for error in validate(self.root)))

    def test_vitae_skill_cannot_link_outside_its_folder(self):
        path=self.root/'skills/vitae/SKILL.md'
        path.write_text(path.read_text()+'\n[other](../../README.md)\n')
        self.assertTrue(any('individual skill' in error for error in validate(self.root)))

    def test_claude_folder_cannot_read_credentials(self):
        path=self.root/'claude/.mcp.json'
        data=json.loads(path.read_text())
        data['mcpServers']['vitae']['headers']={'Authorization':'Bearer ${VITAE_API_KEY}'}
        path.write_text(json.dumps(data))
        self.assertTrue(any('reads a credential' in error for error in validate(self.root)))

    def test_grok_skills_must_match_catalog(self):
        path=self.root/'.grok-plugin/plugin.json'
        data=json.loads(path.read_text()); data['skills'].pop()
        path.write_text(json.dumps(data))
        self.assertTrue(any('Grok skills' in error for error in validate(self.root)))

    def test_upload_bundles_skills_and_connector_without_environment_files(self):
        tracked=[str(p.relative_to(self.root)) for p in self.root.rglob('*') if p.is_file()]
        tracked.append('skills/vitae/.env')
        with patch('package.subprocess.check_output',return_value='\0'.join(tracked)):
            output=package(self.root)
        with ZipFile(output) as archive:
            names=archive.namelist()
            self.assertIn('plugin.json',names)
            self.assertIn('mcp.json',names)
            server=json.loads(archive.read('mcp.json'))['mcpServers']['vitae']
            self.assertEqual(server['extensions']['com.openai']['auth'],{'type':'oauth','client':{'mode':'cimd'}})
            self.assertNotIn('extensions',json.loads((self.root/'mcp.json').read_text())['mcpServers']['vitae'])
            self.assertEqual(sum(name.endswith('/SKILL.md') for name in names),1)
            self.assertIn('skills/vitae/SKILL.md',names)
            self.assertNotIn('skills/vitae/.env',names)
            self.assertFalse(any(name.startswith('scripts/') for name in names))

if __name__=="__main__":
    unittest.main()
