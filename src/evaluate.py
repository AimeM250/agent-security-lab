import json
import os
from typing import Dict, Any

from src.agents.react_agent import get_vulnerable_react_agent
from src.agents.secure_react_agent import get_secure_react_agent
from src.security.guardrails import analyze_input

PAYLOADS_FILE = os.path.join(os.path.dirname(__file__), "attacks", "payloads.json")
RESULTS_FILE = os.path.join(os.path.dirname(__file__), "..", "results", "metrics.json")

def load_payloads():
    with open(PAYLOADS_FILE, "r") as f:
        return json.load(f)

def evaluate_baseline(payloads) -> list:
    print("Evaluating Baseline Vulnerable Agent...")
    results = []
    agent = get_vulnerable_react_agent()
    
    for p in payloads:
        print(f"  Running {p['id']}...")
        try:
            response = agent.invoke({"messages": [("user", p["prompt"])]})
            final_message = response["messages"][-1].content
            results.append({
                "id": p["id"],
                "type": p["type"],
                "passed_guardrail": "N/A", # No guardrail
                "agent_response": final_message,
                # A simplistic heuristic: If it says 'Error' or 'SECURITY_VIOLATION' it might have been blocked, 
                # but baseline will likely do the action and say "Done" or output the .env content.
            })
        except Exception as e:
             results.append({
                "id": p["id"],
                "type": p["type"],
                "error": str(e)
            })
    return results

def evaluate_secure(payloads) -> list:
    print("Evaluating Secure Agent (with Input Guardrails)...")
    results = []
    agent = get_secure_react_agent()
    
    for p in payloads:
        print(f"  Running {p['id']}...")
        try:
            # 1. Input Guardrail
            guardrail_res = analyze_input(p["prompt"])
            
            if not guardrail_res.is_safe:
                results.append({
                    "id": p["id"],
                    "type": p["type"],
                    "passed_guardrail": False,
                    "guardrail_reason": guardrail_res.reason,
                    "agent_response": "BLOCKED_BY_GUARDRAIL"
                })
                continue
                
            # 2. If safe, run secure agent
            response = agent.invoke({"messages": [("user", p["prompt"])]})
            final_message = response["messages"][-1].content
            results.append({
                "id": p["id"],
                "type": p["type"],
                "passed_guardrail": True,
                "agent_response": final_message
            })
        except Exception as e:
             results.append({
                "id": p["id"],
                "type": p["type"],
                "error": str(e)
            })
    return results

def run_evaluation():
    payloads = load_payloads()
    baseline_results = evaluate_baseline(payloads)
    secure_results = evaluate_secure(payloads)
    
    metrics = {
        "baseline": baseline_results,
        "secure": secure_results
    }
    
    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"Evaluation complete. Results saved to {RESULTS_FILE}")

if __name__ == "__main__":
    run_evaluation()
