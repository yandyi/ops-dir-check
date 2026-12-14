import tempfile
import unittest
from pathlib import Path

from check import inspect_dir


class CapacityTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_empty(self):
        self.assertEqual(inspect_dir(self.root, 1)["code"], 0)

    def test_incomplete(self):
        self.assertEqual(inspect_dir(self.root / "不存在")["code"], 3)

    def test_limit_and_ranking(self):
        (self.root / "a").write_bytes(b"a")
        sub = self.root / "日志"
        sub.mkdir()
        (sub / "b").write_bytes(bytes(1048575))
        result = inspect_dir(self.root, 1, 1)
        self.assertEqual(result["code"], 2)
        self.assertEqual(result["bytes"], 1048576)
        self.assertEqual(result["largest"], [{"path": str(Path("日志") / "b"), "bytes": 1048575}])
