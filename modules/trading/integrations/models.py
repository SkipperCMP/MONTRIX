"""Domain models."""

from __future__ import annotations
from dataclasses import dataclass


@dataclass(slots=True)
class PlaceholderModel:
    """Replace with real domain entities."""
    id: str = 'placeholder'
