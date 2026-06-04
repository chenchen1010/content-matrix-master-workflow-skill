from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from report_session_guard import SessionLimitError, ensure_session, load_state, record_apify_call, record_delivery


class ReportSessionGuardTests(unittest.TestCase):
    def test_record_apify_call_rejects_sixth_call(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            session_key = "session-1"
            ensure_session(session_key, state_dir=state_dir, max_apify_calls=5, max_deliveries=1)

            for i in range(5):
                state = record_apify_call(session_key, state_dir=state_dir, metadata={"n": i + 1})
                self.assertEqual(state["apify_calls"], i + 1)

            with self.assertRaisesRegex(SessionLimitError, "Apify call limit exceeded"):
                record_apify_call(session_key, state_dir=state_dir, metadata={"n": 6})

            final_state = load_state(session_key, state_dir=state_dir)
            self.assertEqual(final_state["apify_calls"], 5)
            self.assertEqual(len(final_state["apify_events"]), 5)

    def test_record_delivery_rejects_second_report_in_same_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            session_key = "session-2"
            ensure_session(session_key, state_dir=state_dir, max_apify_calls=5, max_deliveries=1)

            state = record_delivery(session_key, state_dir=state_dir, doc_url="https://example.com/doc1")
            self.assertEqual(state["deliveries"], 1)
            self.assertEqual(state["delivery_events"][0]["doc_url"], "https://example.com/doc1")

            with self.assertRaisesRegex(SessionLimitError, "Delivery limit exceeded"):
                record_delivery(session_key, state_dir=state_dir, doc_url="https://example.com/doc2")

            final_state = load_state(session_key, state_dir=state_dir)
            self.assertEqual(final_state["deliveries"], 1)
            self.assertEqual(len(final_state["delivery_events"]), 1)


if __name__ == "__main__":
    unittest.main()
