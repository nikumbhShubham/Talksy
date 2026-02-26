# backend/generate_latency_graph.py
"""
Script to generate latency distribution graphs from collected data.
Creates line and/or bar graphs showing end-to-end latency over interaction turns.
"""
import argparse
import sys
import os
import json
import csv
import matplotlib.pyplot as plt
import matplotlib
from typing import List, Tuple, Optional

# Use non-interactive backend for server environments
matplotlib.use('Agg')

def load_data_from_json(json_file: str) -> List[Tuple[int, float]]:
    """Load latency data from JSON file."""
    with open(json_file, 'r') as f:
        data = json.load(f)
        measurements = data.get('measurements', [])
    
    # Extract turn index and end-to-end latency
    # Use sequential index (1, 2, 3...) as interaction index
    data_points = []
    for idx, measurement in enumerate(measurements, start=1):
        e2e_latency = measurement.get('end_to_end_latency_ms')
        if e2e_latency is not None:
            data_points.append((idx, e2e_latency))
    
    return data_points

def load_data_from_csv(csv_file: str) -> List[Tuple[int, float]]:
    """Load latency data from CSV file."""
    data_points = []
    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            e2e_latency = row.get('end_to_end_latency_ms')
            if e2e_latency and e2e_latency.strip():
                try:
                    latency = float(e2e_latency)
                    data_points.append((idx, latency))
                except ValueError:
                    continue
    return data_points

