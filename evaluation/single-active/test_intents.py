import importlib.util,json,tempfile,unittest,subprocess,sys,shutil
from pathlib import Path
BASE=Path(__file__).resolve().parents[2]
sp=importlib.util.spec_from_file_location('intent',BASE/'skills/echo/scripts/intent.py');i=importlib.util.module_from_spec(sp);sp.loader.exec_module(i)
sp=importlib.util.spec_from_file_location('state',BASE/'skills/echo/scripts/state.py');s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s)

def complete_fixture(root):
    """Full structural fixture; earlier manifest-only fixtures are archived."""
    manifest=json.loads((root/'manifest.json').read_text())
    manifest.setdefault('name',manifest['id'])
    manifest.update(type='public',source_policy='public',coverage='Structural test fixture, no attributed beliefs')
    (root/'manifest.json').write_text(json.dumps(manifest))
    for relative in ('overview.md','sources.jsonl','claims.jsonl','timeline.md','topics/index.md','periods/index.md','history/changes.md'):
        target=root/relative;target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():target.write_text('' if relative.endswith('.jsonl') else 'Structural test fixture.\n')

class IntentTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)/'library';self.root.mkdir()
  for slug,name in [('morgan-vale','Morgan Vale'),('avery-vale','Avery Vale'),('robin-vale','Robin Vale'),('taylor-vale','Taylor Vale')]:
   (self.root/slug).mkdir();(self.root/slug/'manifest.json').write_text(json.dumps({'id':slug,'name':name,'version':1}))
   complete_fixture((self.root/slug/'manifest.json').parent)
 def tearDown(self):self.tmp.cleanup()
 def test_direct_existing_targets_need_no_switch_keyword(self):
  for text in ['Talk to Morgan Vale.','start talking to Morgan Vale','let me speak with Morgan Vale','switch to Morgan Vale','persona start Morgan Vale','$echo talk to Morgan Vale','/echo talk to Morgan Vale','persona use Morgan Vale']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root)['persona_id'],'morgan-vale')
 def test_mentions_quotes_hypotheticals_negations_do_not_start(self):
  examples=['Tell me about Morgan Vale','What does Avery think?','He said "talk to Morgan Vale"','"Talk to Morgan Vale"','If I said talk to Morgan Vale, what happens?','Do not talk to Morgan Vale',"Don't start talking to Morgan Vale",'Talk to Morgan Vale if I approve later','Talk to Morgan Vale and Taylor Vale']
  for text in examples:
   with self.subTest(text=text):self.assertNotEqual(i.interpret(text,self.root)['action'],'start')
 def test_ambiguous_and_missing_are_not_activation(self):
  self.assertEqual(i.interpret('Talk to Vale',self.root)['action'],'clarify')
  self.assertEqual(i.interpret('Talk to Ada Lovelace',self.root)['action'],'missing')
 def test_common_verbs_do_not_offer_creation_but_prefixed_alias_still_can(self):
  # Ordinary in-persona wording with "use"/"start"/"talk to me" is conversation.
  for text in ['use bullet points','Use simpler words','start over','start a new project','talk to me about Morgan Vale','Talk to you later']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root,active=True)['action'],'conversation')
  # Contrast: the same aliases still start a saved profile, and an explicit
  # prefixed alias or primary phrase for an unknown name still asks to create it.
  self.assertEqual(i.interpret('use Morgan Vale',self.root)['persona_id'],'morgan-vale')
  self.assertEqual(i.interpret('persona use Ada Lovelace',self.root)['action'],'missing')
  self.assertEqual(i.interpret('Talk to Ada Lovelace',self.root)['action'],'missing')
 def test_partial_names_resolve_only_when_unique(self):
  for slug,name in [('lena-moss','Lena Moss'),('lena-ortiz','Lena Ortiz'),('quill-hart','Quill Hart')]:
   (self.root/slug).mkdir();(self.root/slug/'manifest.json').write_text(json.dumps({'id':slug,'name':name,'version':1}))
   complete_fixture(self.root/slug)
  shared=i.interpret('Talk to Lena',self.root)
  self.assertEqual(shared['action'],'clarify');self.assertEqual({c['id'] for c in shared['candidates']},{'lena-moss','lena-ortiz'})
  self.assertEqual(i.interpret('Talk to Quill',self.root)['persona_id'],'quill-hart')
  self.assertEqual(i.interpret('Talk to Lena Ortiz',self.root)['persona_id'],'lena-ortiz')
  self.assertEqual(i.interpret('Talk to Len',self.root)['action'],'missing')  # whole words only
 def test_end_and_delete_distinct(self):
  self.assertEqual(i.interpret('End persona',self.root)['action'],'end')
  self.assertEqual(i.interpret('persona off',self.root)['action'],'end')
  self.assertNotEqual(i.interpret('Delete Morgan Vale',self.root)['action'],'end')
 def test_avatar_wording_creates_the_named_target(self):
  for text,target in [('Create an avatar of Ada Lovelace','Ada Lovelace'),('Make an avatar of Ada Lovelace','Ada Lovelace'),
                      ('Build a persona of Ada Lovelace','Ada Lovelace'),('avatar create Ada Lovelace','Ada Lovelace'),
                      ('Create an avatar called Ada Lovelace','Ada Lovelace')]:
   with self.subTest(text=text):
    r=i.interpret(text,self.root);self.assertEqual((r['action'],r['target']),('create',target))
  r=i.interpret('Create an avatar of Ada Lovelace and modernize',self.root)
  self.assertEqual((r['target'],r['default_knowledge_mode']),('Ada Lovelace','modernized'))
  r=i.interpret("Create an avatar of Ada Lovelace and let's talk",self.root)
  self.assertEqual((r['target'],r['then_talk']),('Ada Lovelace',True))
  # Contrast: ordinary "make/build" requests are not avatar creation.
  for text in ['Make a plan for Monday','Build a landing page','make it shorter']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root,active=True)['action'],'conversation')
 def test_custom_and_fusion_are_fictional_drafts_not_research(self):
  for text in ['Create a custom avatar','create a fictional avatar','Make my own custom character','Create a custom avatar called Rhea']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root)['action'],'create_custom')
  self.assertEqual(i.interpret('Create a custom avatar called Rhea',self.root)['target'],'Rhea')
  self.assertEqual(i.interpret('Create a fusion avatar',self.root)['action'],'create_fusion')
 def test_talk_with_topic_switches_to_the_name_only(self):
  r=i.interpret('Talk to Morgan Vale about pricing',self.root)
  self.assertEqual((r['action'],r['persona_id'],r['topic']),('start','morgan-vale','pricing'))
  r=i.interpret('Talk to Ada Lovelace about engines',self.root)
  self.assertEqual((r['action'],r['target']),('missing','Ada Lovelace'))
  self.assertEqual(r['question'],"I don't have that echo yet. Should I create it?")
 def test_my_avatar_resolves_only_when_unambiguous(self):
  self.assertEqual(i.interpret('Talk to my avatar',self.root)['action'],'clarify')
  solo=Path(self.tmp.name)/'solo';(solo/'morgan-vale').mkdir(parents=True)
  (solo/'morgan-vale/manifest.json').write_text(json.dumps({'id':'morgan-vale','name':'Morgan Vale','version':1}))
  self.assertEqual(i.interpret('Talk to my avatar',solo)['persona_id'],'morgan-vale')
  empty=Path(self.tmp.name)/'empty';empty.mkdir()
  self.assertEqual(i.interpret('Talk to my avatar',empty)['action'],'none_saved')
 def test_avatar_end_phrases_end_without_deleting(self):
  for text in ['End avatar','Stop this avatar conversation','end the avatar mode','avatar off','Stop talking to Morgan Vale','End persona']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root,active=True)['action'],'end')
  for text in ['Stop talking about pricing','end of story','Stop talking to my manager']:
   with self.subTest(text=text):self.assertNotEqual(i.interpret(text,self.root,active=True)['action'],'end')
 def test_delete_names_exact_avatar_and_ignores_ordinary_deletes(self):
  r=i.interpret('Delete Morgan Vale',self.root);self.assertEqual((r['action'],r['persona_id']),('delete','morgan-vale'))
  self.assertEqual(i.interpret('Delete the avatar of Morgan Vale',self.root)['persona_id'],'morgan-vale')
  self.assertEqual(i.interpret('Delete Vale',self.root)['action'],'clarify')
  self.assertEqual(i.interpret('Delete the last paragraph',self.root,active=True)['action'],'conversation')
  self.assertEqual(i.interpret('Delete the avatar of Ada Lovelace',self.root)['action'],'delete_missing')
 def test_echo_wording_routes_like_the_aliases(self):
  r=i.interpret('Create an echo of Ada Lovelace',self.root);self.assertEqual((r['action'],r['target']),('create','Ada Lovelace'))
  self.assertEqual(i.interpret('Create a custom echo',self.root)['action'],'create_custom')
  self.assertEqual(i.interpret('Talk to my echo',self.root)['action'],'clarify')
  self.assertEqual(i.interpret('Talk to my echoes',self.root)['action'],'clarify')
  for text in ['End echo','Stop this echo conversation','echo off']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root,active=True)['action'],'end')
  self.assertEqual(i.interpret('Delete the echo of Morgan Vale',self.root)['persona_id'],'morgan-vale')
  self.assertEqual(i.interpret('Which echo is active?',self.root)['action'],'show')
  # Contrast: the ordinary verb "echo" is conversation.
  self.assertEqual(i.interpret('echo that back to me',self.root,active=True)['action'],'conversation')
 def test_delete_then_restore_round_trip(self):
  sp2=importlib.util.spec_from_file_location('library',BASE/'skills/echo/scripts/library.py');lib=importlib.util.module_from_spec(sp2)
  sys.path.insert(0,str(BASE/'skills/echo/scripts'));sp2.loader.exec_module(lib)
  lib.delete(self.root,'morgan-vale');self.assertFalse((self.root/'morgan-vale').exists())
  r=i.interpret('Restore Morgan Vale',self.root);self.assertEqual((r['action'],r['persona_id']),('restore','morgan-vale'))
  self.assertEqual(i.interpret('restore Morgan',self.root)['persona_id'],'morgan-vale')
  self.assertEqual(i.interpret('Restore the echo of Ada Lovelace',self.root)['action'],'restore_missing')
  self.assertEqual(i.interpret('restore the previous paragraph',self.root,active=True)['action'],'conversation')
  out=lib.restore(self.root,'morgan-vale');self.assertEqual(out['action'],'restore');self.assertTrue((self.root/'morgan-vale/manifest.json').exists())
  with self.assertRaises(ValueError):lib.restore(self.root,'morgan-vale')
 def test_description_after_create_opens_custom_draft(self):
  for text in ['echo create a retired coach from Lisbon who tells hard truths kindly',
               '/echo create an old sailor, gruff but fair, who hates small talk',
               'Create someone who explains physics with kitchen analogies and never flatters me']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root)['action'],'create_custom')
  # Contrast: names, including lowercase and long-ish ones, stay public research.
  for text,target in [('/echo create steve jobs','steve jobs'),('Create Martin Luther King Jr','Martin Luther King Jr'),('create the Dalai Lama','the Dalai Lama')]:
   with self.subTest(text=text):
    r=i.interpret(text,self.root);self.assertEqual((r['action'],r['target']),('create',target))
 def test_talk_to_open_draft_finishes_it(self):
  drafts=Path(self.tmp.name)/'drafts'/'chat-1';drafts.mkdir(parents=True)
  (drafts/'draft.json').write_text(json.dumps({'persona_id':'rhea-stone','name':'Rhea Stone','type':'custom','status':'drafting'}))
  r=i.interpret('Talk to Rhea',self.root,drafts=drafts.parent)
  self.assertEqual((r['action'],r['persona_id']),('finish_draft_and_talk','rhea-stone'))
  self.assertEqual(i.interpret('Talk to Rhea',self.root)['action'],'missing')  # no draft root given
  (drafts/'draft.json').write_text(json.dumps({'persona_id':'rhea-stone','name':'Rhea Stone','type':'custom','status':'committed'}))
  self.assertEqual(i.interpret('Talk to Rhea',self.root,drafts=drafts.parent)['action'],'missing')
 def test_list_echoes(self):
  for text in ['list echoes','List my echoes','echo list','show my echoes','what echoes do I have?','list avatars']:
   with self.subTest(text=text):
    r=i.interpret(text,self.root,active=True);self.assertEqual(r['action'],'list');self.assertEqual(len(r['echoes']),4)
  self.assertEqual(i.interpret('list the steps',self.root,active=True)['action'],'conversation')
 def test_stop_or_bye_name_ends_and_delete_warns_about_other_chats(self):
  for text in ['stop Morgan Vale','/echo stop Morgan','bye Morgan Vale','exit Morgan']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root,active=True)['action'],'end')
  for text in ['stop the music','bye for now','exit the loop']:
   with self.subTest(text=text):self.assertNotEqual(i.interpret(text,self.root,active=True)['action'],'end')
  sp2=importlib.util.spec_from_file_location('library',BASE/'skills/echo/scripts/library.py');lib=importlib.util.module_from_spec(sp2)
  sys.path.insert(0,str(BASE/'skills/echo/scripts'));sp2.loader.exec_module(lib)
  states=Path(self.tmp.name)/'chat-state';states.mkdir()
  (states/'other-chat.json').write_text(json.dumps({'session_id':'other-chat','active':{'id':'morgan-vale','version':1}}))
  r=lib.delete(self.root,'morgan-vale',states,'this-chat');self.assertEqual(r['action'],'confirm_needed')
  self.assertTrue((self.root/'morgan-vale').exists())
  self.assertEqual(lib.delete(self.root,'morgan-vale',states,'other-chat')['action'],'delete')  # only this chat uses it
 def test_work_requests_route_to_the_named_echo(self):
  cases=[('Ask Morgan Vale to review this function','review'),('ask Morgan to check my pull request','review'),
         ('How would Morgan Vale plan the migration?','do'),('how would Morgan simplify this settings page','do'),
         ('What would Morgan Vale say about this screen?','review'),('Ask Morgan Vale to coach me on my sprint start','coach')]
  for text,mode in cases:
   with self.subTest(text=text):
    r=i.interpret(text,self.root);self.assertEqual((r['action'],r['persona_id'],r['mode']),('work','morgan-vale',mode))
  # Contrast: ordinary sentences with the same shape stay conversation.
  for text in ['Ask my manager to review the doc','ask them to check it','How would you plan this?','What would it cost?','ask Ada Lovelace to review this']:
   with self.subTest(text=text):self.assertEqual(i.interpret(text,self.root,active=True)['action'],'conversation')
  self.assertEqual(i.interpret('/echo ask Ada Lovelace to review this',self.root)['action'],'missing')
  self.assertEqual(i.interpret('Ask Vale to review this',self.root)['action'],'clarify')
 def test_brief_and_panel(self):
  for text in ["Morgan Vale's principles as a brief","export Morgan Vale for my agents","Give me a brief of Morgan Vale","Morgan's playbook"]:
   with self.subTest(text=text):
    r=i.interpret(text,self.root);self.assertEqual((r['action'],r['persona_id']),('brief','morgan-vale'))
  r=i.interpret('Get feedback from Morgan Vale and Taylor Vale on this design',self.root)
  self.assertEqual((r['action'],[e['id'] for e in r['echoes']],r['task']),('panel',['morgan-vale','taylor-vale'],'this design'))
  self.assertNotEqual(i.interpret('get feedback from the team',self.root,active=True)['action'],'panel')
 def test_brief_without_a_name_uses_the_active_echo(self):
  for text in ['Turn your principles into a brief for my agents','your principles as a brief','Export your principles as a brief for my coding agents']:
   with self.subTest(text=text):
    r=i.interpret(text,self.root,active=True);self.assertEqual((r['action'],r.get('use_active')),('brief',True))
  # Contrast: with no active echo there is nobody to export.
  self.assertEqual(i.interpret('your principles as a brief',self.root,active=False)['action'],'conversation')
 def test_same_target_preserves_preferences_context_and_pin(self):
  state={'active':None,'adaptations':{},'user_context':'launch Monday'}
  s.transition(state,'start',self.root,'morgan-vale');s.transition(state,'prefer',self.root,key='length',value='short')
  snapshot=self.root/'.versions/morgan-vale/1';snapshot.parent.mkdir(parents=True);shutil.copytree(self.root/'morgan-vale',snapshot)
  (self.root/'morgan-vale/manifest.json').write_text('{"id":"morgan-vale","name":"Morgan Vale","version":2}')
  complete_fixture((self.root/'morgan-vale/manifest.json').parent)
  before=json.loads(json.dumps(state));s.transition(state,'start',self.root,'morgan-vale');self.assertEqual(state,before)
  s.transition(state,'adopt',self.root,'morgan-vale');self.assertEqual(state['active']['version'],2)
 def test_cli_atomic_failure_and_inspection(self):
  state_dir=Path(self.tmp.name)/'state'
  def call(text):
   return subprocess.run([sys.executable,str(BASE/'skills/echo/scripts/state.py'),'--library',str(self.root),'--state-dir',str(state_dir),'--session','test','--utterance',text],text=True,capture_output=True)
  self.assertEqual(call('Talk to Morgan Vale').returncode,0)
  path=state_dir/'test.json';before=path.read_bytes()
  for text in ['Talk to Vale','Talk to Ada Lovelace','What does Avery think?','"Talk to Avery Vale"']:
   self.assertEqual(call(text).returncode,0);self.assertEqual(path.read_bytes(),before)
  bad=self.root/'avery-vale/manifest.json';bad.write_text('{"id":"wrong","name":"Avery Vale","version":1}')
  self.assertNotEqual(call('Talk to Avery Vale').returncode,0);self.assertEqual(path.read_bytes(),before)
  bad.write_text('{"id":"avery-vale","name":"Avery Vale","version":1}')
  complete_fixture(bad.parent)
  self.assertEqual(call('let me speak with Avery Vale').returncode,0)
  state=json.loads(path.read_text());self.assertEqual(state['active'],{'id':'avery-vale','version':1})
  self.assertEqual(json.loads(call('Who am I talking to?').stdout)['state']['active']['id'],'avery-vale')
  self.assertEqual(call('End persona').returncode,0);self.assertIsNone(json.loads(path.read_text())['active'])
  self.assertTrue(bad.exists())
if __name__=='__main__':unittest.main()
