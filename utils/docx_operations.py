"""
DOCX operations module for merging and validating DOCX files.
"""
import os
import logging
from typing import List
from docx import Document
from docxcompose.composer import Composer

logger = logging.getLogger(__name__)


def validate_docx(file_path: str) -> bool:
    """
    Validate DOCX file integrity.
    
    Args:
        file_path: Path to the DOCX file to validate
        
    Returns:
        bool: True if valid DOCX, False otherwise
    """
    try:
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return False
            
        if os.path.getsize(file_path) == 0:
            logger.error(f"File is empty: {file_path}")
            return False
            
        # Try to open the document
        doc = Document(file_path)
        
        # Check if document has at least some content (paragraphs, tables, or sections)
        has_content = (
            len(doc.paragraphs) > 0 or 
            len(doc.tables) > 0 or 
            len(doc.sections) > 0
        )
        
        if not has_content:
            logger.warning(f"DOCX appears to be empty: {file_path}")
            # Don't fail validation for empty docs, just warn
            
        logger.info(f"DOCX validated successfully: {file_path}")
        return True
        
    except Exception as e:
        logger.error(f"DOCX validation failed for {file_path}: {str(e)}")
        return False


def merge_docx_files(docx_files: List[str], output_path: str) -> bool:
    """
    Merge multiple DOCX files into a single document preserving all formatting.
    
    This function uses docxcompose.Composer to merge DOCX files while preserving:
    - Styles and formatting
    - Headers and footers
    - Section breaks
    - Numbering and bullets
    - Tables and images
    
    Args:
        docx_files: List of paths to DOCX files to merge
        output_path: Path where the merged DOCX should be saved
        
    Returns:
        bool: True if merge successful, False otherwise
    """
    if not docx_files:
        logger.error("No DOCX files provided for merging")
        return False
        
    if len(docx_files) < 2:
        logger.error("At least 2 DOCX files are required for merging")
        return False
    
    try:
        # Validate all files first
        valid_files = []
        for docx_path in docx_files:
            if validate_docx(docx_path):
                valid_files.append(docx_path)
            else:
                logger.warning(f"Skipping invalid DOCX: {docx_path}")
        
        if len(valid_files) < 2:
            logger.error("Not enough valid DOCX files to merge")
            return False
        
        # Open the first document as the base
        master_doc = Document(valid_files[0])
        composer = Composer(master_doc)
        
        logger.info(f"Starting with base document: {valid_files[0]}")
        
        # Append all other documents
        for docx_path in valid_files[1:]:
            try:
                doc_to_append = Document(docx_path)
                composer.append(doc_to_append)
                logger.info(f"Appended document: {docx_path}")
                
            except Exception as e:
                logger.error(f"Error appending {docx_path}: {str(e)}")
                continue
        
        # Save the merged document
        composer.save(output_path)
        
        logger.info(f"Successfully merged {len(valid_files)} DOCX files into {output_path}")
        
        # Verify the output file was created
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            return True
        else:
            logger.error("Output file was not created or is empty")
            return False
        
    except Exception as e:
        logger.error(f"DOCX merge failed: {str(e)}")
        return False


def get_docx_info(file_path: str) -> dict:
    """
    Get information about a DOCX file.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        dict: Dictionary containing DOCX information (paragraphs, tables, size, etc.)
    """
    try:
        if not validate_docx(file_path):
            return {}
            
        doc = Document(file_path)
        file_size = os.path.getsize(file_path)
        
        info = {
            'paragraphs': len(doc.paragraphs),
            'tables': len(doc.tables),
            'sections': len(doc.sections),
            'size_bytes': file_size,
            'size_mb': round(file_size / (1024 * 1024), 2),
        }
        
        # Count non-empty paragraphs
        non_empty_paragraphs = sum(1 for p in doc.paragraphs if p.text.strip())
        info['non_empty_paragraphs'] = non_empty_paragraphs
        
        return info
        
    except Exception as e:
        logger.error(f"Failed to get DOCX info for {file_path}: {str(e)}")
        return {}
