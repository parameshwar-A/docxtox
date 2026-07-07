import sys
import os
from doctools.extract import extract_docx


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <docx_file_path> [output_directory]")
        print("Example: python main.py document.docx")
        print("Example: python main.py document.docx output_folder")
        sys.exit(1)
    
    docx_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        result = extract_docx(docx_path, output_dir)
        if result:
            print(f"Extraction completed successfully!")
        else:
            print("Extraction failed.")
            sys.exit(1)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
