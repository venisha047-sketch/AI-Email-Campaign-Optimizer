import json

from services.claude_service import claude_service


def test_generate_optimization_and_update_actuals(client, monkeypatch):
    client.post("/api/campaigns/load-sample")

    monkeypatch.setattr(
        claude_service,
        "generate_subject_lines",
        lambda **_: [
            {"subject": "Exclusive access starts Tuesday morning", "predicted_open_rate": 30.4, "tone_match": "Professional", "power_words": ["exclusive"]},
            {"subject": "Your next upgrade comes with 25% savings", "predicted_open_rate": 28.1, "tone_match": "Professional", "power_words": ["savings"]},
            {"subject": "A smarter send for your best customers", "predicted_open_rate": 27.0, "tone_match": "Professional", "power_words": ["smarter"]},
            {"subject": "Plan the campaign your premium audience wants", "predicted_open_rate": 25.5, "tone_match": "Professional", "power_words": ["premium"]},
            {"subject": "Ready to lift opens with a sharper offer?", "predicted_open_rate": 24.8, "tone_match": "Professional", "power_words": ["lift"]},
        ],
    )
    monkeypatch.setattr(
        claude_service,
        "generate_email_bodies",
        lambda **_: {
            "casual": {"subject_complement": "Quick win", "body": "Casual body copy", "cta": "Shop Now", "word_count": 140, "predicted_ctr": 4.4},
            "professional": {"subject_complement": "Professional follow-up", "body": "Professional body copy", "cta": "View Offer", "word_count": 150, "predicted_ctr": 4.9},
            "urgent": {"subject_complement": "Urgent follow-up", "body": "Urgent body copy", "cta": "Claim Now", "word_count": 145, "predicted_ctr": 5.1},
        },
    )
    monkeypatch.setattr(
        claude_service,
        "analyze_send_time",
        lambda **_: {
            "best_hour": 10,
            "best_hour_display": "10:00 AM",
            "best_day": "Tuesday",
            "confidence_pct": 87,
            "predicted_open_rate_lift": "+8.3%",
            "reasoning": "Tuesday mornings perform best.",
            "alternative_times": [
                {"hour": 14, "hour_display": "2:00 PM", "day": "Wednesday", "confidence_pct": 74},
                {"hour": 9, "hour_display": "9:00 AM", "day": "Thursday", "confidence_pct": 68},
            ],
            "timezone_note": "All times in EST",
        },
    )

    response = client.post(
        "/api/optimize/generate",
        json={
            "campaign_name": "Back to School Campaign",
            "target_segment": "Premium",
            "campaign_type": "Promotional",
            "campaign_goal": "Drive back-to-school product sales with 25% discount",
            "key_offer": "25% off all school supplies until September 1st",
            "tone": "Professional",
            "recipient_count": 15000,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert len(payload["subject_lines"]) == 5
    session_id = payload["session_id"]

    history_response = client.get("/api/optimize/history")
    assert history_response.status_code == 200
    assert history_response.json()["total"] == 1

    actuals_response = client.post(
        "/api/optimize/update-actuals",
        json={"session_id": session_id, "actual_open_rate": 32.0, "actual_ctr": 5.0},
    )
    assert actuals_response.status_code == 200
    assert actuals_response.json()["success"] is True
