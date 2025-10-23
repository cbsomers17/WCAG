#!/usr/bin/env python3
"""
PDF Accessibility Checker - Demo Script
Demonstrates how to use the accessibility checker programmatically
"""

import os
import sys
from pathlib import Path

# Add current directory to path for imports
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

from pdf_accessibility_checker import PDFParser, WCAGChecker, AccessibilityIssue
from accessibility_reports import generate_accessibility_report

def demo_analysis():
    """Demonstrate PDF accessibility analysis"""
    print("PDF Accessibility Checker - Demo")
    print("=" * 50)
    
    # Check if we have any PDF files to demo with
    demo_files = list(Path('.').glob('*.pdf'))
    
    if not demo_files:
        print("No PDF files found in current directory for demo.")
        print("\nTo test the accessibility checker:")
        print("1. Place a PDF file in this directory")
        print("2. Run: python demo.py")
        print("3. Or use the web interface: python web_interface.py")
        print("4. Or use the CLI: python cli.py your_document.pdf")
        return
    
    # Use the first PDF file found
    pdf_path = str(demo_files[0])
    print(f"Analyzing: {pdf_path}")
    print()
    
    try:
        # Step 1: Parse PDF
        print("📄 Step 1: Parsing PDF structure...")
        parser = PDFParser(pdf_path)
        
        if not parser.parse_pdf():
            print("❌ Failed to parse PDF file")
            return
        
        print("✅ PDF parsed successfully")
        print(f"   - Pages: {parser.metadata.page_count}")
        print(f"   - Has text layer: {parser.metadata.has_text_layer}")
        print(f"   - Title: {parser.metadata.title or 'Not specified'}")
        print(f"   - Language: {parser.metadata.language or 'Not specified'}")
        print(f"   - Images found: {len(parser.images)}")
        print(f"   - Headings found: {len(parser.headings)}")
        print()
        
        # Step 2: Run accessibility checks
        print("🔍 Step 2: Running WCAG 2.1 compliance checks...")
        checker = WCAGChecker(parser)
        issues = checker.check_all_criteria()
        
        print(f"✅ Analysis complete - {len(issues)} issues found")
        print()
        
        # Step 3: Display results summary
        print("📊 Step 3: Analysis Results")
        print("-" * 30)
        
        # Categorize issues
        critical = [i for i in issues if i.severity == 'critical']
        major = [i for i in issues if i.severity == 'major']
        minor = [i for i in issues if i.severity == 'minor']
        
        print(f"Critical Issues: {len(critical)}")
        print(f"Major Issues: {len(major)}")
        print(f"Minor Issues: {len(minor)}")
        print(f"Total Issues: {len(issues)}")
        
        # Calculate compliance score
        total_checks = 20  # Approximate number of WCAG checks
        passed_checks = total_checks - len(set(i.wcag_criterion for i in issues))
        compliance_score = (passed_checks / total_checks) * 100
        
        print(f"Compliance Score: {compliance_score:.1f}%")
        
        if len(critical) == 0 and len(major) == 0:
            print("✅ Document appears to meet WCAG 2.1 AA standards!")
        else:
            print("❌ Document requires accessibility improvements")
        
        print()
        
        # Step 4: Show some example issues
        if issues:
            print("🔍 Step 4: Example Issues Found")
            print("-" * 30)
            
            for i, issue in enumerate(issues[:5], 1):  # Show first 5 issues
                severity_emoji = {'critical': '🔴', 'major': '🟡', 'minor': '🔵'}
                print(f"{i}. {severity_emoji.get(issue.severity, '⚪')} WCAG {issue.wcag_criterion} ({issue.level})")
                print(f"   Issue: {issue.description}")
                print(f"   Fix: {issue.recommendation}")
                print()
            
            if len(issues) > 5:
                print(f"   ... and {len(issues) - 5} more issues")
                print()
        
        # Step 5: Generate comprehensive reports
        print("📄 Step 5: Generating Reports...")
        
        try:
            report_files = generate_accessibility_report(pdf_path, '.')
            print("✅ Reports generated successfully:")
            
            for format_type, file_path in report_files.items():
                file_size = os.path.getsize(file_path) / 1024  # KB
                print(f"   - {format_type.upper()}: {file_path} ({file_size:.1f} KB)")
            
        except Exception as e:
            print(f"❌ Error generating reports: {str(e)}")
        
        print()
        print("🎉 Demo complete!")
        print("\nNext steps:")
        print("- Open the HTML report in your browser to see detailed results")
        print("- Use the web interface (python web_interface.py) for easier analysis")
        print("- Try the CLI (python cli.py --help) for batch processing")
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        print("\nTroubleshooting:")
        print("- Ensure the PDF is not password protected")
        print("- Try a different PDF file")
        print("- Check that all dependencies are installed")

def show_feature_overview():
    """Show an overview of the accessibility checker features"""
    print("\n" + "=" * 60)
    print("PDF ACCESSIBILITY CHECKER - FEATURE OVERVIEW")
    print("=" * 60)
    
    features = {
        "🔍 WCAG 2.1 Compliance": [
            "Level A and AA success criteria checking",
            "Document title and language validation",
            "Alternative text analysis for images",
            "Heading structure and hierarchy review",
            "Color contrast verification guidance",
            "Keyboard accessibility assessment"
        ],
        "⚖️ Legal Standards": [
            "Section 508 compliance checking",
            "ADA Title III requirements",
            "PDF/UA (ISO 14289) validation",
            "EN 301 549 compatibility",
            "Legal reference citations"
        ],
        "📊 Comprehensive Reports": [
            "Interactive HTML reports with visual dashboard",
            "JSON data for programmatic integration",
            "CSV format for issue tracking",
            "Detailed remediation recommendations",
            "Priority-based issue classification"
        ],
        "🛠 Multiple Interfaces": [
            "User-friendly web interface",
            "Command-line interface for automation",
            "Python API for custom integration",
            "Batch processing capabilities",
            "Real-time analysis progress"
        ],
        "🎯 Professional Features": [
            "Compliance score calculation",
            "Issue severity classification",
            "Actionable remediation guidance",
            "Legal compliance documentation",
            "Professional report formatting"
        ]
    }
    
    for category, items in features.items():
        print(f"\n{category}")
        print("-" * (len(category) - 2))  # Subtract emoji length
        for item in items:
            print(f"  ✓ {item}")
    
    print(f"\n{'=' * 60}")
    print("Ready to ensure your PDFs are accessible to everyone!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        show_feature_overview()
        print()
        demo_analysis()
    except KeyboardInterrupt:
        print("\nDemo interrupted by user")
    except Exception as e:
        print(f"Demo error: {str(e)}")
        print("Please ensure all dependencies are installed: pip install -r requirements.txt")