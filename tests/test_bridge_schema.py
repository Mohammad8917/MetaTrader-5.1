"""Conformance tests for the normative Bridge envelope JSON Schema."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/bridge/envelope.schema.json"

VALID_ENVELOPE = {
    "protocol_version": "1.0",
    "schema_version": "1.0",
    "message_id": "123e4567-e89b-42d3-a456-426614174000",
    "message_type": "COMMAND",
    "session_id": "123e4567-e89b-42d3-a456-426614174001",
    "correlation_id": "123e4567-e89b-42d3-a456-426614174002",
    "request_id": "123e4567-e89b-42d3-a456-426614174003",
    "batch_id": None,
    "sequence": 1,
    "sent_at_utc": "2026-12-07T10:00:00Z",
    "source": {
        "role": "PYTHON",
        "terminal_instance_id": "terminal-test-01",
        "component": "terminal_bridge",
    },
    "status": "ACCEPTED",
    "payload": {"operation": "chart.snapshot"},
    "error": None,
}


@pytest.fixture()
def validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def test_valid_envelope_conforms(validator: Draft202012Validator) -> None:
    assert list(validator.iter_errors(VALID_ENVELOPE)) == []


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("message_id", "not-a-uuid"),
        ("message_type", "BUY"),
        ("sequence", -1),
        ("sent_at_utc", "2026-12-07T10:00:00+01:00"),
        ("status", "UNKNOWN"),
    ],
)
def test_invalid_envelope_values_are_rejected(
    validator: Draft202012Validator, field: str, value: object
) -> None:
    message = {**VALID_ENVELOPE, field: value}
    assert list(validator.iter_errors(message))


def test_unknown_top_level_fields_are_rejected(
    validator: Draft202012Validator,
) -> None:
    message = {**VALID_ENVELOPE, "private_extension": True}
    assert list(validator.iter_errors(message))


def test_error_message_requires_standard_error_object(
    validator: Draft202012Validator,
) -> None:
    message = {
        **VALID_ENVELOPE,
        "message_type": "ERROR",
        "status": "FAILED",
        "error": {"code": "INTERNAL"},
    }
    assert list(validator.iter_errors(message))


@pytest.mark.parametrize(
    ("message_type", "status"),
    [("ERROR", None), ("COMMAND_RESULT", "FAILED")],
)
def test_error_states_require_error_object(
    validator: Draft202012Validator, message_type: str, status: str | None
) -> None:
    message = {
        **VALID_ENVELOPE,
        "message_type": message_type,
        "status": status,
        "error": None,
    }
    assert list(validator.iter_errors(message))


def test_standard_error_object_is_accepted(
    validator: Draft202012Validator,
) -> None:
    message = {
        **VALID_ENVELOPE,
        "message_type": "COMMAND_RESULT",
        "status": "FAILED",
        "error": {
            "code": "CHART_CONTEXT_UNAVAILABLE",
            "category": "UNAVAILABLE",
            "message": "The selected chart is unavailable.",
            "retryable": True,
            "details": {"component": "chart_context"},
        },
    }
    assert list(validator.iter_errors(message)) == []
