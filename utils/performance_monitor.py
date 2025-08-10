"""
Lightweight performance monitoring for processing time and resource usage.
"""

import time
import gc
from pathlib import Path

class PerformanceMonitor:
    def __init__(self):
        self.start_time = None
        self.psutil_available = self._check_psutil()
        self.process = None
        
        if self.psutil_available:
            try:
                import psutil
                self.process = psutil.Process()
            except Exception:
                self.psutil_available = False
    
    def _check_psutil(self):
        """Check if psutil is available"""
        try:
            import psutil
            return True
        except ImportError:
            return False
    
    def start_monitoring(self):
        """Start performance monitoring"""
        self.start_time = time.time()
        
        # Force garbage collection for clean start
        gc.collect()
    
    def get_current_stats(self):
        """Get current performance statistics"""
        stats = {
            "elapsed_time": 0,
            "memory_mb": 0,
            "cpu_percent": 0
        }
        
        if self.start_time:
            stats["elapsed_time"] = time.time() - self.start_time
        
        if self.psutil_available and self.process:
            try:
                # Get memory usage in MB
                memory_info = self.process.memory_info()
                stats["memory_mb"] = memory_info.rss / (1024 * 1024)
                
                # Get CPU usage percentage
                stats["cpu_percent"] = self.process.cpu_percent()
                
            except Exception:
                pass
        
        return stats
    
    def check_constraints(self, max_time_seconds=10, max_memory_mb=500):
        """Check if processing stays within provided time/memory limits."""
        stats = self.get_current_stats()
        
        constraints_met = {
            "time_ok": stats["elapsed_time"] <= max_time_seconds,
            "memory_ok": stats["memory_mb"] <= max_memory_mb,
            "overall_ok": True
        }
        
        constraints_met["overall_ok"] = (
            constraints_met["time_ok"] and constraints_met["memory_ok"]
        )
        
        return constraints_met, stats
    
    def cleanup(self):
        """Clean up monitoring resources"""
        # Force garbage collection
        gc.collect()
        
        self.start_time = None
