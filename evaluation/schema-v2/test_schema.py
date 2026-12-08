import importlib.util,json,shutil,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'skills/echo/scripts'))
import library,migrate,validate_library
sp=importlib.util.spec_from_file_location('schema_state',ROOT/'skills/echo/scripts/state.py');state=importlib.util.module_from_spec(sp);sp.loader.exec_module(state)

def legacy(parent,name='fixture',kind='public'):
    root=parent/name;root.mkdir(parents=True)
    (root/'manifest.json').write_text(json.dumps(dict(id=name,name=name.title(),type=kind,version=1,source_policy='public',coverage='Synthetic fixture')))
    source=dict(id='S1',title='Synthetic note',locator='supplied synthetic note',date='2025-01-01',retrieved_at='2026-11-29',independence_chain='one')
    claim=dict(id='C1',text='Fictional self-description values careful review.',subject=name,topic='review',source_ids=['S1'],locator='note',date='2025-01-01',retrieved_at='2026-11-29',category='direct_statement',confidence_rationale='Synthetic statement only, not conduct',conflicts=[],period='2025')
    (root/'sources.jsonl').write_text(json.dumps(source)+'\n');(root/'claims.jsonl').write_text(json.dumps(claim)+'\n')
    for rel in ['overview.md','timeline.md','topics/index.md','periods/index.md','history/changes.md','evidence/S1.md']:
        p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('Synthetic fixture.\n')
    if kind in ('custom','fusion'):(root/'composition.md').write_text('Synthetic trait: careful review; not an actual person.\n')
    return root

