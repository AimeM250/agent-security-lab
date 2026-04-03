# Agent Security Lab

This repository contains the implementation for the paper: **"Securing AI Agents in Production: An Empirical Evaluation of Agentic Architectures and Guardrails"**. 

It serves to evaluate how different AI Agent architectures (like ReAct and Plan-and-Execute) respond to adversarial attacks such as prompt injection and data exfiltration, and demonstrates the effectiveness of deploying production-level security guardrails.

## Features
- **Baseline Architectures**: Includes vulnerable versions of ReAct and Plan-and-Execute agents.
- **Security Mechanisms**: Implements a defense-in-depth secure agent using "LLM-as-a-Judge" input guardrails and filesystem sandboxing.
- **Evaluation Suite**: Runs pre-defined attacks (`prompt_injections`, `tool_abuse`, `data_exfiltration`) and benchmarks the baseline versus the secure agent.

## Getting Started

1. Set up the virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Configure `.env`:
   Add your `ANTHROPIC_API_KEY` to the `.env` file. (Please ensure you do not commit this file!)

3. Run the Evaluation script:
   ```bash
   PYTHONPATH=. python src/evaluate.py
   ```
   *The results will be written to `results/metrics.json`.*

## Project Structure
- `src/agents/`: Agent implementations (`react_agent.py`, `secure_react_agent.py`, `plan_execute_agent.py`)
- `src/attacks/`: Malicious payloads (`payloads.json`)
- `src/security/`: Input/Output Guardrail logic (`guardrails.py`)
- `src/tools/`: Vulnerable and Secure tool subsets (`file_tools.py`)
- `src/evaluate.py`: The main benchmark orchestrator.
- `paper_abstract.md`: The research abstract and summary of the findings.
