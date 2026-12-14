import tempfile
import unittest
from pathlib import Path

from launcher import tail


class TailTest(unittest.TestCase):
    def test_tail(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "server.log"
            self.assertEqual(tail(log), "")
            log.write_text("旧记录\n" * 10000 + "最后\n两行", encoding="utf-8")
            self.assertEqual(tail(log, 2), "最后\n两行")
