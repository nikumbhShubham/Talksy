# backend/latency_tracker.py
"""
Latency tracking module for measuring STT, Processing, TTS, and End-to-End latencies.
"""
import time
import json
import statistics
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict
import os

class LatencyTracker:
    """
    Tracks latencies for voice calling system components.
    """
    
    def __init__(self, storage_file: Optional[str] = None):
        """
        Initialize the latency tracker.
        
        Args:
            storage_file: Optional path to JSON file for persistent storage
        """
        self.storage_file = storage_file or os.path.join(
            os.path.dirname(__file__), "latency_data.json"
        )
        self.measurements: List[Dict] = []
        self._load_data()
    
    def _load_data(self):
        """Load existing measurements from file if it exists."""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    data = json.load(f)
                    self.measurements = data.get('measurements', [])
            except Exception as e:
                print(f"Warning: Could not load latency data: {e}")
                self.measurements = []
    
    def _save_data(self):
        """Save measurements to file."""
        try:
            data = {
                'measurements': self.measurements,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.storage_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save latency data: {e}")
    
    def record_measurement(
        self,
        call_sid: str,
        turn_id: int,
        stt_latency_ms: Optional[float] = None,
        processing_latency_ms: Optional[float] = None,
        tts_latency_ms: Optional[float] = None,
        end_to_end_latency_ms: Optional[float] = None,
        metadata: Optional[Dict] = None
    ):
        """
        Record a latency measurement for a conversation turn.
        
        Args:
            call_sid: Twilio Call SID
            turn_id: Turn number in the conversation
            stt_latency_ms: STT latency in milliseconds
            processing_latency_ms: Processing latency in milliseconds
            tts_latency_ms: TTS latency in milliseconds
            end_to_end_latency_ms: End-to-end latency in milliseconds
            metadata: Optional additional metadata
        """
        measurement = {
            'timestamp': datetime.now().isoformat(),
            'call_sid': call_sid,
            'turn_id': turn_id,
            'stt_latency_ms': stt_latency_ms,
            'processing_latency_ms': processing_latency_ms,
            'tts_latency_ms': tts_latency_ms,
            'end_to_end_latency_ms': end_to_end_latency_ms,
            'metadata': metadata or {}
        }
        self.measurements.append(measurement)
        self._save_data()
    
    def get_statistics(self) -> Dict[str, Dict[str, float]]:
        """
        Calculate statistics for all latency components.
        
        Returns:
            Dictionary with statistics for each component
        """
        stats = {
            'stt': self._calculate_stats('stt_latency_ms'),
            'processing': self._calculate_stats('processing_latency_ms'),
            'tts': self._calculate_stats('tts_latency_ms'),
            'end_to_end': self._calculate_stats('end_to_end_latency_ms')
        }
        return stats
    
    def _calculate_stats(self, field: str) -> Dict[str, float]:
        """
        Calculate statistics for a specific latency field.
        
        Args:
            field: Field name in measurements (e.g., 'stt_latency_ms')
            
        Returns:
            Dictionary with mean, median, p95, std_dev
        """
        values = [
            m[field] for m in self.measurements
            if m.get(field) is not None
        ]
        
        if not values:
            return {
                'mean': 0.0,
                'median': 0.0,
                'p95': 0.0,
                'std_dev': 0.0,
                'count': 0
            }
        
        values.sort()
        count = len(values)
        
        mean = statistics.mean(values)
        median = statistics.median(values)
        std_dev = statistics.stdev(values) if count > 1 else 0.0
        
        # 95th percentile
        p95_index = int(count * 0.95)
        p95 = values[p95_index] if p95_index < count else values[-1]
        
        return {
            'mean': round(mean, 2),
            'median': round(median, 2),
            'p95': round(p95, 2),
            'std_dev': round(std_dev, 2),
            'count': count
        }
    
    def generate_report(self) -> str:
        """
        Generate a formatted report with latency statistics.
        
        Returns:
            Formatted report string
        """
        stats = self.get_statistics()
        
        report_lines = [
            "=" * 80,
            "LATENCY MEASUREMENT REPORT",
            "=" * 80,
            "",
            f"Total Measurements: {len(self.measurements)}",
            f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "-" * 80,
            "COMPONENT LATENCY STATISTICS",
            "-" * 80,
            "",
            f"{'Component':<20} {'Mean (ms)':<15} {'Median (ms)':<15} {'95th %ile (ms)':<18} {'Std Dev (ms)':<15} {'Count':<10}",
            "-" * 80
        ]
        
        components = [
            ('STT Latency', 'stt'),
            ('Processing Latency', 'processing'),
            ('TTS Latency', 'tts'),
            ('End-to-End Latency', 'end_to_end')
        ]
        
        for component_name, key in components:
            s = stats[key]
            report_lines.append(
                f"{component_name:<20} {s['mean']:<15.2f} {s['median']:<15.2f} {s['p95']:<18.2f} {s['std_dev']:<15.2f} {s['count']:<10}"
            )
        
        report_lines.extend([
            "",
            "=" * 80,
            ""
        ])
        
        return "\n".join(report_lines)
    
    def generate_table_markdown(self) -> str:
        """
        Generate a markdown table for the report.
        
        Returns:
            Markdown formatted table
        """
        stats = self.get_statistics()
        
        lines = [
            "## Latency Measurement Report",
            "",
            f"**Total Measurements:** {len(self.measurements)}",
            f"**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "| Component | Mean (ms) | Median (ms) | 95th Percentile (ms) | Std Dev (ms) | Count |",
            "|-----------|-----------|-------------|----------------------|--------------|-------|"
        ]
        
        components = [
            ('STT Latency', 'stt'),
            ('Processing Latency', 'processing'),
            ('TTS Latency', 'tts'),
            ('End-to-End Latency', 'end_to_end')
        ]
        
        for component_name, key in components:
            s = stats[key]
            lines.append(
                f"| {component_name} | {s['mean']:.2f} | {s['median']:.2f} | {s['p95']:.2f} | {s['std_dev']:.2f} | {s['count']} |"
            )
        
        return "\n".join(lines)
    
    def clear_data(self):
        """Clear all measurements."""
        self.measurements = []
        self._save_data()
    
    def export_csv(self, output_file: str):
        """
        Export measurements to CSV file.
        
        Args:
            output_file: Path to output CSV file
        """
        import csv
        
        if not self.measurements:
            print("No measurements to export.")
            return
        
        fieldnames = [
            'timestamp', 'call_sid', 'turn_id',
            'stt_latency_ms', 'processing_latency_ms', 'tts_latency_ms', 'end_to_end_latency_ms'
        ]
        
        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for m in self.measurements:
                row = {k: m.get(k, '') for k in fieldnames}
                writer.writerow(row)
        
        print(f"Exported {len(self.measurements)} measurements to {output_file}")


# Global instance
_tracker_instance: Optional[LatencyTracker] = None

def get_tracker() -> LatencyTracker:
    """Get or create the global latency tracker instance."""
    global _tracker_instance
    if _tracker_instance is None:
        _tracker_instance = LatencyTracker()
    return _tracker_instance

