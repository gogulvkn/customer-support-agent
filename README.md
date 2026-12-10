# Customer Support Agent

RAG + tool calling + human-in-the-loop. Gradio UI, Groq LLM (`openai/gpt-oss-20b`), chromadb + MiniLM retrieval.

```
Customer -> triage (angry / sensitive / wants human) -> escalate
         -> agent loop -> search_kb | check_order_status | create_ticket | process_refund | escalate_to_human
process_refund -> validated -> queued -> human approves in the queue tab
```

## Run
```
pip install -r requirements.txt
set GROQ_API_KEY=...
python app.py
python eval/run_eval.py
```

## Escalation rules
1. Triage LLM flags angry / sensitive / human-requested messages before the agent runs.
2. `search_kb` returns `confident=false` when top cosine score < `kb.MIN_SCORE`; the agent must escalate.
3. Agent hits the step limit -> escalate.

## Eval results
(paste output of `eval/run_eval.py` here)
