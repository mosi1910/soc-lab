import tempfile
import unittest
from pathlib import Path
from queue import Queue
from unittest.mock import patch

from scripts import alert


class AlertTest(unittest.TestCase):
    def test_duplicate_fast_log_line_sends_one_notification(self):
        line = (
            "12/09/2026-10:00:00.000000 [**] [1:1000003:1] "
            "Synthetic lab event [**] {ICMP} 192.0.2.10 -> 198.51.100.20"
        )

        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "alerts.db"
            with patch.object(alert, "DB_FILE", db_path), patch.object(
                alert, "msg_queue", Queue()
            ), patch.object(alert.session, "post") as post:
                alert.init_db()
                alert.handle_fast_log_line(line)
                alert.handle_fast_log_line(line)

                while not alert.msg_queue.empty():
                    alert.send_alert("test-token", "test-chat", alert.msg_queue.get_nowait())

                post.assert_called_once()
                message = post.call_args.kwargs["data"]["text"]
                self.assertIn("Suricata Alert", message)
                self.assertIn("INFO", message)
                self.assertIn("Synthetic lab event", message)


if __name__ == "__main__":
    unittest.main()
