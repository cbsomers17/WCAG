"""
Web Interface for PDF Accessibility Checker
Flask-based web application for uploading PDFs and viewing accessibility reports
"""

from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify
import os
import tempfile
import uuid
from werkzeug.utils import secure_filename
from datetime import datetime
import json

# Import our accessibility checker modules
from pdf_accessibility_checker import PDFParser, WCAGChecker
from accessibility_reports import AccessibilityReportGenerator, generate_accessibility_report

app = Flask(__name__)
app.secret_key = 'pdf_accessibility_checker_secret_key_2025'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Configuration
UPLOAD_FOLDER = tempfile.mkdtemp()
ALLOWED_EXTENSIONS = {'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    """Check if uploaded file is a PDF"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page with upload form"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle PDF file upload and redirect to analysis"""
    if 'pdf_file' not in request.files:
        flash('No file selected', 'error')
        return redirect(request.url)
    
    file = request.files['pdf_file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        # Generate unique filename
        unique_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{filename}")
        file.save(file_path)
        
        # Redirect to analysis page
        return redirect(url_for('analyze', file_id=unique_id, filename=filename))
    else:
        flash('Please upload a valid PDF file', 'error')
        return redirect(request.url)

@app.route('/analyze/<file_id>/<filename>')
def analyze(file_id, filename):
    """Analyze uploaded PDF and display results"""
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}_{filename}")
    
    if not os.path.exists(file_path):
        flash('File not found', 'error')
        return redirect(url_for('index'))
    
    try:
        # Parse PDF
        parser = PDFParser(file_path)
        if not parser.parse_pdf():
            flash('Failed to parse PDF file', 'error')
            return redirect(url_for('index'))
        
        # Run accessibility checks
        checker = WCAGChecker(parser)
        issues = checker.check_all_criteria()
        
        # Generate report data
        report_generator = AccessibilityReportGenerator(file_path, parser, issues)
        report_data = report_generator.report_data
        
        return render_template('analysis_results.html', 
                             filename=filename,
                             file_id=file_id,
                             report_data=report_data,
                             issues=issues)
    
    except Exception as e:
        flash(f'Error analyzing PDF: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/download_report/<file_id>/<filename>/<format_type>')
def download_report(file_id, filename, format_type):
    """Download accessibility report in specified format"""
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}_{filename}")
    
    if not os.path.exists(file_path):
        flash('File not found', 'error')
        return redirect(url_for('index'))
    
    try:
        # Generate report
        report_files = generate_accessibility_report(file_path, app.config['UPLOAD_FOLDER'])
        
        if format_type in report_files:
            return send_file(report_files[format_type], as_attachment=True)
        else:
            flash(f'Report format {format_type} not available', 'error')
            return redirect(url_for('analyze', file_id=file_id, filename=filename))
    
    except Exception as e:
        flash(f'Error generating report: {str(e)}', 'error')
        return redirect(url_for('analyze', file_id=file_id, filename=filename))

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for programmatic analysis"""
    if 'pdf_file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['pdf_file']
    if not file or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid PDF file'}), 400
    
    try:
        # Save temporary file
        unique_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"api_{unique_id}_{filename}")
        file.save(file_path)
        
        # Analyze PDF
        parser = PDFParser(file_path)
        if not parser.parse_pdf():
            return jsonify({'error': 'Failed to parse PDF'}), 500
        
        checker = WCAGChecker(parser)
        issues = checker.check_all_criteria()
        
        # Generate report data
        report_generator = AccessibilityReportGenerator(file_path, parser, issues)
        
        # Clean up temporary file
        os.remove(file_path)
        
        return jsonify(report_generator.report_data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Create templates directory and files
    templates_dir = os.path.join(os.path.dirname(__file__), 'templates')
    static_dir = os.path.join(os.path.dirname(__file__), 'static')
    
    os.makedirs(templates_dir, exist_ok=True)
    os.makedirs(static_dir, exist_ok=True)
    
    print("PDF Accessibility Checker Web Interface")
    print("=====================================")
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"Templates folder: {templates_dir}")
    print("Starting server on http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    
    app.run(debug=True, host='0.0.0.0', port=5000)