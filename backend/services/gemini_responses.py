"""Validate Gemini output before caching, independent of stored campaign history."""

from typing import Annotated

from pydantic import BaseModel, BeforeValidator, Field, StringConstraints, TypeAdapter


def parse_percentage(value):
    if isinstance(value, str):
        return value.strip().removesuffix("%")
    if isinstance(value, bool):
        raise ValueError("Expected a percentage")
    return value


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Rate = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False), BeforeValidator(parse_percentage)]
Hour = Annotated[int, Field(strict=True, ge=0, le=23)]
Confidence = Annotated[int, Field(strict=True, ge=0, le=100)]


class Subject(BaseModel):
    subject: Text
    predicted_open_rate: Rate
    tone_match: Text
    power_words: list[Text]


class Body(BaseModel):
    subject_complement: Text
    body: Text
    cta: Text
    word_count: int = Field(strict=True, gt=0)
    predicted_ctr: Rate


class Bodies(BaseModel):
    casual: Body
    professional: Body
    urgent: Body


class Alternative(BaseModel):
    hour: Hour
    hour_display: Text
    day: Text
    confidence_pct: Confidence


class SendTime(BaseModel):
    best_hour: Hour
    best_hour_display: Text
    best_day: Text
    confidence_pct: Confidence
    predicted_open_rate_lift: Text
    reasoning: Text
    alternative_times: list[Alternative] = Field(min_length=2, max_length=2)
    timezone_note: Text


SCHEMAS = {
    "subject_lines": TypeAdapter(Annotated[list[Subject], Field(min_length=5, max_length=5)]),
    "email_bodies": TypeAdapter(Bodies),
    "send_time": TypeAdapter(SendTime),
}


def validate_response(action: str, data):
    schema = SCHEMAS[action]
    return schema.dump_python(schema.validate_python(data), mode="json")
