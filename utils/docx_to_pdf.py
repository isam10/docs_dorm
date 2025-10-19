"""
DOCX to PDF conversion module using LibreOffice headless mode.
"""
import os
import subprocess
import logging
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)


def check_libreoffice_installed(libreoffice_path: str = None) -> tuple:
    """
    Check if LibreOffice is installed and accessible.
    
    Args:
        libreoffice_path: Custom path to LibreOffice executable
        
    Returns:
        tuple: (is_installed: bool, path: str, error_message: str)
    """
    # Try custom path first
    if libreoffice_path:
        if os.path.exists(libreoffice_path):
            return (True, libreoffice_path, None)
    
    # Try to find LibreOffice in common locations
    if os.name == 'nt':  # Windows
        possible_paths = [
            r'C:\Program Files\LibreOffice\program\soffice.exe',
            r'C:\Program Files (x86)\LibreOffice\program\soffice.exe',
            r'C:\Program Files\LibreOffice 7\program\soffice.exe',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return (True, path, None)
                
        # Try to find in PATH
        soffice_path = shutil.which('soffice')
        if soffice_path:
            return (True, soffice_path, None)
            
        error_msg = (
            "LibreOffice not found. Please install LibreOffice from https://www.libreoffice.org/ "
            "and ensure it's installed in the default location."
        )
        return (False, None, error_msg)
        
    else:  # Linux/Mac
        # Try common paths
        possible_paths = [
            '/usr/bin/soffice',
            '/usr/bin/libreoffice',
            '/usr/local/bin/soffice',
            '/Applications/LibreOffice.app/Contents/MacOS/soffice',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return (True, path, None)
                
        # Try to find in PATH
        soffice_path = shutil.which('soffice')
        if soffice_path:
            return (True, soffice_path, None)
            
        error_msg = (
            "LibreOffice not found. Please install LibreOffice:\n"
            "Ubuntu/Debian: sudo apt-get install libreoffice\n"
            "macOS: brew install libreoffice\n"
            "Or download from https://www.libreoffice.org/"
        )
        return (False, None, error_msg)


def convert_docx_to_pdf(docx_path: str, output_path: str, libreoffice_path: str = None) -> bool:
    """
    Convert DOCX to PDF using LibreOffice headless mode with high quality settings.
    
    This function converts DOCX files to PDF format with:
    - MaxImageResolution: 300 DPI
    - Quality: 90
    - EmbedFonts: true
    - Preservation of hyperlinks and bookmarks
    
    Args:
        docx_path: Path to the input DOCX file
        output_path: Path where the converted PDF should be saved
        libreoffice_path: Optional custom path to LibreOffice executable
        
    Returns:
        bool: True if conversion successful, False otherwise
    """
    if not os.path.exists(docx_path):
        logger.error(f"DOCX file not found: {docx_path}")
        return False
        
    if os.path.getsize(docx_path) == 0:
        logger.error(f"DOCX file is empty: {docx_path}")
        return False
    
    # Check if LibreOffice is installed
    is_installed, soffice_path, error_msg = check_libreoffice_installed(libreoffice_path)
    
    if not is_installed:
        logger.error(f"LibreOffice check failed: {error_msg}")
        return False
    
    try:
        logger.info(f"Starting DOCX to PDF conversion: {docx_path}")
        logger.info(f"Using LibreOffice at: {soffice_path}")
        
        # Get output directory
        output_dir = os.path.dirname(output_path)
        if not output_dir:
            output_dir = os.getcwd()
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Get the base filename without extension
        docx_filename = os.path.basename(docx_path)
        expected_pdf_name = os.path.splitext(docx_filename)[0] + '.pdf'
        expected_pdf_path = os.path.join(output_dir, expected_pdf_name)
        
        # Build LibreOffice command with quality settings
        # The filter options specify PDF export settings
        filter_options = (
            "SelectPdfVersion=1;"  # PDF 1.7
            "UseTaggedPDF=true;"  # Tagged PDF for accessibility
            "ExportBookmarks=true;"  # Export bookmarks
            "ExportNotes=false;"  # Don't export comments
            "Quality=90;"  # JPEG quality for images (0-100)
            "MaxImageResolution=300;"  # DPI for images
            "EmbedStandardFonts=true;"  # Embed fonts
            "ExportFormFields=true;"  # Export form fields
            "FormsType=0;"  # FDF format
            "ExportBookmarksToPDFDestination=true"  # Export hyperlinks
        )
        
        command = [
            soffice_path,
            '--headless',
            '--convert-to', f'pdf:writer_pdf_Export:{{FilterData:{{{filter_options}}}}}',
            '--outdir', output_dir,
            docx_path
        ]
        
        logger.info(f"Executing LibreOffice command...")
        
        # Execute conversion with timeout
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300,  # 5 minutes timeout
            cwd=output_dir
        )
        
        # Log output
        if result.stdout:
            logger.debug(f"LibreOffice stdout: {result.stdout}")
        if result.stderr:
            logger.debug(f"LibreOffice stderr: {result.stderr}")
        
        # Check if conversion was successful
        if result.returncode != 0:
            logger.error(f"LibreOffice conversion failed with return code {result.returncode}")
            return False
        
        # LibreOffice creates the PDF with the same name as the DOCX
        # If output_path is different, rename the file
        if expected_pdf_path != output_path:
            if os.path.exists(expected_pdf_path):
                # Remove existing output file if it exists
                if os.path.exists(output_path):
                    os.remove(output_path)
                    
                # Move the file to the desired location
                shutil.move(expected_pdf_path, output_path)
                logger.info(f"Moved PDF from {expected_pdf_path} to {output_path}")
        
        # Verify output file was created
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            output_size = os.path.getsize(output_path)
            logger.info(f"DOCX to PDF conversion successful: {output_path}")
            logger.info(f"Output size: {round(output_size / 1024 / 1024, 2)} MB")
            return True
        else:
            logger.error("Output PDF file was not created or is empty")
            return False
        
    except subprocess.TimeoutExpired:
        logger.error("LibreOffice conversion timed out (exceeded 5 minutes)")
        return False
        
    except Exception as e:
        logger.error(f"DOCX to PDF conversion failed: {str(e)}")
        return False


def batch_convert_docx_to_pdf(docx_files: list, output_dir: str, libreoffice_path: str = None) -> dict:
    """
    Convert multiple DOCX files to PDF in batch.
    
    Args:
        docx_files: List of paths to DOCX files
        output_dir: Directory where PDFs should be saved
        libreoffice_path: Optional custom path to LibreOffice executable
        
    Returns:
        dict: Dictionary with conversion results {'success': [...], 'failed': [...]}
    """
    results = {'success': [], 'failed': []}
    
    os.makedirs(output_dir, exist_ok=True)
    
    for docx_path in docx_files:
        filename = os.path.basename(docx_path)
        pdf_filename = os.path.splitext(filename)[0] + '.pdf'
        output_path = os.path.join(output_dir, pdf_filename)
        
        try:
            if convert_docx_to_pdf(docx_path, output_path, libreoffice_path):
                results['success'].append(docx_path)
            else:
                results['failed'].append(docx_path)
                
        except Exception as e:
            logger.error(f"Batch conversion failed for {docx_path}: {str(e)}")
            results['failed'].append(docx_path)
    
    logger.info(f"Batch conversion complete: {len(results['success'])} succeeded, {len(results['failed'])} failed")
    return results
