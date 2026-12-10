---
title: Customer Support Agent
emoji: 🎧
sdk: gradio
sdk_version: 6.0.0
app_file: app.py
short_description: RAG + tools + human escalation support agent
license: mit
---

# Customer Support Agent

An AI customer support agent that answers from a knowledge base (RAG), calls tools (order status, tickets, refund requests) and escalates to a human when it is unsure, the customer is angry, or the case is sensitive. Refunds are queued for human approval in the "Human agent queue" tab.

Built with Gradio, Groq (`openai/gpt-oss-20b`), ChromaDB and MiniLM embeddings. Builds on my earlier RAG project: [rag_pdf_chat](https://github.com/gogulvkn/rag_pdf_chat).

## Architecture

```
Customer -> triage (angry / sensitive / wants human) -> escalate
         -> agent loop -> search_kb | check_order_status | create_ticket | process_refund | escalate_to_human
process_refund -> validated -> queued -> human approves in the queue tab
```

## Escalation rules
1. A triage LLM call flags angry / sensitive / human-requested messages before the agent runs.
2. `search_kb` returns `confident=false` when the top cosine score is below `kb.MIN_SCORE`. The agent then opens a ticket for non-urgent product bugs and escalates everything else.
3. If the agent hits the step limit, it escalates.

## Run locally
```
pip install -r requirements.txt
set GROQ_API_KEY=your_key      # Windows cmd (use export on Mac/Linux)
python app.py
python eval/run_eval.py
```

## Evaluation
26 test conversations covering KB answers, order lookups, refunds, tickets and escalation (`eval/cases.json`).

| Run | Tool-call accuracy | Escalation precision | Escalation recall |
|---|---|---|---|
| Baseline | 25/26 | 0.88 | 1.00 |
| After fixes | _fill in_ | _fill in_ | _fill in_ |

### Failures and fixes
- **Refund requested for a cancelled order:** the agent called `process_refund` anyway. The tool's validation rejected it, so no refund was queued, but the prompt rule was too loose. Fixed by requiring `status == "delivered"` and `delivered_days_ago <= 30` in the prompt before calling the tool.
- **"Do you accept UPI?" escalated although the answer is in the KB:** a retrieval miss, because the top score fell below the confidence threshold. Fixed by lowering `MIN_SCORE` from 0.35 to 0.25, with an out-of-scope case ("Do you have a physical store in Paris?") guarding against over-answering.
- **App-crash bug escalated instead of ticketed:** two conflicting prompt rules. Fixed by splitting the low-confidence rule into bug (ticket) versus everything else (escalate).

## License
MIT
