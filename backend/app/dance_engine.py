"""Rule-based dance style matching engine.

Matches a given BPM and time signature against known dance styles,
returning ranked suggestions with confidence scores.

Confidence scoring:
- Time signature must match (hard filter, score 0 if no match)
- BPM within ideal range:      confidence 0.85 - 1.0
- BPM within acceptable range:  confidence 0.50 - 0.84
- BPM within tolerance (10%):  confidence 0.10 - 0.49
- BPM beyond tolerance:        excluded (score 0)
"""

from pydantic import BaseModel, Field

from backend.app.dance_styles import DanceStyle, DanceStyleDatabase

# Tolerance beyond bpm_min/bpm_max as a fraction (e.g. 0.10 = 10%)
BPM_TOLERANCE = 0.10

# Minimum confidence threshold for a match to be included in results
MIN_CONFIDENCE = 0.10


class MatchRequest(BaseModel):
    """Input for dance style matching."""

    bpm: float = Field(ge=20, le=300)
    time_signature_numerator: int = Field(ge=1, le=32)
    time_signature_denominator: int = Field(ge=1, le=32)


class DanceMatch(BaseModel):
    """A single dance style match with confidence score."""

    style_id: str
    name: str
    category: str
    confidence: float = Field(ge=0.0, le=1.0)
    bpm: float
    time_signature: str
    reason: str


class MatchResult(BaseModel):
    """Ranked list of dance style matches."""

    matches: list[DanceMatch]
    query_bpm: float
    query_time_signature: str


def _time_signature_matches(style: DanceStyle, numerator: int, denominator: int) -> bool:
    """Check if the given time signature matches any of the style's signatures."""
    return any(
        ts.numerator == numerator and ts.denominator == denominator for ts in style.time_signatures
    )


def _bpm_confidence(style: DanceStyle, bpm: float) -> tuple[float, str]:
    """Calculate BPM-based confidence score and human-readable reason.

    Returns (confidence, reason). Confidence is 0.0 if BPM is beyond tolerance.
    """
    # Check ideal range first (highest confidence)
    if (
        style.ideal_bpm_min is not None
        and style.ideal_bpm_max is not None
        and style.ideal_bpm_min <= bpm <= style.ideal_bpm_max
    ):
        # Scale within ideal range: center = 1.0, edges = 0.85
        ideal_center = (style.ideal_bpm_min + style.ideal_bpm_max) / 2
        ideal_half_width = (style.ideal_bpm_max - style.ideal_bpm_min) / 2
        if ideal_half_width == 0:
            return 1.0, "BPM im idealen Bereich"
        distance = abs(bpm - ideal_center)
        score = 1.0 - (distance / ideal_half_width) * 0.15
        return round(score, 3), "BPM im idealen Bereich"

    # Check acceptable range
    if style.bpm_min <= bpm <= style.bpm_max:
        # Scale within acceptable range but outside ideal: 0.50 - 0.84
        range_center = (style.bpm_min + style.bpm_max) / 2
        range_half_width = (style.bpm_max - style.bpm_min) / 2
        if range_half_width == 0:
            return 0.84, "BPM im Toleranzbereich"
        distance = abs(bpm - range_center)
        # Normalize: closer to center = higher score
        normalized = 1.0 - (distance / range_half_width)
        score = 0.50 + normalized * 0.34
        return round(score, 3), "BPM im Toleranzbereich"

    # Check tolerance zone (outside acceptable range but within BPM_TOLERANCE)
    tolerance_low = style.bpm_min * (1 - BPM_TOLERANCE)
    tolerance_high = style.bpm_max * (1 + BPM_TOLERANCE)

    if tolerance_low <= bpm < style.bpm_min:
        # Below range but within tolerance
        distance_below = style.bpm_min - bpm
        tolerance_width = style.bpm_min * BPM_TOLERANCE
        score = 0.49 * (1 - distance_below / tolerance_width)
        return round(max(score, 0.0), 3), "BPM leicht unter Toleranzbereich"

    if style.bpm_max < bpm <= tolerance_high:
        # Above range but within tolerance
        distance_above = bpm - style.bpm_max
        tolerance_width = style.bpm_max * BPM_TOLERANCE
        score = 0.49 * (1 - distance_above / tolerance_width)
        return round(max(score, 0.0), 3), "BPM leicht über Toleranzbereich"

    return 0.0, "BPM außerhalb des Toleranzbereichs"


def match_dance_styles(
    db: DanceStyleDatabase,
    bpm: float,
    time_signature_numerator: int,
    time_signature_denominator: int,
) -> MatchResult:
    """Match BPM and time signature against all known dance styles.

    Returns a MatchResult with matches sorted by confidence (descending).
    Only matches with confidence >= MIN_CONFIDENCE are included.
    """
    query_ts = f"{time_signature_numerator}/{time_signature_denominator}"
    matches: list[DanceMatch] = []

    for style in db.styles:
        # Hard filter: time signature must match
        if not _time_signature_matches(style, time_signature_numerator, time_signature_denominator):
            continue

        confidence, reason = _bpm_confidence(style, bpm)

        if confidence < MIN_CONFIDENCE:
            continue

        matches.append(
            DanceMatch(
                style_id=style.id,
                name=style.name,
                category=style.category,
                confidence=confidence,
                bpm=bpm,
                time_signature=query_ts,
                reason=reason,
            )
        )

    # Sort by confidence descending, then by name for stable ordering
    matches.sort(key=lambda m: (-m.confidence, m.name))

    return MatchResult(
        matches=matches,
        query_bpm=bpm,
        query_time_signature=query_ts,
    )
