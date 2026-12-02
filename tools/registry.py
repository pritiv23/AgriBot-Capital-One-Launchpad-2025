"""Tool schemas (what the LLM sees) + dispatcher (what actually runs)."""
from tools.prices import get_mandi_price
from tools.weather import get_weather

TOOL_SCHEMAS = {
    "get_weather": {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get daily weather forecast (temperature, rain, wind) and farm advisories for an Indian location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "Village/town/district name in English, e.g. 'Guntur'"},
                    "days": {"type": "integer", "description": "Number of days, 1-7", "default": 3},
                },
                "required": ["location"],
            },
        },
    },
    "get_mandi_price": {
        "type": "function",
        "function": {
            "name": "get_mandi_price",
            "description": "Get today's mandi (market) prices in Rs/quintal for a commodity from Agmarknet.",
            "parameters": {
                "type": "object",
                "properties": {
                    "commodity": {"type": "string", "description": "Commodity name in English, e.g. 'Tomato', 'Wheat', 'Paddy(Dhan)(Common)'"},
                    "state": {"type": "string", "description": "Indian state in English, optional"},
                    "district": {"type": "string", "description": "District in English, optional"},
                },
                "required": ["commodity"],
            },
        },
    },
    "search_knowledge": {
        "type": "function",
        "function": {
            "name": "search_knowledge",
            "description": "Search the agriculture knowledge base (crop guides, pest control, fertilizer, government schemes).",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "Search query"}},
                "required": ["query"],
            },
        },
    },
}


def run_tool(name: str, args: dict, retriever, rag_category: str | None):
    try:
        if name == "get_weather":
            return get_weather(**args)
        if name == "get_mandi_price":
            return get_mandi_price(**args)
        if name == "search_knowledge":
            hits = retriever.search(args["query"], category=rag_category)
            if not hits and rag_category:  # fall back to whole corpus
                hits = retriever.search(args["query"])
            return [{"title": h["title"], "text": h["text"], "source": h["source"]} for h in hits]
        return {"error": f"Unknown tool {name}"}
    except Exception as e:  # never crash the chat because one API failed
        return {"error": f"{name} failed: {e}"}
