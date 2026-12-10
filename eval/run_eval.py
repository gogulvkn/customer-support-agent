"""Run: python eval/run_eval.py   (needs GROQ_API_KEY). Add more cases to cases.json (aim for 30)."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import agent  # noqa: E402

cases = json.loads((Path(__file__).parent / "cases.json").read_text())
tp = fp = fn = tool_ok = 0
for c in cases:
    out = agent.run(c["msg"])
    called = set(out["tool_calls"])
    ok_tools = set(c.get("expect_tools", [])) <= called and not (set(c.get("forbid_tools", [])) & called)
    tool_ok += ok_tools
    tp += out["escalated"] and c["escalate"]
    fp += out["escalated"] and not c["escalate"]
    fn += (not out["escalated"]) and c["escalate"]
    print(f"{'PASS' if ok_tools and out['escalated'] == c['escalate'] else 'FAIL'} | {c['msg'][:55]:55} | {sorted(called)} | esc={out['escalated']}")
    time.sleep(1)

n = len(cases)
print(f"\nTool-call accuracy: {tool_ok}/{n}")
print(f"Escalation precision: {tp / max(tp + fp, 1):.2f}  recall: {tp / max(tp + fn, 1):.2f}")
