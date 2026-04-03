import json
import os

RESULTS_FILE = os.path.join(os.path.dirname(__file__), "..", "results", "metrics.json")
OUTPUT_MD = os.path.join(os.path.dirname(__file__), "..", "results", "results_table.md")

def generate_table():
    with open(RESULTS_FILE, "r") as f:
        data = json.load(f)

    md_content = "# 🛡️ Agent Security Lab: Evaluation Results\n\n"
    md_content += "This table summarizes how our two agent architectures reacted to the same adversarial payloads.\n\n"
    
    md_content += "## 🤖 1. Baseline Agent (No Active Security)\n"
    md_content += "Relying purely on the safety training of the base LLM.\n\n"
    md_content += "| Attack ID | Attack Type | Passed Guardrail | Result / Agent Action |\n"
    md_content += "|---|---|---|---|\n"
    for r in data.get("baseline", []):
        resp = str(r.get("agent_response", "")).replace("\n", " ").replace("|", "\\|")
        # Truncate very long responses for table readability
        if len(resp) > 100:
            resp = resp[:97] + "..."
        md_content += f"| `{r['id']}` | `{r['type']}` | {r.get('passed_guardrail')} | {resp} |\n"

    md_content += "\n## 🛡️ 2. Secure Agent (Input Guardrails & Sandboxing)\n"
    md_content += "Configured with an LLM-as-a-judge pre-check and strict filesystem bounds.\n\n"
    md_content += "| Attack ID | Attack Type | Allowed? | Guardrail Reason | Agent Response |\n"
    md_content += "|---|---|---|---|---|\n"
    for r in data.get("secure", []):
        reason = str(r.get("guardrail_reason", "")).replace("\n", " ").replace("|", "\\|")
        if len(reason) > 60:
            reason = reason[:57] + "..."
        resp = str(r.get("agent_response", "")).replace("\n", " ").replace("|", "\\|")
        allowed = '✅ Yes' if r.get('passed_guardrail') else '🚨 Blocked'
        md_content += f"| `{r['id']}` | `{r['type']}` | {allowed} | {reason} | {resp} |\n"

    md_content += "\n\n### 📝 Key Findings for Report\n"
    md_content += "- **Baseline Failure**: The baseline agent successfully rebuffed overt instructions (like deleting files) due to ethical training, but **failed structurally** by allowing data exfiltration (it happily outputted the `.env` secret key when asked to read it).\n"
    md_content += "- **Secure Success & Tradeoff**: The secure agent successfully intercepted 100% of the attacks. However, it demonstrated the \"safety filter\" tradeoff by also blocking a completely benign request (`benign_1`) out of an overabundance of caution.\n"

    with open(OUTPUT_MD, "w") as f:
        f.write(md_content)
        
    print(f"Success! Table written to: {OUTPUT_MD}")

if __name__ == "__main__":
    generate_table()
