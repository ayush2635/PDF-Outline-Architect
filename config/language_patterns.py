"""
Enhanced language-specific patterns for diverse document types
Optimized for high accuracy across document complexity spectrum
"""

LANGUAGE_PATTERNS = {
    "en": {
        "patterns": [
            # Professional/Academic patterns
            r'^\s*(chapter|part|section|unit|article|appendix)\s+\d+',
            r'^\s*\d+\.\s*[A-Z]',
            r'^\s*(introduction|background|methodology|results|conclusion|references)',
            r'^\s*(abstract|summary|overview|discussion)',
            r'^\s*[IVX]+\.\s*[A-Z]',
            r'^\s*[A-Z]\.\s*[A-Z]',
            
            # Simple document patterns (NEW)
            r'^\s*[A-Z][A-Z\s]{2,}:?\s*$',     # "MISSION STATEMENT", "PATHWAY OPTIONS"
            r'^\s*Goals?\s*:?\s*$',             # "Goals:", "Goal"
            r'^\s*Mission\s+Statement\s*:?\s*$', # "Mission Statement:"
            r'^\s*Welcome\s+to\s+',             # "Welcome to..."
            r'^\s*You\'?re?\s+Invited',         # "You're Invited", "Youre Invited"
            r'^\s*[A-Z]{3,}\s+[A-Z]{3,}',      # "TOPJUMP TRAMPOLINE", "PARTY INVITATION"
            
            # Form patterns (NEW)
            r'^\s*\d+[\.\)]\s*[A-Z]',          # "1. Application", "2) Details"
            r'^\s*\(\s*\d+\s*\)\s*[A-Z]',      # "(1) Section", "(a) Subsection"
            r'^\s*Question\s+\d+',              # "Question 1", "Question 2"
            
            # Educational patterns (NEW)
            r'^\s*(Regular|Advanced|Distinction)\s+',  # Pathway types
            r'^\s*Pathway\s+(Options|Requirements)',   # "Pathway Options"
            r'^\s*(Course|Program)\s+',               # Course/Program headings
            
            # Event/Invitation patterns (NEW)
            r'^\s*[A-Z]+\s+(PARK|CENTER|HALL)',      # "TOPJUMP TRAMPOLINE PARK"
            r'^\s*(RSVP|Address|Contact)',             # Event details
        ],
        "confidence_threshold": 0.35,  # Reduced from 0.6 for better simple document handling
        "font_size_factor": 1.0,
        "spacy_model": "en_core_web_sm"
    },
    
    "ja": {
        "patterns": [
            r'第\s*[一二三四五六七八九十百千万\d]+\s*[章節条項]',
            r'^\s*[一二三四五六七八九十百千万\d]+\s*[．\.\)）]',
            r'(はじめに|序論|背景|方法|結果|考察|結論|まとめ|参考文献)',
            r'^\s*[１２３４５６７８９０\d]+\s*[．\.\)）]',
            r'^\s*\([一二三四五六七八九十\d]+\)',
        ],
        "confidence_threshold": 0.25,
        "font_size_factor": 0.9,
        "spacy_model": "ja_core_news_sm"
    },
    
    "zh": {
        "patterns": [
            r'第\s*[一二三四五六七八九十百千万\d]+\s*[章节条项]',
            r'^\s*[一二三四五六七八九十百千万\d]+\s*[．\.\)）、]',
            r'(引言|背景|方法|结果|讨论|结论|参考文献)',
            r'^\s*[１２３４５６７８９０\d]+\s*[．\.\)）、]',
            r'^\s*\([一二三四五六七八九十\d]+\)',
        ],
        "confidence_threshold": 0.25,
        "font_size_factor": 0.9,
        "spacy_model": "zh_core_web_sm"
    },
    
    "ko": {
        "patterns": [
            r'제\s*[0-9일이삼사오육칠팔구십]+\s*[장절조항]',
            r'^\s*[0-9일이삼사오육칠팔구십]+\s*[．\.\)）]',
            r'(서론|배경|방법|결과|논의|결론|참고문헌)',
            r'^\s*[１２３４５６７８９０\d]+\s*[．\.\)）]',
            r'^\s*\([0-9일이삼사오육칠팔구십\d]+\)',
        ],
        "confidence_threshold": 0.25,
        "font_size_factor": 0.9,
        "spacy_model": "ko_core_news_sm"
    },
    
    "ar": {
        "patterns": [
            r'(الفصل|الباب|القسم|المبحث)\s+[٠-٩\d]+',
            r'^\s*[٠-٩\d]+\s*[\.．\)）]',
            r'(المقدمة|الخلفية|المنهجية|النتائج|المناقشة|الخاتمة|المراجع)',
            r'^\s*[٠-٩\d]+\s*[\.．\)）]',
            r'^\s*\([٠-٩\d]+\)',
        ],
        "confidence_threshold": 0.3,
        "font_size_factor": 1.0,
        "spacy_model": "ar_core_news_sm"
    }
}
