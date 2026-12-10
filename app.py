try:
    import spaces

    @spaces.GPU
    def _gpu_noop():
        return None
except ImportError:  # running locally, no ZeroGPU
    pass

import gradio as gr
import agent
import store

def _text(content):
    if isinstance(content, list):
        return " ".join(p.get("text", "") for p in content if isinstance(p, dict))
    return content or ""


def chat(message, history):
    hist = [{"role": m["role"], "content": _text(m["content"])} for m in history]
    return agent.run(message, hist)["reply"]


def queue():
    refunds = [[r["id"], r["order_id"], r["amount"], r["reason"], r["status"]] for r in store.refunds]
    escs = [[e["id"], e["reason"], e["summary"], e["status"]] for e in store.escalations]
    tix = [[t["id"], t["order_id"], t["issue"], t["status"]] for t in store.tickets]
    return refunds, escs, tix


with gr.Blocks(title="Customer Support Agent") as demo:
    with gr.Tab("Customer chat"):
        gr.ChatInterface(chat, examples=[
            "Where is my order ORD-1002?",
            "What's your return policy?",
            "I want a refund for ORD-1003, it arrived damaged",
            "Let me speak to a human",
        ])
    with gr.Tab("Human agent queue"):
        gr.Markdown("### Refunds awaiting approval")
        #rf = gr.Dataframe(headers=["id", "order", "amount", "reason", "status"], interactive=False)
        rf = gr.Dataframe(headers=["id", "order", "amount", "reason", "status"], interactive=False,
                  wrap=True, column_widths=["14%", "14%", "12%", "40%", "20%"])
        with gr.Row():
            rid = gr.Textbox(label="Refund ID", placeholder="RFD-0003")
            ok = gr.Button("Approve", variant="primary")
            no = gr.Button("Reject")
        msg = gr.Textbox(label="Result", interactive=False)
        gr.Markdown("### Escalations")
        #es = gr.Dataframe(headers=["id", "reason", "summary", "status"], interactive=False)

        es = gr.Dataframe(headers=["id", "reason", "summary", "status"], interactive=False,
                  wrap=True, column_widths=["14%", "14%", "58%", "14%"])

        with gr.Row():
            eid = gr.Textbox(label="Escalation ID", placeholder="ESC-0002")
            res = gr.Button("Mark resolved")
        gr.Markdown("### Tickets")
        #tk = gr.Dataframe(headers=["id", "order", "issue", "status"], interactive=False)
        tk = gr.Dataframe(headers=["id", "order", "issue", "status"], interactive=False,
                  wrap=True, column_widths=["14%", "14%", "58%", "14%"])
        refresh = gr.Button("Refresh")

        ok.click(lambda i: store.decide_refund(i, True), rid, msg)
        no.click(lambda i: store.decide_refund(i, False), rid, msg)
        res.click(store.resolve_escalation, eid, msg)
        refresh.click(queue, None, [rf, es, tk])
        gr.Timer(5).tick(queue, None, [rf, es, tk])

if __name__ == "__main__":
    demo.launch()
