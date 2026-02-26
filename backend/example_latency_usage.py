# backend/example_latency_usage.py
"""
Example script demonstrating how to use the latency measurement system.
This script shows how to programmatically access latency data and generate reports.
"""
from latency_tracker import LatencyTracker, get_tracker

def example_usage():
    """Example of using the latency tracker."""
    
    # Get the global tracker instance
    tracker = get_tracker()
    
    # Example: Record a measurement manually (normally done automatically by app.py)
    tracker.record_measurement(
        call_sid="CA1234567890abcdef",
        turn_id=1,
        stt_latency_ms=250.5,
        processing_latency_ms=1200.3,
        tts_latency_ms=800.0,
        end_to_end_latency_ms=2250.8,
        metadata={"test": True}
    )
    
    # Get statistics
    stats = tracker.get_statistics()
    print("Current Statistics:")
    print(f"STT - Mean: {stats['stt']['mean']}ms, Median: {stats['stt']['median']}ms")
    print(f"Processing - Mean: {stats['processing']['mean']}ms, Median: {stats['processing']['median']}ms")
    print(f"TTS - Mean: {stats['tts']['mean']}ms, Median: {stats['tts']['median']}ms")
    print(f"E2E - Mean: {stats['end_to_end']['mean']}ms, Median: {stats['end_to_end']['median']}ms")
    
    # Generate and print report
    print("\n" + "="*80)
    print("Generated Report:")
    print("="*80)
    print(tracker.generate_report())
    
    # Generate markdown table
    print("\n" + "="*80)
    print("Markdown Table:")
    print("="*80)
    print(tracker.generate_table_markdown())
    
    # Export to CSV
    tracker.export_csv("example_latency_export.csv")
    print("\nExported to CSV: example_latency_export.csv")

if __name__ == "__main__":
    example_usage()

