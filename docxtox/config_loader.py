"""Configuration loader for external config files."""

import yaml
from pathlib import Path
from typing import Optional
from docxtox.config import ExtractionConfig, ExtractionMode


def load_config_from_file(config_path: str) -> ExtractionConfig:
    """
    Load extraction configuration from a YAML file.
    
    Args:
        config_path: Path to the YAML config file
    
    Returns:
        ExtractionConfig instance
    
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config file is invalid
    """
    config_file = Path(config_path)
    
    if not config_file.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_file, 'r') as f:
        config_data = yaml.safe_load(f)
    
    if not config_data:
        raise ValueError(f"Config file is empty: {config_path}")
    
    # Parse mode
    mode_str = config_data.get('mode', 'full')
    mode_map = {
        'text_only': ExtractionMode.TEXT_ONLY,
        'images_only': ExtractionMode.IMAGES_ONLY,
        'tables_only': ExtractionMode.TABLES_ONLY,
        'text_images': ExtractionMode.TEXT_AND_IMAGES,
        'text_tables': ExtractionMode.TEXT_AND_TABLES,
        'full': ExtractionMode.FULL,
        'custom': ExtractionMode.CUSTOM,
    }
    
    if mode_str not in mode_map:
        raise ValueError(f"Invalid mode in config: {mode_str}")
    
    mode = mode_map[mode_str]
    
    # Create config
    config = ExtractionConfig(
        mode=mode,
        custom_elements=set(config_data.get('custom_elements', [])),
        include_metadata=config_data.get('include_metadata', False),
        include_styles=config_data.get('include_styles', False),
        include_hyperlinks=config_data.get('include_hyperlinks', True),
        include_formatting=config_data.get('include_formatting', True),
        minify=config_data.get('minify', False),
    )
    
    return config


def create_sample_config(output_path: str = "docx_parser_config.yaml") -> None:
    """
    Create a sample configuration file.
    
    Args:
        output_path: Path where to create the sample config file
    """
    sample_config = {
        'mode': 'full',  # Options: text_only, images_only, tables_only, text_images, text_tables, full, custom
        'custom_elements': [],  # Only used if mode is 'custom'
        'include_metadata': False,
        'include_styles': False,
        'include_hyperlinks': True,
        'include_formatting': True,
        'minify': False,  # Minify JSON and HTML output
    }
    
    with open(output_path, 'w') as f:
        yaml.dump(sample_config, f, default_flow_style=False, sort_keys=False)
    
    print(f"Sample config created at: {output_path}")
