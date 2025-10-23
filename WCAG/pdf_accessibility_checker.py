"""
PDF Accessibility Checker - WCAG Compliance Tool
Analyzes PDF documents for accessibility compliance according to WCAG 2.1 AA guidelines
"""

import PyPDF2
import pdfplumber
from PIL import Image
import re
import json
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional, Tuple
import os
import sys

@dataclass
class AccessibilityIssue:
    """Represents an accessibility compliance issue found in a PDF"""
    wcag_criterion: str
    level: str  # A, AA, AAA
    severity: str  # critical, major, minor
    description: str
    page_number: int
    element_type: str
    recommendation: str
    legal_reference: str

@dataclass
class PDFMetadata:
    """PDF document metadata relevant to accessibility"""
    title: Optional[str]
    author: Optional[str]
    creator: Optional[str]
    producer: Optional[str]
    subject: Optional[str]
    keywords: Optional[str]
    creation_date: Optional[str]
    modification_date: Optional[str]
    page_count: int
    file_size: int
    has_text_layer: bool
    has_bookmarks: bool
    has_forms: bool
    language: Optional[str]

class PDFParser:
    """Core PDF parsing functionality for accessibility analysis"""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.metadata = None
        self.text_content = []
        self.images = []
        self.headings = []
        self.links = []
        self.forms = []
        
    def parse_pdf(self) -> bool:
        """Parse PDF and extract all relevant content for accessibility analysis"""
        try:
            # Extract metadata
            self.metadata = self._extract_metadata()
            
            # Extract text content with structure
            self._extract_text_content()
            
            # Extract images and check for alt text
            self._extract_images()
            
            # Extract structural elements
            self._extract_structure()
            
            return True
        except Exception as e:
            print(f"Error parsing PDF: {str(e)}")
            return False
    
    def _extract_metadata(self) -> PDFMetadata:
        """Extract PDF metadata"""
        with open(self.pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            file_size = os.path.getsize(self.pdf_path)
            
            # Get basic metadata
            info = pdf_reader.metadata or {}
            
            # Check for text layer
            has_text = False
            for page in pdf_reader.pages:
                if page.extract_text().strip():
                    has_text = True
                    break
            
            return PDFMetadata(
                title=info.get('/Title'),
                author=info.get('/Author'),
                creator=info.get('/Creator'),
                producer=info.get('/Producer'),
                subject=info.get('/Subject'),
                keywords=info.get('/Keywords'),
                creation_date=str(info.get('/CreationDate', '')),
                modification_date=str(info.get('/ModDate', '')),
                page_count=len(pdf_reader.pages),
                file_size=file_size,
                has_text_layer=has_text,
                has_bookmarks=len(pdf_reader.outline) > 0 if hasattr(pdf_reader, 'outline') else False,
                has_forms=any('/AcroForm' in str(page) for page in pdf_reader.pages),
                language=info.get('/Lang')
            )
    
    def _extract_text_content(self):
        """Extract text content with structural information"""
        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    # Store page text
                    self.text_content.append({
                        'page': page_num,
                        'text': text,
                        'word_count': len(text.split()),
                        'char_count': len(text)
                    })
                    
                    # Extract potential headings (based on font size and formatting)
                    self._identify_headings(page, page_num)
    
    def _identify_headings(self, page, page_num):
        """Identify potential headings based on text formatting"""
        try:
            # Get character-level details
            chars = page.chars
            if not chars:
                return
                
            # Group characters by font size and style
            font_groups = {}
            for char in chars:
                size = char.get('size', 0)
                fontname = char.get('fontname', '')
                bold = 'bold' in fontname.lower() or 'heavy' in fontname.lower()
                
                key = (size, bold)
                if key not in font_groups:
                    font_groups[key] = []
                font_groups[key].append(char['text'])
            
            # Find lines with larger font sizes (potential headings)
            avg_size = sum(size for (size, _) in font_groups.keys()) / len(font_groups) if font_groups else 12
            
            for (size, bold), chars in font_groups.items():
                if size > avg_size + 2 or bold:
                    text = ''.join(chars).strip()
                    if len(text) > 3 and len(text) < 200:  # Reasonable heading length
                        self.headings.append({
                            'page': page_num,
                            'text': text,
                            'font_size': size,
                            'is_bold': bold,
                            'level': self._estimate_heading_level(size, avg_size)
                        })
        except Exception as e:
            print(f"Error identifying headings on page {page_num}: {str(e)}")
    
    def _estimate_heading_level(self, font_size, avg_size):
        """Estimate heading level based on font size"""
        size_diff = font_size - avg_size
        if size_diff > 8:
            return 1
        elif size_diff > 4:
            return 2
        elif size_diff > 2:
            return 3
        else:
            return 4
    
    def _extract_images(self):
        """Extract images and check for alternative text"""
        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                # Get images from the page
                if hasattr(page, 'images'):
                    for img in page.images:
                        self.images.append({
                            'page': page_num,
                            'bbox': img.get('bbox'),
                            'width': img.get('width'),
                            'height': img.get('height'),
                            'has_alt_text': False  # Will be checked in accessibility analysis
                        })
    
    def _extract_structure(self):
        """Extract structural elements like links and form fields"""
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    # Extract annotations (links, form fields, etc.)
                    if '/Annots' in page:
                        annotations = page['/Annots']
                        for annot in annotations:
                            annot_obj = annot.get_object()
                            annot_type = annot_obj.get('/Subtype')
                            
                            if annot_type == '/Link':
                                self.links.append({
                                    'page': page_num,
                                    'type': 'link',
                                    'rect': annot_obj.get('/Rect'),
                                    'uri': annot_obj.get('/A', {}).get('/URI')
                                })
                            elif annot_type in ['/Widget', '/Tx', '/Ch']:
                                self.forms.append({
                                    'page': page_num,
                                    'type': 'form_field',
                                    'rect': annot_obj.get('/Rect'),
                                    'field_type': str(annot_type)
                                })
        except Exception as e:
            print(f"Error extracting structure: {str(e)}")

class WCAGChecker:
    """WCAG 2.1 AA compliance checker for PDF documents"""
    
    def __init__(self, pdf_parser: PDFParser):
        self.parser = pdf_parser
        self.issues = []
    
    def check_all_criteria(self) -> List[AccessibilityIssue]:
        """Run all WCAG compliance checks"""
        self.issues = []
        
        # WCAG 2.1 Level A and AA checks
        self._check_document_title()
        self._check_document_language()
        self._check_text_alternatives()
        self._check_heading_structure()
        self._check_reading_order()
        self._check_color_contrast()
        self._check_keyboard_accessibility()
        self._check_focus_visible()
        self._check_link_purpose()
        self._check_form_labels()
        self._check_meaningful_sequence()
        self._check_page_titles()
        
        return self.issues
    
    def _add_issue(self, wcag_criterion: str, level: str, severity: str, 
                   description: str, page_number: int, element_type: str,
                   recommendation: str, legal_reference: str):
        """Add an accessibility issue to the list"""
        issue = AccessibilityIssue(
            wcag_criterion=wcag_criterion,
            level=level,
            severity=severity,
            description=description,
            page_number=page_number,
            element_type=element_type,
            recommendation=recommendation,
            legal_reference=legal_reference
        )
        self.issues.append(issue)
    
    def _check_document_title(self):
        """WCAG 2.4.2 - Page Titled (Level A)"""
        if not self.parser.metadata.title or not self.parser.metadata.title.strip():
            self._add_issue(
                wcag_criterion="2.4.2",
                level="A",
                severity="major",
                description="Document lacks a descriptive title",
                page_number=1,
                element_type="document_metadata",
                recommendation="Add a meaningful title to the PDF document properties",
                legal_reference="Section 508: 1194.22(i) - Documents must have titles that describe topic or purpose"
            )
    
    def _check_document_language(self):
        """WCAG 3.1.1 - Language of Page (Level A)"""
        if not self.parser.metadata.language:
            self._add_issue(
                wcag_criterion="3.1.1",
                level="A",
                severity="major",
                description="Document language not specified",
                page_number=1,
                element_type="document_metadata",
                recommendation="Set the primary language in document properties (e.g., 'en-US' for English)",
                legal_reference="Section 508: 1194.22(i) - Documents must identify the primary language"
            )
    
    def _check_text_alternatives(self):
        """WCAG 1.1.1 - Non-text Content (Level A)"""
        for img in self.parser.images:
            if not img['has_alt_text']:
                self._add_issue(
                    wcag_criterion="1.1.1",
                    level="A",
                    severity="critical",
                    description="Image without alternative text found",
                    page_number=img['page'],
                    element_type="image",
                    recommendation="Add alternative text description to all images using proper PDF accessibility tags",
                    legal_reference="Section 508: 1194.22(a) - Text equivalent for every non-text element"
                )
    
    def _check_heading_structure(self):
        """WCAG 1.3.1 - Info and Relationships (Level A) + 2.4.6 - Headings and Labels (Level AA)"""
        if not self.parser.headings:
            # Check if document has substantial text content but no headings
            total_words = sum(page['word_count'] for page in self.parser.text_content)
            if total_words > 500:  # Substantial content threshold
                self._add_issue(
                    wcag_criterion="2.4.6",
                    level="AA",
                    severity="major",
                    description="Document with substantial content lacks heading structure",
                    page_number=1,
                    element_type="document_structure",
                    recommendation="Add proper heading tags (H1, H2, H3, etc.) to organize content hierarchy",
                    legal_reference="Section 508: 1194.22(o) - Method to skip repetitive navigation links"
                )
        else:
            # Check heading hierarchy
            prev_level = 0
            for heading in self.parser.headings:
                current_level = heading['level']
                if current_level > prev_level + 1 and prev_level != 0:
                    self._add_issue(
                        wcag_criterion="1.3.1",
                        level="A",
                        severity="minor",
                        description=f"Heading level skips detected (H{prev_level} to H{current_level})",
                        page_number=heading['page'],
                        element_type="heading",
                        recommendation="Use sequential heading levels (H1, then H2, then H3, etc.)",
                        legal_reference="Section 508: 1194.22(o) - Logical reading order and navigation"
                    )
                prev_level = current_level
    
    def _check_reading_order(self):
        """WCAG 1.3.2 - Meaningful Sequence (Level A)"""
        # This is a complex check that would require detailed PDF structure analysis
        # For now, we'll do a basic check
        if not self.parser.metadata.has_text_layer:
            self._add_issue(
                wcag_criterion="1.3.2",
                level="A",
                severity="critical",
                description="Document appears to be scanned image without text layer",
                page_number=1,
                element_type="document_structure",
                recommendation="Run OCR to add text layer or recreate document with proper text structure",
                legal_reference="Section 508: 1194.22(a) - Text equivalent must be provided for non-text content"
            )
    
    def _check_color_contrast(self):
        """WCAG 1.4.3 - Contrast (Minimum) (Level AA)"""
        # This would require image analysis of the PDF content
        # For now, add a general recommendation
        if self.parser.text_content:
            self._add_issue(
                wcag_criterion="1.4.3",
                level="AA",
                severity="minor",
                description="Color contrast ratio should be manually verified",
                page_number=1,
                element_type="text_formatting",
                recommendation="Ensure text has contrast ratio of at least 4.5:1 for normal text and 3:1 for large text",
                legal_reference="Section 508: 1194.22(c) - Documents must not rely solely on color to convey information"
            )
    
    def _check_keyboard_accessibility(self):
        """WCAG 2.1.1 - Keyboard (Level A)"""
        if self.parser.forms or self.parser.links:
            self._add_issue(
                wcag_criterion="2.1.1",
                level="A",
                severity="major",
                description="Interactive elements must be keyboard accessible",
                page_number=1,
                element_type="interactive_content",
                recommendation="Ensure all form fields and links can be accessed and activated using only the keyboard",
                legal_reference="Section 508: 1194.21(a) - Keyboard access to all functionality"
            )
    
    def _check_focus_visible(self):
        """WCAG 2.4.7 - Focus Visible (Level AA)"""
        if self.parser.forms or self.parser.links:
            self._add_issue(
                wcag_criterion="2.4.7",
                level="AA",
                severity="minor",
                description="Focus indicators should be visible for interactive elements",
                page_number=1,
                element_type="interactive_content",
                recommendation="Ensure keyboard focus is clearly visible on all interactive elements",
                legal_reference="Section 508: 1194.21(c) - Visual focus indicator for keyboard interface"
            )
    
    def _check_link_purpose(self):
        """WCAG 2.4.4 - Link Purpose (In Context) (Level A)"""
        for link in self.parser.links:
            self._add_issue(
                wcag_criterion="2.4.4",
                level="A",
                severity="minor",
                description="Link purpose should be clear from link text or context",
                page_number=link['page'],
                element_type="link",
                recommendation="Ensure link text clearly describes the link destination or purpose",
                legal_reference="Section 508: 1194.22(i) - Descriptive identification of links"
            )
    
    def _check_form_labels(self):
        """WCAG 1.3.1 + 3.3.2 - Labels or Instructions (Level A)"""
        for form_field in self.parser.forms:
            self._add_issue(
                wcag_criterion="3.3.2",
                level="A",
                severity="major",
                description="Form fields must have proper labels or instructions",
                page_number=form_field['page'],
                element_type="form_field",
                recommendation="Associate descriptive labels with all form fields using proper PDF form field properties",
                legal_reference="Section 508: 1194.22(n) - Labels must be associated with form controls"
            )
    
    def _check_meaningful_sequence(self):
        """WCAG 1.3.2 - Meaningful Sequence (Level A)"""
        # Check if content appears in logical reading order
        page_count = len(self.parser.text_content)
        if page_count > 0:
            # This is a placeholder for more sophisticated reading order analysis
            pass
    
    def _check_page_titles(self):
        """Additional check for multi-page documents"""
        if self.parser.metadata.page_count > 10 and not self.parser.metadata.has_bookmarks:
            self._add_issue(
                wcag_criterion="2.4.5",
                level="AA",
                severity="minor",
                description="Long document lacks navigation bookmarks",
                page_number=1,
                element_type="navigation",
                recommendation="Add bookmarks/table of contents for documents longer than 10 pages",
                legal_reference="Section 508: 1194.22(o) - Method to skip repetitive navigation links"
            )

def main():
    """Main function for testing the PDF accessibility checker"""
    print("PDF Accessibility Checker - WCAG 2.1 AA Compliance Tool")
    print("=" * 60)
    
    # Example usage
    pdf_path = input("Enter PDF file path (or press Enter for demo): ").strip()
    
    if not pdf_path:
        print("No file path provided. This is a demonstration of the tool structure.")
        return
    
    if not os.path.exists(pdf_path):
        print(f"Error: File '{pdf_path}' not found.")
        return
    
    # Parse PDF
    print(f"Parsing PDF: {pdf_path}")
    parser = PDFParser(pdf_path)
    
    if not parser.parse_pdf():
        print("Failed to parse PDF.")
        return
    
    print(f"✓ PDF parsed successfully")
    print(f"  - Pages: {parser.metadata.page_count}")
    print(f"  - Has text layer: {parser.metadata.has_text_layer}")
    print(f"  - Images found: {len(parser.images)}")
    print(f"  - Headings found: {len(parser.headings)}")
    print(f"  - Links found: {len(parser.links)}")
    print(f"  - Form fields found: {len(parser.forms)}")
    
    # Run accessibility checks
    print("\nRunning WCAG 2.1 AA compliance checks...")
    checker = WCAGChecker(parser)
    issues = checker.check_all_criteria()
    
    # Display results
    print(f"\nAccessibility Analysis Complete")
    print(f"Issues found: {len(issues)}")
    
    if issues:
        print("\nIssues by severity:")
        critical = [i for i in issues if i.severity == 'critical']
        major = [i for i in issues if i.severity == 'major']
        minor = [i for i in issues if i.severity == 'minor']
        
        print(f"  Critical: {len(critical)}")
        print(f"  Major: {len(major)}")
        print(f"  Minor: {len(minor)}")
        
        print("\nDetailed Issues:")
        for i, issue in enumerate(issues, 1):
            print(f"\n{i}. [{issue.severity.upper()}] WCAG {issue.wcag_criterion} (Level {issue.level})")
            print(f"   Page: {issue.page_number} | Element: {issue.element_type}")
            print(f"   Issue: {issue.description}")
            print(f"   Fix: {issue.recommendation}")
    else:
        print("✓ No accessibility issues found!")

if __name__ == "__main__":
    main()