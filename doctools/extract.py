import zipfile
import os
import shutil
from .validator import validate_docx_structure, print_validation_errors


def extract_docx(docx_path, output_dir=None):
    """
    This function extracts the docx file into xml files.
    
    Args:
        docx_path (str): Path to the .docx file
        output_dir (str): Directory to extract files to. If None, creates a directory based on the docx filename.
    
    Returns:
        str: Path to the extraction directory if successful, None otherwise.
    
    Raises:
        FileNotFoundError: If the docx file doesn't exist
        ValueError: If the file is not a .docx file
    """
    if not os.path.exists(docx_path):
        raise FileNotFoundError(f"Provided path does not exist: {docx_path}")
    
    if not docx_path.lower().endswith('.docx'):
        raise ValueError(f"File must be a .docx file: {docx_path}")
    
    # Create output directory if not specified
    if output_dir is None:
        base_name = os.path.splitext(os.path.basename(docx_path))[0]
        output_dir = base_name + "_extracted"
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        with zipfile.ZipFile(docx_path, "r") as zip_ref:
            zip_ref.extractall(output_dir)
        print(f"Successfully extracted to: {output_dir}")
        
        # Validate the extracted structure
        print("\nValidating DOCX structure...")
        is_valid, errors = validate_docx_structure(output_dir)
        print_validation_errors(errors)
        
        if not is_valid:
            print("\n⚠ Structure validation failed with critical errors")
            return None
        
        print("\n✓ Structure validation passed")
        return output_dir
    except zipfile.BadZipFile:
        print(f"Error: The file is not a valid zip file: {docx_path}")
        # Clean up empty directory if extraction failed
        if os.path.exists(output_dir) and not os.listdir(output_dir):
            os.rmdir(output_dir)
        return None
    except PermissionError:
        print(f"Error: Permission denied when extracting to: {output_dir}")
        return None
    except Exception as e:
        print(f"Error occurred during extraction: {e}")
        # Clean up empty directory if extraction failed
        if os.path.exists(output_dir) and not os.listdir(output_dir):
            os.rmdir(output_dir)
        return None
