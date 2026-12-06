"""Simple utility tool for DOCX content extraction."""

import sys
import argparse
from docxtox.utils import (
    load_document,
    extract_text,
    extract_markdown,
    list_headings,
    extract_heading_by_index,
    extract_all_headings,
    extract_toc_text,
    extract_toc_markdown,
    list_tables,
    extract_table_by_index,
    list_headers_footers,
    extract_header_footer_by_index,
    extract_all_headers_footers,
    extract_all_headers,
    extract_all_footers
)


def main():
    parser = argparse.ArgumentParser(
        description="Simple utility tool for DOCX content extraction",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract plain text from DOCX
  docxtox-util document.docx text --output output.txt
  
  # Extract plain text from existing JSON (no re-extraction)
  docxtox-util document.json text --output output.txt
  
  # Extract as markdown from DOCX
  docxtox-util document.docx markdown --output output.md
  
  # Interactive heading extraction from JSON
  docxtox-util document.json heading --output section.txt
  
  # Extract TOC from DOCX
  docxtox-util document.docx toc --format markdown --output toc.md
  
  # Interactive table extraction from JSON
  docxtox-util document.json table --output table.html
  
  # Extract all headings from DOCX
  docxtox-util document.docx heading --all --output headings.txt
  
  # Extract all headers and footers from DOCX
  docxtox-util document.docx header-footer --all --output headers_footers.txt
  
  # Extract all headers only from JSON
  docxtox-util document.json header-footer --type header --all --output headers.txt
  
  # Extract all footers only from JSON
  docxtox-util document.json header-footer --type footer --all --output footers.txt
  
  # Interactive header extraction from JSON
  docxtox-util document.json header-footer --type header --output header.txt
  
  # Extract specific footer by index
  docxtox-util document.json header-footer --type footer --index 1 --output footer.txt
        """
    )
    
    parser.add_argument("input_file", help="Path to .docx or .json file")
    parser.add_argument("command", 
                       choices=["text", "markdown", "heading", "toc", "table", "header-footer"],
                       help="Extraction command")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--format", choices=["text", "markdown"], 
                       default="text", help="Output format (for toc command)")
    parser.add_argument("--index", "-i", type=int, 
                       help="Index for heading/table/header-footer selection (skip interactive menu)")
    parser.add_argument("--type", choices=["header", "footer"], 
                       help="Type for header-footer command (header or footer)")
    parser.add_argument("--all", action="store_true", 
                       help="Extract all headers and footers (for header-footer command)")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    args = parser.parse_args()
    
    try:
        # Load document (handles both JSON and DOCX)
        print(f"Loading document from: {args.input_file}")
        images_dir = None
        if args.command == "markdown" and args.output:
            from pathlib import Path

            out_path = Path(args.output)
            images_dir = str(out_path.parent / f"{out_path.stem}_images")
        document = load_document(args.input_file, images_output_dir=images_dir)
        print(f"✓ Loaded document with {len(document.paragraphs)} paragraphs")
        
        # Execute command
        if args.command == "text":
            print("Extracting plain text...")
            result = extract_text(document, args.output)
            if not args.output:
                print(result)
            else:
                print(f"✓ Text written to: {args.output}")
        
        elif args.command == "markdown":
            from docxtox.utils.markdown_converter import FONT_SIZE_DISCLAIMER

            print("Extracting as markdown...")
            print(FONT_SIZE_DISCLAIMER)
            result = extract_markdown(document, args.output)
            if not args.output:
                print(result)
            else:
                print(f"✓ Markdown written to: {args.output}")
        
        elif args.command == "heading":
            if args.all:
                # Extract all headings
                print("Extracting all headings...")
                result = extract_all_headings(document, args.output)
                if not args.output:
                    print(result)
                else:
                    print(f"✓ Headings written to: {args.output}")
            else:
                headings = list_headings(document)
                
                if not headings:
                    print("No headings found in document.")
                    sys.exit(0)
                
                # Use provided index or show interactive menu
                if args.index:
                    heading_index = args.index
                    if heading_index < 1 or heading_index > len(headings):
                        print(f"Error: Invalid index. Valid range: 1-{len(headings)}")
                        sys.exit(1)
                    selected_heading = headings[heading_index - 1]
                else:
                    # Show interactive menu
                    print(f"\nFound {len(headings)} headings:\n")
                    for heading in headings:
                        indent = "  " * (heading['level'] - 1)
                        print(f"{heading['index']}. {indent}H{heading['level']}: {heading['text']}")
                    
                    print("\nSelect heading by index:")
                    try:
                        heading_index = int(input("> "))
                        if heading_index < 1 or heading_index > len(headings):
                            print(f"Error: Invalid index. Valid range: 1-{len(headings)}")
                            sys.exit(1)
                        selected_heading = headings[heading_index - 1]
                    except ValueError:
                        print("Error: Please enter a valid number")
                        sys.exit(1)
                
                print(f"\nExtracting content under: {selected_heading['text']}")
                result = extract_heading_by_index(document, heading_index, args.output)
                
                if not args.output:
                    print(result)
                else:
                    print(f"✓ Content written to: {args.output}")
        
        elif args.command == "toc":
            print("Extracting Table of Contents...")
            if args.format == "markdown":
                result = extract_toc_markdown(document, args.output)
            else:
                result = extract_toc_text(document, args.output)
            
            if not args.output:
                print(result)
            else:
                print(f"✓ TOC written to: {args.output}")
        
        elif args.command == "table":
            tables = list_tables(document)
            
            if not tables:
                print("No tables found in document.")
                sys.exit(0)
            
            # Use provided index or show interactive menu
            if args.index:
                table_index = args.index
                if table_index < 1 or table_index > len(tables):
                    print(f"Error: Invalid index. Valid range: 1-{len(tables)}")
                    sys.exit(1)
                selected_table = tables[table_index - 1]
            else:
                # Show interactive menu
                print(f"\nFound {len(tables)} tables:\n")
                for table in tables:
                    print(f"{table['index']}. Table {table['table_number']} "
                          f"({table['rows_count']}x{table['columns_count']}) "
                          f"- Style: {table['style'] or 'Default'}")
                
                print("\nSelect table by index:")
                try:
                    table_index = int(input("> "))
                    if table_index < 1 or table_index > len(tables):
                        print(f"Error: Invalid index. Valid range: 1-{len(tables)}")
                        sys.exit(1)
                    selected_table = tables[table_index - 1]
                except ValueError:
                    print("Error: Please enter a valid number")
                    sys.exit(1)
            
            print(f"\nExtracting table {selected_table['table_number']}")
            result = extract_table_by_index(document, table_index, args.output)
            
            if not args.output:
                print(result)
            else:
                print(f"✓ Table HTML written to: {args.output}")
        
        elif args.command == "header-footer":
            if args.all:
                # Extract all headers and footers, or specific type if specified
                if args.type == "header":
                    print("Extracting all headers...")
                    result = extract_all_headers(document, args.output)
                elif args.type == "footer":
                    print("Extracting all footers...")
                    result = extract_all_footers(document, args.output)
                else:
                    print("Extracting all headers and footers...")
                    result = extract_all_headers_footers(document, args.output)
                
                if not args.output:
                    print(result)
                else:
                    print(f"✓ Headers and footers written to: {args.output}")
            else:
                # Need to select specific header or footer
                if not args.type:
                    print("Error: --type is required when not using --all")
                    print("Use --type header or --type footer")
                    sys.exit(1)
                
                hf_list = list_headers_footers(document)
                items = hf_list[f"{args.type}s"]
                
                if not items:
                    print(f"No {args.type}s found in document.")
                    sys.exit(0)
                
                # Use provided index or show interactive menu
                if args.index:
                    hf_index = args.index
                    if hf_index < 1 or hf_index > len(items):
                        print(f"Error: Invalid index. Valid range: 1-{len(items)}")
                        sys.exit(1)
                else:
                    # Show interactive menu
                    print(f"\nFound {len(items)} {args.type}s:\n")
                    for item in items:
                        subtype_info = f" ({item['subtype']})" if item['subtype'] != 'default' else ""
                        print(f"{item['index']}. {args.type.capitalize()}{subtype_info} "
                              f"- {item['paragraphs_count']} paragraphs, "
                              f"{item['fields_count']} fields")
                        if item['page_number_position']:
                            print(f"   Page number position: {item['page_number_position']}")
                    
                    print(f"\nSelect {args.type} by index:")
                    try:
                        hf_index = int(input("> "))
                        if hf_index < 1 or hf_index > len(items):
                            print(f"Error: Invalid index. Valid range: 1-{len(items)}")
                            sys.exit(1)
                    except ValueError:
                        print("Error: Please enter a valid number")
                        sys.exit(1)
                
                print(f"\nExtracting {args.type} {hf_index}")
                result = extract_header_footer_by_index(document, args.type, hf_index, args.output)
                
                if not args.output:
                    print(result)
                else:
                    print(f"✓ {args.type.capitalize()} written to: {args.output}")
    
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except IndexError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
