# backend/generate_latency_report.py
"""
Script to generate latency measurement reports from collected data.
"""
import argparse
import sys
from latency_tracker import LatencyTracker

def main():
    parser = argparse.ArgumentParser(
        description='Generate latency measurement reports'
    )
    parser.add_argument(
        '--format',
        choices=['text', 'markdown', 'csv', 'all'],
        default='text',
        help='Output format (default: text)'
    )
    parser.add_argument(
        '--output',
        type=str,
        help='Output file path (default: print to stdout)'
    )
    parser.add_argument(
        '--clear',
        action='store_true',
        help='Clear all measurements after generating report'
    )
    parser.add_argument(
        '--data-file',
        type=str,
        help='Path to latency data file (default: latency_data.json)'
    )
    
    args = parser.parse_args()
    
    # Initialize tracker
    tracker = LatencyTracker(storage_file=args.data_file)
    
    # Check if we have any measurements
    if not tracker.measurements:
        print("No latency measurements found. Run some calls first to collect data.")
        return 1
    
    # Generate reports
    outputs = []
    
    if args.format in ['text', 'all']:
        report = tracker.generate_report()
        outputs.append(('text', report))
    
    if args.format in ['markdown', 'all']:
        report = tracker.generate_table_markdown()
        outputs.append(('markdown', report))
    
    if args.format in ['csv', 'all']:
        csv_file = args.output or 'latency_report.csv'
        tracker.export_csv(csv_file)
        print(f"CSV exported to {csv_file}")
    
    # Write text/markdown outputs
    for fmt, content in outputs:
        if args.output and args.format != 'all':
            output_file = args.output
        elif args.format == 'all':
            if fmt == 'text':
                output_file = args.output or 'latency_report.txt'
            else:
                output_file = args.output or 'latency_report.md'
        else:
            output_file = None
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"{fmt.upper()} report written to {output_file}")
        else:
            print(content)
    
    # Clear data if requested
    if args.clear:
        tracker.clear_data()
        print("Latency data cleared.")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())

