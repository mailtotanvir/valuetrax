# 🚀 valuetrax — ePMO & Vendor FinOps Intelligence Swarm

`valuetrax` is a multi-agent ePMO (Enterprise Project Management Office) and Vendor FinOps intelligence cockpit. It continuously audits project milestones, budgets, and vendor SLA logs to identify overruns, delays, and critical compliance breaches. 

To safeguard enterprise finances and secure system changes, `valuetrax` enforces **Agent Token Economics (FinOps)** tracking and two strict manual human review gates—optimizing model selection costs while keeping human leaders firmly in control.

---

## 📊 Executive FinOps Cockpit Console

The platform provides a futuristic frosted-glass executive dashboard featuring multi-criteria portfolio scoreboard gauges, active RAG status charts, interactive model-cost comparison boards, trace logs, and side-by-side strategy inspectors:

![valuetrax ePMO FinOps Cockpit Dashboard](static/dashboard.png)

---

## 📐 Swarm Architecture & Token Economics Path

The swarm shifts traditional PMO reporting into an active decision support and billing optimization loop:

```mermaid
graph TD
    Alert["Risk Event: Overrun, SLA Breach"] --> Super["Supervisor & Portfolio Intelligence Specialist"]
    
    subgraph "Specialist Customer Swarm"
        Super -->|1. Scan telemetry| Monitor["Continuous Risk Monitor Agent: GPT-4o"]
        Super -->|2. Score SLA metrics| Scorecard["Vendor Scorecard Specialist: Gemini Flash"]
        
        Monitor -->|Project Budget Risks| Prioritize["Portfolio Prioritization Specialist: Claude Sonnet"]
        Scorecard -->|Contract SLA Violations| Prioritize
        
        Prioritize -->|Proposed Budget Reallocation| HITL_Realloc{"HITL Gate 1: Reallocation Sign-Off"}
        Prioritize -->|Proposed Vendor SLA Penalty| HITL_Penalty{"HITL Gate 2: Penalty Notice Sign-Off"}
    end
    
    HITL_Realloc -->|Approved Reallocation| SQLite[("SQLite PMO & FinOps DB")]
    HITL_Penalty -->|Approved SLA Credit| SQLite
    
    HITL_Realloc -->|Rejected with Comments| Prioritize
    HITL_Penalty -->|Rejected with Comments| Prioritize
    
    SQLite --> ExecutiveNarrative["Narrative Generation & FinOps Cost Audit"]
    ExecutiveNarrative --> Dashboard["UI Executive PMO Dashboard"]
```

### Specialized Swarm Agents & Provider Routing:
1. **Supervisor Agent**: Manages the pipeline, maps specialists to cost-effective models, and tracks input/output token cost allocations.
2. **Continuous Risk Monitor Agent**: Audits project burn-rates, timelines, and milestones (e.g., using GPT-4o for complex risk synthesis).
3. **Vendor Scorecard Specialist**: Integrates SLA logs, contract deadlines, and service uptime (e.g., routed to Gemini 1.5 Flash for high-frequency, low-cost audits).
4. **Portfolio Prioritization Specialist**: Recommends budget reallocations or penalty notices (routed to Claude 3.5 Sonnet for high-quality strategic proposals).

---

## 🪙 Token Economics & FinOps Governance

To prevent runaway agent expenses, `valuetrax` treats token costs as a core design priority:
- **Task per Token (TPT) Efficiency**: Real-time ratio tracking measuring solved portfolio remediations per 100k tokens consumed.
- **FinOps Budget Envelopes**: Enforces strict budgets (e.g. max $1.50 per remediation run) on every execution, tracking input/output tokens and billing them using actual provider cost schedules.
- **Provider Cost Evaluation Matrix**: An interactive dashboard matrix comparing OpenAI, Anthropic, Gemini, and Local Ollama on pricing (input/output per million), average latency, and task accuracy ratings.

---

## 🚦 Dual Manual Human-in-the-Loop Safeguards

- **Gate 1: Budget Reallocation Approval**: When a project triggers a RED RAG status due to overrunning costs, the *Prioritization Specialist* calculates and proposes reallocating contingency funds or pausing non-essential milestones. Pauses for manual ePMO Director sign-off.
- **Gate 2: Vendor SLA Penalty Sign-Off**: If a vendor violates operational SLAs, the *Scorecard Specialist* drafts a formal service-credit penalty note. Pauses for a Vendor Manager to authorize the credit before updating ledgers.

---

## 🔌 Enterprise PPM Connect & MCP Router

To operate as part of an integrated enterprise ecosystem rather than a standalone silo, `valuetrax` incorporates a bi-directional integration layer connecting to leading PPM solutions:
1. **Atlassian Jira Align**: Syncs sprint velocity logs, epic hierarchies, and active feature roadmaps.
2. **Planview Enterprise Portfolio**: Maps strategic contingency funds and logs transaction write-backs.
3. **Broadcom Clarity PPM**: Audits contractor staffing resource pools and active timesheet burn-rates.

### 🤖 Model Context Protocol (MCP) Server
`valuetrax` exposes standard, schema-compliant MCP tool definitions so external AI agents (e.g., Cursor, Claude desktop, custom LLMs) can auto-discover and trigger actions directly inside the connected enterprise ecosystem:
- **`get_ppm_project_metrics`**: Tool to query budgets, velocity, and staff allocations.
- **`sync_contingency_reallocation`**: Tool to push approved budget allocations back to Planview ledger accounts.
- **`create_sla_violation_jira_align_ticket`**: Tool to automatically create a blocking ticket on dependent Jira Epics.

---

## 📂 Project Structure

```
/home/tanvir/valuetrax/
├── config.py             # FinOps model pricing tables & RAG limits
├── database.py           # Projects, Vendors, SLAs, and FinOps tables
├── main.py               # FastAPI routers and background tasks
├── requirements.txt      # Base dependencies
├── static/               # Control plane UI files
│   ├── index.html        # Frosted glass dashboard
│   ├── app.css           # Styling sheets
│   └── app.js            # Customer registry controllers
├── services/             # Orchestration layers
│   ├── __init__.py
│   ├── orchestrator.py   # State machine, trace loggers, and reallocations
│   └── agents/           # Specialized agent prompt configurations
│       ├── __init__.py
│       ├── risk_monitor.py
│       ├── scorecard.py
│       └── prioritize.py
├── test_pmo.py           # Integration checks (FinOps ledgers & states)
└── README.md             # Developer documentation
```

---

## 🛠 Tech Stack & Quickstart

- **Backend**: Python 3.11+, FastAPI, Uvicorn, SQLite
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (ES6)

### 🚀 Getting Started

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch the Server**:
   ```bash
   uvicorn main:app --port 8003 --reload
   ```

3. **Access the Console**:
   Open **[http://localhost:8003](http://localhost:8003)** in your browser, select the overrunning project (e.g. *Project Aurora*), and trigger a mock alert stream to watch the Swarm coordinate!
