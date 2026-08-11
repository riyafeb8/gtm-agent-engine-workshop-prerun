"""Tests that update_prospect_info persists the tech stack it reports adding."""

import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent import data_service
from gtm_agent.gtm_agent import build_prospect_profile

PROSPECT_ID = "LEAD-70001"


def test_added_technology_is_persisted_and_profile_rebuilt():
    build_prospect_profile.func(PROSPECT_ID)

    result = data_service.update_prospect_info(PROSPECT_ID, "Terraform")

    assert result["updated"] is True
    assert "Terraform" in data_service.fetch_tech_stack(PROSPECT_ID)
    profile = build_prospect_profile.func(PROSPECT_ID)["prospect_profile"]
    assert "Terraform" in profile["tech_stack"]


def test_duplicate_technology_reports_not_updated():
    data_service.update_prospect_info(PROSPECT_ID, "Terraform")

    result = data_service.update_prospect_info(PROSPECT_ID, "Terraform")

    assert result["updated"] is False
    assert result["found"] is True
