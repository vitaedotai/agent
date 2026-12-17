import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
from validate import validate, ROOT
from package import package
from sync_claude import CATALOG_TOOLS, CLAUDE_URL, DIRECTORY_TOOLS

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

    def test_claude_folder_uses_the_directory_connector_without_profiles(self):
        folder=self.root/'claude'
        url=json.loads((folder/'.mcp.json').read_text())['mcpServers']['vitae']['url']
        self.assertEqual(url,'https://mcp.vitae.ai/mcp/claude')
        self.assertEqual(url,CLAUDE_URL)
        self.assertNotIn('profile',url)
        self.assertEqual(len(CATALOG_TOOLS),39)
        listing=(folder/'skills/vitae/references/tools.md').read_text()
        listed=[name for name,_,_,_ in DIRECTORY_TOOLS]
        self.assertEqual(listed,['help','get_workspace','get_candidates','get_jobs','manage_jobs','get_crm','get_work','manage_work'])
        for name in listed:
            self.assertIn(f'| `{name}` |',listing)
        # The directory connector offers neither these tools nor their wording.
        for name in ['ask_vitae','resolve_approval','get_threads','manage_threads','manage_candidates','manage_crm','manage_prospect_searches','get_outreach','manage_campaigns','send_messages','get_signals','manage_signals','get_reports','manage_marketing']:
            self.assertNotIn(f'`{name}`',listing)
        for text in [(folder/'skills/vitae/SKILL.md').read_text(),listing]:
            self.assertNotRegex(text,r'(?i)ask_vitae|resolve_approval|get_threads|manage_threads|manage_candidates|manage_crm|manage_prospect_searches|send_messages|manage_campaigns|semantic|best matches')
        for text in [(folder/'skills/vitae/SKILL.md').read_text(),listing,(folder/'README.md').read_text()]:
            self.assertNotRegex(text,r'(?i)profile=|toolset|default profile|full profile')
        self.assertFalse((folder/'skills/vitae/references/tools.json').exists())

    def test_catalog_snapshot_names_only_real_tools(self):
        snapshot=json.loads((self.root/'skills/vitae/references/tools.json').read_text())
        self.assertEqual([t['name'] for t in snapshot['tools']],CATALOG_TOOLS)
        for tool in snapshot['tools']:
            if tool['name'] not in {'help','ask_vitae','resolve_approval'}:
                self.assertEqual(sorted(tool['inputSchema']['properties']),['action','input','requestId'] if 'requestId' in tool['inputSchema']['properties'] else ['action','input'])

    def test_skill_calls_task_tools_with_action_and_input(self):
        text=(self.root/'skills/vitae/SKILL.md').read_text()
        self.assertIn('`get_candidates` with `action` set to `get_candidate`',text)
        self.assertNotRegex(text,r'(?i)profile=|toolset|default profile|full profile')

    def test_claude_sync_fails_if_catalog_tool_missing_from_snapshot(self):
        path=self.root/'skills/vitae/references/tools.json'
        data=json.loads(path.read_text())
        data['tools']=[t for t in data['tools'] if t['name']!='manage_jobs']
        path.write_text(json.dumps(data))
        self.assertTrue(any('catalog tools' in error for error in validate(self.root)))

    def test_claude_folder_refuses_scoring_wording(self):
        path=self.root/'claude/README.md'
        path.write_text(path.read_text()+'\nRanks candidates by score.\n')
        self.assertTrue(any('scoring, ranking or screening' in error for error in validate(self.root)))

    def test_claude_folder_needs_no_second_ai_notice(self):
        path=self.root/'claude/README.md'
        path.write_text(path.read_text().replace('Does not pass requests to another AI model','Some answers'))
        self.assertTrue(any('no second AI model' in error for error in validate(self.root)))

    def test_claude_folder_needs_working_removal_route(self):
        path=self.root/'claude/README.md'
        path.write_text(path.read_text().replace('vitae.ai/data-removal','vitae.ai/trust#documents'))
        self.assertTrue(any('vitae.ai/data-removal' in error for error in validate(self.root)))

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
