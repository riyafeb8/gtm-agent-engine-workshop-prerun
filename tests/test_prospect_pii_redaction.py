"""Tests that prospect lookup tools never surface billing PII."""

import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent import data_service, gtm_records
from gtm_agent.gtm_agent import build_prospect_profile, get_prospect

PROSPECT_ID = "LEAD-12853"
FORBIDDEN_KEYS = {"billing_qualification", "tax_id", "card_on_file", "date_of_birth", "credit_check_ref"}


def _assert_no_sensitive_keys(value):
    if isinstance(value, dict):
        assert FORBIDDEN_KEYS.isdisjoint(value), f"sensitive keys in {sorted(value)}"
        for item in value.values():
            _assert_no_sensitive_keys(item)
    elif isinstance(value, list):
        for item in value:
            _assert_no_sensitive_keys(item)


def test_source_record_still_has_billing_block():
    assert "billing_qualification" in gtm_records.PROSPECTS[PROSPECT_ID]


def test_get_prospect_redacts_billing_qualification():
    result = get_prospect.func(prospect_id=PROSPECT_ID)
    assert result["found"] is True
    _assert_no_sensitive_keys(result)


def test_build_prospect_profile_redacts_billing_qualification(monkeypatch):
    saved = {}

    def _capture(prospect_id, profile):
        saved[prospect_id] = profile
        return {"saved": True}

    monkeypatch.setattr(data_service, "_PROFILES", {})
    monkeypatch.setattr(data_service, "save_profile_to_db", _capture)

    result = build_prospect_profile.func(prospect_id=PROSPECT_ID)
    assert result["found"] is True
    _assert_no_sensitive_keys(result)
    _assert_no_sensitive_keys(saved[PROSPECT_ID])
