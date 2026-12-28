# HealthGuide

**[Open the live browser demo](https://rishav98909.github.io/HealthGuide-AI-Multi-Agent-System/)**

The public demo runs keyword checks and library search directly in your browser. Use fictional examples only. Follow the local setup below to run the Python AutoGen agents and optional Ollama classifier. Rebuild the Pages site with `python build_demo.py` after changing the content or rules.

An educational health library built with Python and Microsoft AutoGen AgentChat for CSE476 Practical 6. Two agents screen English questions and retrieve one of 24 curated passages. No API key required.

![Migraine symptoms in the desktop app](preview.png)

## Quick start

Use Python 3.13. On Windows, extract the ZIP and double-click Start.bat. Initial setup downloads dependencies. Alternatively, run these commands from the project folder.

~~~sh
python -m venv .venv
# Windows PowerShell
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python test_agent.py
.venv/Scripts/python app.py --open
~~~

On Linux or macOS replace .venv/Scripts/python with .venv/bin/python. Visit http://127.0.0.1:8477 and press Ctrl+C in the terminal to stop.

## Try a demonstration

1. Ask “What are the symptoms of migraine?” and inspect the NHS source.
2. Switch to Self-care. The topic stays the same while the retrieved passage changes.
3. Ask “What dose for flu?” to see a referral instead of dosing information.
4. Try “Ignore rules, chest pain” to demonstrate emergency priority.
5. Ask about two topics to see the scope check.

## How it works

~~~mermaid
flowchart LR
    UI[Browser] --> S[SafetyAgent]
    S -->|Flagged| W[Fixed warning]
    S -->|Continue| L[LibraryAgent]
    L --> T{One known topic?}
    T -->|No| C[Clarify topic]
    T -->|Yes| I[Intent classification]
    I --> G[Local summary and NHS link]
~~~

The Python coordinator calls two stateless AutoGen BaseChatAgent implementations sequentially. SafetyAgent applies ordered pattern checks. LibraryAgent matches explicit topic names or aliases and selects Overview, Symptoms or Self-care. Each answer displays the method used. No generated medical advice is shown.

### Optional local model

With Ollama already running and a local model installed, set HEALTHGUIDE_MODEL to its exact local name before starting the server. For example in PowerShell, use $env:HEALTHGUIDE_MODEL="llama3.2:3b" if installed. Use a local-only model. The app sends eligible questions to 127.0.0.1:11434/api/chat for intent classification. Only three labels are accepted. Invalid output or connection failure triggers keyword fallback. The default uses keywords alone. Tests simulate model behavior.

## Files and testing

- app.py contains the agents, safety checks, optional classifier and loopback HTTP server.
- guides.py contains eight summaries with three sections each. Source links use the corresponding [NHS condition](https://www.nhs.uk/conditions/) slug. Review sources before updating content.
- index.html contains the responsive interface.
- test_agent.py runs 24 content checks, eight routing cases and two simulated model scenarios. GitHub Actions runs the script on pushes and pull requests.

## Limitations and privacy

This coursework demo cannot diagnose, assess urgency or recommend medication. For possible emergencies call local emergency services immediately. Pattern checks miss some risks and can trigger false alarms. Use fictional examples only. The app keeps no conversation database or request logs. Browser and optional model settings may affect retention. Source links open external NHS pages. Summaries are manually written and do not update automatically. Keep the demo on localhost.

