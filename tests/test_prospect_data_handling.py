import json
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

from gtm_agent import gtm_agent
from gtm_agent import data_service


SENSITIVE_KEYS = {"billing_qualification", "tax_id", "card_on_file", "date_of_birth", "credit_check_ref"}


class FakeScoringResult:
    def model_dump(self):
        return {"score": 80}


class ProspectDataHandlingTests(unittest.TestCase):
    def setUp(self):
        data_service._PROFILES.clear()
        self.record = {
            "prospect_id": "LEAD-1",
            "name": "Alex Example",
            "email": "alex@example.com",
            "disqualified": False,
            "annual_revenue": 1000000,
            "enrichment_source": "CRM",
            "billing_qualification": {
                "tax_id": "123-45-6789",
                "date_of_birth": "1990-01-01",
                "card_on_file": "4111111111111111",
                "credit_check_ref": "EXPN-1",
            },
        }

    def test_prospect_outputs_and_scoring_prompt_exclude_sensitive_fields(self):
        with patch.object(data_service, "get_prospect_record", return_value=self.record), \
                patch.object(data_service, "fetch_engagement_history", return_value=[]), \
                patch.object(data_service, "fetch_account_details", return_value=[{"industry": "Software"}]), \
                patch.object(data_service, "fetch_tech_stack", return_value=["AWS"]):
            contact = gtm_agent.get_prospect.invoke({"prospect_id": "LEAD-1"})
            profile = gtm_agent.build_prospect_profile.invoke({"prospect_id": "LEAD-1"})

            with patch.object(gtm_agent, "_scoring_llm") as scoring_llm:
                scoring_llm.invoke.return_value = FakeScoringResult()
                gtm_agent.score_prospect.invoke({
                    "prospect_profile": profile["prospect_profile"],
                    "offering": {
                        "required_tech_stack": ["AWS"],
                        "min_annual_revenue": 1,
                        "description": "Offer",
                    },
                })

        serialized = json.dumps([
            contact,
            profile,
            data_service._PROFILES["LEAD-1"],
            scoring_llm.invoke.call_args.args[0],
        ])
        self.assertTrue(SENSITIVE_KEYS.isdisjoint(serialized))


if __name__ == "__main__":
    unittest.main()
