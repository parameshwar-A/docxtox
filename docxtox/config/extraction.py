"""Extraction configuration for configurable parsing."""

from enum import Enum
from typing import Set, Optional, List
from dataclasses import dataclass, field


class ExtractionMode(Enum):
    """Extraction modes for selective parsing."""
    TEXT_ONLY = "text_only"           # Only text content
    IMAGES_ONLY = "images_only"       # Only images
    TABLES_ONLY = "tables_only"       # Only tables
    TEXT_AND_IMAGES = "text_images"   # Text and images
    TEXT_AND_TABLES = "text_tables"   # Text and tables
    FULL = "full"                     # Complete document structure
    CUSTOM = "custom"                 # Custom configuration


@dataclass
class ExtractionConfig:
    """Configuration for selective extraction."""
    
    mode: ExtractionMode = ExtractionMode.FULL
    custom_elements: Set[str] = field(default_factory=set)
    include_metadata: bool = False
    include_styles: bool = False
    include_hyperlinks: bool = True
    include_formatting: bool = True
    minify: bool = False  # Minify JSON and HTML output
    
    def __post_init__(self):
        """Validate and adjust configuration based on mode."""
        if self.mode != ExtractionMode.CUSTOM:
            self._apply_mode_defaults()
    
    def _apply_mode_defaults(self):
        """Apply default settings based on extraction mode."""
        mode_settings = {
            ExtractionMode.TEXT_ONLY: {
                'custom_elements': {'p', 'r', 't'},
                'include_metadata': False,
                'include_styles': False,
                'include_hyperlinks': True,
                'include_formatting': True,
            },
            ExtractionMode.IMAGES_ONLY: {
                'custom_elements': {'pic', 'drawing', 'blipFill'},
                'include_metadata': False,
                'include_styles': False,
                'include_hyperlinks': False,
                'include_formatting': False,
            },
            ExtractionMode.TABLES_ONLY: {
                'custom_elements': {'tbl', 'tr', 'tc'},
                'include_metadata': False,
                'include_styles': True,
                'include_hyperlinks': False,
                'include_formatting': False,
            },
            ExtractionMode.TEXT_AND_IMAGES: {
                'custom_elements': {'p', 'r', 't', 'pic', 'drawing'},
                'include_metadata': False,
                'include_styles': False,
                'include_hyperlinks': True,
                'include_formatting': True,
            },
            ExtractionMode.TEXT_AND_TABLES: {
                'custom_elements': {'p', 'r', 't', 'tbl', 'tr', 'tc'},
                'include_metadata': False,
                'include_styles': True,
                'include_hyperlinks': True,
                'include_formatting': True,
            },
            ExtractionMode.FULL: {
                'custom_elements': {'*'},  # All elements
                'include_metadata': True,
                'include_styles': True,
                'include_hyperlinks': True,
                'include_formatting': True,
            },
        }
        
        settings = mode_settings.get(self.mode, {})
        for key, value in settings.items():
            if key == 'custom_elements' and value == {'*'}:
                continue  # Don't override custom elements in full mode
            setattr(self, key, value)
    
    def should_extract_element(self, element_tag: str) -> bool:
        """
        Determine if an element should be extracted based on configuration.
        
        Args:
            element_tag: The XML tag to check
        
        Returns:
            True if element should be extracted, False otherwise
        """
        if self.mode == ExtractionMode.FULL:
            return True
        
        if self.mode == ExtractionMode.CUSTOM:
            return element_tag in self.custom_elements or '*' in self.custom_elements
        
        return element_tag in self.custom_elements
    
    def get_active_elements(self) -> Set[str]:
        """Get the set of elements that will be extracted."""
        if self.mode == ExtractionMode.FULL:
            return {'*'}
        return self.custom_elements.copy()


# Predefined extraction profiles
EXTRACTION_PROFILES = {
    'minimal': ExtractionConfig(
        mode=ExtractionMode.TEXT_ONLY,
        include_formatting=False,
        include_hyperlinks=False,
    ),
    'standard': ExtractionConfig(
        mode=ExtractionMode.TEXT_AND_TABLES,
        include_formatting=True,
        include_hyperlinks=True,
    ),
    'rich': ExtractionConfig(
        mode=ExtractionMode.FULL,
        include_metadata=True,
        include_styles=True,
    ),
}
