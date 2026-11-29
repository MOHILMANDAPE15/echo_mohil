import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class OnboardingTests(unittest.TestCase):
    def test_each_host_welcome_and_existing_data(self):
        for host,folder,invocation in [('codex','.agents','$echo help'),('claude','.claude','/echo help')]:
            with self.subTest(host=host), tempfile.TemporaryDirectory() as tmp:
                project=Path(tmp)
                for directory in ['echoes','chat-state','echo-drafts']:
                    (project/directory).mkdir()
                    (project/directory/'existing.txt').write_text('keep existing user data')
                cmd=[sys.executable,str(ROOT/'scripts/install_project.py'),'--project',tmp,'--host',host]
                result=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                target=project/folder/'skills/echo'
                self.assertTrue((target/'SKILL.md').exists())
                self.assertIn(invocation,result.stdout)
                self.assertIn('Next step for the user: start a new chat',result.stdout)
                self.assertNotIn('not been verified',result.stdout)
                self.assertIn((target/'templates/welcome.txt').read_text(),result.stdout)
                self.assertEqual(result.stdout.count('What would you like to do first?'),1)
                self.assertNotIn('\u2014',result.stdout)
                before={str(p.relative_to(project)):p.read_bytes() for p in project.rglob('*') if p.is_file()}
                again=subprocess.run(cmd,capture_output=True,text=True)
                self.assertNotEqual(again.returncode,0)
                self.assertNotIn('You can ask me to:',again.stdout)
                after={str(p.relative_to(project)):p.read_bytes() for p in project.rglob('*') if p.is_file()}
                self.assertEqual(before,after)
                for directory in ['echoes','chat-state','echo-drafts']:
                    self.assertEqual((project/directory/'existing.txt').read_text(),'keep existing user data')
                    self.assertIn(directory,result.stdout)
                    # User data stays outside the replaceable skill folder.
                    self.assertFalse((target/directory).exists())

    def test_legacy_persona_install_is_backed_up_only_on_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            project=Path(tmp)
            legacy=project/'.claude/skills/persona';legacy.mkdir(parents=True);(legacy/'SKILL.md').write_text('old skill')
            library=project/'persona-library/rhea';library.mkdir(parents=True);(library/'manifest.json').write_text('{}')
            cmd=[sys.executable,str(ROOT/'scripts/install_project.py'),'--project',tmp,'--host','claude']
            refused=subprocess.run(cmd,capture_output=True,text=True)
            self.assertNotEqual(refused.returncode,0);self.assertIn('--replace-legacy',refused.stderr)
            self.assertTrue((legacy/'SKILL.md').exists());self.assertFalse((project/'.claude/skills/echo').exists())
            done=subprocess.run(cmd+['--replace-legacy'],capture_output=True,text=True)
            self.assertEqual(done.returncode,0,done.stderr)
            self.assertFalse(legacy.exists());self.assertTrue((project/'.claude/skills/echo/SKILL.md').exists())
            backups=list((project/'echo-backups').iterdir())
            self.assertEqual(len(backups),1);self.assertEqual((backups[0]/'SKILL.md').read_text(),'old skill')
            # Existing saved data keeps its old folder; no new empty library is created beside it.
            self.assertEqual((library/'manifest.json').read_text(),'{}')
            self.assertFalse((project/'echoes').exists());self.assertIn('persona-library',done.stdout)

    def test_cli_help_has_no_install_side_effect(self):
        with tempfile.TemporaryDirectory() as tmp:
            result=subprocess.run([sys.executable,str(ROOT/'scripts/install_project.py'),'--help'],cwd=tmp,capture_output=True,text=True)
            self.assertEqual(result.returncode,0)
            self.assertIn('--host {codex,claude}',result.stdout)
            self.assertEqual(list(Path(tmp).iterdir()),[])

if __name__=='__main__':unittest.main()
