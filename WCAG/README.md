# PDF Accessibility Checker - WCAG 2.1 AA Compliance Tool

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![WCAG 2.1 AA](https://img.shields.io/badge/WCAG-2.1%20AA-green.svg)](https://www.w3.org/WAI/WCAG21/quickref/?currentsidebar=%23col_overview&levels=a%2Caa)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A comprehensive tool for analyzing PDF documents against WCAG 2.1 Level AA accessibility guidelines, Section 508 compliance, and ADA requirements. This tool helps ensure your PDF documents are accessible to users with disabilities and legally compliant.

## 🚀 Features

- **Comprehensive WCAG 2.1 Analysis**: Checks all Level A and AA success criteria
- **Legal Compliance**: Validates against Section 508, ADA Title III, and PDF/UA standards  
- **Multiple Output Formats**: HTML reports, JSON data, CSV issue lists
- **Web Interface**: User-friendly web application for easy PDF uploads and analysis
- **Command Line Interface**: Batch processing and automation support
- **Detailed Reporting**: Specific remediation recommendations for each issue
- **Priority Classification**: Critical, major, and minor issue categorization

## 📋 What We Check

### Document Structure & Metadata
- Document title and language specification
- Heading structure and hierarchy (H1-H6)
- Reading order and meaningful sequence
- Table of contents and bookmarks for long documents

### Content Accessibility
- Alternative text for images and non-text content
- Color contrast ratios (minimum 4.5:1 for normal text, 3:1 for large text)
- Text layer presence and searchability
- Font and text formatting accessibility

### Interactive Elements
- Form field labels and instructions
- Link purpose and context clarity
- Keyboard navigation and focus management
- Focus visible indicators

### Technical Standards
- PDF/UA compliance (ISO 14289)
- Proper tagging and structure
- Language identification
- Metadata completeness

## 🛠 Installation

### Prerequisites
- Python 3.8 or higher
- Windows, macOS, or Linux

### Install Dependencies

```bash
# Clone or download the project
cd pdf-accessibility-checker

# Install required packages
pip install PyPDF2 pdfplumber pillow flask reportlab python-docx openpyxl colorama requests
```

### Alternative: Requirements File
```bash
pip install -r requirements.txt
```

## 📖 Usage

### Web Interface (Recommended for Most Users)

1. **Start the web server:**
   ```bash
   python web_interface.py
   ```

2. **Open your browser to:** `http://localhost:5000`

3. **Upload and analyze:**
   - Drag and drop a PDF file or click to browse
   - View instant results with detailed compliance report
   - Download reports in HTML, JSON, or CSV format

### Command Line Interface

#### Basic Analysis
```bash
# Analyze a single PDF
python cli.py document.pdf

# Analyze with verbose output
python cli.py document.pdf --verbose

# Generate all report formats
python cli.py document.pdf --format all
```

#### Batch Processing
```bash
# Analyze multiple PDFs
python cli.py *.pdf --batch --output-dir ./reports

# Analyze with compliance requirements
python cli.py *.pdf --min-score 80 --fail-on-issues
```

#### Advanced Options
```bash
# Custom output and JSON export
python cli.py document.pdf --output-dir ./reports --json-output results.json

# Quiet mode for automation
python cli.py document.pdf --quiet --format json --json-output compliance.json

# Summary only (no detailed issues)
python cli.py document.pdf --summary-only --no-color
```

### Python API

```python
from pdf_accessibility_checker import PDFParser, WCAGChecker
from accessibility_reports import generate_accessibility_report

# Quick analysis with reports
report_files = generate_accessibility_report('document.pdf', './output')
print("Generated reports:", report_files)

# Detailed programmatic analysis
parser = PDFParser('document.pdf')
parser.parse_pdf()

checker = WCAGChecker(parser)
issues = checker.check_all_criteria()

print(f"Found {len(issues)} accessibility issues")
for issue in issues:
    print(f"WCAG {issue.wcag_criterion}: {issue.description}")
```

## 📊 Report Formats

### HTML Report
- **Interactive web report** with visual compliance dashboard
- **Issue categorization** by severity (Critical, Major, Minor)
- **WCAG criteria status** with pass/fail indicators
- **Remediation guidance** with specific recommendations
- **Legal references** for compliance requirements

### JSON Report
- **Structured data** for integration with other tools
- **Complete analysis results** including metadata and issues
- **Programmatic access** to all findings and recommendations
- **API compatibility** for automated workflows

### CSV Report
- **Issue tracking** format for project management
- **Spreadsheet compatibility** for team collaboration
- **Filtering and sorting** capabilities
- **Progress tracking** for remediation efforts

## 🎯 WCAG 2.1 Criteria Coverage

### Level A (Critical)
- **1.1.1** Non-text Content - Alternative text for images
- **1.3.1** Info and Relationships - Proper structure and tags
- **1.3.2** Meaningful Sequence - Logical reading order
- **2.1.1** Keyboard - Keyboard accessibility for interactive elements
- **2.4.2** Page Titled - Descriptive document titles
- **2.4.4** Link Purpose - Clear link descriptions
- **3.1.1** Language of Page - Document language specification
- **3.3.2** Labels or Instructions - Form field labels

### Level AA (Standard)
- **1.4.3** Contrast (Minimum) - Sufficient color contrast
- **2.4.5** Multiple Ways - Navigation options for long documents
- **2.4.6** Headings and Labels - Descriptive headings and labels
- **2.4.7** Focus Visible - Visible focus indicators

## ⚖️ Legal Compliance Standards

### United States
- **Section 508** (29 U.S.C § 794d) - Federal accessibility requirements
- **ADA Title III** - Public accommodations accessibility
- **21st Century Communications Accessibility Act** - Digital accessibility

### International
- **EN 301 549** - European accessibility standard
- **PDF/UA (ISO 14289)** - Universal accessibility for PDF
- **WCAG 2.1** - International web accessibility guidelines

## 🔧 Configuration

### Environment Variables
```bash
# Web interface settings
export FLASK_ENV=development
export FLASK_DEBUG=1
export MAX_CONTENT_LENGTH=52428800  # 50MB

# Analysis settings
export DEFAULT_OUTPUT_DIR=./reports
export DEFAULT_FORMAT=html
```

### Custom Analysis Rules
You can extend the checker by modifying the `WCAGChecker` class:

```python
class CustomWCAGChecker(WCAGChecker):
    def _check_custom_rule(self):
        # Add your custom accessibility checks here
        pass
```

## 🚨 Common Issues and Solutions

### Issue: "Failed to parse PDF"
**Solution:** The PDF may be corrupted, password-protected, or have unusual encoding. Try:
- Removing password protection
- Re-saving the PDF from the original application
- Using PDF repair tools

### Issue: "No text layer found"
**Solution:** The PDF is likely a scanned image. To fix:
- Run OCR (Optical Character Recognition) on the document
- Recreate the PDF from original source with proper text
- Use Adobe Acrobat's "Make Accessible" feature

### Issue: High number of false positives
**Solution:** Automated analysis has limitations. Always:
- Review findings manually
- Test with actual assistive technologies
- Consider user feedback and usability testing

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. **Report Issues:** Found a bug? [Open an issue](https://github.com/your-repo/issues)
2. **Suggest Features:** Have ideas? [Start a discussion](https://github.com/your-repo/discussions)
3. **Submit Code:** Fork, develop, and create a pull request
4. **Improve Documentation:** Help make this README and docs better

### Development Setup
```bash
# Clone the repository
git clone https://github.com/your-repo/pdf-accessibility-checker.git
cd pdf-accessibility-checker

# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Start development server
python web_interface.py --debug
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **WCAG Working Group** - For accessibility guidelines and standards
- **PDF Association** - For PDF/UA specifications
- **PyPDF2 & pdfplumber** - For PDF parsing capabilities
- **Flask** - For web interface framework
- **Accessibility Community** - For feedback and testing

## 📞 Support

- **Documentation:** [Full documentation](https://github.com/your-repo/docs)
- **Issues:** [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions:** [Community Forum](https://github.com/your-repo/discussions)
- **Email:** accessibility-support@example.com

## 🔄 Version History

### v1.0.0 (Current)
- Initial release with full WCAG 2.1 AA support
- Web interface and CLI tools
- HTML, JSON, and CSV reporting
- Batch processing capabilities

### Roadmap
- **v1.1.0:** Enhanced color contrast analysis
- **v1.2.0:** PDF remediation suggestions
- **v2.0.0:** Real-time collaborative analysis
- **v2.1.0:** Integration with popular PDF editors

---

**Made with ❤️ for digital accessibility**

*This tool helps create inclusive digital experiences for everyone.*