import importlib.util,json,shutil,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
BASE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BASE/'skills/echo/scripts'))
import library as lib
sp=importlib.util.spec_from_file_location('full_state',BASE/'skills/echo/scripts/state.py');state=importlib.util.module_from_spec(sp);sp.loader.exec_module(state)

def make_draft(parent,name='avery',version=1,kind='private'):
 root=Path(parent)/name;root.mkdir(parents=True)
 manifest={'id':name,'name':name.title(),'type':kind,'version':version,'source_policy':'supplied-only','allowed_sources':['S1'],'coverage':'Synthetic structural fixture only'}
 (root/'manifest.json').write_text(json.dumps(manifest))
 source={'id':'S1','locator':'synthetic supplied source','title':'Fixture note','date':'2025-01-10','retrieved_at':'2026-11-29','independence_chain':'synthetic-note-1'}
 claim={'id':'C1','text':'The fictional fixture prefers written proposals for policy reviews.','subject':name,'topic':'review','source_ids':['S1'],'locator':'fixture note','date':'2025-01-10','retrieved_at':'2026-11-29','category':'direct_statement','confidence_rationale':'Synthetic source-contract test, not a real person.','conflicts':[],'period':'2025'}
 (root/'sources.jsonl').write_text(json.dumps(source)+'\n');(root/'claims.jsonl').write_text(json.dumps(claim)+'\n')
 for relative,text in [('overview.md','Fictional fixture, not a real person.'),('timeline.md','2025 fixture note.'),('topics/index.md','Review: C1.'),('periods/index.md','2025: C1.'),('evidence/S1.md','Synthetic supplied statement.'),('history/changes.md','Version 1 created from synthetic supplied source.\n')]:
  p=root/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 if kind in ('custom','fusion'):(root/'composition.md').write_text('Fictional selected trait: written review, source avery@1 C1. Visual examples permitted for visual questions; no source persona modified.\n')
 return root

def update_draft(parent,current):
 root=Path(parent)/current.name;shutil.copytree(current,root)
 m=json.loads((root/'manifest.json').read_text());m['version']+=1;(root/'manifest.json').write_text(json.dumps(m))
 p=root/'history/changes.md';p.write_text(p.read_text()+f"Version {m['version']}: explicit fixture update.\n")
 (root/'overview.md').write_text('Updated fictional fixture coverage, no change of identity.\n')
 return root

class LifecycleTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name);self.library=self.base/'library'
  self.draft=make_draft(self.base/'draft1');lib.publish(self.library,self.draft,'create')
 def tearDown(self):self.tmp.cleanup()
 def test_create_persists_and_duplicate_refused(self):
  self.assertEqual(lib.hashes(self.library/'avery'),lib.hashes(self.draft))
  with self.assertRaises(FileExistsError):lib.publish(self.library,self.draft,'create')
  (self.draft/'overview.md').write_text('Changed outside draft')
  self.assertNotEqual((self.library/'avery/overview.md').read_text(),'Changed outside draft')
 def test_versioned_update_pin_and_explicit_adoption(self):
  old=lib.hashes(self.library/'avery');chat={'active':None,'adaptations':{}}
  state.transition(chat,'start',self.library,'avery')
  draft=update_draft(self.base/'draft2',self.library/'avery');result=lib.publish(self.library,draft,'update')
  self.assertEqual(result['version'],2);self.assertEqual(lib.hashes(self.library/'.versions/avery/1'),old)
  self.assertEqual(chat['active']['version'],1)
  self.assertEqual(state.transition(chat,'resolve',self.library),str((self.library/'.versions/avery/1').resolve()))
  state.transition(chat,'start',self.library,'avery');self.assertEqual(chat['active']['version'],1)
  state.transition(chat,'adopt',self.library,'avery');self.assertEqual(chat['active']['version'],2)
 def test_invalid_update_keeps_current_and_provenance(self):
  old=lib.hashes(self.library/'avery');draft=update_draft(self.base/'bad',self.library/'avery')
  c=json.loads((draft/'claims.jsonl').read_text());c['source_ids']=['missing'];(draft/'claims.jsonl').write_text(json.dumps(c)+'\n')
  with self.assertRaises(ValueError):lib.publish(self.library,draft,'update')
  self.assertEqual(lib.hashes(self.library/'avery'),old)
 def test_scope_change_requires_explicit_authorization_flag(self):
  old=lib.hashes(self.library/'avery');draft=update_draft(self.base/'scope',self.library/'avery')
  m=json.loads((draft/'manifest.json').read_text());m['allowed_sources'].append('S2');(draft/'manifest.json').write_text(json.dumps(m))
  with self.assertRaises(ValueError):lib.publish(self.library,draft,'update')
  self.assertEqual(lib.hashes(self.library/'avery'),old)
  self.assertEqual(lib.publish(self.library,draft,'update',allow_scope_change=True)['version'],2)
 def test_commit_failure_rolls_back_and_preserves_snapshot(self):
  old=lib.hashes(self.library/'avery');draft=update_draft(self.base/'retry',self.library/'avery');real_rename=lib.os.rename
  def fail_commit(src,dst):
   if Path(src).parent.name=='candidate':raise OSError('injected commit failure')
   return real_rename(src,dst)
  with patch.object(lib.os,'rename',side_effect=fail_commit):
   with self.assertRaises(OSError):lib.publish(self.library,draft,'update')
  self.assertEqual(lib.hashes(self.library/'avery'),old)
  self.assertEqual(lib.hashes(self.library/'.versions/avery/1'),old)
  self.assertEqual(lib.publish(self.library,draft,'update')['version'],2)
 def test_recoverable_delete_exact_target_and_active_cleanup(self):
  other=make_draft(self.base/'other','other');lib.publish(self.library,other,'create');other_hash=lib.hashes(self.library/'other')
  draft=update_draft(self.base/'v2',self.library/'avery');lib.publish(self.library,draft,'update')
  chat={'active':None,'adaptations':{}};state.transition(chat,'start',self.library,'avery');old=lib.hashes(self.library/'avery')
  result=lib.delete(self.library,'avery')
  self.assertFalse((self.library/'avery').exists());self.assertEqual(lib.hashes(Path(result['recoverable_path'])),old)
  self.assertTrue((self.library/'.versions/avery/1/manifest.json').exists());self.assertEqual(lib.hashes(self.library/'other'),other_hash)
  with self.assertRaises(ValueError):state.transition(chat,'resolve',self.library)
  state.transition(chat,'end',self.library);self.assertIsNone(chat['active'])
 def test_custom_fusion_sources_unchanged_and_one_active(self):
  old=lib.hashes(self.library/'avery')
  custom=make_draft(self.base/'custom-draft','custom',kind='custom');lib.publish(self.library,custom,'create')
  fusion=make_draft(self.base/'fusion-draft','fusion',kind='fusion');lib.publish(self.library,fusion,'create')
  self.assertEqual(lib.hashes(self.library/'avery'),old)
  chat={'active':None,'adaptations':{}};state.transition(chat,'start',self.library,'avery');state.transition(chat,'start',self.library,'fusion')
  self.assertEqual(chat['active'],{'id':'fusion','version':1});state.transition(chat,'end',self.library)
  lib.delete(self.library,'fusion');self.assertEqual(lib.hashes(self.library/'avery'),old)
 def test_mutation_lock_does_not_overwrite_or_remove_other_lock(self):
  lock=self.library/'.mutation.lock';lock.write_text('test-held lock');old=lib.hashes(self.library/'avery')
  draft=update_draft(self.base/'locked',self.library/'avery')
  with self.assertRaises(FileExistsError):lib.publish(self.library,draft,'update')
  self.assertEqual(lock.read_text(),'test-held lock');self.assertEqual(lib.hashes(self.library/'avery'),old)
 def test_incomplete_target_does_not_replace_active_profile(self):
  chat={'active':None,'adaptations':{}};state.transition(chat,'start',self.library,'avery');before=json.loads(json.dumps(chat))
  bad=self.library/'broken';bad.mkdir();(bad/'manifest.json').write_text('{"id":"broken","version":1}')
  with self.assertRaises(ValueError):state.transition(chat,'start',self.library,'broken')
  self.assertEqual(chat,before)
 def test_identity_change_and_history_loss_rejected(self):
  old=lib.hashes(self.library/'avery');draft=update_draft(self.base/'wrong',self.library/'avery')
  m=json.loads((draft/'manifest.json').read_text());m['name']='Different identity';(draft/'manifest.json').write_text(json.dumps(m))
  with self.assertRaises(ValueError):lib.publish(self.library,draft,'update')
  m['name']='Avery';(draft/'manifest.json').write_text(json.dumps(m));(draft/'history/changes.md').write_text('Lost history')
  with self.assertRaises(ValueError):lib.publish(self.library,draft,'update')
  self.assertEqual(lib.hashes(self.library/'avery'),old)

if __name__=='__main__':unittest.main()
