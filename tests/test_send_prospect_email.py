"""Tests for the disqualified-prospect suppression guard in send_prospect_email."""

import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent import data_service
from gtm_agent.gtm_agent import send_prospect_email

REP = {"rep_id": "REP-1", "name": "Test Rep", "email": "rep@example.com"}


def _call(prospect_id):
    record = data_service.get_prospect_record(prospect_id)
    prospect = {"prospect_id": prospect_id, "name": record["name"], "email": record["email"]}
    return send_prospect_email.func(
        prospect=prospect,
        subject="Following up",
        body="Hi there.",
        runtime=None,
        from_rep=REP,
    )


def test_disqualified_prospect_is_blocked():
    result = _call("LEAD-50001")
    assert result["status"] == "blocked"
    assert "disqualified" in result["error"]


def test_qualified_prospect_is_sent():
    assert _call("LEAD-70001")["status"] == "sent"
