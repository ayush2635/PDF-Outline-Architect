import re
from utils.language_utils import LanguageDetector
from config.language_patterns import LANGUAGE_PATTERNS

class HeadingDetector:
    def __init__(self):
        self.language_detector = LanguageDetector()
        self.min_font_threshold = 1.1
        self.max_heading_length = 250

    def detect_headings(self, text_blocks, time_limit=10):
        if not text_blocks: return []
        
        lang = self.language_detector.detect_language(" ".join(b["text"] for b in text_blocks[:20]))
        config = LANGUAGE_PATTERNS.get(lang, LANGUAGE_PATTERNS["en"])
        font_stats = self._calculate_font_stats(text_blocks)
        
        candidates = []
        for block in text_blocks:
            text = block["text"]
            if len(text) < 2 or len(text) > self.max_heading_length: continue
            
            confidence = self._calculate_heading_confidence(block, text, font_stats, config["patterns"])
            if confidence >= config["confidence_threshold"]:
                candidates.append({**block, "confidence": confidence})
        
        # Apply the final semantic "Quality Gate"
        high_quality_headings = self._semantic_quality_gate(candidates)
        return sorted(high_quality_headings, key=lambda x: x.get('confidence', 0), reverse=True)

    def _calculate_font_stats(self, blocks):
        sizes = [b["font_size"] for b in blocks if b["font_size"] > 0]
        if not sizes: return {"median": 12, "p75": 14}
        sizes.sort()
        n = len(sizes)
        return {"median": sizes[n // 2], "p75": sizes[int(n * 0.75)]}

    def _calculate_heading_confidence(self, block, text, font_stats, patterns):
        confidence = 0.0
        # Font size is a strong signal
        if block["font_size"] >= font_stats["p75"] * 1.1: confidence += 0.45
        elif block["font_size"] > font_stats["median"] * self.min_font_threshold: confidence += 0.3
        
        # Formatting adds to confidence
        if block["font_flags"] & 16: confidence += 0.15 # Bold
        if text.isupper() and len(text.split()) > 1: confidence += 0.25
        if text.rstrip().endswith(":"): confidence += 0.2
        
        # Patterns are a very strong signal
        if re.match(r'^\d+[\.\)]\s*\S+', text): confidence += 0.35
        for pat in patterns:
            if re.search(pat, text, re.IGNORECASE):
                confidence += 0.45; break
        
        # Shorter text is more likely to be a heading
        if len(text) < 120: confidence += 0.1
        
        return min(1.0, confidence)

    def _semantic_quality_gate(self, candidates):
        """A final, strict filter to ensure only true headings pass."""
        passed = []
        for cand in candidates:
            if self._is_true_heading(cand["text"]):
                passed.append(cand)
        return passed

    def _is_true_heading(self, text):
        """A strict function to validate if a string is a true heading."""
        # Rule 1: Must not be a long sentence.
        if len(text.split()) > 18:
            return False
        # Rule 2: Sentences ending in a period are usually not headings.
        if len(text.split()) > 8 and text.endswith('.'):
            return False
        # Rule 3: Filter out copyright notices and metadata.
        if re.search(r'(copyright|©|all\s+rights\s+reserved|version\s+\d+\.\d+|author|working\s+group)', text, re.I):
            return False
        # Rule 4: Must have meaningful content.
        if len(text) < 3 and not text.isdigit():
            return False
        # Rule 5: Should generally not be all lowercase.
        if text.islower() and len(text.split()) > 3:
            return False
            
        return True
