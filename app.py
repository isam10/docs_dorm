"""
Flask application for document conversion and merging.

This application provides a web interface for:
- Merging multiple PDF files
- Merging multiple DOCX files
- Converting PDF to DOCX
- Converting DOCX to PDF
"""
import os
import uuid
import logging
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify, url_for
from werkzeug.utils import secure_filename
import threading
import time

from config import Config
from utils.pdf_operations import merge_pdfs, validate_pdf
from utils.docx_operations import merge_docx_files, validate_docx
from utils.pdf_to_docx import convert_pdf_to_docx
from utils.docx_to_pdf import convert_docx_to_pdf, check_libreoffice_installed
from utils.images_to_pdf import convert_images_to_pdf, validate_image

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask application
app = Flask(__name__)
app.config.from_object(Config)

# Initialize configuration
Config.init_app(app)


@app.after_request
def add_cors_headers(response):
    """Add CORS headers to all responses."""
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response


def allowed_file(filename: str, allowed_extensions: set = None) -> bool:
    """
    Check if file has an allowed extension.
    
    Args:
        filename: Name of the file to check
        allowed_extensions: Set of allowed extensions (default: from config)
        
    Returns:
        bool: True if file extension is allowed
    """
    if allowed_extensions is None:
        allowed_extensions = app.config['ALLOWED_EXTENSIONS']
        
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename and add UUID to prevent conflicts.
    
    Args:
        filename: Original filename
        
    Returns:
        str: Sanitized filename with UUID
    """
    # Use werkzeug's secure_filename
    secure_name = secure_filename(filename)
    
    # Add UUID to prevent conflicts
    name, ext = os.path.splitext(secure_name)
    unique_name = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
    
    return unique_name


def cleanup_old_files():
    """
    Background task to delete files older than FILE_RETENTION_HOURS.
    
    This runs periodically to clean up temporary uploaded and converted files.
    """
    while True:
        try:
            upload_folder = app.config['UPLOAD_FOLDER']
            retention_hours = app.config['FILE_RETENTION_HOURS']
            cutoff_time = datetime.now() - timedelta(hours=retention_hours)
            
            if not os.path.exists(upload_folder):
                time.sleep(3600)  # Sleep for 1 hour
                continue
            
            deleted_count = 0
            for filename in os.listdir(upload_folder):
                if filename == '.gitkeep':
                    continue
                    
                filepath = os.path.join(upload_folder, filename)
                
                try:
                    # Get file modification time
                    file_mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                    
                    # Delete if older than retention period
                    if file_mtime < cutoff_time:
                        os.remove(filepath)
                        deleted_count += 1
                        logger.info(f"Deleted old file: {filename}")
                        
                except Exception as e:
                    logger.error(f"Error deleting file {filename}: {str(e)}")
            
            if deleted_count > 0:
                logger.info(f"Cleanup completed: {deleted_count} files deleted")
            
            # Sleep for 1 hour before next cleanup
            time.sleep(3600)
            
        except Exception as e:
            logger.error(f"Error in cleanup task: {str(e)}")
            time.sleep(3600)


# Start cleanup task in background
cleanup_thread = threading.Thread(target=cleanup_old_files, daemon=True)
cleanup_thread.start()


@app.route('/')
def index():
    """Render the main page."""
    logger.info("Index page accessed")
    return render_template('index.html')


@app.route('/test')
def test():
    """Test endpoint to verify server is responding."""
    return jsonify({'status': 'ok', 'message': 'Server is running'})


@app.route('/check-libreoffice')
def check_libreoffice():
    """Check if LibreOffice is installed."""
    is_installed, path, error_msg = check_libreoffice_installed(
        app.config.get('LIBREOFFICE_PATH')
    )
    
    return jsonify({
        'installed': is_installed,
        'path': path,
        'error': error_msg
    })


@app.route('/merge-pdf', methods=['POST'])
def merge_pdf():
    """
    Merge multiple PDF files into a single PDF.
    
    Expected: Multiple files with key 'files[]'
    Returns: JSON with download URL or error message
    """
    try:
        logger.info("Received PDF merge request")
        
        # Check if files were uploaded
        if 'files[]' not in request.files:
            logger.error("No files[] in request")
            return jsonify({'error': 'No files uploaded'}), 400
        
        files = request.files.getlist('files[]')
        logger.info(f"Received {len(files)} files for merging")
        
        if len(files) < 2:
            return jsonify({'error': 'At least 2 PDF files are required for merging'}), 400
        
        # Validate and save uploaded files
        uploaded_files = []
        for file in files:
            if file.filename == '':
                continue
                
            if not allowed_file(file.filename, {'pdf'}):
                return jsonify({'error': f'Invalid file type: {file.filename}. Only PDF files are allowed.'}), 400
            
            # Save file
            filename = sanitize_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Validate PDF
            if not validate_pdf(filepath):
                # Clean up uploaded files
                for f in uploaded_files:
                    try:
                        os.remove(f)
                    except:
                        pass
                return jsonify({'error': f'Invalid or corrupted PDF file: {file.filename}'}), 400
            
            uploaded_files.append(filepath)
        
        if len(uploaded_files) < 2:
            return jsonify({'error': 'At least 2 valid PDF files are required'}), 400
        
        # Generate output filename
        output_filename = f"merged_{uuid.uuid4().hex[:8]}.pdf"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        # Merge PDFs
        success = merge_pdfs(uploaded_files, output_path)
        
        # Clean up uploaded files (keep output file)
        for filepath in uploaded_files:
            try:
                os.remove(filepath)
            except Exception as e:
                logger.error(f"Error removing file {filepath}: {str(e)}")
        
        if success:
            download_url = url_for('download_file', filename=output_filename)
            return jsonify({
                'success': True,
                'download_url': download_url,
                'filename': 'merged_document.pdf'
            })
        else:
            return jsonify({'error': 'Failed to merge PDF files. Please ensure all files are valid PDFs.'}), 500
        
    except Exception as e:
        logger.error(f"Error in merge_pdf: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/merge-docx', methods=['POST'])
def merge_docx():
    """
    Merge multiple DOCX files into a single DOCX.
    
    Expected: Multiple files with key 'files[]'
    Returns: JSON with download URL or error message
    """
    try:
        # Check if files were uploaded
        if 'files[]' not in request.files:
            return jsonify({'error': 'No files uploaded'}), 400
        
        files = request.files.getlist('files[]')
        
        if len(files) < 2:
            return jsonify({'error': 'At least 2 DOCX files are required for merging'}), 400
        
        # Validate and save uploaded files
        uploaded_files = []
        for file in files:
            if file.filename == '':
                continue
                
            if not allowed_file(file.filename, {'docx'}):
                return jsonify({'error': f'Invalid file type: {file.filename}. Only DOCX files are allowed.'}), 400
            
            # Save file
            filename = sanitize_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Validate DOCX
            if not validate_docx(filepath):
                # Clean up uploaded files
                for f in uploaded_files:
                    try:
                        os.remove(f)
                    except:
                        pass
                return jsonify({'error': f'Invalid or corrupted DOCX file: {file.filename}'}), 400
            
            uploaded_files.append(filepath)
        
        if len(uploaded_files) < 2:
            return jsonify({'error': 'At least 2 valid DOCX files are required'}), 400
        
        # Generate output filename
        output_filename = f"merged_{uuid.uuid4().hex[:8]}.docx"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        # Merge DOCX files
        success = merge_docx_files(uploaded_files, output_path)
        
        # Clean up uploaded files (keep output file)
        for filepath in uploaded_files:
            try:
                os.remove(filepath)
            except Exception as e:
                logger.error(f"Error removing file {filepath}: {str(e)}")
        
        if success:
            download_url = url_for('download_file', filename=output_filename)
            return jsonify({
                'success': True,
                'download_url': download_url,
                'filename': 'merged_document.docx'
            })
        else:
            return jsonify({'error': 'Failed to merge DOCX files. Please ensure all files are valid DOCX documents.'}), 500
        
    except Exception as e:
        logger.error(f"Error in merge_docx: {str(e)}")
        return jsonify({'error': f'An error occurred during DOCX merging: {str(e)}'}), 500


@app.route('/pdf-to-docx', methods=['POST'])
def pdf_to_docx():
    """
    Convert PDF file to DOCX.
    
    Expected: Single file with key 'file'
    Returns: JSON with download URL or error message
    """
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename, {'pdf'}):
            return jsonify({'error': 'Invalid file type. Only PDF files are allowed.'}), 400
        
        # Save uploaded file
        filename = sanitize_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Validate PDF
        if not validate_pdf(filepath):
            try:
                os.remove(filepath)
            except:
                pass
            return jsonify({'error': 'Invalid or corrupted PDF file'}), 400
        
        # Generate output filename
        output_filename = f"converted_{uuid.uuid4().hex[:8]}.docx"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        # Convert PDF to DOCX
        success = convert_pdf_to_docx(filepath, output_path, quality='high')
        
        # Clean up uploaded file (keep output file)
        try:
            os.remove(filepath)
        except Exception as e:
            logger.error(f"Error removing file {filepath}: {str(e)}")
        
        if success:
            download_url = url_for('download_file', filename=output_filename)
            original_name = os.path.splitext(file.filename)[0]
            return jsonify({
                'success': True,
                'download_url': download_url,
                'filename': f'{original_name}_converted.docx'
            })
        else:
            return jsonify({'error': 'Failed to convert PDF to DOCX. The PDF may be image-based or corrupted.'}), 500
        
    except Exception as e:
        logger.error(f"Error in pdf_to_docx: {str(e)}")
        return jsonify({'error': f'An error occurred during conversion: {str(e)}'}), 500


@app.route('/docx-to-pdf', methods=['POST'])
def docx_to_pdf():
    """
    Convert DOCX file to PDF.
    
    Expected: Single file with key 'file'
    Returns: JSON with download URL or error message
    """
    try:
        # Check LibreOffice installation first
        is_installed, lo_path, error_msg = check_libreoffice_installed(
            app.config.get('LIBREOFFICE_PATH')
        )
        
        if not is_installed:
            return jsonify({
                'error': 'LibreOffice is not installed. ' + error_msg
            }), 500
        
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename, {'docx'}):
            return jsonify({'error': 'Invalid file type. Only DOCX files are allowed.'}), 400
        
        # Save uploaded file
        filename = sanitize_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Validate DOCX
        if not validate_docx(filepath):
            try:
                os.remove(filepath)
            except:
                pass
            return jsonify({'error': 'Invalid or corrupted DOCX file'}), 400
        
        # Generate output filename
        output_filename = f"converted_{uuid.uuid4().hex[:8]}.pdf"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        # Convert DOCX to PDF
        success = convert_docx_to_pdf(filepath, output_path, lo_path)
        
        # Clean up uploaded file (keep output file)
        try:
            os.remove(filepath)
        except Exception as e:
            logger.error(f"Error removing file {filepath}: {str(e)}")
        
        if success:
            download_url = url_for('download_file', filename=output_filename)
            original_name = os.path.splitext(file.filename)[0]
            return jsonify({
                'success': True,
                'download_url': download_url,
                'filename': f'{original_name}_converted.pdf'
            })
        else:
            return jsonify({'error': 'Failed to convert DOCX to PDF. Please ensure the file is a valid DOCX document.'}), 500
        
    except Exception as e:
        logger.error(f"Error in docx_to_pdf: {str(e)}")
        return jsonify({'error': f'An error occurred during conversion: {str(e)}'}), 500


@app.route('/images-to-pdf', methods=['POST'])
def images_to_pdf():
    """
    Convert multiple images to a single PDF file.
    
    Expected: Multiple files with key 'files[]'
    Returns: JSON with download URL or error message
    """
    try:
        # Check if files were uploaded
        if 'files[]' not in request.files:
            return jsonify({'error': 'No files uploaded'}), 400
        
        files = request.files.getlist('files[]')
        
        if not files or len(files) == 0:
            return jsonify({'error': 'No files selected'}), 400
        
        logger.info(f"Received {len(files)} image files for conversion")
        
        # Allowed image extensions
        allowed_image_extensions = {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'tiff'}
        
        # Save and validate uploaded files
        saved_files = []
        for file in files:
            if file.filename == '':
                continue
            
            if not allowed_file(file.filename, allowed_image_extensions):
                # Clean up already saved files
                for saved_file in saved_files:
                    try:
                        os.remove(saved_file)
                    except:
                        pass
                return jsonify({'error': f'Invalid file type: {file.filename}. Only image files are allowed (JPG, PNG, GIF, BMP, WEBP).'}), 400
            
            # Save uploaded file
            filename = sanitize_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Validate image
            if not validate_image(filepath):
                # Clean up already saved files
                for saved_file in saved_files:
                    try:
                        os.remove(saved_file)
                    except:
                        pass
                try:
                    os.remove(filepath)
                except:
                    pass
                return jsonify({'error': f'Invalid or corrupted image file: {file.filename}'}), 400
            
            saved_files.append(filepath)
            logger.info(f"Saved and validated: {file.filename}")
        
        if len(saved_files) == 0:
            return jsonify({'error': 'No valid image files were uploaded'}), 400
        
        logger.info(f"Processing {len(saved_files)} valid images")
        
        # Generate output filename
        output_filename = f"images_to_pdf_{uuid.uuid4().hex[:8]}.pdf"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        # Convert images to PDF
        success = convert_images_to_pdf(saved_files, output_path)
        
        # Clean up uploaded image files (keep output PDF)
        for filepath in saved_files:
            try:
                os.remove(filepath)
                logger.info(f"Cleaned up: {filepath}")
            except Exception as e:
                logger.error(f"Error removing file {filepath}: {str(e)}")
        
        if success:
            download_url = url_for('download_file', filename=output_filename)
            return jsonify({
                'success': True,
                'download_url': download_url,
                'filename': f'images_converted_{len(saved_files)}_pages.pdf'
            })
        else:
            return jsonify({'error': 'Failed to convert images to PDF. Please ensure all files are valid images.'}), 500
        
    except Exception as e:
        logger.error(f"Error in images_to_pdf: {str(e)}")
        return jsonify({'error': f'An error occurred during conversion: {str(e)}'}), 500


@app.route('/download/<filename>')
def download_file(filename):
    """
    Download a converted/merged file.
    
    Args:
        filename: Name of the file to download (UUID-based, secure)
        
    Returns:
        File download response
    """
    try:
        # Sanitize filename to prevent directory traversal
        secure_name = secure_filename(filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_name)
        
        # Check if file exists
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found or has expired'}), 404
        
        # Send file
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        logger.error(f"Error in download_file: {str(e)}")
        return jsonify({'error': 'Failed to download file'}), 500


@app.route('/health')
def health():
    """Health check endpoint for deployment platforms."""
    return jsonify({
        'status': 'healthy',
        'upload_folder_exists': os.path.exists(app.config['UPLOAD_FOLDER']),
        'libreoffice_installed': check_libreoffice_installed()[0]
    })


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error."""
    return jsonify({
        'error': 'File too large. Maximum file size is 200MB.'
    }), 413


@app.errorhandler(500)
def internal_server_error(error):
    """Handle internal server errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'error': 'An internal server error occurred. Please try again later.'
    }), 500


if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Log startup information
    logger.info("Starting Document Converter Application")
    logger.info(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
    
    # Check LibreOffice installation
    is_installed, lo_path, error_msg = check_libreoffice_installed(
        app.config.get('LIBREOFFICE_PATH')
    )
    if is_installed:
        logger.info(f"LibreOffice found at: {lo_path}")
    else:
        logger.warning(f"LibreOffice not found: {error_msg}")
        logger.warning("DOCX to PDF conversion will not work without LibreOffice")
    
    # Run the application
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=os.environ.get('FLASK_ENV') == 'development'
    )
