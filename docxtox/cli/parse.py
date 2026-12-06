import sys
import argparse
import tempfile
import shutil
from docxtox.doctools.extract import extract_docx
from docxtox.parser import parse_docx, DocxParseError
from docxtox.config import ExtractionConfig, ExtractionMode, EXTRACTION_PROFILES
from docxtox.config_loader import load_config_from_file
from docxtox.logger_config import setup_logger, get_logger


def main():
    parser = argparse.ArgumentParser(
        description="Extract and parse DOCX files to structured JSON output"
    )
    parser.add_argument("docx_file", help="Path to the .docx file")
    parser.add_argument(
        "output_dir", nargs="?", help="Directory to extract files to (optional, defaults to temp directory)"
    )
    parser.add_argument("--json", "-j", help="Path to write JSON output (optional)")
    parser.add_argument("--markdown", "-m", help="Path to write Markdown output (optional)")
    parser.add_argument(
        "--extract-only",
        action="store_true",
        help="Only extract DOCX without parsing to JSON",
    )
    parser.add_argument(
        "--config", "-c",
        help="Path to YAML configuration file (overrides other options)"
    )
    parser.add_argument(
        "--images-dir",
        help="Directory to extract images to (optional)"
    )
    parser.add_argument(
        "--tables-dir",
        help="Directory to extract table HTML files to (optional)"
    )
    parser.add_argument(
        "--minify",
        action="store_true",
        help="Minify JSON and HTML output to reduce size"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging mode"
    )
    
    # Extraction mode options
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--mode",
        choices=["text_only", "images_only", "tables_only", "text_images", "text_tables", "full"],
        help="Extraction mode for selective parsing"
    )
    mode_group.add_argument(
        "--profile",
        choices=["minimal", "standard", "rich"],
        help="Predefined extraction profile"
    )
    
    # Additional extraction options
    parser.add_argument(
        "--include-metadata",
        action="store_true",
        help="Include document metadata in output"
    )
    parser.add_argument(
        "--include-styles",
        action="store_true",
        help="Include style information in output"
    )
    parser.add_argument(
        "--no-formatting",
        action="store_true",
        help="Exclude text formatting (bold, italic, etc.)"
    )
    parser.add_argument(
        "--no-hyperlinks",
        action="store_true",
        help="Exclude hyperlink information"
    )

    args = parser.parse_args()
    
    # Setup logging
    log_level = "DEBUG" if args.debug else "INFO"
    logger = setup_logger("docx_parser", log_level)
    logger.info(f"Starting DOCX parser with log level: {log_level}")

    try:
        # Step 1: Extract DOCX
        print(f"Extracting DOCX file: {args.docx_file}")
        
        # Use temp directory if output_dir not specified
        use_temp = args.output_dir is None
        if use_temp:
            temp_dir = tempfile.mkdtemp(prefix="docx_extract_")
            extraction_dir = extract_docx(args.docx_file, temp_dir)
        else:
            extraction_dir = extract_docx(args.docx_file, args.output_dir)

        if not extraction_dir:
            print("Extraction failed.")
            if use_temp:
                shutil.rmtree(temp_dir, ignore_errors=True)
            sys.exit(1)

        print(f"✓ Extraction completed successfully to: {extraction_dir}")

        # Step 2: Parse to JSON (unless extract-only flag is set)
        if not args.extract_only:
            print("\nParsing document structure...")
            json_output = args.json if args.json else None
            markdown_output = args.markdown if args.markdown else None
            
            # Build extraction configuration
            config = None
            
            # Load from config file if provided (overrides other options)
            if args.config:
                try:
                    config = load_config_from_file(args.config)
                    print(f"Using config file: {args.config}")
                except (FileNotFoundError, ValueError) as e:
                    print(f"Error loading config file: {e}")
                    if use_temp:
                        shutil.rmtree(temp_dir, ignore_errors=True)
                    sys.exit(1)
            elif args.profile:
                config = EXTRACTION_PROFILES[args.profile]
                print(f"Using profile: {args.profile}")
            elif args.mode:
                mode_map = {
                    "text_only": ExtractionMode.TEXT_ONLY,
                    "images_only": ExtractionMode.IMAGES_ONLY,
                    "tables_only": ExtractionMode.TABLES_ONLY,
                    "text_images": ExtractionMode.TEXT_AND_IMAGES,
                    "text_tables": ExtractionMode.TEXT_AND_TABLES,
                    "full": ExtractionMode.FULL,
                }
                config = ExtractionConfig(mode=mode_map[args.mode])
                print(f"Using mode: {args.mode}")
            
            # Apply additional options if config exists and not from config file
            if config and not args.config:
                if args.include_metadata:
                    config.include_metadata = True
                if args.include_styles:
                    config.include_styles = True
                if args.no_formatting:
                    config.include_formatting = False
                if args.no_hyperlinks:
                    config.include_hyperlinks = False
                if args.minify:
                    config.minify = True

            try:
                document = parse_docx(
                    extraction_dir,
                    json_output,
                    config,
                    args.images_dir,
                    args.tables_dir,
                    output_markdown=markdown_output,
                )

                if json_output:
                    print(f"✓ JSON output written to: {json_output}")
                if markdown_output:
                    from docxtox.utils.markdown_converter import FONT_SIZE_DISCLAIMER

                    print(f"✓ Markdown output written to: {markdown_output}")
                    print(f"  {FONT_SIZE_DISCLAIMER}")
                if not json_output and not markdown_output:
                    print("✓ Document parsed successfully")
                    print(f"  - Paragraphs extracted: {len(document.paragraphs)}")

                    # Print summary
                    print("\nDocument Summary:")
                    for i, para in enumerate(document.paragraphs[:5], 1):
                        preview = (
                            para.text[:50] + "..." if len(para.text) > 50 else para.text
                        )
                        print(f"  {i}. {preview}")

                    if len(document.paragraphs) > 5:
                        print(
                            f"  ... and {len(document.paragraphs) - 5} more paragraphs"
                        )

                # Cleanup temp directory after successful JSON creation
                if use_temp:
                    print(f"\nCleaning up temporary extraction directory: {temp_dir}")
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    print("✓ Cleanup completed")

            except DocxParseError as e:
                print(f"Parsing error: {e}")
                if use_temp:
                    shutil.rmtree(temp_dir, ignore_errors=True)
                sys.exit(1)
        else:
            # Extract-only mode: keep the extraction directory
            print(f"\nExtraction-only mode. Files preserved in: {extraction_dir}")

    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
