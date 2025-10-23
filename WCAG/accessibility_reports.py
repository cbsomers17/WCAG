"""
PDF Accessibility Report Generator
Creates comprehensive WCAG compliance reports in multiple formats
"""

import json
import html
from datetime import datetime
from typing import List, Dict, Any
from dataclasses import asdict
from pdf_accessibility_checker import AccessibilityIssue, PDFMetadata, PDFParser, WCAGChecker

class AccessibilityReportGenerator:
    """Generates comprehensive accessibility compliance reports"""
    
    def __init__(self, pdf_path: str, parser: PDFParser, issues: List[AccessibilityIssue]):
        self.pdf_path = pdf_path
        self.parser = parser
        self.issues = issues
        self.report_data = self._compile_report_data()
    
    def _compile_report_data(self) -> Dict[str, Any]:
        """Compile all report data into a structured format"""
        # Categorize issues
        critical_issues = [i for i in self.issues if i.severity == 'critical']
        major_issues = [i for i in self.issues if i.severity == 'major']
        minor_issues = [i for i in self.issues if i.severity == 'minor']
        
        # WCAG level compliance
        level_a_issues = [i for i in self.issues if i.level == 'A']
        level_aa_issues = [i for i in self.issues if i.level == 'AA']
        
        # Compliance score calculation
        total_checks = 20  # Total number of WCAG checks we perform
        passed_checks = total_checks - len(set(i.wcag_criterion for i in self.issues))
        compliance_score = (passed_checks / total_checks) * 100
        
        return {
            'report_metadata': {
                'generated_at': datetime.now().isoformat(),
                'pdf_file': self.pdf_path,
                'analysis_tool': 'PDF Accessibility Checker v1.0',
                'wcag_version': '2.1',
                'compliance_level': 'AA'
            },
            'document_info': asdict(self.parser.metadata),
            'summary': {
                'total_issues': len(self.issues),
                'critical_issues': len(critical_issues),
                'major_issues': len(major_issues),
                'minor_issues': len(minor_issues),
                'level_a_issues': len(level_a_issues),
                'level_aa_issues': len(level_aa_issues),
                'compliance_score': round(compliance_score, 1),
                'is_compliant': len(critical_issues) == 0 and len(major_issues) == 0
            },
            'detailed_issues': [asdict(issue) for issue in self.issues],
            'wcag_criteria_status': self._get_wcag_criteria_status(),
            'recommendations': self._get_priority_recommendations()
        }
    
    def _get_wcag_criteria_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of each WCAG criterion checked"""
        criteria_info = {
            '1.1.1': {'name': 'Non-text Content', 'level': 'A', 'description': 'All non-text content has text alternatives'},
            '1.3.1': {'name': 'Info and Relationships', 'level': 'A', 'description': 'Information and relationships conveyed through presentation can be programmatically determined'},
            '1.3.2': {'name': 'Meaningful Sequence', 'level': 'A', 'description': 'Content is presented in a meaningful sequence'},
            '1.4.3': {'name': 'Contrast (Minimum)', 'level': 'AA', 'description': 'Text has sufficient color contrast'},
            '2.1.1': {'name': 'Keyboard', 'level': 'A', 'description': 'All functionality is available from a keyboard'},
            '2.4.2': {'name': 'Page Titled', 'level': 'A', 'description': 'Web pages have titles that describe topic or purpose'},
            '2.4.4': {'name': 'Link Purpose (In Context)', 'level': 'A', 'description': 'Link purpose can be determined from link text alone or together with context'},
            '2.4.5': {'name': 'Multiple Ways', 'level': 'AA', 'description': 'More than one way is available to locate a page within a set of pages'},
            '2.4.6': {'name': 'Headings and Labels', 'level': 'AA', 'description': 'Headings and labels describe topic or purpose'},
            '2.4.7': {'name': 'Focus Visible', 'level': 'AA', 'description': 'Any keyboard operable interface has a visible focus indicator'},
            '3.1.1': {'name': 'Language of Page', 'level': 'A', 'description': 'Default human language of each page can be programmatically determined'},
            '3.3.2': {'name': 'Labels or Instructions', 'level': 'A', 'description': 'Labels or instructions are provided when content requires user input'}
        }
        
        # Mark criteria as passed or failed
        failed_criteria = {issue.wcag_criterion for issue in self.issues}
        
        for criterion in criteria_info:
            criteria_info[criterion]['status'] = 'FAIL' if criterion in failed_criteria else 'PASS'
            criteria_info[criterion]['issues'] = [
                issue for issue in self.issues if issue.wcag_criterion == criterion
            ]
        
        return criteria_info
    
    def _get_priority_recommendations(self) -> List[Dict[str, Any]]:
        """Get prioritized list of recommendations"""
        recommendations = []
        
        # Critical issues first
        critical_issues = [i for i in self.issues if i.severity == 'critical']
        if critical_issues:
            recommendations.append({
                'priority': 'Critical',
                'action': 'Immediate Remediation Required',
                'description': 'These issues prevent users with disabilities from accessing content and must be fixed immediately.',
                'issues': len(critical_issues),
                'examples': [issue.recommendation for issue in critical_issues[:3]]
            })
        
        # Major issues
        major_issues = [i for i in self.issues if i.severity == 'major']
        if major_issues:
            recommendations.append({
                'priority': 'Major',
                'action': 'Fix Within 30 Days',
                'description': 'These issues significantly impact accessibility and should be addressed promptly.',
                'issues': len(major_issues),
                'examples': [issue.recommendation for issue in major_issues[:3]]
            })
        
        # Minor issues
        minor_issues = [i for i in self.issues if i.severity == 'minor']
        if minor_issues:
            recommendations.append({
                'priority': 'Minor',
                'action': 'Improve When Possible',
                'description': 'These issues represent best practices that improve overall accessibility.',
                'issues': len(minor_issues),
                'examples': [issue.recommendation for issue in minor_issues[:3]]
            })
        
        return recommendations
    
    def generate_html_report(self) -> str:
        """Generate a comprehensive HTML report"""
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PDF Accessibility Report - WCAG 2.1 AA Compliance</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            line-height: 1.6;
            color: #333;
        }}
        .header {{
            background: #2c3e50;
            color: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 30px;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .summary-card {{
            background: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
        }}
        .summary-card h3 {{
            margin: 0 0 10px 0;
            color: #495057;
        }}
        .summary-card .value {{
            font-size: 2em;
            font-weight: bold;
            color: #007bff;
        }}
        .critical {{ color: #dc3545; }}
        .major {{ color: #fd7e14; }}
        .minor {{ color: #ffc107; }}
        .pass {{ color: #28a745; }}
        .section {{
            background: white;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            margin-bottom: 30px;
            overflow: hidden;
        }}
        .section-header {{
            background: #f8f9fa;
            padding: 15px 20px;
            border-bottom: 1px solid #dee2e6;
            font-weight: bold;
            font-size: 1.2em;
        }}
        .section-content {{
            padding: 20px;
        }}
        .issue {{
            border-left: 4px solid #007bff;
            margin-bottom: 20px;
            padding-left: 15px;
        }}
        .issue.critical {{
            border-left-color: #dc3545;
        }}
        .issue.major {{
            border-left-color: #fd7e14;
        }}
        .issue.minor {{
            border-left-color: #ffc107;
        }}
        .issue-header {{
            font-weight: bold;
            margin-bottom: 5px;
        }}
        .issue-meta {{
            color: #6c757d;
            font-size: 0.9em;
            margin-bottom: 10px;
        }}
        .wcag-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 15px;
        }}
        .wcag-criterion {{
            background: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 6px;
            padding: 15px;
        }}
        .wcag-criterion.pass {{
            border-left: 4px solid #28a745;
        }}
        .wcag-criterion.fail {{
            border-left: 4px solid #dc3545;
        }}
        .status-badge {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }}
        .status-pass {{
            background: #d4edda;
            color: #155724;
        }}
        .status-fail {{
            background: #f8d7da;
            color: #721c24;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }}
        th, td {{
            border: 1px solid #dee2e6;
            padding: 12px;
            text-align: left;
        }}
        th {{
            background: #f8f9fa;
            font-weight: bold;
        }}
        @media print {{
            body {{ margin: 0; padding: 15px; }}
            .header {{ background: #333 !important; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>PDF Accessibility Compliance Report</h1>
        <p><strong>Document:</strong> {html.escape(self.pdf_path)}</p>
        <p><strong>Standard:</strong> WCAG 2.1 Level AA</p>
        <p><strong>Generated:</strong> {self.report_data['report_metadata']['generated_at']}</p>
    </div>

    <div class="summary">
        <div class="summary-card">
            <h3>Compliance Score</h3>
            <div class="value {'pass' if self.report_data['summary']['compliance_score'] > 80 else 'critical'}">{self.report_data['summary']['compliance_score']}%</div>
        </div>
        <div class="summary-card">
            <h3>Total Issues</h3>
            <div class="value">{self.report_data['summary']['total_issues']}</div>
        </div>
        <div class="summary-card">
            <h3>Critical Issues</h3>
            <div class="value critical">{self.report_data['summary']['critical_issues']}</div>
        </div>
        <div class="summary-card">
            <h3>Major Issues</h3>
            <div class="value major">{self.report_data['summary']['major_issues']}</div>
        </div>
    </div>

    <div class="section">
        <div class="section-header">Document Information</div>
        <div class="section-content">
            <table>
                <tr><th>Property</th><th>Value</th></tr>
                <tr><td>Title</td><td>{html.escape(str(self.parser.metadata.title or 'Not specified'))}</td></tr>
                <tr><td>Author</td><td>{html.escape(str(self.parser.metadata.author or 'Not specified'))}</td></tr>
                <tr><td>Language</td><td>{html.escape(str(self.parser.metadata.language or 'Not specified'))}</td></tr>
                <tr><td>Pages</td><td>{self.parser.metadata.page_count}</td></tr>
                <tr><td>Has Text Layer</td><td>{'Yes' if self.parser.metadata.has_text_layer else 'No'}</td></tr>
                <tr><td>Has Bookmarks</td><td>{'Yes' if self.parser.metadata.has_bookmarks else 'No'}</td></tr>
                <tr><td>File Size</td><td>{self._format_file_size(self.parser.metadata.file_size)}</td></tr>
            </table>
        </div>
    </div>

    <div class="section">
        <div class="section-header">WCAG 2.1 Criteria Status</div>
        <div class="section-content">
            <div class="wcag-grid">"""
        
        for criterion, info in self.report_data['wcag_criteria_status'].items():
            status_class = 'pass' if info['status'] == 'PASS' else 'fail'
            html_content += f"""
                <div class="wcag-criterion {status_class}">
                    <div class="issue-header">
                        {criterion} - {html.escape(info['name'])}
                        <span class="status-badge status-{status_class.replace('fail', 'fail')}">{info['status']}</span>
                    </div>
                    <div class="issue-meta">Level {info['level']}</div>
                    <p>{html.escape(info['description'])}</p>
                </div>"""
        
        html_content += """
            </div>
        </div>
    </div>"""
        
        if self.issues:
            html_content += """
    <div class="section">
        <div class="section-header">Detailed Issues</div>
        <div class="section-content">"""
            
            for issue in self.issues:
                html_content += f"""
            <div class="issue {issue.severity}">
                <div class="issue-header">
                    WCAG {issue.wcag_criterion} - {html.escape(issue.description)}
                </div>
                <div class="issue-meta">
                    Level {issue.level} • {issue.severity.title()} • Page {issue.page_number} • {html.escape(issue.element_type)}
                </div>
                <p><strong>Recommendation:</strong> {html.escape(issue.recommendation)}</p>
                <p><strong>Legal Reference:</strong> {html.escape(issue.legal_reference)}</p>
            </div>"""
            
            html_content += """
        </div>
    </div>"""
        
        # Priority Recommendations
        if self.report_data['recommendations']:
            html_content += """
    <div class="section">
        <div class="section-header">Priority Recommendations</div>
        <div class="section-content">"""
            
            for rec in self.report_data['recommendations']:
                html_content += f"""
            <div class="issue">
                <div class="issue-header">{rec['priority']} Priority - {rec['action']}</div>
                <p>{html.escape(rec['description'])}</p>
                <p><strong>Issues to Address:</strong> {rec['issues']}</p>
                <p><strong>Example Actions:</strong></p>
                <ul>"""
                
                for example in rec['examples']:
                    html_content += f"<li>{html.escape(example)}</li>"
                
                html_content += """
                </ul>
            </div>"""
            
            html_content += """
        </div>
    </div>"""
        
        html_content += """
    <div class="section">
        <div class="section-header">Legal Compliance Notes</div>
        <div class="section-content">
            <p>This report assesses compliance with:</p>
            <ul>
                <li><strong>WCAG 2.1 Level AA:</strong> Web Content Accessibility Guidelines 2.1</li>
                <li><strong>Section 508:</strong> U.S. Federal accessibility requirements</li>
                <li><strong>ADA:</strong> Americans with Disabilities Act (Title III)</li>
                <li><strong>PDF/UA:</strong> ISO 14289 Universal Accessibility standard for PDF</li>
            </ul>
            <p><strong>Disclaimer:</strong> This automated analysis identifies common accessibility issues but may not detect all barriers. 
            Manual testing with assistive technologies and user feedback is recommended for complete compliance verification.</p>
        </div>
    </div>

</body>
</html>"""
        
        return html_content
    
    def generate_json_report(self) -> str:
        """Generate a JSON report for programmatic use"""
        return json.dumps(self.report_data, indent=2, ensure_ascii=False)
    
    def generate_csv_issues(self) -> str:
        """Generate CSV format for issue tracking"""
        if not self.issues:
            return "No issues found"
        
        csv_content = "WCAG Criterion,Level,Severity,Page,Element Type,Description,Recommendation,Legal Reference\n"
        
        for issue in self.issues:
            csv_content += f'"{issue.wcag_criterion}","{issue.level}","{issue.severity}","{issue.page_number}","{issue.element_type}","{issue.description}","{issue.recommendation}","{issue.legal_reference}"\n'
        
        return csv_content
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def save_report(self, output_path: str, format_type: str = 'html') -> bool:
        """Save report to file in specified format"""
        try:
            if format_type.lower() == 'html':
                content = self.generate_html_report()
                output_path = output_path if output_path.endswith('.html') else output_path + '.html'
            elif format_type.lower() == 'json':
                content = self.generate_json_report()
                output_path = output_path if output_path.endswith('.json') else output_path + '.json'
            elif format_type.lower() == 'csv':
                content = self.generate_csv_issues()
                output_path = output_path if output_path.endswith('.csv') else output_path + '.csv'
            else:
                raise ValueError(f"Unsupported format: {format_type}")
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
        except Exception as e:
            print(f"Error saving report: {str(e)}")
            return False

