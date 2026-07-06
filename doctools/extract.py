import zipfile
import os


def extract_docx(docx_path):
    """
    This function extract the docx into the xml files
    """
    if not os.path.exists(docx_path):
        raise FileNotFoundError(f"Provided path does not exists: {docx_path}")

    try:
        with zipfile.Zipfile(docx_path, "r") as zip_ref:
            zip_ref.extractall(".")
    except zipfile.BadZipFile:
        print("The file given is nto valid zip file")
    except Exception as e:
        print(f"Error occured during extraction: {e}")
