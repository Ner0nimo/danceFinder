"""Tests for the dance matching engine."""

from pathlib import Path

import pytest

from backend.app.dance_engine import MIN_CONFIDENCE, match_dance_styles
from backend.app.dance_styles import DanceStyleDatabase, load_dance_styles

DANCE_STYLES_PATH = (
    Path(__file__).resolve().parent.parent / "shared" / "dance_styles" / "dance_styles.json"
)


@pytest.fixture
def db() -> DanceStyleDatabase:
    return load_dance_styles(DANCE_STYLES_PATH)


def _match(db: DanceStyleDatabase, bpm: float, num: int, den: int):
    """Shorthand for match_dance_styles."""
    return match_dance_styles(
        db,
        bpm=bpm,
        time_signature_numerator=num,
        time_signature_denominator=den,
    )


def _ids(result) -> set[str]:
    return {m.style_id for m in result.matches}


# --- Time signature filtering ---


def test_walzer_matched_with_3_4(db):
    result = _match(db, 90, 3, 4)
    assert "walzer" in _ids(result)


def test_walzer_not_matched_with_4_4(db):
    result = _match(db, 90, 4, 4)
    assert "walzer" not in _ids(result)


def test_wiener_walzer_matched_with_3_4(db):
    result = _match(db, 176, 3, 4)
    assert "wiener-walzer" in _ids(result)


def test_tango_matched_with_2_4(db):
    result = _match(db, 128, 2, 4)
    assert "tango" in _ids(result)


def test_tango_matched_with_4_4(db):
    result = _match(db, 128, 4, 4)
    assert "tango" in _ids(result)


def test_unusual_time_signature_no_matches(db):
    result = _match(db, 120, 7, 8)
    assert len(result.matches) == 0


def test_5_4_time_signature_no_matches(db):
    result = _match(db, 120, 5, 4)
    assert len(result.matches) == 0


# --- BPM within ideal range (highest confidence) ---


def test_bpm_in_ideal_range_high_confidence(db):
    result = _match(db, 90, 3, 4)
    walzer = next(m for m in result.matches if m.style_id == "walzer")
    assert walzer.confidence >= 0.85
    assert "ideal" in walzer.reason.lower()


def test_bpm_at_ideal_center_highest_confidence(db):
    result = _match(db, 90, 3, 4)
    walzer = next(m for m in result.matches if m.style_id == "walzer")
    assert walzer.confidence == 1.0


# --- BPM within acceptable range but outside ideal ---


def test_bpm_in_acceptable_range_medium_confidence(db):
    # Walzer acceptable: 84-96, ideal: 88-92. BPM=85 is below ideal.
    result = _match(db, 85, 3, 4)
    walzer = next(m for m in result.matches if m.style_id == "walzer")
    assert 0.50 <= walzer.confidence < 0.85
    assert "Toleranzbereich" in walzer.reason


def test_bpm_at_acceptable_edge_lower_confidence(db):
    # Walzer acceptable: 84-96. BPM=84 is at the very edge.
    result = _match(db, 84, 3, 4)
    walzer = next(m for m in result.matches if m.style_id == "walzer")
    assert 0.50 <= walzer.confidence < 0.70


# --- BPM within tolerance zone (outside acceptable range) ---


def test_bpm_slightly_below_range_within_tolerance(db):
    # Walzer bpm_min=84, tolerance=10% → 75.6. BPM=80 is within tolerance.
    result = _match(db, 80, 3, 4)
    walzer = next((m for m in result.matches if m.style_id == "walzer"), None)
    assert walzer is not None
    assert walzer.confidence < 0.50
    assert walzer.confidence >= MIN_CONFIDENCE


def test_bpm_slightly_above_range_within_tolerance(db):
    # Walzer bpm_max=96, tolerance=10% → 105.6. BPM=100 is within tolerance.
    result = _match(db, 100, 3, 4)
    walzer = next((m for m in result.matches if m.style_id == "walzer"), None)
    assert walzer is not None
    assert walzer.confidence < 0.50


