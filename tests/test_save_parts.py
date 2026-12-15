"""python3 -m unittest tests/test_save_parts.py  (no network: builds the parts manifest and the upload addresses only)"""
import importlib.util, json, tempfile, unittest
from pathlib import Path

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('save_parts', R / 'tools/save_parts.py')
sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)


class SaveParts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); d = self.d = Path(self.tmp.name) / 'skydive'; d.mkdir()
        for n in ['clean.mp4', 'words.json', 'joins.json', 'base.mp4', 'plan.json', 'text.json', 'captions.json', 'captions.ass',
                  'broll-1.mp4', 'clip-hook2.mp4', 'end-card.png', 'logo.png', 'music.mp3', 'final-main.mp4', 'notes.txt', 'bad name.mp4']:
            (d / n).write_text('x')
        (d / 'clips.json').write_text(json.dumps([{'file': 'broll-1.mp4', 'source': '1AbCdEfGhIjKlMnOp', 'in': 1, 'out': 3.5, 'at': 4.2},
                                                   {'file': 'drive:2AbCdEfGhIjKlMnOp', 'source': 'raw take', 'role': 'take'}]))
        (d / 'recipes.json').write_text(json.dumps([{'key': 'main', 'driveId': '3AbCdEfGhIjKlMnOp', 'base': 'base.mp4', 'uses': ['captions.ass', 'text.json'], 'changes': {'hook': 'This is Skydive'}}, {'label': 'no key'}]))

    def tearDown(self):
        self.tmp.cleanup()

    def test_finds_every_part(self):
        p = sp.find_parts(self.d)
        self.assertEqual(p['clean'], {'file': 'clean.mp4', 'words': 'words.json', 'joins': 'joins.json'})
        self.assertEqual(p['base'], 'base.mp4')
        self.assertEqual(p['plan'], 'plan.json'); self.assertEqual(p['text'], 'text.json')
        self.assertEqual(p['captions'], [{'file': 'captions.json', 'kind': 'words'}, {'file': 'captions.ass', 'kind': 'ass'}])
        self.assertEqual(p['clips'][0], {'file': 'broll-1.mp4', 'source': '1AbCdEfGhIjKlMnOp', 'in': 1, 'out': 3.5, 'at': 4.2, 'role': 'broll'})
        self.assertEqual(p['clips'][1]['role'], 'take')
        self.assertIn({'file': 'drive:2AbCdEfGhIjKlMnOp', 'source': 'raw take', 'role': 'take'}, p['clips'])
        self.assertEqual(p['endCards'], ['end-card.png']); self.assertEqual(p['images'], ['logo.png']); self.assertEqual(p['audio'], ['music.mp3'])
        self.assertEqual([r['key'] for r in p['recipes']], ['main'])

    def test_files_to_upload_skip_drive_refs_and_finished_files(self):
        files = sp.part_files(sp.find_parts(self.d))
        self.assertIn('clean.mp4', files); self.assertIn('captions.ass', files); self.assertIn('clip-hook2.mp4', files)
        self.assertNotIn('final-main.mp4', files); self.assertNotIn('notes.txt', files); self.assertNotIn('bad name.mp4', files)
        self.assertFalse(any(f.startswith('drive:') for f in files))
        self.assertEqual(len(files), len(set(files)))

    def test_project_and_overrides(self):
        (self.d / 'parts.json').write_text(json.dumps({'clean': {'file': 'drive:4AbCdEfGhIjKlMnOp'}}))
        proj = sp.build_project(self.d, 'Skydive', info={'width': 1080, 'height': 1920, 'duration': 31.2})
        self.assertEqual(proj['video'], 'base.mp4'); self.assertEqual(proj['title'], 'Skydive')
        self.assertEqual(proj['width'], 1080); self.assertEqual(proj['parts']['clean']['file'], 'drive:4AbCdEfGhIjKlMnOp')
        self.assertNotIn('clean.mp4', sp.part_files(proj['parts']))

    def test_upload_address(self):
        self.assertEqual(sp.job_url('https://x.supabase.co/functions/v1/claude-results?job=abc', 'captions.ass'),
                         'https://x.supabase.co/functions/v1/claude-results?job=abc&file=captions.ass')

    def test_dry_run_prints_project(self):
        import io, contextlib
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sp.main([str(self.d), '--dry-run', '--title', 'Skydive'])
        self.assertEqual(json.loads(out.getvalue())['project']['parts']['base'], 'base.mp4')


if __name__ == '__main__':
    unittest.main()
