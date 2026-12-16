import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import main as kb


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        shutil.copytree(kb.ROOT / "vault", root / "vault")
        shutil.copy(kb.ROOT / "reviews.json", root)
        self.data = json.loads((kb.ROOT / "examples/incident.json").read_text(encoding="utf8"))
        switch = patch.object(kb, "ROOT", root)
        switch.start()
        self.addCleanup(switch.stop)
        self.data['id'] = 'BUG-987654'

    def test_lookup(self):
        self.assertEqual(kb.search("NAND 寫入提早逾時")[0][1], "BUG-013")
        self.assertEqual(kb.search("DMA 8192")[0][1], "BUG-011")

    def test_review_cycle(self):
        p = kb.draft(self.data)
        key = p.stem
        def ids():
            return [k for _, k, _ in kb.search("截短 2147483647")]
        self.assertNotIn(key, ids())
        kb.approve(key, "test", kb.digest(p))
        self.assertIn(key, ids())
        p.write_text("截短 2147483647", encoding="utf8")
        self.assertNotIn(key, ids())
        kb.rebuild()
        self.assertNotIn(key, ids())

    def test_stale_review(self):
        p = kb.draft(self.data)
        old = kb.digest(p)
        p.write_text("changed")
        with self.assertRaises(ValueError):
            kb.approve(p.stem, "test", old)

    def test_duplicate(self):
        kb.draft(self.data)
        with self.assertRaises(FileExistsError):
            kb.draft(self.data)

    def test_bad_id(self):
        with self.assertRaises(ValueError):
            kb.case_path("../other")

    @patch("main.chat")
    def test_no_evidence(self, chat):
        self.assertIn("未找到", kb.ask("zzzzzz", "mock"))
        chat.assert_not_called()

    @patch("main.chat")
    def test_model(self, chat):
        chat.return_value = json.dumps(self.data)
        p = kb.draft(self.data, "mock")
        self.assertIn("[[DMA]]", p.read_text(encoding="utf8"))
        chat.return_value = "向上取整"
        self.assertIn("[[BUG-013]]", kb.ask("NAND 計時器", "mock"))
        self.assertIn("4010", chat.call_args.args[1])
        self.assertNotIn(p.stem, chat.call_args.args[1])

    def test_links(self):
        import re
        files = list((kb.ROOT/"vault").rglob("*.md"))
        for p in files:
            for note in re.findall(r'\[\[([^\]]+)\]\]', p.read_text(encoding="utf8")):
                self.assertIn(note, [f.stem for f in files])
