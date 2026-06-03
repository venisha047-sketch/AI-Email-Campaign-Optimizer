from io import BytesIO


def test_load_sample_data(client):
    response = client.post("/api/campaigns/load-sample")

    assert response.status_code == 200
    payload = response.json()
    assert payload["campaigns_added"] == 30
    assert "Premium" in payload["segments_found"]


def test_csv_upload_rejects_missing_columns(client):
    csv_body = b"campaign_name,sent_date\nTest,2024-01-01\n"
    response = client.post(
        "/api/campaigns/upload",
        files={"file": ("broken.csv", BytesIO(csv_body), "text/csv")},
    )

    assert response.status_code == 400
    assert "required_columns" in response.json()["detail"]

