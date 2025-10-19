# Document Converter & Merger

A production-ready Flask web application for FREE document conversion and merging with professional-grade quality.

## ✨ Features

- **PDF Merger**: Combine multiple PDF files into one document
- **DOCX Merger**: Merge multiple Word documents preserving all formatting
- **PDF to DOCX**: Convert PDF files to editable Word documents (85-95% accuracy)
- **DOCX to PDF**: Convert Word documents to PDF with 300 DPI quality
- **Drag & Drop Upload**: Modern, intuitive file upload interface
- **High Quality**: Maintains 300 DPI for images, preserves fonts and formatting
- **Large File Support**: Handles files up to 200MB
- **Automatic Cleanup**: Files auto-delete after 1 hour for privacy
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile

## 🛠️ Technology Stack

**Backend:**
- Python 3.11
- Flask 3.0.3
- pypdf 4.0.1 (PDF operations)
- pdf2docx 0.5.8 (PDF to DOCX conversion)
- python-docx 1.1.0 (DOCX manipulation)
- docxcompose 1.4.0 (DOCX merging)
- LibreOffice 7.6+ (DOCX to PDF conversion)

**Frontend:**
- HTML5, CSS3, Vanilla JavaScript
- Modern UI with animations and gradients
- Responsive design (mobile-first)

## 📋 Prerequisites

- Python 3.10 or higher
- LibreOffice (for DOCX to PDF conversion)
- Git (optional, for cloning)

## 🚀 Local Installation & Setup

### 1. Clone or Download the Project

```bash
git clone <your-repository-url>
cd docs_dorm
```

Or download and extract the ZIP file.

### 2. Create Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install LibreOffice

LibreOffice is required for DOCX to PDF conversion.

