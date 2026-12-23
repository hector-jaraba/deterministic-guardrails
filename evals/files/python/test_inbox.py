from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from inbox import ingest


class InboxTest(TestCase):
    def test_receipt(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "inbox.db"
            self.assertEqual(ingest(path, "east", '{"id":"7","body":"hello"}'), "hello")