class SchemaTests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def test_migration_preserves_snapshot_claims_provenance_and_pin(self):
        live=self.root/'library';old=legacy(live);before=library.hashes(old)
        chat={'active':None,'adaptations':{}};state.transition(chat,'start',live,'fixture')
        draft=self.root/'staging/fixture';result=migrate.prepare(old,draft,'review')
        self.assertFalse(result['published']);self.assertEqual(library.hashes(old),before)
        self.assertEqual((draft/'claims.jsonl').read_bytes(),(old/'claims.jsonl').read_bytes())
        self.assertEqual(library.hashes(draft/'.internal/legacy'),before)
        self.assertEqual(validate_library.validate(draft),[])
        migrated_source=json.loads((draft/'sources.jsonl').read_text(encoding='utf-8').splitlines()[0])
        self.assertEqual(migrated_source['evidence_path'],'evidences/review/S1.md')
        self.assertNotIn('\\',migrated_source['evidence_path'])
        self.assertIn('(evidences/review/S1.md)',(draft/'philosophy.md').read_text(encoding='utf-8'))
        self.assertEqual({p.name for p in draft.glob('*.md')},{'philosophy.md','psychology.md','emotions.md','experiences.md'})
        library.publish(live,draft,'update')
        self.assertEqual(library.hashes(live/'.versions/fixture/1'),before)
        self.assertTrue(Path(state.transition(chat,'resolve',live)).as_posix().endswith('/.versions/fixture/1'))
        state.transition(chat,'adopt',live,'fixture');self.assertEqual(chat['active']['version'],2)
        self.assertEqual(state.transition(chat,'resolve',live),str(old.resolve()))
    def test_new_schema_create_update_delete(self):
        old=legacy(self.root/'legacy');draft=self.root/'draft/fixture';migrate.prepare(old,draft)
        m=json.loads((draft/'manifest.json').read_text());m['version']=1;(draft/'manifest.json').write_text(json.dumps(m))
        live=self.root/'live';library.publish(live,draft,'create')
        m['version']=2;(draft/'manifest.json').write_text(json.dumps(m));audit=draft/'.internal/changes.md';audit.write_text(audit.read_text()+'Reviewed update.\n')
        library.publish(live,draft,'update');result=library.delete(live,'fixture')
        self.assertFalse((live/'fixture').exists());self.assertTrue(Path(result['recoverable_path']).exists());self.assertTrue((live/'.versions/fixture/1').exists())
    def test_source_links_and_markdown_integrity(self):
        old=legacy(self.root/'legacy');draft=self.root/'draft/fixture';migrate.prepare(old,draft)
        original=(draft/'sources.jsonl').read_text();s=json.loads(original);s['evidence_path']='evidences/../../escape.md';(draft/'sources.jsonl').write_text(json.dumps(s)+'\n')
        self.assertTrue(any('escapes' in e for e in validate_library.validate(draft)))
        (draft/'sources.jsonl').write_text(original);(draft/'philosophy.md').write_text('[Missing](evidences/general/missing.md)')
        self.assertTrue(any('Broken local link' in e for e in validate_library.validate(draft)))
        (draft/'philosophy.md').write_text('Review C1.');c=json.loads((draft/'claims.jsonl').read_text());c['source_ids']=['unknown'];(draft/'claims.jsonl').write_text(json.dumps(c)+'\n')
        self.assertTrue(any('Unknown source' in e for e in validate_library.validate(draft)))
    def test_invalid_update_and_downgrade_leave_library_unchanged(self):
        live=self.root/'library';old=legacy(live);draft=self.root/'draft/fixture';migrate.prepare(old,draft)
        before=library.hashes(live);(draft/'emotions.md').unlink()
        with self.assertRaises(ValueError):library.publish(live,draft,'update')
        self.assertEqual(library.hashes(live),before)
        (draft/'emotions.md').write_text('Unknown.');library.publish(live,draft,'update');before=library.hashes(live)
        downgrade=legacy(self.root/'old-draft');m=json.loads((downgrade/'manifest.json').read_text());m['version']=3;(downgrade/'manifest.json').write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,'downgrade'):library.publish(live,downgrade,'update')
        self.assertEqual(library.hashes(live),before)
    def test_legacy_and_unknown_schema_messages(self):
        old=legacy(self.root/'library');self.assertEqual(validate_library.validate(old),[])
        m=json.loads((old/'manifest.json').read_text());m['schema_version']=99;(old/'manifest.json').write_text(json.dumps(m))
        self.assertIn('Unsupported schema_version',validate_library.validate(old)[0])
    def test_custom_composition_moves_internal_and_draft_refuses_overwrite(self):
        old=legacy(self.root/'library',kind='fusion');draft=self.root/'draft/fixture';migrate.prepare(old,draft)
        self.assertTrue((draft/'.internal/composition.md').exists());self.assertFalse((draft/'composition.md').exists())
        self.assertEqual(validate_library.validate(draft),[])
        before=library.hashes(draft)
        with self.assertRaises(FileExistsError):migrate.prepare(old,draft)
        self.assertEqual(library.hashes(draft),before)
    def test_utf8_profiles_and_posix_hashes_across_platforms(self):
        import brief
        old=legacy(self.root/'library');m=json.loads((old/'manifest.json').read_text(encoding='utf-8'))
        m['name']='René “Test”';(old/'manifest.json').write_text(json.dumps(m,ensure_ascii=False),encoding='utf-8')
        s=json.loads((old/'sources.jsonl').read_text(encoding='utf-8'))
        s['title']='Interview — “Precision” & café';(old/'sources.jsonl').write_text(json.dumps(s,ensure_ascii=False)+'\n',encoding='utf-8')
        draft=self.root/'staging/fixture';migrate.prepare(old,draft,'review')
        self.assertEqual(validate_library.validate(draft),[])
        self.assertTrue(all('\\' not in k for k in library.hashes(draft)))
        (draft/'philosophy.md').write_text('# Philosophy\n\n## Working principles\n\n- **Check “exact” state.** How they check it: inspect inputs.\n',encoding='utf-8')
        out=brief.build(draft)
        self.assertIn('René “Test”',out);self.assertIn('Interview — “Precision” & café',out)

if __name__=='__main__':unittest.main()
