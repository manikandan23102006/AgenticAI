# Agentic AI: Amazon Fulfilment Centre SLAM Packing Exception Agent & Showcase Application

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/orchestration-LangGraph-orange.svg)](https://github.com/langchain-ai/langgraph)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An enterprise-grade, controlled **Agentic AI System** and **Full-Stack Showcase Application** designed to automate Scan, Label, Apply, Manifest (**SLAM**) package exceptions in Amazon Fulfilment Centres using **LangGraph**, multi-provider LLM routing, and **Human-in-the-Loop** safety guardrails.

---

## 🌟 Key Highlights

- **Controlled Agentic Architecture**: Built using `LangGraph` (`StateGraph`) for deterministic, state-driven execution instead of unpredictable chatbot prompts.
- **Multi-Provider LLM Router**: Seamlessly routes inference requests across **Groq**, **Ollama**, **OpenAI**, **Gemini**, **Anthropic**, **DeepSeek**, or an offline **Mimic** fallback.
- **Human-in-the-Loop (HITL) Guardrail**: Automatically intercepts high-risk compliance or hazardous material (UN3481 Lithium Battery) violations, pausing automated shipping until a human supervisor approves.
- **Full-Stack Showcase Application**: A real-time, dark-glassmorphic web dashboard (HTML5/CSS3/JavaScript + Python Backend API) demonstrating package queue tracking, animated node execution pipelines, and supervisor audit logs.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    SLAMLine["Conveyor SLAM Line Scanner & Scale"] --> KickoutSpur["Exception Spur / Kick-out Area"]
    KickoutSpur --> BackendAPI["Backend HTTP Server (app.py)"]
    
    subgraph Agentic Engine ["LangGraph State Machine Engine"]
        Node1["1. Diagnose SLAM (Weight Delta & SOP Lookup)"] --> Node2["2. Evaluate Operational & Compliance Risk"]
        Node2 --> Condition{High Risk / Hazmat?}
        Condition -- Yes --> Node3["3. Trigger Human-in-the-Loop Safety Intercept"]
        Condition -- No --> Node4["4. Synthesize AI Operator Directive"]
        Node3 --> Node4
    end

    BackendAPI --> Agentic Engine
    Agentic Engine --> LLMRouter["ProviderRouter (Groq / Ollama / Mimic)"]
    BackendAPI <--> Dashboard["Frontend Dashboard UI (index.html)"]
```

---

## 📦 Problem Statement: Amazon SLAM Kickout Bottlenecks

At the final stage of order packaging, **SLAM** lines process thousands of parcels per hour. When a parcel fails automated checks (e.g. weight mismatch, missing hazmat sticker, unreadable barcode, or box dimensional penalty), it is kicked out onto an **Exception Spur**.

Human operators spend substantial time manually diagnosing the failure cause. This system automates the diagnosis and generates instant, review-ready directives while strictly enforcing human sign-offs on hazardous materials.

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10 or higher
- Git

### 2. Installation & Virtual Environment Setup
```bash
# Clone the repository
git clone https://github.com/manikandan23102006/AgenticAI.git
cd AgenticAI

# Create virtual environment
python3 -m venv resources/.venv
source resources/.venv/bin/activate

# Upgrade pip and install all requirements
pip install --upgrade pip
pip install -r resources/requirements.txt
```

### 3. Configure Environment Variables (Optional)
Create `resources/.env` to configure your preferred LLM provider keys:
```ini
# First-Class Hosted Provider
GROQ_API_KEY=your_groq_api_key_here

# Local LLM Provider
OLLAMA_BASE_URL=http://127.0.0.1:11434

# Provider Order Strategy
AUTO_PROVIDER_ORDER=groq,ollama,openai,gemini,mimic
```
*(If no API keys are provided, the system automatically runs on the offline deterministic `Mimic` fallback).*

---

## 🖥️ Launching the Full-Stack Showcase Application

Launch the real-time web dashboard server:
```bash
python3 resources/src/app.py
```
Open your browser and navigate to:
👉 **`http://localhost:5050`**

### Showcase Features:
- 📊 **Interactive Queue**: Test real-world SLAM kickout scenarios (`SP0098412`, `SP0098413`, etc.).
- ⚡ **Animated Pipeline**: Watch LangGraph nodes execute live (`Diagnose` $\rightarrow$ `Evaluate Risk` $\rightarrow$ `Human Gate` $\rightarrow$ `AI Directive`).
- 🚨 **Human-in-the-Loop Card**: Intercepts Hazmat violations with `Approve` and `Reject` buttons.
- 📋 **Supervisor Audit Log**: Tracks human review decisions in real-time with timestamps.
- 🧪 **Custom Scenario Generator**: Input custom package weights and hazmat flags to test the live agent.

---

## 🧪 Running Terminal CLI Verification Demo

Run the automated verification test suite:
```bash
python3 resources/src/run_packing_exception_demo.py
```

---

## 📁 Repository Structure

```text
├── One_Week_Programme_Outline.md
├── README.md
├── References_and_Further_Reading.md
└── resources/
    ├── data/
    │   └── amazon_packing_exceptions.csv       # SLAM kickout test cases
    ├── notebooks/
    │   ├── Day_0_Setup_and_Provider_Check.ipynb
    │   ├── Day_1_LLM_Routing_and_Ollama_Groq_Warmup.ipynb
    │   ├── Day_2_LangGraph_Tool_Calling_State.ipynb
    │   ├── Day_3_Amazon_Visit_Observation_Agent.ipynb
    │   ├── Day_4_RAG_and_Human_in_the_Loop.ipynb
    │   └── Day_5_Capstone_Fulfilment_Centre_Support_Agent.ipynb
    ├── requirements.txt
    ├── src/
    │   ├── app.py                              # Backend HTTP Server & REST API
    │   ├── langgraph_agents.py                 # Core LangGraph agent patterns
    │   ├── packing_exception_agent.py          # Amazon SLAM Exception Agent
    │   ├── providers.py                        # Multi-provider LLM Router
    │   ├── run_packing_exception_demo.py       # Terminal demo & test script
    │   ├── tools.py                            # SLAM exception & safety tools
    │   └── vector_store.py                     # Embeddings & retrieval utilities
    └── templates/
        └── index.html                          # Full-Stack Showcase Dashboard UI
```

---

## 📜 License & Credits

Built as part of the **Agentic AI Bootcamp**. Distributed under the [MIT License](LICENSE).