**Windows:**
1. Download from [libreoffice.org](https://www.libreoffice.org/download/download/)
2. Run the installer
3. Install to default location (C:\Program Files\LibreOffice)

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install libreoffice
```

**macOS:**
```bash
brew install libreoffice
```

**Verify Installation:**
```bash
# Windows
"C:\Program Files\LibreOffice\program\soffice.exe" --version

# Linux/Mac
soffice --version
```

### 5. Run the Application

```bash
python app.py
```

The application will start at: **http://localhost:5000**

### 6. Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

## 📁 Project Structure

```
docs_dorm/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── Procfile                    # Railway/Render deployment config
├── runtime.txt                 # Python version specification
├── .gitignore                  # Git ignore rules
│
├── utils/                      # Utility modules
│   ├── __init__.py
│   ├── pdf_operations.py       # PDF merge & validation
│   ├── docx_operations.py      # DOCX merge & validation
│   ├── pdf_to_docx.py         # PDF to DOCX converter
│   └── docx_to_pdf.py         # DOCX to PDF converter
│
├── templates/                  # HTML templates
│   └── index.html             # Main page
│
├── static/                     # Static files
│   ├── css/
│   │   └── style.css          # Stylesheet
│   ├── js/
│   │   └── main.js            # JavaScript
│   └── uploads/               # Temporary upload folder
│
└── README.md                   # This file
```

## 🎯 Usage Guide

### Merge PDF Files

1. Click on the "Merge PDF Files" card
2. Drag & drop multiple PDF files or click "Choose Files"
3. Review the file list (you can remove files by clicking ×)
4. Click "Merge PDFs"
5. Download the merged file

### Merge DOCX Files

1. Click on the "Merge DOCX Files" card
2. Upload multiple DOCX files
3. Click "Merge DOCX"
4. Download the merged document

### Convert PDF to DOCX

1. Click on the "PDF to DOCX" card
2. Upload a single PDF file
3. Click "Convert to DOCX"
4. Download the converted Word document

### Convert DOCX to PDF

1. Click on the "DOCX to PDF" card
2. Upload a single DOCX file
3. Click "Convert to PDF"
4. Download the high-quality PDF (300 DPI)

## 🌐 Deployment

### Deploy to Railway

1. **Create GitHub Repository:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Sign up at Railway:**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

3. **Create New Project:**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

4. **Configure Environment:**
   - Railway auto-detects Flask
   - Add environment variable (optional):
     - Key: `LIBREOFFICE_PATH`
     - Value: `/usr/bin/soffice`

5. **Generate Domain:**
   - Go to Settings → Networking
   - Click "Generate Domain"
   - Your app will be live at: `https://your-app.up.railway.app`

### Deploy to Render

1. **Push to GitHub** (same as Railway step 1)

2. **Sign up at Render:**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub

3. **Create Web Service:**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

4. **Configure Service:**
   - **Name**: `document-converter`
   - **Environment**: `Python 3`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt && apt-get update && apt-get install -y libreoffice
     ```
   - **Start Command**:
     ```bash
     gunicorn app:app
     ```

5. **Deploy:**
   - Click "Create Web Service"
   - Wait for deployment (5-10 minutes)
   - Your app will be live at: `https://document-converter.onrender.com`

## ⚙️ Configuration

Edit `config.py` to customize settings:

```python
# Maximum file size (in bytes)
MAX_CONTENT_LENGTH = 200 * 1024 * 1024  # 200MB

# File retention period (in hours)
FILE_RETENTION_HOURS = 1

# PDF conversion quality
PDF_DPI = 300
PDF_QUALITY = 90

# PDF to DOCX conversion zoom
PDF2DOCX_ZOOM = 1.5
```

## 🔒 Security Features

- **File Validation**: Checks MIME types and extensions
- **Size Limits**: Enforces 200MB maximum file size
- **Filename Sanitization**: Prevents directory traversal attacks
- **UUID Filenames**: Prevents file conflicts and enumeration
- **Automatic Cleanup**: Deletes files after 1 hour
- **No Data Retention**: Files are not permanently stored

## 🐛 Troubleshooting

### LibreOffice Not Found

**Error**: "LibreOffice is not installed"

**Solution**:
1. Install LibreOffice (see installation instructions above)
2. Set `LIBREOFFICE_PATH` environment variable:
   ```bash
   # Windows
   set LIBREOFFICE_PATH=C:\Program Files\LibreOffice\program\soffice.exe
   
   # Linux/Mac
   export LIBREOFFICE_PATH=/usr/bin/soffice
   ```

### Import Errors

**Error**: `ModuleNotFoundError: No module named 'flask'`

**Solution**:
```bash
# Ensure virtual environment is activated
pip install -r requirements.txt
```

### Port Already in Use

**Error**: `Address already in use`

**Solution**:
```bash
# Use a different port
python app.py
# Or set PORT environment variable
set PORT=8000
python app.py
```

### PDF Appears Corrupted

**Error**: "PDF appears corrupted"

**Solution**:
- Ensure the PDF is not password-protected
- Try opening the PDF in a PDF reader to verify it's valid
- Re-download or re-create the PDF

### DOCX Merge Fails

**Error**: "Failed to merge DOCX files"

**Solution**:
- Ensure all files are valid DOCX (not DOC)
- Check that files are not corrupted
- Try with fewer files to isolate the problematic document

## 📊 API Endpoints

### POST /merge-pdf
Merge multiple PDF files.
- **Body**: `multipart/form-data` with `files[]`
- **Response**: JSON with `download_url` or `error`

### POST /merge-docx
Merge multiple DOCX files.
- **Body**: `multipart/form-data` with `files[]`
- **Response**: JSON with `download_url` or `error`

### POST /pdf-to-docx
Convert PDF to DOCX.
- **Body**: `multipart/form-data` with `file`
- **Response**: JSON with `download_url` or `error`

### POST /docx-to-pdf
Convert DOCX to PDF.
- **Body**: `multipart/form-data` with `file`
- **Response**: JSON with `download_url` or `error`

### GET /download/<filename>
Download converted/merged file.
- **Response**: File download

### GET /health
Health check endpoint.
- **Response**: JSON with status information

## 🧪 Testing

Create test files in a `tests/` directory:

```bash
mkdir tests
# Add sample PDF and DOCX files for testing
```

Test each operation:
1. Upload valid files
2. Upload invalid files (wrong type)
3. Upload large files (>200MB)
4. Test merge with 2+ files
5. Test conversion with single file

## 📝 License

This project is open source and available for personal and commercial use.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact the development team

## 🎉 Acknowledgments

- Built with Flask and Python
- Uses LibreOffice for document conversion
- Powered by pypdf, pdf2docx, and python-docx libraries

---

**Made with ❤️ for free document processing**
