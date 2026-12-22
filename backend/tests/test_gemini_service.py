import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from services.gemini_service import GeminiService, GeminiServiceError


@pytest.fixture
def service(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    instance = GeminiService()
    instance.client = Mock()
    return instance


SUBJECTS = [
    {"subject": f"Member preview {i}", "predicted_open_rate": 25,
     "tone_match": "Casual", "power_words": ["preview"]}
    for i in range(5)
]


def request(service, action="subject_lines"):
    return service._request_json(action, "test prompt", {})


def test_malformed_then_valid_is_cached(service, caplog):
    generate = service.client.models.generate_content
    generate.side_effect = [SimpleNamespace(text="{"), SimpleNamespace(text=json.dumps(SUBJECTS))]
    assert request(service) == SUBJECTS
    assert "Malformed Gemini JSON on attempt 1" in caplog.text
    assert request(service) == SUBJECTS
    assert generate.call_count == 2


def test_malformed_twice_stops(service):
    generate = service.client.models.generate_content
    generate.return_value.text = "{"
    with pytest.raises(GeminiServiceError, match="malformed after retry"):
        request(service)
    assert generate.call_count == 2
    assert service._get_cache(service._cache_key("subject_lines", {})) is None


def test_timeout_does_not_retry(service):
    generate = service.client.models.generate_content
    generate.side_effect = TimeoutError()
    with pytest.raises(GeminiServiceError, match="temporarily unavailable"):
        request(service)
    generate.assert_called_once()


@pytest.mark.parametrize("action,data", [
    ("subject_lines", [{}] * 5),
    ("subject_lines", SUBJECTS[:4]),
    ("subject_lines", [dict(SUBJECTS[0], predicted_open_rate=101)] * 5),
    ("email_bodies", {"casual": {}}),
    ("send_time", {"best_hour": 25}),
])
def test_invalid_fields_are_neither_retried_nor_cached(service, action, data):
    generate = service.client.models.generate_content
    generate.return_value.text = json.dumps(data)
    with pytest.raises(GeminiServiceError, match="required format"):
        request(service, action)
    generate.assert_called_once()
    assert service._get_cache(service._cache_key(action, {})) is None


def test_invalid_legacy_entry_is_replaced(service):
    key = service._cache_key("subject_lines", {})
    service._set_cache(key, [{}])
    service.client.models.generate_content.return_value.text = json.dumps(SUBJECTS)
    assert request(service) == SUBJECTS
    assert service._get_cache(key) == SUBJECTS
    service.client.models.generate_content.assert_called_once()
