# Latency Graph Generation

This script generates visualization graphs for latency distribution data.

## Installation

Make sure matplotlib is installed:
```bash
pip install matplotlib
```

Or install all requirements:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage (Line Graph - Default)

Generate a line graph from default data files:
```bash
python backend/generate_latency_graph.py
```

This will:
- Look for `latency_data.json` or `latency_report.csv` in the backend directory
- Create a line graph saved as `latency_graph_line.png`

### Specify Input File

```bash
python backend/generate_latency_graph.py --input latency_report.csv
```

### Generate Bar Graph

```bash
python backend/generate_latency_graph.py --type bar
```

### Generate Both Line and Bar Graphs

```bash
python backend/generate_latency_graph.py --type both
```

### Custom Output File

```bash
python backend/generate_latency_graph.py --output my_latency_graph.png
```

### Custom Title and Caption

```bash
python backend/generate_latency_graph.py --title "My Custom Title" --caption "My custom caption"
```

## Graph Features

- **X-axis**: Interaction Index / Call Turn (sequential turn numbers)
- **Y-axis**: End-to-End Latency (ms)
- **Mean line**: Horizontal dashed line showing average latency
- **Markers**: Data points are clearly marked
- **Grid**: Light grid for easier reading
- **Caption**: Figure caption at the bottom

## Output

The script generates high-resolution PNG images (300 DPI) suitable for:
- Reports
- Presentations
- Documentation
- Analysis

## Example Output Files

- `latency_graph_line.png` - Line graph (default)
- `latency_graph_bar.png` - Bar graph
- `latency_graph_line.png` and `latency_graph_bar.png` - Both (when using `--type both`)