def test_bpm_far_below_tolerance_excluded(db):
    # Walzer tolerance low = 75.6. BPM=70 is far below.
    result = _match(db, 70, 3, 4)
    assert "walzer" not in _ids(result)


def test_bpm_far_above_tolerance_excluded(db):
    # Walzer tolerance high = 105.6. BPM=120 is far above.
    result = _match(db, 120, 3, 4)
    assert "walzer" not in _ids(result)


# --- Multiple matches and ranking ---


def test_multiple_matches_sorted_by_confidence(db):
    result = _match(db, 128, 4, 4)
    assert len(result.matches) > 1
    confidences = [m.confidence for m in result.matches]
    assert confidences == sorted(confidences, reverse=True)


def test_best_match_is_first(db):
    result = _match(db, 90, 3, 4)
    assert len(result.matches) > 0
    assert result.matches[0].style_id == "walzer"
    assert result.matches[0].confidence == 1.0


def test_chacha_vs_rumba_at_124_bpm(db):
    # At 124 BPM 4/4: Cha-Cha ideal (122-126), Rumba ideal (120-128)
    result = _match(db, 124, 4, 4)
    ids = _ids(result)
    assert "cha-cha" in ids
    assert "rumba" in ids


# --- Edge cases ---


def test_very_low_bpm(db):
    result = _match(db, 20, 4, 4)
    assert len(result.matches) == 0


def test_very_high_bpm(db):
    # Salsa max 250, +10% = 275. 300 is beyond.
    result = _match(db, 300, 4, 4)
    assert "salsa" not in _ids(result)


def test_salsa_wide_range_ideal(db):
    # Salsa: 150-250, ideal 180-220. Test at 200 (ideal).
    result = _match(db, 200, 4, 4)
    salsa = next(m for m in result.matches if m.style_id == "salsa")
    assert salsa.confidence >= 0.85


def test_salsa_at_range_edge(db):
    # Salsa: 150-250. Test at 155 (acceptable, below ideal).
    result = _match(db, 155, 4, 4)
    salsa = next(m for m in result.matches if m.style_id == "salsa")
    assert 0.50 <= salsa.confidence < 0.85


def test_query_params_in_result(db):
    result = _match(db, 128, 4, 4)
    assert result.query_bpm == 128
    assert result.query_time_signature == "4/4"


def test_match_contains_required_fields(db):
    result = _match(db, 90, 3, 4)
    assert len(result.matches) > 0
    match = result.matches[0]
    assert match.style_id
    assert match.name
    assert match.category
    assert 0.0 <= match.confidence <= 1.0
    assert match.bpm == 90
    assert match.time_signature == "3/4"
    assert match.reason


# --- API endpoint tests ---


def test_match_api_endpoint():
    from fastapi.testclient import TestClient

    from backend.app.main import app

    with TestClient(app) as client:
        response = client.post(
            "/api/match",
            json={
                "bpm": 90,
                "time_signature_numerator": 3,
                "time_signature_denominator": 4,
            },
        )
    assert response.status_code == 200
    data = response.json()
    assert "matches" in data
    assert data["query_bpm"] == 90
    assert data["query_time_signature"] == "3/4"
    assert len(data["matches"]) > 0
    assert data["matches"][0]["style_id"] == "walzer"


def test_match_api_endpoint_invalid_bpm():
    from fastapi.testclient import TestClient

    from backend.app.main import app

    with TestClient(app) as client:
        response = client.post(
            "/api/match",
            json={
                "bpm": 500,
                "time_signature_numerator": 4,
                "time_signature_denominator": 4,
            },
        )
    assert response.status_code == 422


def test_match_api_endpoint_missing_fields():
    from fastapi.testclient import TestClient

    from backend.app.main import app

    with TestClient(app) as client:
        response = client.post("/api/match", json={"bpm": 120})
    assert response.status_code == 422
