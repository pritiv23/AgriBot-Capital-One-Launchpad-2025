"""Measure intent accuracy per language -- gives you real numbers for your resume/interview.
Add more labelled examples (aim for 10+ per intent) as you go.
Run:  python eval_intents.py
"""
from collections import defaultdict

from agent import AgriBot
from language import detect_language

TESTS = [
    ("Will it rain in Guntur tomorrow?", "rainfall_alert"),
    ("What is the temperature in Nashik this week?", "weather_forecast"),
    ("Should I irrigate my wheat today in Ludhiana?", "irrigation_advice"),
    ("Which crop should I grow in black soil this kharif?", "crop_recommendation"),
    ("When should I transplant paddy seedlings?", "sowing_time"),
    ("My cotton leaves have white flies, what to do?", "pest_disease"),
    ("How much urea for one acre of maize?", "fertilizer"),
    ("How do I get my soil tested?", "soil_health"),
    ("How should I store onions after harvest?", "harvest_storage"),
    ("Hello", "greeting"),
    ("कल दिल्ली में बारिश होगी क्या?", "rainfall_alert"),
    ("इंदौर मंडी में गेहूं का भाव क्या है?", "market_price"),
    ("पीएम किसान योजना के लिए आवेदन कैसे करें?", "govt_scheme"),
    ("రేపు గుంటూరులో వర్షం పడుతుందా?", "rainfall_alert"),
    ("వరి పంటకు ఏ ఎరువు వేయాలి?", "fertilizer"),
    ("టమాటా ధర ఎంత ఉంది?", "market_price"),
]

if __name__ == "__main__":
    bot = AgriBot()
    stats = defaultdict(lambda: [0, 0])
    for q, expected in TESTS:
        got = bot.classify(q)["intent"]
        lang = detect_language(q)
        stats[lang][1] += 1
        stats[lang][0] += got == expected
        print(f"{'OK ' if got == expected else 'XX '} [{lang}] {q}  -> {got} (expected {expected})")
    print()
    for lang, (ok, n) in stats.items():
        print(f"{lang}: {ok}/{n} = {ok / n:.0%}")
