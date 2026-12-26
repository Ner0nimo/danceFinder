"""Dance style data loading and validation."""

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator


class TimeSignature(BaseModel):
    """A time signature as numerator/denominator (e.g. 3/4)."""

    numerator: int = Field(ge=1, le=32)
    denominator: int = Field(ge=1, le=32)

    def __str__(self) -> str:
        return f"{self.numerator}/{self.denominator}"


class DanceStyle(BaseModel):
    """A single dance style with its typical BPM range and time signatures."""

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    category: str = Field(min_length=1)
    bpm_min: int = Field(ge=20, le=300)
    bpm_max: int = Field(ge=20, le=300)
    ideal_bpm_min: int | None = Field(default=None, ge=20, le=300)
    ideal_bpm_max: int | None = Field(default=None, ge=20, le=300)
    time_signatures: list[TimeSignature] = Field(min_length=1)
    description: str = ""

    @field_validator("bpm_max")
    @classmethod
    def bpm_max_must_be_gte_bpm_min(cls, v: int, info: Any) -> int:
        if "bpm_min" in info.data and v < info.data["bpm_min"]:
            raise ValueError("bpm_max must be >= bpm_min")
        return v

    @field_validator("ideal_bpm_max")
    @classmethod
    def ideal_bpm_max_must_be_gte_ideal_bpm_min(cls, v: int | None, info: Any) -> int | None:
        if v is None:
            return v
        ideal_min = info.data.get("ideal_bpm_min")
        if ideal_min is not None and v < ideal_min:
            raise ValueError("ideal_bpm_max must be >= ideal_bpm_min")
        return v

    @field_validator("ideal_bpm_min", "ideal_bpm_max")
    @classmethod
    def ideal_bpm_must_be_within_acceptable_range(cls, v: int | None, info: Any) -> int | None:
        if v is None:
            return v
        bpm_min = info.data.get("bpm_min")
        bpm_max = info.data.get("bpm_max")
        if bpm_min is not None and v < bpm_min:
            raise ValueError("ideal_bpm must be >= bpm_min")
        if bpm_max is not None and v > bpm_max:
            raise ValueError("ideal_bpm must be <= bpm_max")
        return v


class DanceStyleDatabase(BaseModel):
    """Collection of all known dance styles."""

    styles: list[DanceStyle] = Field(min_length=1)


def load_dance_styles(path: Path | None = None) -> DanceStyleDatabase:
    """Load and validate dance style data from the shared JSON file."""
    if path is None:
        path = (
            Path(__file__).resolve().parent.parent.parent
            / "shared"
            / "dance_styles"
            / "dance_styles.json"
        )
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    return DanceStyleDatabase.model_validate(raw)
