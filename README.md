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

An AI customer support agent that answers from a knowledge base (RAG), calls tools (order status, tickets, refund requests) and escalates to a human when it is unsure, the customer is angry, or the case is sensitive. Refunds are never automatic: they are validated, then queued for human approval in the **Human agent queue** tab.

**Live demo:** https://huggingface.co/spaces/gogulvkn/customer-support-agent

Builds on my earlier RAG project: [rag_pdf_chat](https://github.com/gogulvkn/rag_pdf_chat).

## Features
- **RAG knowledge base:** FAQ, returns, shipping, warranty and account docs, indexed in ChromaDB with MiniLM embeddings. Each answer comes with a confidence flag.
- **Tool calling:** `search_kb`, `check_order_status`, `create_ticket`, `process_refund`, `escalate_to_human`.
- **Human-in-the-loop refunds:** `process_refund` checks the order (delivered, within 30 days) and queues a request. A human approves or rejects it in the queue tab.
- **Smart escalation:** angry, sensitive (legal, fraud, safety, hacked account) or human-requested messages go straight to a human, with a 3-line summary.
- **Fallbacks:** step limit, malformed tool calls and low-confidence retrieval all end in a handoff instead of a guess.

## Architecture

```
Customer message
   │
   ▼
Triage (LLM): angry? sensitive? wants human? ──yes──► escalate_to_human (with summary)
   │ no
   ▼
Agent loop (LLM + tool calling, max 6 steps)
   ├─ search_kb(query)           → ChromaDB (confident = top score ≥ MIN_SCORE)
   ├─ check_order_status(id)     → orders store
   ├─ create_ticket(issue)       → tickets queue
   ├─ process_refund(id)         → validated → pending approval → human approves
   └─ escalate_to_human(summary) → handoff queue
```

## Tech stack
Python, Gradio, Groq (`openai/gpt-oss-20b`), ChromaDB, sentence-transformers (`all-MiniLM-L6-v2`).

## Project structure
```
app.py            Gradio UI (customer chat + human agent queue)
agent.py          triage, agent loop, escalation, fallbacks
tools.py          tool functions and JSON schemas
kb.py             chunking, embeddings, retrieval, MIN_SCORE
store.py          in-memory orders, tickets, refunds, escalations
data/kb/*.md      knowledge base documents
data/orders.json  sample orders
eval/             test cases and eval runner
```

## Run locally
```
pip install -r requirements.txt
set GROQ_API_KEY=your_key        # Windows cmd (use export on Mac/Linux)
python app.py
```

Run the evaluation:
```
python eval/run_eval.py
```

## Escalation rules
1. A triage LLM call flags angry, sensitive or human-requested messages before the agent runs.
2. App or product problems with no KB answer open a ticket. Anything else with `confident=false` is escalated.
3. A malformed tool call is retried once, then escalated.
4. If the agent hits the step limit, it escalates.

## Evaluation
30 test conversations covering KB answers, order lookups, refunds, cancellations, tickets and escalation (`eval/cases.json`).

| Run | Tool-call accuracy | Escalation precision | Escalation recall |
|---|---|---|---|
| Baseline (26 cases) | 25/26 | 0.88 | 1.00 |
| After fixes (30 cases) | 30/30 | 1.00 | 1.00 |

The test cases are self-written and were used while tuning the prompts, so treat them as regression tests, not a held-out benchmark.

### Failures and fixes
| Problem | Cause | Fix |
|---|---|---|
| Agent tried to refund a cancelled order | Prompt rule too loose (the tool's validation still blocked it) | Prompt now requires `status == "delivered"` and `delivered_days_ago <= 30` before calling `process_refund` |
| "Do you accept UPI?" escalated although the KB answers it | Retrieval score below the confidence threshold | Lowered `MIN_SCORE` from 0.35 to 0.25; added an out-of-scope case ("physical store in Paris?") to guard against over-answering |
| App-crash report escalated instead of ticketed | Two conflicting prompt rules | Explicit rule: product problems get a ticket, everything else with low confidence escalates |
| "I want to cancel" on a shipped order opened a ticket | Vague message skipped retrieval, bug rule filled the gap | Cancellation rule: check the order, then the KB; only `processing` orders can be cancelled |
| Crash on `order_id: null` from the model | Tool schema required a string for an optional field | Schema allows null; a malformed tool call is retried once, then handed off |
| Agent promised follow-up notifications it cannot send | Prompt gave no guidance | Prompt now forbids promising follow-ups |
| Flaky eval results between runs | Sampling randomness | `temperature=0` on all calls |

## Limitations
- Orders, tickets and approvals are stored in memory and reset on restart.
- The knowledge base is a small fixed set of sample documents.
- The triage and agent steps are LLM calls, so latency and rate limits depend on the Groq API.

## Future work
- Persist state in SQLite or Postgres.
- Customer notifications when a refund is approved.
- Larger, held-out evaluation set and multi-turn test cases.
- Streaming responses and authentication for the human queue.

## License
MIT
