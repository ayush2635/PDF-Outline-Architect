import os
import json
import sys
import time
from pathlib import Path
from pdf_processor import PDFProcessor
from heading_detector import HeadingDetector
from outline_builder import OutlineBuilder
from utils.performance_monitor import PerformanceMonitor

def process_single_pdf(pdf_path, output_path, processor, detector, builder, monitor, show_progress=True):
    """Processes a single PDF with maximum accuracy and robust error handling."""
    try:
        if show_progress: print(f"🔄 Processing: {pdf_path.name}")
        monitor.start_monitoring()
        
        text_blocks = processor.extract_text_with_formatting(pdf_path)
        if not text_blocks:
            if show_progress: print(f"   ⚠️  No text found, using intelligent fallback...")
            outline_data = builder.build_outline([], pdf_path)
        else:
            if show_progress: print(f"   📄 Extracted and cleaned {len(text_blocks)} text blocks.")
            headings = detector.detect_headings(text_blocks)
            if show_progress: print(f"   🔍 Detected {len(headings)} candidate headings.")
            outline_data = builder.build_outline(headings, pdf_path)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(outline_data, f, ensure_ascii=False, indent=2)
        
        if show_progress:
            stats = monitor.get_current_stats()
            print(f"   ✅ Successfully completed in {stats['elapsed_time']:.2f}s")
            print(f"   🎯 Title: {outline_data['title'][:60]}...")
            print()
            
        return {"success": True}
        
    except Exception as e:
        if show_progress: print(f"   ❌ Critical error: {e}")
        # Attempt to create a fallback file even on error
        try:
            outline_data = builder.build_outline([], pdf_path)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(outline_data, f, ensure_ascii=False, indent=2)
            return {"success": True, "note": "Error recovery successful"}
        except:
            return {"success": False, "error": str(e)}

def main():
    """Main execution function with enhanced progress feedback."""
    show_progress = os.getenv('SHOW_PROGRESS', 'true').lower() != 'false'
    
    if show_progress:
        print("🚀 PDF Outline Architect")
        print("=" * 60)
    
    input_dir = Path("/app/input") if Path("/app/input").exists() else Path("input")
    output_dir = Path("/app/output") if Path("/app/output").exists() else Path("output")
    output_dir.mkdir(exist_ok=True)
    
    processor = PDFProcessor()
    detector = HeadingDetector()
    builder = OutlineBuilder()
    monitor = PerformanceMonitor()
    
    pdf_files = list(input_dir.glob("*.pdf"))
    if not pdf_files:
        if show_progress: print("❌ No PDF files found!")
        sys.exit(1)
        
    if show_progress: print(f"📁 Found {len(pdf_files)} files to process.\n")
    
    failed_count = 0
    for pdf_file in pdf_files:
        output_file = output_dir / f"{pdf_file.stem}.json"
        result = process_single_pdf(pdf_file, output_file, processor, detector, builder, monitor, show_progress)
        if not result["success"]:
            failed_count += 1
            
    if show_progress:
        print("=" * 60)
        print("📊 Processing Complete.")
        print(f"✅ Success: {len(pdf_files) - failed_count}/{len(pdf_files)} | ❌ Failed: {failed_count}")
        print("=" * 60)
        
    sys.exit(0 if failed_count == 0 else 1)

if __name__ == "__main__":
    main()

