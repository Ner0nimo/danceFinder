"""Tests for dance style data loading and validation."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.app.dance_styles import (
    DanceStyle,
    DanceStyleDatabase,
    TimeSignature,
    load_dance_styles,
)

DANCE_STYLES_PATH = (
    Path(__file__).resolve().parent.parent / "shared" / "dance_styles" / "dance_styles.json"
)


def test_dance_styles_file_exists() -> None:
    assert DANCE_STYLES_PATH.is_file(), f"Missing: {DANCE_STYLES_PATH}"


def test_dance_styles_file_is_valid_json() -> None:
    with open(DANCE_STYLES_PATH, encoding="utf-8") as f:
        data = json.load(f)
    assert "styles" in data
    assert isinstance(data["styles"], list)
    assert len(data["styles"]) > 0


def test_load_dance_styles_returns_valid_database() -> None:
    db = load_dance_styles(DANCE_STYLES_PATH)
    assert isinstance(db, DanceStyleDatabase)
    assert len(db.styles) > 0


def test_all_styles_have_required_fields() -> None:
    db = load_dance_styles(DANCE_STYLES_PATH)
    for style in db.styles:
        assert style.id
        assert style.name
        assert style.category
        assert style.bpm_min > 0
        assert style.bpm_max >= style.bpm_min
        assert len(style.time_signatures) > 0


def test_style_ids_are_unique() -> None:
    db = load_dance_styles(DANCE_STYLES_PATH)
    ids = [s.id for s in db.styles]
    assert len(ids) == len(set(ids)), "Duplicate dance style IDs found"


def test_expected_standard_dances_present() -> None:
    db = load_dance_styles(DANCE_STYLES_PATH)
    ids = {s.id for s in db.styles}
    expected = {"walzer", "tango", "foxtrott", "quickstep"}
    assert expected.issubset(ids), f"Missing standard dances: {expected - ids}"


def test_expected_latin_dances_present() -> None:
    db = load_dance_styles(DANCE_STYLES_PATH)
    ids = {s.id for s in db.styles}
    expected = {"cha-cha", "rumba", "jive", "samba", "salsa", "bachata"}
    assert expected.issubset(ids), f"Missing latin dances: {expected - ids}"


def test_bpm_max_less_than_bpm_min_raises() -> None:
    with pytest.raises(ValidationError):
        DanceStyle(
            id="invalid",
            name="Invalid",
            category="Test",
            bpm_min=100,
            bpm_max=50,
            time_signatures=[TimeSignature(numerator=4, denominator=4)],
        )


def test_time_signature_str() -> None:
    ts = TimeSignature(numerator=3, denominator=4)
    assert str(ts) == "3/4"


def test_dance_styles_api_endpoint() -> None:
    from fastapi.testclient import TestClient

    from backend.app.main import app

    with TestClient(app) as client:
        response = client.get("/api/dance-styles")
    assert response.status_code == 200
    data = response.json()
    assert "styles" in data
    assert len(data["styles"]) > 0
