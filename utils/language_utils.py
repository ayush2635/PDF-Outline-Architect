import re
import unicodedata
from pathlib import Path

class LanguageDetector:
    def __init__(self):
        self.nlp = None
        self._initialize_spacy()
        self.language_patterns = {
            "ja": re.compile(r'[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FAF]'),
            "zh": re.compile(r'[\u4E00-\u9FFF]'),
            "ko": re.compile(r'[\uAC00-\uD7AF\u1100-\u11FF\u3130-\u318F]'),
            "ar": re.compile(r'[\u0600-\u06FF\u0750-\u077F]'),
        }

    def _initialize_spacy(self):
        try:
            import spacy
            local_model_path = Path("models/en_core_web_sm")
            if local_model_path.exists():
                self.nlp = spacy.load(str(local_model_path))
            else:
                self.nlp = spacy.load("en_core_web_sm")
        except Exception:
            self.nlp = None

    def detect_language(self, text):
        if not text:
            return "en"
        sample = text[:1000]
        for lang_code, pattern in self.language_patterns.items():
            if pattern.search(sample):
                return lang_code
        return "en"

    def clean_ocr_artifacts(self, text):
        if not text:
            return text
        corrections = [
            (r"quest f+o+r+\s*Pr", "Request for Proposal"),
            (r"r Pr+proposal", "Proposal"), (r"foooor", "for"),
            (r"\bGoyernment\b", "Government"), (r"\bSeryice\b", "Service"),
            (r"\boposal\b", "proposal"), (r"Pr\s?oposal", "Proposal"),
            (r"\bEnyironmental\b", "Environmental"), (r"Managernent", "Management"),
            # Compact multi-spaced uppercase fragments
            (r"([A-Z])\s{1,3}([A-Z])", r"\1\2"),
        ]
        out = text
        for pat, rep in corrections:
            out = re.sub(pat, rep, out, flags=re.I)
        out = re.sub(r"\s{2,}", " ", out)
        return out

    def normalize_text(self, text):
        if not text:
            return ""
        text = self.clean_ocr_artifacts(text)
        text = unicodedata.normalize('NFKC', text)
        text = re.sub(r'\s+', ' ', text.strip())
        return text
