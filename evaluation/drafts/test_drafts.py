"""Workflow/storage checks, not proof of factual grounding or arbitrary-agent compliance."""
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'skills/echo/scripts'))
import drafts
import library
import intent
sp=importlib.util.spec_from_file_location('draft_state',ROOT/'skills/echo/scripts/state.py');state=importlib.util.module_from_spec(sp);sp.loader.exec_module(state)

def candidate(parent,name='avery',kind='public'):
    p=parent/name;p.mkdir(parents=True)
    manifest=dict(id=name,name=name.title(),type=kind,schema_version=2,version=1,source_policy='supplied-only',allowed_sources=['S1'],coverage='Synthetic draft fixture')
    (p/'manifest.json').write_text(json.dumps(manifest))
    for rel in ['philosophy.md','psychology.md','emotions.md','experiences.md','.internal/changes.md','evidences/fixture/S1.md']:
        d=p/rel;d.parent.mkdir(parents=True,exist_ok=True);d.write_text('Synthetic fixture.\n')
    if kind in ('custom','fusion'):(p/'.internal/composition.md').write_text('Explicit fictional trait selected by user; no real-person evidence created.\n')
    source=dict(id='S1',title='Synthetic supplied note',date='2000-01-01',retrieved_at='2026-11-29',independence_chain='synthetic',locator='Test fixture',evidence_path='evidences/fixture/S1.md',author='Synthetic author',target_attribution=name,account_type='self_statement',context='Structural fixture, not a real person')
    claim=dict(id='C1',text='Fixture favors deliberate review.',subject=name,topic='review',source_ids=['S1'],locator='Synthetic note',date='2000-01-01',retrieved_at='2026-11-29',category='direct_statement',confidence_rationale='Synthetic evidence contract only',conflicts=[],period='2000')
    (p/'sources.jsonl').write_text(json.dumps(source)+'\n');(p/'claims.jsonl').write_text(json.dumps(claim)+'\n')
    return p

def grounding(kind):
    return dict(basis=drafts.BASIS[kind],summary='Reviewed synthetic sources/selected authored traits.',unresolved_requests=[],claims={'C1':'evidence_supported'})

class DraftTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.lib=self.root/'library';self.lib.mkdir();self.private=self.root/'draft-state'
    def tearDown(self):self.tmp.cleanup()
    def args(self,session='chat'):return (self.lib,self.private,session)
    def begin_create(self,kind='public',name='avery',session='chat'):
        return drafts.begin(*self.args(session),'create',name,'Create '+name,kind,name.title())
    def ready(self,p,kind='public',session='chat',scope=None):
        return drafts.review(*self.args(session),p,'Ready draft: deliberate review.',grounding(kind),scope)
    def update_candidate(self,name,kind,parent='edit'):
        p=self.root/parent/name;shutil.copytree(self.lib/name,p)
        m=json.loads((p/'manifest.json').read_text());m['version']+=1;(p/'manifest.json').write_text(json.dumps(m))
        history=p/'.internal/changes.md';history.write_text(history.read_text()+'Explicit updated review.\n')
        return p
    def test_multiturn_create_all_types_waits_for_reviewed_completion(self):
        for kind in drafts.KINDS:
            with self.subTest(kind=kind):
                self.begin_create(kind,kind,kind);p=candidate(self.root/'candidates',kind,kind)
                drafts.append(*self.args(kind),'I want direct answers, not empty reassurance.','Direct but evidence-grounded.')
                drafts.append(*self.args(kind),'Also keep answers concise.')
                record=drafts.inspect(*self.args(kind));self.assertEqual(record['revision'],3);self.assertEqual(len(record['requirements']),3)
                self.assertFalse((self.lib/kind).exists())
                with self.assertRaises(ValueError):drafts.finalize(*self.args(kind),"That's all, create it")
                self.ready(p,kind,kind)
                with self.assertRaises(ValueError):drafts.finalize(*self.args(kind),'')
                self.assertFalse((self.lib/kind).exists())
                result=drafts.finalize(*self.args(kind),"That's all, create it")
                self.assertFalse(result['activation_changed']);self.assertEqual(result['requested_after'],'none');self.assertTrue((self.lib/kind).exists())
    def test_append_invalidates_review_and_explicit_talk_is_separate(self):
        self.begin_create('custom');p=candidate(self.root/'candidates',kind='custom');self.ready(p,'custom')
        drafts.append(*self.args(),'Not finished: add careful questions.')
        with self.assertRaises(ValueError):drafts.finalize(*self.args(),'ready, let us talk',after='talk')
        self.assertFalse((self.lib/'avery').exists());self.ready(p,'custom')
        result=drafts.finalize(*self.args(),'ready, let us talk',after='talk')
        self.assertEqual(result['requested_after'],'talk');self.assertFalse(result['activation_changed'])
    def test_cancel_and_ordinary_conversation_cannot_write_base(self):
        p=candidate(self.root/'source');library.publish(self.lib,p,'create');before=library.hashes(self.lib)
        with self.assertRaises(ValueError):drafts.append(*self.args(),'Be like this next time')
        self.assertEqual(library.hashes(self.lib),before)
        drafts.begin(*self.args(),'update','avery','Update Avery with new evidence')
        drafts.append(*self.args(),'I may want to change this, still considering.')
        result=drafts.cancel(*self.args(),'Cancel the update')
        self.assertFalse(result['live_library_changed']);self.assertEqual(library.hashes(self.lib),before)
        with self.assertRaises(ValueError):drafts.finalize(*self.args(),'save')
    def test_updates_all_types_preserve_pin_until_requested_adoption(self):
        for kind in drafts.KINDS:
            with self.subTest(kind=kind):
                p=candidate(self.root/'start',kind,kind);library.publish(self.lib,p,'create')
                chat={'active':None,'adaptations':{}};state.transition(chat,'start',self.lib,kind);state.transition(chat,'modernize',self.lib)
                pinned=copy.deepcopy(chat);base=library.hashes(self.lib/kind)
                drafts.begin(*self.args(kind),'update',kind,'Update '+kind+' with this evidence')
                edit=self.update_candidate(kind,kind);self.ready(edit,kind,kind)
                result=drafts.finalize(*self.args(kind),'Finish the update and use it',after='adopt')
                self.assertEqual(result['requested_after'],'adopt');self.assertEqual(chat,pinned)
                self.assertEqual(library.hashes(self.lib/'.versions'/kind/'1'),base)
                self.assertTrue(Path(state.transition(chat,'resolve',self.lib)).as_posix().endswith('/1'))
                state.transition(chat,'adopt',self.lib,kind);self.assertEqual(chat['active']['version'],2);self.assertEqual(chat['knowledge_mode'],'modernized')
    def test_grounding_review_rejects_unsupported_real_traits_but_allows_authored_custom(self):
        self.begin_create();p=candidate(self.root/'real');bad=grounding('public');bad['unresolved_requests']=['User wants unsupported historical belief']
        with self.assertRaises(ValueError):drafts.review(*self.args(),p,'Ready',bad)
        bad=grounding('public');bad['claims']={'C1':'desired_trait'}
        with self.assertRaises(ValueError):drafts.review(*self.args(),p,'Ready',bad)
        bad=grounding('custom')
        with self.assertRaises(ValueError):drafts.review(*self.args(),p,'Ready',bad)
        self.assertFalse((self.lib/'avery').exists())
        self.begin_create('custom','invented','fiction');fiction=candidate(self.root/'fiction','invented','custom');self.ready(fiction,'custom','fiction')
        drafts.finalize(*self.args('fiction'),'save');self.assertTrue((self.lib/'invented').exists())
    def test_candidate_invalid_or_changed_after_review_never_publishes(self):
        self.begin_create();p=candidate(self.root/'draft');raw=(p/'claims.jsonl').read_text();(p/'claims.jsonl').write_text(raw.replace('"S1"','"missing"'))
        with self.assertRaises(ValueError):self.ready(p)
        (p/'claims.jsonl').write_text(raw);record=self.ready(p)
        (Path(record['review']['candidate'])/'philosophy.md').write_text('Changed after review')
        with self.assertRaises(ValueError):drafts.finalize(*self.args(),'save')
        self.assertFalse((self.lib/'avery').exists())
    def test_stale_base_and_atomic_expected_hash_guard(self):
        p=candidate(self.root/'draft');library.publish(self.lib,p,'create')
        drafts.begin(*self.args(),'update','avery','Update Avery');edit=self.update_candidate('avery','public');self.ready(edit)
        (self.lib/'avery/philosophy.md').write_text('Another update changed the base')
        before=library.hashes(self.lib)
        with self.assertRaises(ValueError):drafts.finalize(*self.args(),'save')
        self.assertEqual(library.hashes(self.lib),before)
        with self.assertRaises(ValueError):library.publish(self.lib,edit,'update',expected_hashes={})
        self.assertEqual(library.hashes(self.lib),before)
    def test_source_scope_change_needs_explicit_authorization(self):
        p=candidate(self.root/'start');library.publish(self.lib,p,'create');drafts.begin(*self.args(),'update','avery','Update Avery')
        edit=self.update_candidate('avery','public');m=json.loads((edit/'manifest.json').read_text());m['source_policy']='public';(edit/'manifest.json').write_text(json.dumps(m))
        before=library.hashes(self.lib);self.ready(edit)
        with self.assertRaises(ValueError):drafts.finalize(*self.args(),'save')
        self.assertEqual(library.hashes(self.lib),before)
        self.ready(edit,scope='User explicitly permits public research for this update')
        drafts.finalize(*self.args(),'save');self.assertEqual(json.loads((self.lib/'avery/manifest.json').read_text())['source_policy'],'public')
    def test_session_isolation_and_identity_guard(self):
        self.begin_create();self.begin_create('private','blair','other')
        with self.assertRaises(ValueError):self.begin_create('custom','new')
        with self.assertRaises(ValueError):drafts.begin(self.lib,self.lib/'private','third','create','third','Create third','custom','Third')
        wrong=candidate(self.root/'wrong','blair','private')
        with self.assertRaises(ValueError):self.ready(wrong)
        self.assertEqual(drafts.inspect(*self.args('other'))['persona_id'],'blair')
    def test_intent_draft_controls_do_not_steal_modes_or_maintenance(self):
        self.assertEqual(intent.interpret('Update Avery with this letter',self.lib,active=True)['action'],'update_draft')
        self.assertEqual(intent.interpret('update the skill',self.lib,active=True)['action'],'maintenance_blocked')
        self.assertEqual(intent.interpret('modernize',self.lib,active=True)['action'],'modernize')
        self.assertEqual(intent.interpret('save',self.lib,active=True)['action'],'conversation')
        self.assertEqual(intent.interpret('be like this next time',self.lib,active=True)['action'],'conversation')
        self.assertEqual(intent.interpret('create Avery --modernize',self.lib)['default_knowledge_mode'],'modernized')

if __name__=='__main__':unittest.main()