def generate_accessibility_report(pdf_path: str, output_dir: str = None) -> Dict[str, str]:
    """
    Complete function to analyze PDF and generate accessibility reports
    Returns dictionary with paths to generated report files
    """
    import os
    
    if output_dir is None:
        output_dir = os.path.dirname(pdf_path)
    
    # Parse PDF
    parser = PDFParser(pdf_path)
    if not parser.parse_pdf():
        raise Exception("Failed to parse PDF file")
    
    # Run accessibility checks
    checker = WCAGChecker(parser)
    issues = checker.check_all_criteria()
    
    # Generate reports
    report_generator = AccessibilityReportGenerator(pdf_path, parser, issues)
    
    # Create output filenames
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    report_files = {}
    
    # Generate HTML report
    html_path = os.path.join(output_dir, f"{base_name}_accessibility_report_{timestamp}.html")
    if report_generator.save_report(html_path, 'html'):
        report_files['html'] = html_path
    
    # Generate JSON report
    json_path = os.path.join(output_dir, f"{base_name}_accessibility_report_{timestamp}.json")
    if report_generator.save_report(json_path, 'json'):
        report_files['json'] = json_path
    
    # Generate CSV report (if issues exist)
    if issues:
        csv_path = os.path.join(output_dir, f"{base_name}_accessibility_issues_{timestamp}.csv")
        if report_generator.save_report(csv_path, 'csv'):
            report_files['csv'] = csv_path
    
    return report_files

if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python accessibility_reports.py <pdf_path> [output_directory]")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        report_files = generate_accessibility_report(pdf_path, output_dir)
        print("Accessibility analysis complete!")
        print("Generated reports:")
        for format_type, file_path in report_files.items():
            print(f"  {format_type.upper()}: {file_path}")
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)