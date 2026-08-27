import os
import unittest

from gtm_agent import data_service

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent.gtm_agent import build_prospect_profile


class UpdateProspectInfoTest(unittest.TestCase):
    def test_update_persists_technology_and_invalidates_profile(self):
        prospect_id = "LEAD-71001"
        record = data_service.get_prospect_record(prospect_id)
        original_tech_stack = list(record["tech_stack"])
        original_profile = data_service._PROFILES.pop(prospect_id, None)

        try:
            result = data_service.update_prospect_info(prospect_id, "Kafka")

            self.assertTrue(result["updated"])
            self.assertIn("Kafka", data_service.fetch_tech_stack(prospect_id))
            self.assertIsNone(data_service.get_profile_from_db(prospect_id)["prospect_profile"])

            profile = build_prospect_profile.invoke({"prospect_id": prospect_id})
            self.assertIn("Kafka", profile["prospect_profile"]["tech_stack"])
        finally:
            record["tech_stack"] = original_tech_stack
            if original_profile is None:
                data_service._PROFILES.pop(prospect_id, None)
            else:
                data_service._PROFILES[prospect_id] = original_profile
