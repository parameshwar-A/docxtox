import sys
import os
import argparse
from doctools.extract import extract_docx
from parser import parse_docx, DocxParseError


def main():
    parser = argparse.ArgumentParser(
        description='Extract and parse DOCX files to structured JSON output'
    )
    parser.add_argument('docx_file', help='Path to the .docx file')
    parser.add_argument('output_dir', nargs='?', help='Directory to extract files to (optional)')
    parser.add_argument('--json', '-j', help='Path to write JSON output (optional)')
    parser.add_argument('--extract-only', action='store_true', 
                       help='Only extract DOCX without parsing to JSON')
    
    args = parser.parse_args()
    
    try:
        # Step 1: Extract DOCX
        print(f"Extracting DOCX file: {args.docx_file}")
        extraction_dir = extract_docx(args.docx_file, args.output_dir)
        
        if not extraction_dir:
            print("Extraction failed.")
            sys.exit(1)
        
        print(f"✓ Extraction completed successfully to: {extraction_dir}")
        
        # Step 2: Parse to JSON (unless extract-only flag is set)
        if not args.extract_only:
            print("\nParsing document structure...")
            json_output = args.json if args.json else None
            
            try:
                document = parse_docx(extraction_dir, json_output)
                
                if json_output:
                    print(f"✓ JSON output written to: {json_output}")
                else:
                    print(f"✓ Document parsed successfully")
                    print(f"  - Paragraphs extracted: {len(document.paragraphs)}")
                    
                    # Print summary
                    print("\nDocument Summary:")
                    for i, para in enumerate(document.paragraphs[:5], 1):
                        preview = para.text[:50] + "..." if len(para.text) > 50 else para.text
                        print(f"  {i}. {preview}")
                    
                    if len(document.paragraphs) > 5:
                        print(f"  ... and {len(document.paragraphs) - 5} more paragraphs")
                
            except DocxParseError as e:
                print(f"Parsing error: {e}")
                sys.exit(1)
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
