# Latency Measurement System

This system measures and reports latencies for the voice calling application across four key components:

1. **STT Latency** - Time from when speech input is gathered until text is received
2. **Processing Latency** - Time for the agent to process the input and generate a response
3. **TTS Latency** - Estimated time for text-to-speech conversion
4. **End-to-End Latency** - Total time from user input to response completion

## Components

### 1. `latency_tracker.py`
Core module that:
- Tracks latency measurements for each conversation turn
- Calculates statistics (mean, median, 95th percentile, standard deviation)
- Stores data persistently in JSON format
- Generates reports in multiple formats

### 2. `app.py` (Modified)
Integrated latency tracking that:
- Measures STT latency by tracking Gather initiation and SpeechResult receipt
- Measures processing latency during agent response generation
- Estimates TTS latency based on response length
- Calculates end-to-end latency for each turn

### 3. `generate_latency_report.py`
Script to generate latency reports from collected data.

## Usage

### Automatic Tracking
Latency tracking is automatically enabled when the application runs. Each conversation turn is measured and stored.

### Generating Reports

#### Text Report (Default)
```bash
python backend/generate_latency_report.py
```

#### Markdown Report
```bash
python backend/generate_latency_report.py --format markdown
```

#### CSV Export
```bash
python backend/generate_latency_report.py --format csv
```

#### All Formats
```bash
python backend/generate_latency_report.py --format all --output report
```
This generates:
- `report.txt` - Text format
- `report.md` - Markdown format
- `latency_report.csv` - CSV format

#### Custom Data File
```bash
python backend/generate_latency_report.py --data-file custom_data.json
```

#### Clear Data After Report
```bash
python backend/generate_latency_report.py --clear
```

## Report Format

The report includes a table with the following metrics for each component:

| Component | Mean (ms) | Median (ms) | 95th Percentile (ms) | Std Dev (ms) | Count |
|-----------|-----------|-------------|----------------------|--------------|-------|
| STT Latency | ... | ... | ... | ... | ... |
| Processing Latency | ... | ... | ... | ... | ... |
| TTS Latency | ... | ... | ... | ... | ... |
| End-to-End Latency | ... | ... | ... | ... | ... |

## Data Storage

Latency measurements are stored in `backend/latency_data.json` by default. The file structure:

```json
{
  "measurements": [
    {
      "timestamp": "2025-01-20T10:30:00",
      "call_sid": "CA123...",
      "turn_id": 1,
      "stt_latency_ms": 250.5,
      "processing_latency_ms": 1200.3,
      "tts_latency_ms": 800.0,
      "end_to_end_latency_ms": 2250.8,
      "metadata": {
        "user_input_length": 45,
        "response_length": 120
      }
    }
  ],
  "last_updated": "2025-01-20T10:30:00"
}
```

## Understanding the Metrics

### Mean Latency
Average latency across all measurements. Useful for understanding typical performance.

### Median Latency
Middle value when all measurements are sorted. Less affected by outliers than mean.

### 95th Percentile Latency
95% of requests complete within this time. Important for understanding worst-case performance.

### Standard Deviation
Measure of variability. Higher values indicate inconsistent performance.

## Example Output

```
================================================================================
LATENCY MEASUREMENT REPORT
================================================================================

Total Measurements: 150
Report Generated: 2025-01-20 14:30:00

--------------------------------------------------------------------------------
COMPONENT LATENCY STATISTICS
--------------------------------------------------------------------------------

Component            Mean (ms)       Median (ms)     95th %ile (ms)    Std Dev (ms)    Count    
--------------------------------------------------------------------------------
STT Latency          245.50          230.00          450.00            85.30           150      
Processing Latency   1250.75         1180.00         2100.00          350.20          150      
TTS Latency          850.00          800.00          1200.00           150.50          150      
End-to-End Latency   2346.25         2210.00         3750.00           450.80          150      

================================================================================
```

## Notes

- **STT Latency**: Measured from Gather initiation to SpeechResult receipt
- **Processing Latency**: Actual time for agent processing (LLM + RAG + tools)
- **TTS Latency**: Estimated based on response length (average speaking rate: 150 WPM)
- **End-to-End Latency**: Total time from receiving user input to completing response generation

## Integration

The latency tracking is automatically integrated into the voice calling flow. No additional configuration is required. Simply run your application and make calls - measurements will be collected automatically.

## Troubleshooting

### No measurements found
- Ensure the application has processed at least one conversation turn
- Check that `latency_data.json` exists and contains data
- Verify the application is running with the modified `app.py`

### Inaccurate TTS latency
- TTS latency is estimated based on response length
- For more accurate measurements, consider using Twilio status callbacks
- The estimation assumes average speaking rate of 150 words per minute

