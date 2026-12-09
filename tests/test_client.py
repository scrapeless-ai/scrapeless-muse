import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
import scrapeless as sc


class ClientTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.ok = json.dumps({"padding": "x" * 21000, "organic_results": [
            {"title": "=unsafe", "link": "https://example.com/phone"}]}).encode()

    def test_immediate_full_body(self):
        sc.search(self.out, "test", query="phone", send=Mock(return_value=(200, self.ok)))
        self.assertEqual((self.out / "submit.body").read_bytes(), self.ok)
        self.assertIn("'=unsafe", (self.out / "candidates.csv").read_text())

    def test_pending_uses_same_task(self):
        send = Mock(side_effect=[(201, b'{"taskId":"test-id"}'), (201, b"{}"), (200, self.ok)])
        sc.search(self.out, "test", query="phone", send=send, pause=lambda n: None)
        self.assertEqual([c.args[0] for c in send.call_args_list], [sc.SUBMIT, sc.RESULT+"test-id", sc.RESULT+"test-id"])

    def test_resume_stops_and_preserves_id(self):
        send = Mock(return_value=(201, b"{}"))
        with self.assertRaisesRegex(ValueError, "pending"):
            sc.search(self.out, "test", task="saved", send=send, pause=lambda n: None)
        self.assertEqual(send.call_count, 10)
        self.assertEqual((self.out / "task-id.txt").read_text(), "saved")

    def test_failed_page_keeps_evidence(self):
        with self.assertRaisesRegex(ValueError, "HTTP 400"):
            sc.page(self.out, "test", "https://example.com", Mock(return_value=(400, b"error")))
        self.assertEqual((self.out / "page.body").read_bytes(), b"error")
        self.assertEqual(json.loads((self.out / "receipt.json").read_text())["http_status"], 400)

    def test_timeout_receipt_has_no_http_status(self):
        with self.assertRaises(TimeoutError):
            sc.page(self.out, "test", "https://example.com", Mock(side_effect=TimeoutError()))
        receipt = json.loads((self.out / "receipt.json").read_text())
        self.assertIsNone(receipt["http_status"])
        self.assertEqual(receipt["error"], "TimeoutError")
