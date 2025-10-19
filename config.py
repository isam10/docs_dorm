"""
Configuration settings for the Document Converter application.
"""
import os

class Config:
    """Application configuration class."""
    
    # File upload settings
    MAX_CONTENT_LENGTH = 200 * 1024 * 1024  # 200MB max file size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # LibreOffice configuration - will be detected at runtime
    LIBREOFFICE_PATH = os.environ.get('LIBREOFFICE_PATH')
    
    # File retention settings
    FILE_RETENTION_HOURS = 1  # Delete files older than 1 hour
    
    # Conversion quality settings
    PDF_DPI = 300
    PDF_QUALITY = 90
    PDF2DOCX_ZOOM = 1.5
    
    # Processing timeouts
    CONVERSION_TIMEOUT = 300  # 5 minutes in seconds
    
    @staticmethod
    def init_app(app):
        """Initialize application with configuration."""
        # Create upload folder if it doesn't exist
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
