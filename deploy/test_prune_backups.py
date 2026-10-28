import importlib.util
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('prune', Path(__file__).with_name('prune-backups.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ArchiveRetentionTest(unittest.TestCase):
    def test_only_complete_expired_archive_is_removed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ('20260901T000000Z', '20261027T000000Z'):
                folder = root / name
                folder.mkdir()
                for filename in module.ALLOWED: (folder / filename).write_text('test')
            unrelated = root / 'keep-this-folder'
            unrelated.mkdir()
            module.prune(root, datetime(2026,10,28,tzinfo=timezone.utc))
            self.assertFalse((root / '20260901T000000Z').exists())
            self.assertTrue((root / '20261027T000000Z').exists())
            self.assertTrue(unrelated.exists())

    def test_unknown_contents_are_never_removed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            folder = root / '20260901T000000Z'
            folder.mkdir()
            (folder / 'unrelated.txt').write_text('keep')
            with self.assertRaises(RuntimeError):
                module.prune(root, datetime(2026,10,28,tzinfo=timezone.utc))
            self.assertEqual((folder / 'unrelated.txt').read_text(), 'keep')

if __name__ == '__main__': unittest.main()
