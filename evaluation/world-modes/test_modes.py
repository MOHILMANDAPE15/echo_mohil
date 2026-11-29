"""World-mode state and provenance contracts, not model historical-knowledge simulation."""
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'skills/echo/scripts'))
import intent
import validate_library
import library
spec=importlib.util.spec_from_file_location('world_state',ROOT/'skills/echo/scripts/state.py')
state=importlib.util.module_from_spec(spec);spec.loader.exec_module(state)


def fixture(parent,name='avery',mode='their_world',legacy=False,restricted=False):
    p=parent/name;p.mkdir(parents=True)
    manifest=dict(id=name,name=name.title(),type='public',schema_version=2,version=1,
                  source_policy='supplied-only' if restricted else 'public',coverage='Synthetic historical fixture only')
    if restricted:manifest['allowed_sources']=['S1']
    if not legacy:manifest['knowledge']=dict(default_mode=mode,as_of='1905-01-01',cutoff_basis='Chosen fictional era, supported 1900 record; later publication is not a later event.',subject_status='historical',event_cutoff_notes='Publication date differs from the described event date.')
    (p/'manifest.json').write_text(json.dumps(manifest))
    for rel in ['philosophy.md','psychology.md','emotions.md','experiences.md','.internal/changes.md','evidences/history/S1.md']:
        t=p/rel;t.parent.mkdir(parents=True,exist_ok=True);t.write_text('Synthetic source fixture.\n')
    source=dict(id='S1',title='2020 publication describing 1900 statement',date='2020-01-01',retrieved_at='2026-11-29',independence_chain='synthetic-record',locator='Synthetic retrospective, event 1900',evidence_path='evidences/history/S1.md',author='Fictional editor',target_attribution=name,account_type='third_party',context='Later publication about a pre-cutoff event, not a post-cutoff belief.')
    claim=dict(id='C1',text='Fictional person reportedly values deliberate review.',subject=name,topic='review',source_ids=['S1'],locator='Historical 1900 passage',date='1900-01-01',retrieved_at='2026-11-29',category='third_party_account',confidence_rationale='Synthetic attributed historical report, not truth certification',conflicts=[],period='1900')
    (p/'sources.jsonl').write_text(json.dumps(source)+'\n');(p/'claims.jsonl').write_text(json.dumps(claim)+'\n')
    return p


class WorldModeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.lib=self.root/'library'
        fixture(self.lib,'avery');fixture(self.lib,'blair','modernized');fixture(self.lib,'legacy',legacy=True);fixture(self.lib,'private',restricted=True)
    def tearDown(self):self.temp.cleanup()
    def chat(self,name='avery'):
        chat={'active':None,'adaptations':{}};state.transition(chat,'start',self.lib,name);return chat
    def test_default_and_create_flag_preserve_source_request(self):
        for request,mode in [('persona create Avery','their_world'),('persona create Avery --modernize','modernized'),('persona create Avery modernize','modernized'),('persona create Avery and modernize','modernized')]:
            result=intent.interpret(request,self.lib)
            self.assertEqual(result['action'],'create');self.assertEqual(result['target'],'Avery');self.assertEqual(result['default_knowledge_mode'],mode);self.assertFalse(result['executes_tools'])
        result=intent.interpret('persona create Avery using only this letter --modernize',self.lib)
        self.assertEqual(result['source_request'],'using only this letter');self.assertEqual(result['default_knowledge_mode'],'modernized')
        self.assertEqual(state.knowledge_status(self.chat(),self.lib)['mode'],'their_world')
        self.assertEqual(state.knowledge_status(self.chat('blair'),self.lib)['mode'],'modernized')
    def test_publish_new_modernized_profile_keeps_historical_basis(self):
        draft=fixture(self.root/'drafts','newmodern',mode='modernized')
        before=(draft/'claims.jsonl').read_bytes()
        result=library.publish(self.lib,draft,'create')
        self.assertFalse(result['activation_changed'])
        chat=self.chat('newmodern');info=state.knowledge_status(chat,self.lib)
        self.assertEqual(info['mode'],'modernized')
        self.assertEqual(info['as_of'],'1905-01-01')
        self.assertEqual((self.lib/'newmodern/claims.jsonl').read_bytes(),before)

    def test_reversible_mode_preserves_identity_preferences_and_base(self):
        chat=self.chat('private');state.transition(chat,'prefer',self.lib,key='length',value='short')
        identity=copy.deepcopy(chat['active']);before=library.hashes(self.lib)
        state.transition(chat,'modernize',self.lib);info=state.knowledge_status(chat,self.lib)
        self.assertEqual(info['mode'],'modernized');self.assertEqual(info['source_policy'],'supplied-only');self.assertEqual(info['allowed_sources'],['S1'])
        self.assertEqual(chat['active'],identity);self.assertEqual(chat['adaptations'],{'length':'short'})
        state.transition(chat,'their-world',self.lib);self.assertEqual(state.knowledge_status(chat,self.lib)['mode'],'their_world')
        self.assertEqual(library.hashes(self.lib),before)
    def test_same_target_switch_off_and_inactive_modernize(self):
        chat=self.chat();state.transition(chat,'modernize',self.lib);before=copy.deepcopy(chat)
        state.transition(chat,'start',self.lib,'avery');self.assertEqual(chat,before)
        state.transition(chat,'start',self.lib,'legacy');self.assertEqual(chat['knowledge_mode'],'their_world');self.assertFalse(chat['knowledge_mode_override'])
        state.transition(chat,'start',self.lib,'blair');self.assertEqual(chat['knowledge_mode'],'modernized')
        state.transition(chat,'off',self.lib);self.assertNotIn('knowledge_mode',chat);self.assertNotIn('knowledge_mode_override',chat);self.assertIsNone(state.knowledge_status(chat,self.lib))
        before=copy.deepcopy(chat)
        with self.assertRaises(ValueError):state.transition(chat,'modernize',self.lib)
        self.assertEqual(chat,before)
    def test_legacy_state_never_silently_adopts_modern_default(self):
        chat={'active':{'id':'blair','version':1},'adaptations':{}};before=copy.deepcopy(chat)
        self.assertEqual(state.knowledge_status(chat,self.lib)['mode'],'their_world')
        state.transition(chat,'start',self.lib,'blair');self.assertEqual(chat,before)
        legacy=state.knowledge_status(self.chat('legacy'),self.lib)
        self.assertIsNone(legacy['as_of']);self.assertIn('not established',legacy['cutoff_basis'])
    def test_version_pin_and_adopt_default_vs_explicit_override(self):
        plain=self.chat();override=self.chat();state.transition(override,'modernize',self.lib)
        draft=self.root/'draft/avery';shutil.copytree(self.lib/'avery',draft)
        m=json.loads((draft/'manifest.json').read_text());m['version']=2;m['knowledge']['as_of']='1910-01-01';m['knowledge']['default_mode']='modernized';(draft/'manifest.json').write_text(json.dumps(m));audit=draft/'.internal/changes.md';audit.write_text(audit.read_text()+'New scope reviewed.\n')
        library.publish(self.lib,draft,'update')
        self.assertEqual(state.knowledge_status(plain,self.lib)['as_of'],'1905-01-01')
        state.transition(plain,'adopt',self.lib,'avery');self.assertEqual(state.knowledge_status(plain,self.lib)['as_of'],'1910-01-01');self.assertEqual(plain['knowledge_mode'],'modernized');self.assertFalse(plain['knowledge_mode_override'])
        state.transition(override,'their-world',self.lib);state.transition(override,'adopt',self.lib,'avery');self.assertEqual(override['knowledge_mode'],'their_world');self.assertTrue(override['knowledge_mode_override'])
    def test_commands_do_not_capture_evidence_update_or_noncommands(self):
        for phrase in ['modernize',"get this person updated", "get this person updated to today's world", 'get this person updated to today’s world']:
            self.assertEqual(intent.interpret(phrase,self.lib,active=True)['action'],'modernize')
        for phrase in ['return to their world','back to their world']:
            self.assertEqual(intent.interpret(phrase,self.lib,active=True)['action'],'their-world')
        for phrase in ['Do not modernize','If I say modernize, what happens?','"modernize"','Modernize if I approve later','Get this person updated with this letter','Explain one modern topic']:
            self.assertEqual(intent.interpret(phrase,self.lib,active=True)['action'],'conversation')
        self.assertEqual(intent.interpret('Update Avery with this new evidence',self.lib,active=True)['action'],'update_draft')
        self.assertEqual(intent.interpret('update the skill',self.lib,active=True)['action'],'maintenance_blocked')
    def test_metadata_dates_are_validated_not_inferred_from_publication(self):
        p=self.lib/'avery';m=json.loads((p/'manifest.json').read_text());self.assertEqual(validate_library.validate(p),[])
        self.assertEqual(state.knowledge_status(self.chat(),self.lib)['as_of'],'1905-01-01')
        for key,value in [('default_mode','omniscient'),('as_of','1900-02-30'),('as_of','2020'),('cutoff_basis',''),('subject_status','immortal'),('event_cutoff_notes',42)]:
            bad=copy.deepcopy(m);bad['knowledge'][key]=value;(p/'manifest.json').write_text(json.dumps(bad))
            with self.subTest(key=key):self.assertTrue(validate_library.validate(p))
        (p/'manifest.json').write_text(json.dumps(m))
    def test_cli_inspects_mode_without_writes_and_keeps_scopes(self):
        directory=self.root/'state'
        def call(*args):return subprocess.run([sys.executable,str(ROOT/'skills/echo/scripts/state.py'),'--library',str(self.lib),'--state-dir',str(directory),'--session','check',*args],capture_output=True,text=True)
        self.assertEqual(call('--utterance','Talk to Private').returncode,0)
        before=library.hashes(self.lib)
        self.assertEqual(call('--utterance','modernize').returncode,0)
        snapshot=(directory/'check.json').read_bytes()
        reply=call('--utterance','show world mode');self.assertEqual(reply.returncode,0,reply.stderr);info=json.loads(reply.stdout)['knowledge']
        self.assertEqual(info['mode'],'modernized');self.assertEqual(info['allowed_sources'],['S1'])
        self.assertEqual((directory/'check.json').read_bytes(),snapshot);self.assertEqual(library.hashes(self.lib),before)
        self.assertEqual(call('--utterance','return to their world').returncode,0)

if __name__=='__main__':unittest.main()
