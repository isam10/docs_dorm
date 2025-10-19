"""
PDF operations module for merging and validating PDF files.
"""
import os
import logging
from typing import List
from pypdf import PdfWriter, PdfReader

logger = logging.getLogger(__name__)


def validate_pdf(file_path: str) -> bool:
    """
    Validate PDF file integrity.
    
    Args:
        file_path: Path to the PDF file to validate
        
    Returns:
        bool: True if valid PDF, False otherwise
    """
    try:
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return False
            
        if os.path.getsize(file_path) == 0:
            logger.error(f"File is empty: {file_path}")
            return False
            
        # Try to read the PDF
        reader = PdfReader(file_path)
        page_count = len(reader.pages)
        
        if page_count == 0:
            logger.error(f"PDF has no pages: {file_path}")
            return False
            
        logger.info(f"PDF validated successfully: {file_path} ({page_count} pages)")
        return True
        
    except Exception as e:
        logger.error(f"PDF validation failed for {file_path}: {str(e)}")
        return False


def merge_pdfs(pdf_files: List[str], output_path: str) -> bool:
    """
    Merge multiple PDF files into a single PDF maintaining original quality.
    
    Args:
        pdf_files: List of paths to PDF files to merge
        output_path: Path where the merged PDF should be saved
        
    Returns:
        bool: True if merge successful, False otherwise
    """
    if not pdf_files:
        logger.error("No PDF files provided for merging")
        return False
        
    if len(pdf_files) < 2:
        logger.error("At least 2 PDF files are required for merging")
        return False
    
    try:
        # Create a PDF writer object
        pdf_writer = PdfWriter()
        
        # Process each PDF file
        for pdf_path in pdf_files:
            if not validate_pdf(pdf_path):
                logger.error(f"Skipping invalid PDF: {pdf_path}")
                continue
                
            try:
                # Read the PDF
                pdf_reader = PdfReader(pdf_path)
                
                # Add all pages from this PDF
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    pdf_writer.add_page(page)
                    
                # Preserve metadata from the first PDF
                if pdf_files.index(pdf_path) == 0 and pdf_reader.metadata:
                    pdf_writer.add_metadata(pdf_reader.metadata)
                    
                logger.info(f"Added {len(pdf_reader.pages)} pages from {pdf_path}")
                
            except Exception as e:
                logger.error(f"Error processing {pdf_path}: {str(e)}")
                continue
        
        # Check if we have any pages to write
        if len(pdf_writer.pages) == 0:
            logger.error("No valid pages to merge")
            return False
            
        # Write the merged PDF to output file
        with open(output_path, 'wb') as output_file:
            pdf_writer.write(output_file)
            
        logger.info(f"Successfully merged {len(pdf_files)} PDFs into {output_path}")
        logger.info(f"Total pages in merged PDF: {len(pdf_writer.pages)}")
        
        return True
        
    except Exception as e:
        logger.error(f"PDF merge failed: {str(e)}")
        return False


def get_pdf_info(file_path: str) -> dict:
    """
    Get information about a PDF file.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        dict: Dictionary containing PDF information (pages, size, etc.)
    """
    try:
        if not validate_pdf(file_path):
            return {}
            
        reader = PdfReader(file_path)
        file_size = os.path.getsize(file_path)
        
        info = {
            'pages': len(reader.pages),
            'size_bytes': file_size,
            'size_mb': round(file_size / (1024 * 1024), 2),
            'metadata': dict(reader.metadata) if reader.metadata else {}
        }
        
        return info
        
    except Exception as e:
        logger.error(f"Failed to get PDF info for {file_path}: {str(e)}")
        return {}
