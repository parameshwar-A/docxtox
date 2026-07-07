import os
import xml.etree.ElementTree as ET


class ValidationError:
    """Class to represent validation errors"""
    def __init__(self, severity, message):
        self.severity = severity  # 'critical', 'warning', 'info'
        self.message = message
    
    def __str__(self):
        return f"[{self.severity.upper()}] {self.message}"


def validate_docx_structure(extracted_dir):
    """
    Validates the structure of an extracted DOCX file.
    
    Args:
        extracted_dir (str): Path to the extracted DOCX directory
    
    Returns:
        tuple: (is_valid (bool), errors (list of ValidationError))
    """
    errors = []
    
    if not os.path.exists(extracted_dir):
        errors.append(ValidationError('critical', f"Extracted directory does not exist: {extracted_dir}"))
        return False, errors
    
    # Check required files
    required_files = [
        '[Content_Types].xml',
        '_rels/.rels',
        'word/document.xml'
    ]
    
    for required_file in required_files:
        file_path = os.path.join(extracted_dir, required_file)
        if not os.path.exists(file_path):
            errors.append(ValidationError('critical', f"Required file missing: {required_file}"))
    
    # Check required directories
    required_dirs = [
        '_rels',
        'word'
    ]
    
    for required_dir in required_dirs:
        dir_path = os.path.join(extracted_dir, required_dir)
        if not os.path.exists(dir_path):
            errors.append(ValidationError('critical', f"Required directory missing: {required_dir}"))
    
    # Validate [Content_Types].xml structure
    content_types_path = os.path.join(extracted_dir, '[Content_Types].xml')
    if os.path.exists(content_types_path):
        content_types_errors = _validate_content_types(content_types_path)
        errors.extend(content_types_errors)
    
    # Validate _rels/.rels structure
    rels_path = os.path.join(extracted_dir, '_rels/.rels')
    if os.path.exists(rels_path):
        rels_errors = _validate_package_rels(rels_path)
        errors.extend(rels_errors)
    
    # Validate word/document.xml structure
    document_path = os.path.join(extracted_dir, 'word/document.xml')
    if os.path.exists(document_path):
        document_errors = _validate_document_xml(document_path)
        errors.extend(document_errors)
    
    # Check for common optional files (warnings if missing)
    optional_files = [
        'docProps/app.xml',
        'docProps/core.xml',
        'word/_rels/document.xml.rels',
        'word/styles.xml'
    ]
    
    for optional_file in optional_files:
        file_path = os.path.join(extracted_dir, optional_file)
        if not os.path.exists(file_path):
            errors.append(ValidationError('warning', f"Optional file missing: {optional_file}"))
    
    # Determine if valid (no critical errors)
    critical_errors = [e for e in errors if e.severity == 'critical']
    is_valid = len(critical_errors) == 0
    
    return is_valid, errors


def _validate_content_types(content_types_path):
    """Validate the [Content_Types].xml file structure"""
    errors = []
    
    try:
        tree = ET.parse(content_types_path)
        root = tree.getroot()
        
        # Check for correct namespace
        expected_ns = "http://schemas.openxmlformats.org/package/2006/content-types"
        if root.tag != f"{{{expected_ns}}}Types":
            errors.append(ValidationError('critical', 
                f"[Content_Types].xml root element should be 'Types' with namespace {expected_ns}"))
        
        # Check for required Default elements
        defaults = root.findall('.//{*}Default')
        has_rels_default = any(d.get('Extension') == 'rels' for d in defaults)
        has_xml_default = any(d.get('Extension') == 'xml' for d in defaults)
        
        if not has_rels_default:
            errors.append(ValidationError('critical', 
                "[Content_Types].xml missing Default element for 'rels' extension"))
        
        if not has_xml_default:
            errors.append(ValidationError('critical', 
                "[Content_Types].xml missing Default element for 'xml' extension"))
        
        # Check for required Override element for document.xml
        overrides = root.findall('.//{*}Override')
        has_document_override = any(o.get('PartName') == '/word/document.xml' for o in overrides)
        
        if not has_document_override:
            errors.append(ValidationError('critical', 
                "[Content_Types].xml missing Override element for '/word/document.xml'"))
        
    except ET.ParseError as e:
        errors.append(ValidationError('critical', f"[Content_Types].xml parsing error: {e}"))
    except Exception as e:
        errors.append(ValidationError('critical', f"[Content_Types].xml validation error: {e}"))
    
    return errors


def _validate_package_rels(rels_path):
    """Validate the _rels/.rels file structure"""
    errors = []
    
    try:
        tree = ET.parse(rels_path)
        root = tree.getroot()
        
        # Check for correct namespace
        expected_ns = "http://schemas.openxmlformats.org/package/2006/relationships"
        if root.tag != f"{{{expected_ns}}}Relationships":
            errors.append(ValidationError('critical', 
                f"_rels/.rels root element should be 'Relationships' with namespace {expected_ns}"))
        
        # Check for officeDocument relationship
        relationships = root.findall('.//{*}Relationship')
        office_doc_type = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
        has_office_doc = any(r.get('Type') == office_doc_type for r in relationships)
        
        if not has_office_doc:
            errors.append(ValidationError('critical', 
                "_rels/.rels missing relationship to officeDocument"))
        
        # Check that the target points to word/document.xml
        office_doc_rels = [r for r in relationships if r.get('Type') == office_doc_type]
        for rel in office_doc_rels:
            target = rel.get('Target')
            if target != 'word/document.xml':
                errors.append(ValidationError('warning', 
                    f"_rels/.rels officeDocument target is '{target}', expected 'word/document.xml'"))
        
    except ET.ParseError as e:
        errors.append(ValidationError('critical', f"_rels/.rels parsing error: {e}"))
    except Exception as e:
        errors.append(ValidationError('critical', f"_rels/.rels validation error: {e}"))
    
    return errors


def _validate_document_xml(document_path):
    """Validate the word/document.xml file structure"""
    errors = []
    
    try:
        tree = ET.parse(document_path)
        root = tree.getroot()
        
        # Check for correct namespace
        expected_ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        if root.tag != f"{{{expected_ns}}}document":
            errors.append(ValidationError('critical', 
                f"word/document.xml root element should be 'document' with namespace {expected_ns}"))
        
        # Check for body element
        body = root.find('.//{*}body')
        if body is None:
            errors.append(ValidationError('critical', 
                "word/document.xml missing required 'body' element"))
        
    except ET.ParseError as e:
        errors.append(ValidationError('critical', f"word/document.xml parsing error: {e}"))
    except Exception as e:
        errors.append(ValidationError('critical', f"word/document.xml validation error: {e}"))
    
    return errors


def print_validation_errors(errors):
    """Print validation errors in a readable format"""
    if not errors:
        print("✓ No validation errors found")
        return
    
    critical = [e for e in errors if e.severity == 'critical']
    warnings = [e for e in errors if e.severity == 'warning']
    info = [e for e in errors if e.severity == 'info']
    
    if critical:
        print(f"\n{'='*60}")
        print(f"CRITICAL ERRORS ({len(critical)}):")
        print('='*60)
        for error in critical:
            print(f"  ✗ {error.message}")
    
    if warnings:
        print(f"\n{'='*60}")
        print(f"WARNINGS ({len(warnings)}):")
        print('='*60)
        for error in warnings:
            print(f"  ⚠ {error.message}")
    
    if info:
        print(f"\n{'='*60}")
        print(f"INFO ({len(info)}):")
        print('='*60)
        for error in info:
            print(f"  ℹ {error.message}")
