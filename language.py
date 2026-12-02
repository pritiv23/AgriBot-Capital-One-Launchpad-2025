"""Language detection by Unicode script.

Script detection is more reliable than statistical detectors for short farmer
queries ("బియ్యం ధర?"). Limitation: romanized Hindi ("mausam kaisa hai") is
detected as English -- the LLM still usually replies sensibly.
"""
from config import SUPPORTED_LANGS

SCRIPT_RANGES = {
    "hi": ("ऀ", "ॿ"),  # Devanagari
    "te": ("ఀ", "౿"),  # Telugu
}


def detect_language(text: str) -> str:
    counts = {lang: 0 for lang in SCRIPT_RANGES}
    for ch in text:
        for lang, (lo, hi) in SCRIPT_RANGES.items():
            if lo <= ch <= hi:
                counts[lang] += 1
    best = max(counts, key=counts.get)
    return best if counts[best] > 0 else "en"


def language_name(code: str) -> str:
    return SUPPORTED_LANGS.get(code, "English")