def create_line_graph(
    data_points: List[Tuple[int, float]],
    output_file: str,
    title: str = "End-to-End Latency Distribution",
    caption: str = "Figure 1. End-to-end latency observed across multiple automated call interactions."
):
    """
    Create a line graph showing end-to-end latency over interaction turns.
    
    Args:
        data_points: List of (interaction_index, latency_ms) tuples
        output_file: Path to save the graph
        title: Graph title
        caption: Figure caption
    """
    if not data_points:
        print("No data points to plot.")
        return
    
    interaction_indices = [x[0] for x in data_points]
    latencies = [x[1] for x in data_points]
    
    # Create figure with appropriate size
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Plot line graph
    ax.plot(interaction_indices, latencies, marker='o', linewidth=2, markersize=6, 
            color='#2E86AB', markerfacecolor='#A23B72', markeredgecolor='white', 
            markeredgewidth=1.5, label='End-to-End Latency')
    
    # Add horizontal line for mean
    mean_latency = sum(latencies) / len(latencies)
    ax.axhline(y=mean_latency, color='#F18F01', linestyle='--', linewidth=1.5, 
              label=f'Mean: {mean_latency:.2f} ms', alpha=0.7)
    
    # Customize the plot
    ax.set_xlabel('Interaction Index / Call Turn', fontsize=12, fontweight='bold')
    ax.set_ylabel('End-to-End Latency (ms)', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(loc='best', fontsize=10)
    
    # Add caption below the graph
    fig.text(0.5, 0.02, caption, ha='center', fontsize=10, style='italic', wrap=True)
    
    # Adjust layout to make room for caption
    plt.tight_layout(rect=[0, 0.05, 1, 0.98])
    
    # Save the figure
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Line graph saved to {output_file}")
    plt.close()

def create_bar_graph(
    data_points: List[Tuple[int, float]],
    output_file: str,
    title: str = "End-to-End Latency Distribution",
    caption: str = "Figure 1. End-to-end latency observed across multiple automated call interactions."
):
    """
    Create a bar graph showing end-to-end latency over interaction turns.
    
    Args:
        data_points: List of (interaction_index, latency_ms) tuples
        output_file: Path to save the graph
        title: Graph title
        caption: Figure caption
    """
    if not data_points:
        print("No data points to plot.")
        return
    
    interaction_indices = [x[0] for x in data_points]
    latencies = [x[1] for x in data_points]
    
    # Create figure with appropriate size
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Create color map based on latency values
    colors = plt.cm.viridis([(x - min(latencies)) / (max(latencies) - min(latencies)) 
                             if max(latencies) != min(latencies) else 0.5 
                             for x in latencies])
    
    # Plot bar graph
    bars = ax.bar(interaction_indices, latencies, color=colors, edgecolor='white', 
                  linewidth=1.5, alpha=0.8, label='End-to-End Latency')
    
    # Add horizontal line for mean
    mean_latency = sum(latencies) / len(latencies)
    ax.axhline(y=mean_latency, color='#F18F01', linestyle='--', linewidth=1.5, 
              label=f'Mean: {mean_latency:.2f} ms', alpha=0.7)
    
    # Customize the plot
    ax.set_xlabel('Interaction Index / Call Turn', fontsize=12, fontweight='bold')
    ax.set_ylabel('End-to-End Latency (ms)', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.3, linestyle='--', axis='y')
    ax.legend(loc='best', fontsize=10)
    
    # Rotate x-axis labels if there are many data points
    if len(interaction_indices) > 10:
        plt.xticks(rotation=45, ha='right')
    
    # Add caption below the graph
    fig.text(0.5, 0.02, caption, ha='center', fontsize=10, style='italic', wrap=True)
    
    # Adjust layout to make room for caption
    plt.tight_layout(rect=[0, 0.05, 1, 0.98])
    
    # Save the figure
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Bar graph saved to {output_file}")
    plt.close()

def main():
    parser = argparse.ArgumentParser(
        description='Generate latency distribution graphs'
    )
    parser.add_argument(
        '--type',
        choices=['line', 'bar', 'both'],
        default='line',
        help='Graph type: line (default), bar, or both'
    )
    parser.add_argument(
        '--input',
        type=str,
        help='Input file (CSV or JSON). Default: latency_data.json or latency_report.csv'
    )
    parser.add_argument(
        '--output',
        type=str,
        help='Output file path (default: latency_graph.png or latency_graph_line.png/bar.png)'
    )
    parser.add_argument(
        '--title',
        type=str,
        default='End-to-End Latency Distribution',
        help='Graph title'
    )
    parser.add_argument(
        '--caption',
        type=str,
        default='Figure 1. End-to-end latency observed across multiple automated call interactions.',
        help='Figure caption'
    )
    
    args = parser.parse_args()
    
    # Determine input file
    input_file = args.input
    if not input_file:
        # Try to find default files
        json_file = os.path.join(os.path.dirname(__file__), 'latency_data.json')
        csv_file = os.path.join(os.path.dirname(__file__), 'latency_report.csv')
        
        if os.path.exists(json_file):
            input_file = json_file
        elif os.path.exists(csv_file):
            input_file = csv_file
        else:
            print("Error: No input file specified and no default files found.")
            print("Please specify --input or ensure latency_data.json or latency_report.csv exists.")
            return 1
    
    if not os.path.exists(input_file):
        print(f"Error: Input file not found: {input_file}")
        return 1
    
    # Load data
    print(f"Loading data from {input_file}...")
    if input_file.endswith('.json'):
        data_points = load_data_from_json(input_file)
    elif input_file.endswith('.csv'):
        data_points = load_data_from_csv(input_file)
    else:
        print("Error: Input file must be .json or .csv")
        return 1
    
    if not data_points:
        print("No valid data points found in the input file.")
        return 1
    
    print(f"Loaded {len(data_points)} data points.")
    
    # Generate graphs
    if args.type in ['line', 'both']:
        output_file = args.output or 'latency_graph_line.png'
        if args.type == 'both':
            output_file = args.output or 'latency_graph_line.png'
            if args.output:
                # If output specified, create separate files
                base, ext = os.path.splitext(args.output)
                output_file = f"{base}_line{ext}"
        create_line_graph(data_points, output_file, args.title, args.caption)
    
    if args.type in ['bar', 'both']:
        output_file = args.output or 'latency_graph_bar.png'
        if args.type == 'both':
            output_file = args.output or 'latency_graph_bar.png'
            if args.output:
                # If output specified, create separate files
                base, ext = os.path.splitext(args.output)
                output_file = f"{base}_bar{ext}"
        create_bar_graph(data_points, output_file, args.title, args.caption)
    
    return 0

if __name__ == '__main__':
    sys.exit(main())

