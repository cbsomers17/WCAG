#!/usr/bin/env python3
"""
PDF Accessibility Checker - Command Line Interface
Comprehensive WCAG 2.1 AA compliance analysis for PDF documents
"""

import argparse
import sys
import os
from pathlib import Path
import json

from pdf_accessibility_checker import PDFParser, WCAGChecker
from accessibility_reports import generate_accessibility_report
from colorama import Fore, Back, Style, init

# Initialize colorama for Windows compatibility
init(autoreset=True)

class PDFAccessibilityCLI:
    """Command line interface for PDF accessibility checking"""
    
    def __init__(self):
        self.parser = self._create_parser()
    
    def _create_parser(self):
        """Create command line argument parser"""
        parser = argparse.ArgumentParser(
            description='PDF Accessibility Checker - WCAG 2.1 AA Compliance Tool',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s document.pdf
  %(prog)s document.pdf --output-dir ./reports --format html json
  %(prog)s document.pdf --quiet --json-output results.json
  %(prog)s --batch *.pdf --output-dir ./batch_reports
  %(prog)s document.pdf --verbose --no-color

Legal Standards Checked:
  • WCAG 2.1 Level A and AA success criteria
  • Section 508 federal accessibility requirements  
  • ADA Title III compliance guidelines
  • PDF/UA (ISO 14289) universal accessibility standard

For more information: https://github.com/your-repo/pdf-accessibility-checker
            """
        )
        
        # Main arguments
        parser.add_argument(
            'pdf_files',
            nargs='+',
            help='PDF file(s) to analyze (supports wildcards for batch processing)'
        )
        
        parser.add_argument(
            '-o', '--output-dir',
            default='.',
            help='Output directory for reports (default: current directory)'
        )
        
        parser.add_argument(
            '-f', '--format',
            choices=['html', 'json', 'csv', 'all'],
            nargs='*',
            default=['html'],
            help='Report format(s) to generate (default: html)'
        )
        
        parser.add_argument(
            '--json-output',
            help='Save JSON analysis results to specific file'
        )
        
        parser.add_argument(
            '-q', '--quiet',
            action='store_true',
            help='Suppress console output except errors'
        )
        
        parser.add_argument(
            '-v', '--verbose',
            action='store_true',
            help='Show detailed analysis progress'
        )
        
        parser.add_argument(
            '--no-color',
            action='store_true',
            help='Disable colored output'
        )
        
        parser.add_argument(
            '--batch',
            action='store_true',
            help='Enable batch processing mode'
        )
        
        parser.add_argument(
            '--fail-on-issues',
            action='store_true',
            help='Exit with error code if accessibility issues found'
        )
        
        parser.add_argument(
            '--min-score',
            type=float,
            default=0,
            help='Minimum compliance score required (0-100, default: 0)'
        )
        
        parser.add_argument(
            '--summary-only',
            action='store_true',
            help='Show only summary information, skip detailed issue list'
        )
        
        parser.add_argument(
            '--version',
            action='version',
            version='PDF Accessibility Checker v1.0'
        )
        
        return parser
    
    def run(self, args=None):
        """Main CLI entry point"""
        args = self.parser.parse_args(args)
        
        # Handle format selection
        if 'all' in args.format:
            args.format = ['html', 'json', 'csv']
        
        # Expand wildcards and validate files
        pdf_files = self._expand_file_paths(args.pdf_files)
        
        if not pdf_files:
            self._error("No PDF files found to analyze")
            return 1
        
        # Process files
        results = []
        exit_code = 0
        
        for pdf_file in pdf_files:
            try:
                result = self._analyze_file(pdf_file, args)
                results.append(result)
                
                # Check failure conditions
                if args.fail_on_issues and result['summary']['total_issues'] > 0:
                    exit_code = 1
                
                if result['summary']['compliance_score'] < args.min_score:
                    exit_code = 1
                    
            except Exception as e:
                self._error(f"Failed to analyze {pdf_file}: {str(e)}")
                exit_code = 1
                continue
        
        # Generate batch summary if multiple files
        if len(pdf_files) > 1 and not args.quiet:
            self._print_batch_summary(results, args)
        
        return exit_code
    
    def _expand_file_paths(self, file_patterns):
        """Expand file patterns and validate PDF files"""
        import glob
        
        pdf_files = []
        for pattern in file_patterns:
            if '*' in pattern or '?' in pattern:
                matches = glob.glob(pattern)
                pdf_files.extend([f for f in matches if f.lower().endswith('.pdf')])
            else:
                if os.path.exists(pattern) and pattern.lower().endswith('.pdf'):
                    pdf_files.append(pattern)
                else:
                    self._warning(f"File not found or not a PDF: {pattern}")
        
        return list(set(pdf_files))  # Remove duplicates
    
    def _analyze_file(self, pdf_file, args):
        """Analyze a single PDF file"""
        if not args.quiet:
            self._info(f"Analyzing: {os.path.basename(pdf_file)}")
        
        # Parse PDF
        if args.verbose:
            self._info("  Parsing PDF structure...")
        
        parser = PDFParser(pdf_file)
        if not parser.parse_pdf():
            raise Exception("Failed to parse PDF file")
        
        # Run accessibility checks
        if args.verbose:
            self._info("  Running WCAG 2.1 compliance checks...")
        
        checker = WCAGChecker(parser)
        issues = checker.check_all_criteria()
        
        # Generate reports
        if args.verbose:
            self._info(f"  Generating reports in format(s): {', '.join(args.format)}")
        
        # Generate report files if requested
        report_files = {}
        if args.format:
            try:
                report_files = generate_accessibility_report(pdf_file, args.output_dir)
                # Filter to requested formats
                report_files = {fmt: path for fmt, path in report_files.items() if fmt in args.format}
            except Exception as e:
                self._warning(f"Failed to generate some report files: {str(e)}")
        
        # Compile results
        from accessibility_reports import AccessibilityReportGenerator
        report_generator = AccessibilityReportGenerator(pdf_file, parser, issues)
        result_data = report_generator.report_data
        result_data['report_files'] = report_files
        
        # Save JSON output if requested
        if args.json_output:
            try:
                with open(args.json_output, 'w', encoding='utf-8') as f:
                    json.dump(result_data, f, indent=2, ensure_ascii=False, default=str)
                if args.verbose:
                    self._info(f"  JSON results saved to: {args.json_output}")
            except Exception as e:
                self._warning(f"Failed to save JSON output: {str(e)}")
        
        # Display results
        if not args.quiet:
            self._display_results(result_data, args)
        
        return result_data
    
    def _display_results(self, result_data, args):
        """Display analysis results to console"""
        filename = os.path.basename(result_data['report_metadata']['pdf_file'])
        summary = result_data['summary']
        
        # Header
        self._print_separator()
        self._info(f"📄 {filename}", bold=True)
        self._print_separator(light=True)
        
        # Compliance status
        is_compliant = summary['is_compliant']
        score = summary['compliance_score']
        
        if is_compliant:
            self._success(f"✅ WCAG 2.1 AA COMPLIANT (Score: {score}%)")
        else:
            self._error(f"❌ WCAG 2.1 AA NON-COMPLIANT (Score: {score}%)")
        
        # Issue summary
        print()
        self._info("📊 Issue Summary:")
        self._print_issue_count("Critical", summary['critical_issues'], 'red')
        self._print_issue_count("Major", summary['major_issues'], 'yellow')  
        self._print_issue_count("Minor", summary['minor_issues'], 'blue')
        self._print_issue_count("Total", summary['total_issues'], 'white')
        
        # Document info
        if args.verbose:
            doc_info = result_data['document_info']
            print()
            self._info("📋 Document Information:")
            self._print_doc_info("Title", doc_info.get('title'))
            self._print_doc_info("Language", doc_info.get('language'))
            self._print_doc_info("Pages", doc_info.get('page_count'))
            self._print_doc_info("Text Layer", "Yes" if doc_info.get('has_text_layer') else "No")
            self._print_doc_info("Bookmarks", "Yes" if doc_info.get('has_bookmarks') else "No")
        
        # Detailed issues
        if not args.summary_only and result_data['detailed_issues']:
            print()
            self._info("🔍 Issues Found:")
            for i, issue in enumerate(result_data['detailed_issues'][:10], 1):  # Limit to first 10
                severity_color = {'critical': 'red', 'major': 'yellow', 'minor': 'blue'}
                self._print_issue(i, issue, severity_color.get(issue['severity'], 'white'))
            
            if len(result_data['detailed_issues']) > 10:
                self._info(f"... and {len(result_data['detailed_issues']) - 10} more issues")
        
        # Report files
        if result_data.get('report_files'):
            print()
            self._info("📁 Generated Reports:")
            for format_type, file_path in result_data['report_files'].items():
                self._info(f"  {format_type.upper()}: {file_path}")
        
        print()
    
    def _print_batch_summary(self, results, args):
        """Print summary for batch processing"""
        self._print_separator()
        self._info("📊 BATCH PROCESSING SUMMARY", bold=True)
        self._print_separator(light=True)
        
        total_files = len(results)
        compliant_files = sum(1 for r in results if r['summary']['is_compliant'])
        total_issues = sum(r['summary']['total_issues'] for r in results)
        avg_score = sum(r['summary']['compliance_score'] for r in results) / total_files
        
        self._info(f"Files Processed: {total_files}")
        self._info(f"Compliant Files: {compliant_files}/{total_files} ({compliant_files/total_files*100:.1f}%)")
        self._info(f"Total Issues Found: {total_issues}")
        self._info(f"Average Score: {avg_score:.1f}%")
        
        # List non-compliant files
        non_compliant = [r for r in results if not r['summary']['is_compliant']]
        if non_compliant:
            print()
            self._warning("❌ Non-Compliant Files:")
            for result in non_compliant:
                filename = os.path.basename(result['report_metadata']['pdf_file'])
                score = result['summary']['compliance_score']
                issues = result['summary']['total_issues']
                self._info(f"  {filename} - Score: {score}%, Issues: {issues}")
    
    def _print_separator(self, light=False):
        """Print a separator line"""
        char = '-' if light else '='
        print(char * 60)
    
    def _print_issue_count(self, label, count, color):
        """Print issue count with color"""
        color_map = {'red': Fore.RED, 'yellow': Fore.YELLOW, 'blue': Fore.BLUE, 'white': Fore.WHITE}
        if self.parser.parse_known_args()[0].no_color:
            print(f"  {label}: {count}")
        else:
            print(f"  {label}: {color_map.get(color, '')}{count}{Style.RESET_ALL}")
    
    def _print_doc_info(self, label, value):
        """Print document information"""
        value_str = str(value) if value is not None else "Not specified"
        print(f"  {label}: {value_str}")
    
    def _print_issue(self, index, issue, color):
        """Print individual issue"""
        color_map = {'red': Fore.RED, 'yellow': Fore.YELLOW, 'blue': Fore.BLUE, 'white': Fore.WHITE}
        severity = issue['severity'].upper()
        criterion = issue['wcag_criterion']
        description = issue['description']
        page = issue['page_number']
        
        if self.parser.parse_known_args()[0].no_color:
            print(f"  {index}. [{severity}] WCAG {criterion} (Page {page})")
        else:
            color_code = color_map.get(color, '')
            print(f"  {index}. {color_code}[{severity}]{Style.RESET_ALL} WCAG {criterion} (Page {page})")
        print(f"      {description}")
    
    def _info(self, message, bold=False):
        """Print info message"""
        if bold and not self.parser.parse_known_args()[0].no_color:
            print(f"{Style.BRIGHT}{message}{Style.RESET_ALL}")
        else:
            print(message)
    
    def _success(self, message):
        """Print success message"""
        if self.parser.parse_known_args()[0].no_color:
            print(message)
        else:
            print(f"{Fore.GREEN}{message}{Style.RESET_ALL}")
    
    def _warning(self, message):
        """Print warning message"""
        if self.parser.parse_known_args()[0].no_color:
            print(f"WARNING: {message}")
        else:
            print(f"{Fore.YELLOW}WARNING: {message}{Style.RESET_ALL}")
    
    def _error(self, message):
        """Print error message"""
        if self.parser.parse_known_args()[0].no_color:
            print(f"ERROR: {message}", file=sys.stderr)
        else:
            print(f"{Fore.RED}ERROR: {message}{Style.RESET_ALL}", file=sys.stderr)

def main():
    """Main CLI entry point"""
    try:
        cli = PDFAccessibilityCLI()
        exit_code = cli.run()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()