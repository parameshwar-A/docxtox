"""Simple utility tool for DOCX content extraction."""

import sys
import argparse
from utils import (
    load_document,
    extract_text,
    extract_markdown,
    list_headings,
    extract_heading_by_index,
    extract_toc_text,
    extract_toc_markdown,
    list_tables,
    extract_table_by_index
)


def main():
    parser = argparse.ArgumentParser(
        description="Simple utility tool for DOCX content extraction",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract plain text from DOCX
  python docx_util.py document.docx text --output output.txt
  
  # Extract plain text from existing JSON (no re-extraction)
  python docx_util.py document.json text --output output.txt
  
  # Extract as markdown from DOCX
  python docx_util.py document.docx markdown --output output.md
  
  # Interactive heading extraction from JSON
  python docx_util.py document.json heading --output section.txt
  
  # Extract TOC from DOCX
  python docx_util.py document.docx toc --format markdown --output toc.md
  
  # Interactive table extraction from JSON
  python docx_util.py document.json table --output table.html
        """
    )
    
    parser.add_argument("input_file", help="Path to .docx or .json file")
    parser.add_argument("command", 
                       choices=["text", "markdown", "heading", "toc", "table"],
                       help="Extraction command")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--format", choices=["text", "markdown"], 
                       default="text", help="Output format (for toc command)")
    parser.add_argument("--index", "-i", type=int, 
                       help="Index for heading/table selection (skip interactive menu)")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    args = parser.parse_args()
    
    try:
        # Load document (handles both JSON and DOCX)
        print(f"Loading document from: {args.input_file}")
        document = load_document(args.input_file)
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
            print("Extracting as markdown...")
            result = extract_markdown(document, args.output)
            if not args.output:
                print(result)
            else:
                print(f"✓ Markdown written to: {args.output}")
        
        elif args.command == "heading":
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
