"""AgriBot agent: language detection -> intent routing -> tool-calling loop -> answer.

Pipeline for each query:
  1. detect_language()           en / hi / te
  2. classify()                  fast LLM in JSON mode -> intent + entities
  3. WORKFLOWS[intent]           decides which tools are allowed
  4. agent loop                  LLM calls tools (weather / prices / FAISS) until it can answer
  5. answer in the user's language
"""
import json

from groq import Groq

from config import GROQ_API_KEY, GROQ_FAST_MODEL, GROQ_MODEL
from intents import INTENTS, WORKFLOWS
from language import detect_language, language_name
from retriever import Retriever
from tools.registry import TOOL_SCHEMAS, run_tool

MAX_STEPS = 4

CLASSIFY_PROMPT = """You classify farmer queries (English, Hindi or Telugu) for an agriculture assistant.
Intents:
{intents}

Return ONLY JSON: {{"intent": "<one intent name>", "location": <string or null>, "crop": <string or null>, "state": <string or null>}}
Write location/crop/state in English (transliterate if needed)."""

SYSTEM_PROMPT = """You are AgriBot, a friendly expert agriculture advisor for Indian farmers.
- Detected intent: {intent}. Extracted info: {entities}.
- Use the tools to fetch real data. Never invent weather numbers or prices.
- Base farming advice on search_knowledge results when available; if the knowledge base has nothing relevant, say so and give cautious general advice.
- Give practical, step-by-step advice in simple words. Keep it under 150 words unless asked for more.
- For chemicals, add: "follow the label dose and consult your local KVK/agri officer".
- ALWAYS reply in {language}, even though tool results are in English."""


class AgriBot:
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.retriever = Retriever()

    def classify(self, query: str) -> dict:
        intents = "\n".join(f"- {k}: {v}" for k, v in INTENTS.items())
        resp = self.client.chat.completions.create(
            model=GROQ_FAST_MODEL,
            messages=[{"role": "system", "content": CLASSIFY_PROMPT.format(intents=intents)},
                      {"role": "user", "content": query}],
            response_format={"type": "json_object"},
            temperature=0,
        )
        try:
            data = json.loads(resp.choices[0].message.content)
        except json.JSONDecodeError:
            data = {}
        if data.get("intent") not in INTENTS:
            data["intent"] = "general_agri"
        return data

    def answer(self, query: str, history: list[dict] | None = None) -> dict:
        lang = detect_language(query)
        info = self.classify(query)
        intent = info["intent"]
        wf = WORKFLOWS[intent]
        tools = [TOOL_SCHEMAS[t] for t in wf["tools"]]
        entities = {k: v for k, v in info.items() if k != "intent" and v}

        messages = [{"role": "system", "content": SYSTEM_PROMPT.format(
            intent=intent, entities=json.dumps(entities), language=language_name(lang))}]
        messages += (history or [])[-6:]  # short memory
        messages.append({"role": "user", "content": query})

        trace = []
        for _ in range(MAX_STEPS):
            kwargs = {"model": GROQ_MODEL, "messages": messages, "temperature": 0.3}
            if tools:
                kwargs.update(tools=tools, tool_choice="auto")
            msg = self.client.chat.completions.create(**kwargs).choices[0].message

            if not msg.tool_calls:
                return {"answer": msg.content, "lang": lang, "intent": intent,
                        "entities": entities, "trace": trace}

            messages.append({"role": "assistant", "content": msg.content or "",
                             "tool_calls": [{"id": tc.id, "type": "function",
                                             "function": {"name": tc.function.name,
                                                          "arguments": tc.function.arguments}}
                                            for tc in msg.tool_calls]})
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments or "{}")
                result = run_tool(tc.function.name, args, self.retriever, wf["rag_category"])
                trace.append({"tool": tc.function.name, "args": args})
                messages.append({"role": "tool", "tool_call_id": tc.id,
                                 "content": json.dumps(result, ensure_ascii=False)[:6000]})

        return {"answer": "Sorry, I could not complete that request. Please try rephrasing.",
                "lang": lang, "intent": intent, "entities": entities, "trace": trace}


if __name__ == "__main__":  # quick CLI
    bot = AgriBot()
    while True:
        q = input("\nYou: ").strip()
        if q.lower() in {"exit", "quit"}:
            break
        r = bot.answer(q)
        print(f"[{r['lang']} | {r['intent']} | tools: {[t['tool'] for t in r['trace']]}]")
        print("AgriBot:", r["answer"])
