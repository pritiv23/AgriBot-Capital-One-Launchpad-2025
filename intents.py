"""Intent catalogue + the modular workflow each intent maps to.

Each workflow says which tools the agent may call and which knowledge-base
category to search. Adding a new capability = add an intent + a workflow row.
"""

INTENTS = {
    "weather_forecast":   "Weather, temperature, forecast for a place",
    "rainfall_alert":     "Will it rain, rainfall amount, storm or flood risk",
    "irrigation_advice":  "When/how much to irrigate given weather",
    "crop_recommendation":"Which crop to grow for season/soil/region",
    "sowing_time":        "Best time / method to sow or transplant a crop",
    "pest_disease":       "Pests, insects, diseases, symptoms on crops",
    "fertilizer":         "Fertilizer, manure, nutrient dose",
    "soil_health":        "Soil type, pH, soil testing, soil health card",
    "market_price":       "Mandi / market price of a commodity",
    "govt_scheme":        "Government schemes, subsidies, insurance, loans, eligibility",
    "harvest_storage":    "Harvesting, post-harvest handling, storage",
    "greeting":           "Hello, thanks, small talk",
    "general_agri":       "Any other farming question",
}

# tools: names from tools/registry.py ; rag_category: filter for knowledge search (None = all)
WORKFLOWS = {
    "weather_forecast":   {"tools": ["get_weather"], "rag_category": None},
    "rainfall_alert":     {"tools": ["get_weather"], "rag_category": None},
    "irrigation_advice":  {"tools": ["get_weather", "search_knowledge"], "rag_category": "crops"},
    "crop_recommendation":{"tools": ["get_weather", "search_knowledge"], "rag_category": "crops"},
    "sowing_time":        {"tools": ["get_weather", "search_knowledge"], "rag_category": "crops"},
    "pest_disease":       {"tools": ["search_knowledge", "get_weather"], "rag_category": "crops"},
    "fertilizer":         {"tools": ["search_knowledge"], "rag_category": "crops"},
    "soil_health":        {"tools": ["search_knowledge"], "rag_category": None},
    "market_price":       {"tools": ["get_mandi_price"], "rag_category": None},
    "govt_scheme":        {"tools": ["search_knowledge"], "rag_category": "schemes"},
    "harvest_storage":    {"tools": ["search_knowledge", "get_weather"], "rag_category": "crops"},
    "greeting":           {"tools": [], "rag_category": None},
    "general_agri":       {"tools": ["search_knowledge", "get_weather", "get_mandi_price"], "rag_category": None},
}

assert set(INTENTS) == set(WORKFLOWS)
