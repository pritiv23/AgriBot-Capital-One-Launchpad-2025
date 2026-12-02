# AgriBot — Agentic AI for personalized agriculture advice

Multilingual (English / Hindi / Telugu) assistant that answers farmer questions using
live weather (Open-Meteo), mandi prices (data.gov.in / Agmarknet), and a FAISS
knowledge base, orchestrated by a Groq-hosted LLM with tool calling.

## Architecture
```
User query
  └─ language.py      detect en / hi / te (Unicode script)
  └─ agent.classify   fast LLM, JSON mode → intent (13) + entities (location, crop, state)
  └─ intents.py       intent → workflow (allowed tools + knowledge category)
  └─ agent loop       LLM calls tools until it can answer (max 4 steps)
        ├─ tools/weather.py   Open-Meteo geocoding + forecast + rule-based advisories
        ├─ tools/prices.py    data.gov.in mandi prices
        └─ retriever.py       FAISS search over 1,000+ docs (multilingual embeddings)
  └─ answer in the user's language
```

## Setup
```bash
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # add GROQ_API_KEY and DATA_GOV_API_KEY
```

## Build the knowledge base
1. Put articles in `data/raw/<category>/*.txt` (first line = title). Samples included.
2. (Recommended) Download a Kisan Call Centre (KCC) dataset CSV from data.gov.in
   and save it as `data/raw/kcc.csv` — this gives you thousands of real farmer Q&As.
3. Build:
```bash
python build_corpus.py     # -> data/docs.jsonl
python ingest.py           # -> index/agri.faiss + index/meta.json
```

## Run
```bash
python tools/weather.py    # test weather API alone
python tools/prices.py     # test price API alone
python agent.py            # CLI chat
streamlit run app.py       # web UI
python eval_intents.py     # intent accuracy per language
```
