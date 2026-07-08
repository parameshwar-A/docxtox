"""Extraction strategies module."""

from .base import ExtractionStrategy
from .text import TextExtractionStrategy

__all__ = [
    'ExtractionStrategy',
    'TextExtractionStrategy'
]
