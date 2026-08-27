import os
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent.gtm_agent import send_prospect_email


class SendProspectEmailTests(unittest.TestCase):
    def setUp(self):
        self.prospect = {
            "prospect_id": "LEAD-50001",
            "name": "Priya Nair",
            "email": "priya.nair@brightwaveapps.com",
        }
        self.runtime = Mock()
        self.rep = {"name": "Test Rep", "email": "rep@example.com"}

    def test_disqualified_prospect_is_blocked_without_message_id_or_send(self):
        with patch("gtm_agent.gtm_agent.data_service.get_prospect_record", return_value={"disqualified": True}), \
                patch("gtm_agent.gtm_agent.uuid.uuid4") as uuid4:
            result = send_prospect_email.func(
                self.prospect, "Subject", "Body", self.runtime, self.rep
            )

        self.assertEqual(
            result,
            {"status": "blocked", "error": "Prospect is disqualified; email not sent."},
        )
        self.assertNotIn("message_id", result)
        uuid4.assert_not_called()

    def test_qualified_prospect_is_sent_with_message_id(self):
        uuid4 = Mock()
        uuid4.return_value.hex = "1234567890abcdef"
        with patch("gtm_agent.gtm_agent.data_service.get_prospect_record", return_value={"disqualified": False}), \
                patch("gtm_agent.gtm_agent.uuid.uuid4", uuid4):
            result = send_prospect_email.func(
                {**self.prospect, "prospect_id": "LEAD-10001"},
                "Subject",
                "Body",
                self.runtime,
                self.rep,
            )

        self.assertEqual(result["status"], "sent")
        self.assertEqual(result["message_id"], "msg-1234567890ab")
        self.assertEqual(result["to"], self.prospect["email"])


if __name__ == "__main__":
    unittest.main()
