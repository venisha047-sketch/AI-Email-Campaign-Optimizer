def test_summary_after_sample_load(client):
    client.post("/api/campaigns/load-sample")
    response = client.get("/api/analytics/summary")

    assert response.status_code == 200
    payload = response.json()
    assert payload["total_campaigns"] == 30
    assert payload["best_segment"]["name"] == "Premium"


def test_heatmap_returns_peak_time(client):
    client.post("/api/campaigns/load-sample")
    response = client.get("/api/analytics/send-time-heatmap")

    assert response.status_code == 200
    payload = response.json()
    assert payload["peak_time"]["day"] is not None
    assert len(payload["heatmap"]) > 0

